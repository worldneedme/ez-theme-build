const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const crypto = require('node:crypto');
assert(process.env.RUNNER_TEMP && path.isAbsolute(process.env.RUNNER_TEMP), 'require runner temp');
const runner = fs.realpathSync(process.env.RUNNER_TEMP);
const { chromium, webkit } = require(path.join(runner, 'ez-faq-playwright/node_modules/playwright'));
const screenshotDir = path.join(runner, 'hark-real-notice-screenshots');
if (process.env.IMAGE_OUTPUT) {
  assert.equal(path.resolve(process.env.IMAGE_OUTPUT), screenshotDir, 'screenshots must remain in runner temp');
  fs.mkdirSync(screenshotDir, { recursive: true, mode: 0o700 });
  assert.equal(fs.realpathSync(screenshotDir), screenshotDir, 'no screenshot symlink');
}

const STACK = 'dialog[open].notice-stack-layer .notice-stack--tactile';
const DETAILS = 'dialog[open].notice-modal-layer .popup-title';
// Exact titles and calendar dates supplied with the user's decoded DEMO screenshot (2026-12-13).
// Article bodies are synthetic and no live account/session access is used.
const A = { id: 71001, title: '感恩节·感恩有你', content: '<p>演示正文，只验证详情滚动及关闭。</p>', created_at: Date.UTC(2026,10,26,4)/1000, tags: ['弹窗'], sort: 2 };
const B = { id: 71002, title: '特殊时期说明&对应措施', content: '<p>演示正文，只验证详情滚动及关闭。</p>', created_at: Date.UTC(2026,6,25,4)/1000, tags: ['弹窗'], sort: 1 };
const seenKey = n => `hark_notice_seen_${n.id}_${n.created_at}`;
const online = process.env.NOTICE_ONLINE === '1';
assert.notEqual(process.env.NOTICE_BASELINE, '1', 'no baseline override');
const SUB = 'https://subscription-fixture.example.test/example-config';
const demourl = 'https://ez1105-hark-demo.vercel.app';

