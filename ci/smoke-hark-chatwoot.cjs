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
    if (u.origin === 'https://app.chatwoot.com') {
      if (u.pathname === '/packs/js/sdk.js') return route.fulfill({contentType:'application/javascript', body:realSdk});
      if (req.resourceType() === 'document') return route.fulfill({contentType:'text/html',body:'<!doctype html><html lang="en"><body>Isolated Chatwoot iframe fixture</body></html>'});
      return route.abort();
    }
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
const realSdk=fs.readFileSync(process.env.CHATWOOT_SDK_FIXTURE,'utf8');
assert(realSdk.length>5000 && realSdk.includes('chatwootSDK'),'live public SDK fixture expected');
const broken=process.env.CHATWOOT_NEGATIVE==='1';
(async()=>{
 const site=await serve();
 try {
  for (const [engine,launcher] of [['chromium',chromium],['webkit',webkit]]) {
    const browser=await launcher.launch();
    try {
      for(let round=1;round<=3;round++){
        const [ctx,page]=await open(browser,site.base,{},true);
        try {
          const errors=[]; page.on('pageerror',e=>errors.push(e.stack||String(e)));
          const el=page.locator('iframe#chatwoot_live_chat_widget');
          await el.waitFor({state:'attached'});
          const child=await (await el.elementHandle()).contentFrame();
          assert(child);
          await child.waitForURL(/app\.chatwoot\.com/);
          assert.equal(await page.locator('.woot-widget-bubble').count(),0,'bubble must still be absent before SDK loads');
          assert.equal(await page.evaluate(()=>window.$chatwoot.hideMessageBubble),!broken,'initial mute state before widget');
          const send=async (event,attrs={})=>child.evaluate(([target,event,data])=>parent.postMessage('chatwoot-widget:'+JSON.stringify({event,...data}),target),[site.base,event,attrs]);
          await send('handleNotificationDot',{unreadMessageCount:1});
          await page.waitForTimeout(120);
          if(broken){
            assert.equal(errors.length,1); assert.match(errors[0],/Cannot read properties of null \(reading 'classList'\)/);
          }else assert.equal(errors.length,0,errors.join('\n'));
          await send('loaded',{config:{authToken:'only-local-fixture',channelConfig:{widgetColor:'#341642'}}});
          await page.locator('.woot-widget-bubble').first().waitFor({state:'attached'});
          await page.waitForFunction(()=>window.$chatwoot.hideMessageBubble===false);
          await send('handleNotificationDot',{unreadMessageCount:2});
          await page.locator('.woot-widget-bubble.unread-notification').first().waitFor({state:'attached'});
          assert.equal(errors.length,broken?1:0,errors.join('\n'));
          console.log('[CHATWOOT EARLY-READY PASS]',JSON.stringify({engine,round,negative:broken, earlyErrors:errors.length,lateUnread:'visible-state'}));
        }finally{await ctx.close();}
      }
    }finally{await browser.close();}
  }
 }finally{await site.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
