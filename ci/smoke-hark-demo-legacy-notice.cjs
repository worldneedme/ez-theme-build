const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const crypto = require('node:crypto');
const { chromium, webkit } = require(process.env.NOTICE_PLAYWRIGHT ||
  path.join(process.env.RUNNER_TEMP, 'ez-faq-playwright/node_modules/playwright'));

const STACK = 'dialog[open].notice-stack-layer .notice-stack--tactile';
const DETAILS = 'dialog[open].notice-modal-layer .popup-title';
const A = { id: 71001, title: '第一条公告信息标题必须完整显示：包括使用说明、更新提醒、账户与帮助中心入口', content: '<p>Fixture A</p>', created_at: 1797000000, tags: ['弹窗'], sort: 2 };
const B = { id: 71002, title: '第二条公告信息标题不被遮挡：请先阅读迁移操作以及服务更新说明后再继续', content: '<p>Fixture B</p>', created_at: 1797000001, tags: ['弹窗'], sort: 1 };
const seenKey = n => `hark_notice_seen_${n.id}_${n.created_at}`;
assert(process.env.NOTICE_ONLINE !== '1','compiled DEMO fixture only');
const baseline = process.env.NOTICE_BASELINE === '1';
const SUB = 'https://subscription-fixture.example.test/example-config';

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
    await page.waitForURL(/#\/dashboard(?:\?|$)/,{timeout:60000,waitUntil:"domcontentloaded"});
    if (fixtureEntrySearch) assert.equal(new URL(page.url()).search,'?'+fixtureEntrySearch);
    if (!imports) {
      await page.locator(STACK+' .notice-stack-card-1').waitFor({state:'visible'});
      assert(servedNotices > 0, 'actual app must get both notices from its normal endpoint');
    }
    assert.deepEqual(errors,[]);
    return [ctx,page];
  } catch (e) { await ctx.close(); throw e; }
}



