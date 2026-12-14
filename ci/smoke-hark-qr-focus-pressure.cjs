const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const crypto = require('node:crypto');
const { chromium, webkit } = require(process.env.NOTICE_PLAYWRIGHT ||
  path.join(process.env.RUNNER_TEMP, 'ez-faq-playwright/node_modules/playwright'));

const STACK = 'dialog[open].notice-stack-layer .notice-stack--tactile';
const DETAILS = 'dialog[open].notice-modal-layer .popup-title';
const A = { id: 71001, title: 'Fixture notice A', content: '<p>Fixture A</p>', created_at: 1797000000, tags: ['弹窗'], sort: 2 };
const B = { id: 71002, title: 'Fixture notice B', content: '<p>Fixture B</p>', created_at: 1797000001, tags: ['弹窗'], sort: 1 };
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
  const mime = { '.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.json':'application/json', '.svg':'image/svg+xml', '.png':'image/png' };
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
  const { fixtureEntrySearch, ...browserOptions } = opts;
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', ...browserOptions });
  let servedNotices = 0;
  const errors = [];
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
    if (endpoint === '/passport/auth/login') data = { auth_data:'Bearer notice-fixture-not-a-real-secret', token:'notice-fixture', is_admin:0 };
    if (endpoint === '/user/getSubscribe') data = imports ?
      {plan_id:7, plan:{id:7,name:'Fixture Test Plan'}, u:0,d:0,transfer_enable:1073741824000,expired_at:0,subscribe_url:SUB,allow_new_period:0} :
      {plan_id:null, u:0, d:0, transfer_enable:0, expired_at:0};
    if (endpoint === '/user/info') data = { id:42, email:'notice-fixture@example.test', plan_id:imports?7:null, balance:0, commission_balance:0, is_admin:0 };
    if (endpoint === '/user/getStat') data = [0,0,0];
    if (endpoint === '/user/checkLogin') data = { is_login:true,is_admin:false };
    if (endpoint === '/guest/comm/config' || endpoint === '/user/comm/config') data = {
      currency: 'CNY', currency_symbol: '¥', is_email_verify: 0, is_invite_force: 0,
      email_whitelist_suffix: 0, is_recaptcha: 0, tos_url: ''
    };
    if (endpoint === '/user/notice/fetch') { data = imports ? [] : [A,B]; servedNotices++; }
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
const mode=process.env.QR_LOCAL_CASE||'natural';
const tries=+(process.env.QR_LOCAL_ROUNDS||24);
const engine=process.env.QR_LOCAL_ENGINE||'webkit';
const verifyPatch=process.env.QR_LOCAL_EXPECT_PATCH==='1';
const state=async q=>q.evaluate(el=>{
 const f=document.activeElement;
 return {open:el.open,modal:el.matches(':modal'),focusInside:el.contains(f),active:f?.tagName,
   atTrigger:f===document.querySelector('button.qrcode-action'), events:window.__qrFocusTrace||[]};
});
async function trace(p,q) {
 await q.evaluate(el=>{
  window.__qrFocusTrace=[];
  const save=(s,e)=>window.__qrFocusTrace.push({kind:s,target:e?.target?.tagName,related:e?.relatedTarget?.tagName,
   active:document.activeElement?.tagName,modal:el.matches(':modal'),open:el.open,at:Math.round(performance.now()),
   key:e?.key, trusted:e?.isTrusted});
  document.addEventListener('focusin',e=>save('in',e),true);
  document.addEventListener('focusout',e=>save('out',e),true);
  el.addEventListener('close',e=>save('close',e));
  el.addEventListener('cancel',e=>save('cancel',e));
  el.addEventListener('transitionend',e=>save('end:'+e.propertyName,e));
  el.addEventListener('transitioncancel',e=>save('swap:'+e.propertyName,e));
  document.addEventListener('keydown',e=>{if(e.key==='Escape'||e.code==='Space')save('key',e);},true);
  new MutationObserver(()=>save('attr')).observe(el,{attributes:true,attributeFilter:['open']});
 });
}
async function until(p,what,ms=5000){
 await p.waitForFunction(what,undefined,{timeout:ms});
}
const opening=()=>{const e=document.querySelector('dialog.qrcode-modal-layer');return e.open&&e.matches(':modal')&&e.contains(document.activeElement)};
const closed=()=>{const e=document.querySelector('dialog.qrcode-modal-layer');return !e.open&&document.activeElement===document.querySelector('button.qrcode-action')};
(async()=>{
 const site=await serve(), browser=await (engine==='webkit'?webkit:chromium).launch();
 let stats={engine,mode,scope:online?'online-isolated':'compiled-isolated',tries,verifyPatch,opened:0,escaped:0,recovered:0,expectedLateFailures:0,unexpected:0};
 try {
 for(const reducedMotion of ['no-preference','reduce']){
  const [ctx,p]=await open(browser,site.base,{viewport:{width:390,height:844},hasTouch:true,isMobile:true,reducedMotion},true);
  try{
   const launcher=p.locator('button.qrcode-action');
   if(!(await launcher.isVisible())){
    await p.locator('.subscription-actions button').filter({hasText:/导入订阅|Import\s+Subscription/i}).click();
   }
   await launcher.waitFor({state:'visible'});
   const q=p.locator('dialog.qrcode-modal-layer');
   await trace(p,q);
   for(let i=0;i<tries;i++){
    try{
      const prior=(await state(q)).events;
      const eventIndex=prior.length, closeCount=prior.filter(a=>a.kind==='close').length;
      if(mode==='mixed'&&i%3===1){
        await q.evaluate(el=>el.addEventListener('close',()=>{
          queueMicrotask(()=>document.activeElement?.blur());
        },{once:true}));
      }
      if(mode==='late'&&i%2===0){
        await q.evaluate(el=>{
          window.qrLateFired=false; window.qrLateDone=false;
          const m=new MutationObserver(()=>{
            if(!el.open)return;
            m.disconnect();setTimeout(()=>{
              if(el.open && el.contains(document.activeElement)) document.activeElement.blur();
              window.qrLateFired=el.open&&document.activeElement===document.body;
              window.qrLateDone=true;
            },520);
          });
          m.observe(el,{attributes:true,attributeFilter:['open']});
        });
      }
      // Real keyboard open; only the regular QR trigger is focused here, never modal content.
      await launcher.focus();
      await p.keyboard.press('Space');
      await until(p,opening);
      stats.opened++;
      if(mode==='late'&&i%2===0){
        await p.waitForFunction(()=>window.qrLateDone,undefined,{timeout:1800});
        assert(await p.evaluate(()=>window.qrLateFired),'fault fixture must actually move native focus to BODY');
        await p.waitForTimeout(200);
        const s=await state(q);
        if(!s.focusInside&&!verifyPatch){
         stats.expectedLateFailures++;
         console.log('[QR LATE BASELINE]',JSON.stringify({reducedMotion,i,state:s.events.slice(-9)}));
         await q.locator('[data-hark-dialog-initial-focus]').click();
         await until(p,closed);
         continue;
        }
        assert(s.focusInside,'late BODY loss trapped focus outside modal');
        stats.recovered++;
      }
      await p.keyboard.press('Escape');
      await until(p,closed);
      await p.waitForFunction(n=>window.__qrFocusTrace.filter(x=>x.kind==='close').length>n,closeCount,{timeout:2500});
      const tr=(await state(q)).events.slice(eventIndex);
      assert.equal(tr.filter(x=>x.kind==='key'&&x.key==='Escape'&&x.trusted).length,1,'require exactly one trusted Escape per close');
      assert.equal(tr.filter(x=>x.kind==='cancel'&&x.trusted).length,1,'require exactly one native cancel');
      assert.equal(tr.filter(x=>x.kind==='close'&&x.trusted).length,1,'require exactly one native close');
      stats.escaped++;
    }catch(e){
      stats.unexpected++;const s=await state(q).catch(()=>null);console.log('[QR OFFLINE FAILURE]',JSON.stringify({reducedMotion,i,error:e.message,state:s?.events.slice(-17),active:s?.active,open:s?.open}));
      break;
    }
   }
  }finally{await ctx.close();}
 }
 }finally{await browser.close();await site.close();}
 console.log('[QR OFFLINE SUMMARY]',JSON.stringify(stats));
 assert.equal(stats.unexpected,0);
 if(mode==='late'&&verifyPatch)assert.equal(stats.recovered,2*Math.ceil(tries/2));
 if(mode==='late'&&!verifyPatch)assert(stats.expectedLateFailures>0);
})().catch(e=>{console.error(e);process.exitCode=1;});
