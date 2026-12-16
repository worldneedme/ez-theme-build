const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const crypto = require('node:crypto');
const { inspectPaperArt, assertPaperMetrics } = require('./paper-winter-inspect.cjs');
const { chromium, webkit } = require(process.env.NOTICE_PLAYWRIGHT ||
  path.join(process.env.RUNNER_TEMP, 'ez-faq-playwright/node_modules/playwright'));

const STACK = 'dialog[open].notice-stack-layer .notice-stack--tactile';
const DETAILS = 'dialog[open].notice-modal-layer .popup-title';
const A = { id: 71001, title: '第一条公告信息标题必须完整显示：包括使用说明、更新提醒、账户与帮助中心入口', content: '<p>Fixture A</p>', created_at: 1797000000, tags: ['弹窗'], sort: 2 };
const B = { id: 71002, title: '第二条公告信息标题不被遮挡：请先阅读迁移操作以及服务更新说明后再继续', content: '<p>Fixture B</p>', created_at: 1797000001, tags: ['弹窗'], sort: 1 };
const seenKey = n => `hark_notice_seen_${n.id}_${n.created_at}`;
const online = process.env.NOTICE_ONLINE === '1';
const baseline = process.env.NOTICE_BASELINE === '1';
const SUB = 'https://subscription-fixture.example.test/example-config';
const demourl = 'https://ez1105-hark-demo.vercel.app';

// Use the already-public browser transport codec defined by the existing DEMO
// smoke harness, not deployment secrets or real credentials. Never emit it.
const workflow = fs.readFileSync(process.env.NOTICE_DEPLOY_WORKFLOW, 'utf8');
const codec = workflow.match(/const EZ_KEY = Buffer\.from\('([^']+)', '([^']+)'\);/);
assert(codec, 'expected existing browser codec declaration');
const key = Buffer.from(codec[1], codec[2]);

function apiPath(req) {
  const u = new URL(req.url());
  const marker = '/ez/ez/';
  if (u.pathname.includes(marker)) {
    if (req.method() === 'OPTIONS') return '/fixture-options';
    const payload = Buffer.from(decodeURIComponent(u.pathname.split(marker)[1]), 'base64').toString('utf8');
    const iv = req.headers()['x-iv'] || '';
    if (iv.length !== 16) throw Error('unexpected fixture API encoding');
    const d = crypto.createDecipheriv('aes-128-cbc', key, Buffer.from(iv, 'utf8'));
    return (d.update(Buffer.from(payload, 'base64'), undefined, 'utf8') + d.final('utf8')).split('?')[0];
  }
  const direct=u.pathname.match(/\/(?:api\/v[0-9]+\/)?((?:guest|passport|user)\/[^?]+)$/);
  if (direct && ['xhr','fetch'].includes(req.resourceType())) return '/' + direct[1];
  return '';
}