// Use the already-public browser transport codec defined by the existing DEMO
// smoke harness, not deployment secrets or real credentials. Never emit it.
const workflow = fs.readFileSync(path.join(runner, 'notice-deploy-workflow.yml'), 'utf8');
assert.equal(crypto.createHash('sha256').update(workflow).digest('hex'),
  '1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3', 'fixed DEMO fixture transport source');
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
  assert(!process.env.NOTICE_BASE_URL, 'offline is local dist only');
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
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', timezoneId:'Asia/Shanghai', ...browserOptions });
  let servedNotices = 0;
  const mockCounts={login:0,config:0,check:0,notice:0,other:0};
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
      const kind=req.resourceType();
      const asset=/^\/(?:static|assets|images|theme|css)\//.test(u.pathname);
      const safeRead = ['GET','HEAD'].includes(req.method()) &&
        (![ 'xhr', 'fetch', 'websocket', 'eventsource' ].includes(kind) || asset);
      return u.origin === base && safeRead ? route.continue() : route.abort();
    }
    const category=endpoint==='/passport/auth/login'?'login':endpoint==='/guest/comm/config'||endpoint==='/user/comm/config'?'config':endpoint==='/user/checkLogin'?'check':endpoint==='/user/notice/fetch'?'notice':'other';
    mockCounts[category]++;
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
  let routeStage='goto';
  const diag={responses:{},failed:{},errors:{}};
  const add=(o,k)=>{o[k]=(o[k]||0)+1};
  const classify=req=>{
    try{
      const u=new URL(req.url());
      if(u.origin!==base)return 'other-origin';
      if(req.resourceType()==='document')return 'document';
      if(/^\/static\/js\/[^/]+\.js$/.test(u.pathname))return 'js';
      if(/^\/static\/css\/[^/]+\.css$/.test(u.pathname))return 'css';
      if(u.pathname==='/css/hark-ios-fade.css')return 'seam';
      if(['xhr','fetch'].includes(req.resourceType()))return 'api';
      return 'other-static';
    }catch{return 'other';}
  };
  page.on('response',r=>add(diag.responses,classify(r.request())+'-'+r.status()));
  page.on('requestfailed',req=>add(diag.failed,classify(req)));
  page.on('pageerror',e=>add(diag.errors,['TypeError','SyntaxError','ReferenceError','EvalError','RangeError','URIError','Error'].includes(e.name)?e.name:'Other'));
  try {
    await page.bringToFront();
    const beforeVisibility=await page.evaluate(()=>({visible:document.visibilityState==='visible'&&!document.hidden,focused:document.hasFocus()}));
    assert(beforeVisibility.visible,'fresh product context must be foreground before navigation');
    await page.goto(base + (fixtureEntrySearch ? '/?'+fixtureEntrySearch+'#/dashboard' : '/#/login'), {waitUntil:'domcontentloaded'});
    routeStage='initial-login-route';
    if (fixtureEntrySearch) {
      await page.waitForURL(/#\/login(?:\?|$)/);
      // Require both hash and requested synthetic query to finish routing.
      const expected='?'+fixtureEntrySearch;
      const initialMatch=new URL(page.url()).search===expected;
      console.log('HARK_STATIC_OPEN_QUERY '+JSON.stringify({stage:'login',initialMatch}));
      await page.waitForFunction(({search,base})=>location.origin===base&&/^#\/login(?:\?|$)/.test(location.hash)&&location.search===search,{search:expected,base},{timeout:1500}).catch(()=>{throw Error('static-login-route-or-search-mismatch')});
      assert.equal(new URL(page.url()).search,expected,'static-login-search-final-mismatch');
    }
    routeStage='login-input';
    await page.locator('#email').fill('notice-fixture@example.test');
    await page.locator('#password').fill('FixtureOnlyNoServicePassword!1');
    await page.locator('button[type=submit]').click();
    routeStage='post-login-dashboard';
    await page.waitForURL(/#\/dashboard(?:\?|$)/,{timeout:60000,waitUntil:"domcontentloaded"});
    if (fixtureEntrySearch) {
      const expected='?'+fixtureEntrySearch;
      const initialMatch=new URL(page.url()).search===expected;
      console.log('HARK_STATIC_OPEN_QUERY '+JSON.stringify({stage:'dashboard',initialMatch}));
      await page.waitForFunction(({search,base})=>location.origin===base&&/^#\/dashboard(?:\?|$)/.test(location.hash)&&location.search===search,{search:expected,base},{timeout:1500}).catch(()=>{throw Error('static-dashboard-route-or-search-mismatch')});
      assert.equal(new URL(page.url()).search,expected,'static-dashboard-search-final-mismatch');
    }
    if (!imports) {
      await page.locator(STACK+' .notice-stack-card-1').waitFor({state:'visible'});
      assert(servedNotices > 0, 'actual app must get both notices from its normal endpoint');
    }
    assert.deepEqual(errors,[]);
    const afterVisibility=await page.evaluate(()=>({visible:document.visibilityState==='visible'&&!document.hidden,focused:document.hasFocus()}));
    console.log('HARK_STATIC_FOREGROUND '+JSON.stringify({before:beforeVisibility,after:afterVisibility}));
    assert(afterVisibility.visible,'actual product page must remain foreground');
    return [ctx,page];
  } catch (e) {
    const state=await page.evaluate(({base,fixtureEntrySearch})=>{
      const hash=location.hash;
      return {origin:location.origin===base,query:!fixtureEntrySearch||location.search==='?'+fixtureEntrySearch,
        route:/^#\/login(?:\?|$)/.test(hash)?'login':/^#\/dashboard(?:\?|$)/.test(hash)?'dashboard':hash===''?'empty':'other',
        ready:document.readyState,app:!!document.querySelector('#app'),appChildren:document.querySelector('#app')?.children.length||0,
        loginInput:!!document.querySelector('#email'),passwordInput:!!document.querySelector('#password'),
        scripts:document.scripts.length,modules:[...document.scripts].filter(x=>x.type==='module').length};
    },{base,fixtureEntrySearch}).catch(()=>null);
    console.log('HARK_STATIC_ROUTE_DIAG '+JSON.stringify({stage:routeStage,state,diag,mockCounts,fixtureErrors:errors.length,servedNotices}));
    await ctx.close(); throw e;
  }
}





// Adds desktop/mobile P1 interactions to the established exact Hark fixture above.
// Synthetic subscription and notices only; no real user, copy, payment or production call.
