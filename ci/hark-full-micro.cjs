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





// Adds desktop/mobile P1 interactions to the established exact Hark fixture above.
// Synthetic subscription and notices only; no real user, copy, payment or production call.
const microMain=async()=>{
  const site=await serve();
  const screenshot=process.env.MICRO_CAPTURE_SCREENSHOT==='1';
  const output=path.join(runner,'hark-micro-feedback-screenshots');
  if(screenshot){fs.mkdirSync(output,{recursive:true,mode:0o700}); assert.equal(fs.realpathSync(output),output);}
  try{
    assert(['chromium','webkit'].includes(process.env.HARK_PARITY_ENGINE), 'exact assigned engine');
    for(const [engine,browserType] of [['chromium',chromium],['webkit',webkit]].filter(([e])=>e===process.env.HARK_PARITY_ENGINE)){
      const b=await browserType.launch();
      try{
        for(const [width,height,touch] of [[1440,900,false],[390,844,true]]){
          const [ctx,p]=await open(b,site.base,{viewport:{width,height},isMobile:touch,hasTouch:touch,fixtureInitialTheme:touch?'dark':'light',fixtureEntrySearch:'christmas=1'},true);
          try{
            const trigger=p.locator('.subscription-actions button').filter({hasText:/导入订阅|Import\s+Subscription/i});
            await trigger.click();
            const btn=p.locator('.import-card button.copy-action[data-ez-receipt]');
            await btn.waitFor({state:'visible'});
            assert.equal(await btn.getAttribute('data-ez-receipt'),'idle');
            assert(await btn.evaluate(e=>e.classList.contains('ez-micro-press')));
            await p.evaluate(()=>{
              window.__copyStubValue='';
              Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText(v){
                window.__copyStubValue=v;
                return new Promise(resolve=>{window.__allowCopyFixture=resolve;});
              }}});
            });
            if(touch)await btn.tap();else await btn.click();
            await p.waitForFunction(()=>document.querySelector('.import-card button.copy-action')?.dataset.ezReceipt==='pending');
            assert.equal(await p.evaluate(()=>window.__copyStubValue),SUB,'only synthetic source should reach clipboard');
            await p.evaluate(()=>window.__allowCopyFixture());
            await p.waitForFunction(()=>document.querySelector('.import-card button.copy-action')?.dataset.ezReceipt==='success');
            assert.equal(await btn.locator('.ez-micro-receipt-icon').count(),1);
            if(screenshot)await p.screenshot({path:path.join(output,`${engine}-${width}x${height}-copy-success.png`)});
            await p.waitForFunction(()=>document.querySelector('.import-card button.copy-action')?.dataset.ezReceipt==='idle',null,{timeout:8000});
            await p.evaluate(()=>{
              window.__copyFailureCalls=0;
              // Observe the actual live role before the injected failure. An alert can
              // appear and expire between browser command roundtrips in slow WebKit.
              const preceding=new WeakSet(document.querySelectorAll('.toast-error [role="alert"]'));
              window.__newFailureAlert=false;
              const watch=new MutationObserver(()=>{
                for(const e of document.querySelectorAll('.toast-error [role="alert"]')){
                  if(!preceding.has(e)&&e.textContent?.trim()&&getComputedStyle(e).display!=='none'){
                    window.__newFailureAlert=true;watch.disconnect();break;
                  }
                }
              });
              watch.observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['class','role']});

              Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText(){
                window.__copyFailureCalls++;return Promise.reject(new Error('synthetic clipboard failure'));
              }}});
              const command=document.execCommand?.bind(document);
              document.execCommand=(method,...args)=>String(method).toLowerCase()==='copy'?false:command?.(method,...args);
            });
            if(touch)await btn.tap();else await btn.click();
            await p.waitForFunction(()=>window.__copyFailureCalls===1 && document.querySelector('.import-card button.copy-action')?.dataset.ezReceipt==='idle');
            assert.equal(await btn.locator('.ez-micro-receipt-icon').count(),0,'failed copy cannot look successful');
            await p.locator('.import-card .close-btn').click();
            await p.locator('.import-card').waitFor({state:'hidden'});
            // The just-validated transient error toast intentionally remains visible
            // over the mobile toolbar; verify the next distinct action after it clears.
            await p.waitForFunction(()=>window.__newFailureAlert===true,null,{timeout:8500});
            // Let the real transient alert expire, without hovering it.
            await p.locator('.toast-error').waitFor({state:'hidden',timeout:8500});
            // Distinct scenario: start a clean authenticated context with no prior toast,
            // no import sheet, and the same device viewport. Use a genuine pointer input.
            const [themeCtx,themePage]=await open(b,site.base,{viewport:{width,height},isMobile:touch,hasTouch:touch,fixtureInitialTheme:touch?'dark':'light',fixtureEntrySearch:'christmas=1'},true);
            try{
              const tg=themePage.locator('.top-toolbar .theme-toggle:visible').first();
              await tg.waitFor({state:'visible'});
              assert(await tg.evaluate(e=>e.classList.contains('ez-micro-press')));
              const dark=await themePage.evaluate(()=>document.documentElement.classList.contains('dark-theme'));
              if(touch)await tg.tap();else await tg.click();
              await themePage.waitForFunction(d=>document.documentElement.classList.contains('dark-theme')!==d,dark);
            }finally{await themeCtx.close();}
            console.log(`DEMO_MICRO_BROWSER engine=${engine} viewport=${width}x${height} copy=pending-success-idle+failure-no-success toast=expired theme=changed pass`);
          }finally{await ctx.close();}
        }
      }finally{await b.close();}
    }
  }finally{await site.close();}
};
microMain().catch(e=>{ console.error(String(e.message).slice(0,200));process.exitCode=1; });