async function serve() {
  if (online) {
    assert.equal(process.env.NOTICE_BASE_URL, demourl);
    return { base: demourl, close: () => {} };
  }
  const root = path.resolve('dist');
  const mime = { '.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.json':'application/json', '.svg':'image/svg+xml', '.png':'image/png', '.webp':'image/webp' };
  const server = http.createServer((req,res)=>{
    const p = path.resolve(root, '.' + (new URL(req.url, 'http://fixture').pathname === '/' ? '/index.html' : new URL(req.url, 'http://fixture').pathname));
    if (!p.startsWith(root + path.sep) || !fs.existsSync(p) || !fs.statSync(p).isFile()) { res.writeHead(404).end(); return; }
    res.writeHead(200, {'content-type':mime[path.extname(p)] || 'application/octet-stream'});
    fs.createReadStream(p).pipe(res);
  });
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  return { base: `http://127.0.0.1:${server.address().port}`, close: () => new Promise(r=>server.close(r)) };
}
async function open(browser, base, opts, imports = false) {
  const { fixtureEntrySearch, fixtureDetailsArticle, fixtureInitialTheme, fixtureVoucherCredits=0, ...browserOptions } = opts;
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', ...browserOptions });
  let servedNotices = 0;
  const errors = [];
  if (fixtureInitialTheme) await ctx.addInitScript(theme=>localStorage.setItem('theme',theme),fixtureInitialTheme);
  await ctx.addInitScript(() => {
    window.__noticeWrites = [];
    const orig = Storage.prototype.setItem;
    Storage.prototype.setItem = function(k,v) {
      if (this === localStorage && /^hark_notice_seen_7100[12]_/.test(k)) window.__noticeWrites.push([k,v]);
      return orig.call(this,k,v);
    };
  });
  await ctx.route('**/*', async route => {
    const req = route.request();
    const u = new URL(req.url());
    let endpoint;
    try { endpoint = apiPath(req); }
    catch { errors.push('invalid fixture transport'); return route.abort(); }
    if (!endpoint) {
      return u.origin === base && ['GET','HEAD'].includes(req.method()) ? route.continue() : route.abort();
    }
    const headers = { 'access-control-allow-origin':base, 'access-control-allow-methods':'GET, POST, OPTIONS',
      'access-control-allow-credentials':'true',
      'access-control-allow-headers':req.headers()['access-control-request-headers'] || 'authorization, content-type, x-iv, x-ez',
      'content-type':'application/json' };
    if (req.method() === 'OPTIONS') return route.fulfill({status:204,headers});
    let data = [];
    if (endpoint === '/user/traffic-reset/use') { errors.push('fixture may not consume reset credits'); return route.abort(); }
    if (endpoint === '/passport/auth/login') data = { auth_data:'Bearer notice-fixture-not-a-real-secret', token:'notice-fixture', is_admin:0 };
    if (endpoint === '/user/getSubscribe') data = imports ?
      {plan_id:7, plan:{id:7,name:'Fixture Test Plan'}, u:fixtureVoucherCredits?1073741824:0,d:0,transfer_enable:1073741824000,expired_at:0,subscribe_url:SUB,allow_new_period:0} :
      {plan_id:null, u:0, d:0, transfer_enable:0, expired_at:0};
    if (endpoint === '/user/info') data = { id:42, email:'notice-fixture@example.test', plan_id:imports?7:null, balance:0, commission_balance:0, is_admin:0, traffic_reset:{available_credits:fixtureVoucherCredits} };
    if (endpoint === '/user/getStat') data = [0,0,0];
    if (endpoint === '/user/checkLogin') data = { is_login:true,is_admin:false };
    if (endpoint === '/guest/comm/config' || endpoint === '/user/comm/config') data = {
      currency: 'CNY', currency_symbol: '¥', is_email_verify: 0, is_invite_force: 0,
      email_whitelist_suffix: 0, is_recaptcha: 0, tos_url: ''
    };
    if (endpoint === '/user/notice/fetch') {
      data = imports ? [] : [A,B].map(n => fixtureDetailsArticle ? { ...n, content: fixtureDetailsArticle } : n);
      servedNotices++;
    }
    return route.fulfill({status:200,headers,body:JSON.stringify({data,total:data.length||0})});
  });
  const page = await ctx.newPage();
  try {
    await page.goto(base + (fixtureEntrySearch ? '/?'+fixtureEntrySearch+'#/dashboard' : '/#/login'), {waitUntil:'domcontentloaded'});
    if (fixtureEntrySearch) {
      await page.waitForURL(/#\/login(?:\?|$)/);
      assert.equal(new URL(page.url()).search,'?'+fixtureEntrySearch);
    }
    await page.locator('#email').fill('notice-fixture@example.test');
    await page.locator('#password').fill('FixtureOnlyNoServicePassword!1');
    await page.locator('button[type=submit]').click();
    await page.waitForURL(/#\/dashboard(?:\?|$)/,{timeout:20000});
    if (fixtureEntrySearch) assert.equal(new URL(page.url()).search,'?'+fixtureEntrySearch);
    if (!imports) {
      await page.locator(STACK+' .notice-stack-card-1').waitFor({state:'visible'});
      assert(servedNotices > 0, 'actual app must get both notices from its normal endpoint');
    }
    assert.deepEqual(errors,[]);
    return [ctx,page];
  } catch (e) { await ctx.close(); throw e; }
}

assert(!online,'isolated synthetic fixture only');
(async()=>{
 const site=await serve(), w=process.env.EZ_NOTICE_GEOMETRY_ENGINE;
 try{
 for(const [engine,pw] of [['chromium',chromium],['webkit',webkit]]){
  if(w&&w!==engine) continue;
  const b=await pw.launch();
  try{
   for(const [width,height] of [[320,380],[390,844],[1440,900]]){
    const touch=width<=640;
    for(const theme of ['light','dark']){
      const [ctx,page]=await open(b,site.base,{fixtureInitialTheme:theme,fixtureEntrySearch:'christmas=1',viewport:{width,height},hasTouch:touch,isMobile:touch,reducedMotion:'no-preference'});
      try{
       await page.waitForFunction(t=>document.documentElement.dataset.theme===t&&!document.body.classList.contains('theme-switching'),theme);
       const deck=page.locator(STACK); const cards=deck.locator('.notice-stack-card');
       await deck.evaluate(el=>Promise.all(el.getAnimations({subtree:true}).filter(a=>a.effect?.getTiming().iterations!==Infinity).map(a=>a.finished.catch(()=>{}))));
       const snap=await deck.evaluate((el,phone)=>{
          const t=[...el.querySelectorAll('.notice-stack-title')];const rs=t.map(x=>{const node=x.firstChild;const range=new Range();range.selectNodeContents(node); return {rects:[...range.getClientRects()].map(r=>[r.left,r.top,r.right,r.bottom]),height:x.clientHeight,scroll:x.scrollHeight,clamp:getComputedStyle(x).webkitLineClamp};});
          const cards=[...el.querySelectorAll('.notice-stack-card')].map(x=>{const b=x.getBoundingClientRect();return [b.left,b.top,b.right,b.bottom];});
          const gap=phone?cards[1][1]-cards[0][3]:cards[1][0]-cards[0][2];
          return {gap,rs,cards,deck:[el.clientHeight,el.scrollHeight],display:getComputedStyle(el).display,overflow:getComputedStyle(el).overflowY};
       },touch);
       assert.equal(snap.display,'grid'); assert(snap.gap>=8,JSON.stringify(snap));
       assert(snap.rs.every(x=>x.rects.length>=1&&x.scroll<=x.height+1&&x.clamp==='none'),JSON.stringify(snap));
       if(height===380){assert(snap.deck[1]>snap.deck[0]&&snap.overflow==='auto',JSON.stringify(snap));}
       const index=theme==='dark'?1:0; await cards.nth(index).scrollIntoViewIfNeeded();
       const clickable=await cards.nth(index).evaluate(el=>{
        const b=el.getBoundingClientRect(), t=el.querySelector('.notice-stack-title'), r=t.getBoundingClientRect(), d=el.closest('dialog').getBoundingClientRect();
        const x=(r.left+r.right)/2,y=Math.max(r.top,Math.min((r.top+r.bottom)/2,d.bottom-3));
        return document.elementFromPoint(x,y)?.closest('.notice-stack-card')===el && b.width>0;
       }); assert(clickable,'notice title topmost');
       if(touch)await cards.nth(index).tap();else await cards.nth(index).click();
       const detail=page.locator(DETAILS);await detail.waitFor({state:'visible',timeout:6500});
       assert.equal(await detail.innerText(),index?B.title:A.title);
       const close=page.locator('dialog[open].notice-modal-layer .popup-action-btn');
       const pair=await close.evaluate(el=>{const sample=document.createElement('span');sample.style.backgroundColor='var(--theme-color)';el.append(sample);const out=[getComputedStyle(sample).backgroundColor,getComputedStyle(el).backgroundColor];sample.remove();return out;});
       assert.equal(pair[0],pair[1]);
       if(touch)await close.tap();else await close.click(); await detail.waitFor({state:'hidden'});
       console.log(JSON.stringify({pass:true,engine,width,height,theme,gapPx:Math.round(snap.gap),lines:snap.rs.map(x=>x.rects.length),scroll:snap.deck,notice:index+1,detail:'click+close'}));
      }finally{await ctx.close();}
    }
   }
  }finally{await b.close();}
 }
 }finally{await site.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