const article=('<p>'+('公告滚动内容，关闭按钮保持见。'.repeat(9))+'</p>').repeat(32);
const samples=(e,visibleOnly)=>[...e.querySelectorAll('.notice-stack-card')].map(c=>{
 const t=c.querySelector('.notice-stack-title'), a=c.querySelector('.notice-stack-title'), rr=new Range();rr.selectNodeContents(t);
 const dr=e.getBoundingClientRect();const yMax=dr.bottom;
 const lines=[...rr.getClientRects()].filter(r=>r.width>2&&(!visibleOnly||(r.top+r.height/2<yMax-1&&r.top+r.height/2>dr.top+1)));
 const titleMiss=lines.flatMap(r=>[.22,.5,.78].map(f=>document.elementFromPoint(r.left+r.width*f,r.top+r.height*.5)?.closest('.notice-stack-title')!==t)).filter(Boolean).length;
 const css=getComputedStyle(c), ab=a.getBoundingClientRect(), at=document.elementFromPoint(ab.left+ab.width*.5,ab.top+ab.height*.5);
 const titleCss=getComputedStyle(t);
 return {titleMiss,lines:lines.length,titleH:t.clientHeight,titleScroll:t.scrollHeight,clamp:titleCss.webkitLineClamp,filter:css.filter,opacity:+css.opacity,ctaHit:at?.closest('.notice-stack-title')===a};
});
async function cdpPress(ctx,page,p){
 const sess=await ctx.newCDPSession(page); await sess.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:p.x,y:p.y}]});return sess;
}
(async()=>{
 const site=await serve();const by=process.env.ENGINE;let count=0;
 try{
 assert(['chromium','webkit'].includes(by),'explicit browser required');
 const engine=by==='webkit'?webkit:chromium, b=await engine.launch();
 try{
 for(const [width,height] of [[320,380],[390,844],[1440,900]])for(const theme of ['light','dark']){
  const touch=width<=640, i=theme==='light'?0:1;
  const [ctx,page]=await open(b,site.base,{fixtureInitialTheme:theme,fixtureEntrySearch:'christmas=1',fixtureDetailsArticle:article,viewport:{width,height},colorScheme:theme,hasTouch:touch,isMobile:touch,reducedMotion:'no-preference'});
  try{
   const stack=page.locator(STACK); const c=stack.locator('.notice-stack-card').nth(i), cta=c.locator('.notice-stack-title');
   await page.waitForFunction(t=>document.documentElement.dataset.theme===t&&!document.body.classList.contains('theme-switching'),theme);
   await stack.evaluate(el=>Promise.all(el.getAnimations({subtree:true}).filter(a=>a.effect?.getTiming().iterations!==Infinity).map(a=>a.finished.catch(()=>{}))));
   const stat=await stack.evaluate(samples,width===320);assert(stat.every(v=>v.lines>0&&!v.titleMiss&&v.titleScroll<=v.titleH+1&&v.clamp==='none'),JSON.stringify(stat));
   await cta.scrollIntoViewIfNeeded();
   const at=await cta.evaluate(e=>{const a=e.getBoundingClientRect();return {x:a.left+a.width*.55,y:a.top+a.height*.55}});
   assert(await cta.evaluate((e,p)=>document.elementFromPoint(p.x,p.y)?.closest('.notice-stack-title')===e,at));
   let hover=[],depth=[],drag=null, held=[],touchMoved=[],released=[],layoutScroll=[],cardHeights=[];
   const clearTitles=v=>v.length===2&&v.every(c=>!c.titleMiss&&c.ctaHit&&c.filter==='none');
   cardHeights=await stack.locator('.notice-stack-card').evaluateAll(cs=>cs.map(c=>c.offsetHeight));
   if(width===320){
     const max=await stack.evaluate(e=>e.scrollHeight-e.clientHeight);
     const positions=[];
     for(let j=0;j<2;j++){
       const a=stack.locator('.notice-stack-card').nth(j).locator('.notice-stack-title');await a.scrollIntoViewIfNeeded();
       positions.push(await a.evaluate(e=>{const z=e.getBoundingClientRect();return [e.closest('.notice-stack').scrollTop,document.elementFromPoint(z.left+z.width/2,z.top+z.height/2)?.closest('.notice-stack-title')===e]}));
     }
     layoutScroll=[max,...positions];
     assert(positions.every(x=>x[1]),JSON.stringify(layoutScroll));
     await cta.scrollIntoViewIfNeeded();
   }
   if(!touch){
    await page.mouse.move(at.x,at.y);
    await c.evaluate(e=>new Promise(r=>{const t=performance.now();function f(){if(e.hasAttribute('data-notice-hover')||performance.now()-t>850)r();else requestAnimationFrame(f)}requestAnimationFrame(f)}));
    await page.waitForTimeout(300);
    hover=await stack.evaluate(samples,false);
    assert(clearTitles(hover),JSON.stringify({hover}));
    await page.mouse.down();
    await c.evaluate(e=>new Promise(done=>{const end=performance.now()+800;
      function frame(){const m=new DOMMatrixReadOnly(getComputedStyle(e).transform);if(Math.max(Math.abs(m.m13),Math.abs(m.m23))>.002||performance.now()>end)done();else requestAnimationFrame(frame)}requestAnimationFrame(frame)}));
    depth=await c.evaluate(e=>{const m=new DOMMatrixReadOnly(getComputedStyle(e).transform);return [e.hasAttribute('data-notice-pressed'),m.m13,m.m23,e.getAttributeNames().filter(n=>n.startsWith('data-notice')),['--notice-y','--notice-scale','--notice-rx','--notice-ry','--notice-cursor-rx','--notice-cursor-ry'].map(n=>getComputedStyle(e).getPropertyValue(n))]});
    assert(depth[0]&&Math.max(Math.abs(depth[1]),Math.abs(depth[2]))>.002,JSON.stringify(depth));
    held=await stack.evaluate(samples,false);assert(clearTitles(held),JSON.stringify({held}));
    await page.mouse.move(at.x-20,at.y-17,{steps:6});await page.mouse.up();await page.waitForTimeout(200);
    drag=await page.locator(DETAILS).count();assert.equal(drag,0);
   }else if(by==='chromium'&&width===390){
    const sess=await cdpPress(ctx,page,at);
    await c.evaluate(e=>new Promise(done=>{const end=performance.now()+800;
      function frame(){const m=new DOMMatrixReadOnly(getComputedStyle(e).transform);if((m.a*m.a+m.b*m.b)**.5<.97&&m.m42>3||performance.now()>end)done();else requestAnimationFrame(frame)}requestAnimationFrame(frame)}));
    depth=await c.evaluate(e=>{const m=new DOMMatrixReadOnly(getComputedStyle(e).transform);return [e.hasAttribute('data-notice-pressed'),(m.a*m.a+m.b*m.b)**.5,m.m42,e.getAttributeNames().filter(n=>n.startsWith('data-notice')),['--notice-y','--notice-scale','--notice-rx','--notice-ry','--notice-cursor-rx','--notice-cursor-ry'].map(n=>getComputedStyle(e).getPropertyValue(n))]});
    assert(depth[0]&&depth[1]<.97&&depth[2]>3,JSON.stringify(depth));
    held=await stack.evaluate(samples,false);assert(clearTitles(held),JSON.stringify({held}));
    await sess.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:at.x-26,y:at.y}]});
    await c.evaluate(e=>new Promise(done=>{const end=performance.now()+800;
      function frame(){const m=new DOMMatrixReadOnly(getComputedStyle(e).transform);if(Math.max(Math.abs(m.m13),Math.abs(m.m23))>.002||performance.now()>end)done();else requestAnimationFrame(frame)}requestAnimationFrame(frame)}));
    touchMoved=await c.evaluate(e=>{const m=new DOMMatrixReadOnly(getComputedStyle(e).transform);return [e.hasAttribute('data-notice-touch-tilt'),m.m13,m.m23]});
    assert(touchMoved[0]&&Math.max(Math.abs(touchMoved[1]),Math.abs(touchMoved[2]))>.002,JSON.stringify({touchMoved}));
    await sess.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await page.waitForTimeout(220);
    drag=await page.locator(DETAILS).count();assert.equal(drag,0);
   }
   await cta.scrollIntoViewIfNeeded();
   if(width!==320){
    await page.evaluate((sampler)=>{
       const sample=Function('return ('+sampler+')')(), frames=[];
       window.__sampleRebound=frames;
       function sampleFrame(){const stack=document.querySelector('dialog[open].notice-stack-layer .notice-stack--tactile'); if(!stack)return;const el=stack.querySelector('[data-notice-releasing]');if(el)frames.push({phase:el.dataset.noticeReleasing,titles:sample(stack,false)});requestAnimationFrame(sampleFrame)}
       requestAnimationFrame(sampleFrame);
    },samples.toString());
   }
   if(touch)await cta.tap();else await cta.click();
   const detail=page.locator(DETAILS);await detail.waitFor({state:'visible',timeout:7000});assert.equal(await detail.innerText(),i?B.title:A.title);
   if(width!==320){
      const frames=await page.evaluate(()=>window.__sampleRebound||[]);
      assert(frames.length>0,'no rebound frames sampled');
      const bad=frames.find(x=>!clearTitles(x.titles));assert(!bad,JSON.stringify({reboundBad:bad}));
      released=[frames.filter(f=>f.phase==='peak').length,frames.filter(f=>f.phase==='settle').length];
   }
   const pane=page.locator('dialog[open].notice-modal-layer .notice-modal-content');const scroll=await pane.evaluate(e=>{e.scrollTop=500;return {actual:e.scrollTop,max:e.scrollHeight-e.clientHeight}});assert(scroll.actual>0);
   const close=page.locator('dialog[open].notice-modal-layer .popup-action-btn');
   const match=await close.evaluate(e=>{const s=document.createElement('span');s.style.background='var(--theme-color)';e.appendChild(s);const m=getComputedStyle(e).backgroundColor===getComputedStyle(s).backgroundColor;s.remove();return m});assert(match);
   if(touch)await close.tap();else await close.click();await detail.waitFor({state:'hidden'});assert(await page.locator('.dashboard-card.notice-card').isVisible());
   console.log(JSON.stringify({by,width,height,theme,stat,hover,depth,held,touchMoved,released,layoutScroll,cardHeights,drag,scroll,close:match}));count++;
  }catch(e){console.error(JSON.stringify({by,width,height,theme,error:e.message}));if(!process.exitCode)process.exitCode=1;}
  finally{await ctx.close()}
 }
 }finally{await b.close()}
 }finally{await site.close()}
 assert.equal(count,6);
 console.log('passed',count,'of 6');
})().catch(e=>{console.error(e);process.exitCode=1});
