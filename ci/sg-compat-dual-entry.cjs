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
  const { fixtureEntrySearch, fixtureDetailsArticle, fixtureInitialTheme, fixtureVoucherCredits=0, fixtureGuestRoute, fixtureTosUrl, fixtureUiAuth=false, fixtureProdRegistration, onResponse, onRequestFailed, onPageError, ...browserOptions } = opts;
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', timezoneId:'Asia/Shanghai', ...browserOptions });
  if(onResponse) ctx.on('response',onResponse);
  if(onRequestFailed) ctx.on('requestfailed',onRequestFailed);
  if(onPageError) ctx.on('page',p=>p.on('pageerror',onPageError));
  let servedNotices = 0;
  const errors = [];
  const regReceipt={posts:0,fixtureOnly:true};
  if(fixtureProdRegistration!==undefined){
    assert.equal(process.env.HARK_UI_ONLY,'1');assert.equal(fixtureGuestRoute,'/register');assert(/^http:\/\/127\.0\.0\.1:[0-9]{1,5}$/.test(base));
    assert(['center','split'].includes(fixtureProdRegistration.layout)&&typeof fixtureProdRegistration.autoAgree==='boolean');
    if(fixtureProdRegistration.inject!==false)await ctx.addInitScript(x=>{
      let current, assignments=0;
      Object.defineProperty(window,'EZ_CONFIG',{configurable:true,enumerable:true,
        get(){return current},
        set(value){
          if(!value||typeof value!=='object')throw Error('expected genuine configuration');
          assignments++;
          current={...value,AUTH_LAYOUT_CONFIG:{...value.AUTH_LAYOUT_CONFIG,layoutType:x.layout},
            AUTH_CONFIG:{...value.AUTH_CONFIG,autoAgreeTerms:x.autoAgree}};
        }
      });
      Object.defineProperty(window,'__harkRegistrationConfigAssignments',{configurable:false,get(){return assignments}});
    },fixtureProdRegistration);
    else assert(fixtureProdRegistration.layout==='split'&&fixtureProdRegistration.autoAgree===true);
  }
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
    if (process.env.HARK_UI_ONLY==='1' && /^\/passport\/(?:auth\/register|comm\/sendEmailVerify)(?:\/|$)/.test(endpoint)) {
      // Exact isolated registration contract: only the expected synthetic POST
      // is intercepted locally; never send registration or verification upstream.
      const u=new URL(req.frame().url());
      if(fixtureProdRegistration&&fixtureGuestRoute==='/register'&&endpoint==='/passport/auth/register'&&req.method()==='POST'&&u.origin===base&&u.hash==='#/register'&&regReceipt.posts===0){
        regReceipt.posts++;
        return route.fulfill({status:422,headers,body:JSON.stringify({message:'Synthetic register request intercepted; no account created.'})});
      }
      errors.push('fixture prohibited auth mutation'); return route.abort();
    }
    if (process.env.HARK_UI_ONLY==='1' && endpoint==='/user/coupon/check' && req.method()==='POST')
      data={type:1,value:80,name:'UI fixture discount'};
    // No request below escapes the synthetic handler. Never exercise mutations.
    if (/^\/user\/(?:order\/(?:save|checkout|cancel)|traffic-reset\/use)(?:\/|$)/.test(endpoint)) {
      errors.push('fixture prohibited mutation'); return route.abort();
    }
    if (endpoint === '/user/knowledge/fetch') data = {
      id:71003,title:'Width fixture documentation',category:'Fixture',body:'<p>Rendered fixture article; no network write.</p>',
      updated_at:1797552000
    };
    if (endpoint === '/user/plan/fetch') data = {
      id:7,name:'Width Fixture Plan',month_price:1000,year_price:9600,transfer_enable:1000,device_limit:5,content:'Width fixture only'
    };
    if (process.env.HARK_UI_ONLY==='1' && endpoint==='/user/plan/fetch' && new URL(req.frame().url()).hash.split('?')[0]==='#/shop')
      data=[{...data,capacity_limit:30,quarter_price:2700,half_year_price:5300,two_year_price:18000,three_year_price:25000,onetime_price:null}];
    // Synthetic Max receipt and ornamental regression. This exists only in Actions:
    // all outgoing API requests remain routed here and order mutations are blocked.
    if (process.env.HARK_UI_ONLY==='1' && endpoint==='/user/plan/fetch') {
      const r=new URL(req.frame().url()).hash;
      const q=new URLSearchParams(r.split('?')[1]||'');
      const variant=q.get('order_max_visual_fixture');
      if (r.split('?')[0]==='#/order-confirm' && q.get('id')==='5' && ['1','2'].includes(variant)) {
        const badge=variant==='2'
          ? '<div class="synthetic-badge-ornament" style="background-image:linear-gradient(red,red)"><span style="color:white">推荐</span><span class="synthetic-empty-box" style="background-image:linear-gradient(white,white)"></span></div>'
          : '<span style="color:white;font-size:0.9rem;font-weight:bold">推荐</span>';
        data={id:5,name:'𝑴𝒂𝒙（演示数据）',capacity_limit:30,month_price:9400,quarter_price:28200,half_year_price:56400,year_price:107160,two_year_price:203040,three_year_price:287820,onetime_price:null,transfer_enable:380,device_limit:4,content:'<div style="line-height:1.5">'+badge+'<span style="font-size:1rem">✅ RMB 3.13 /天</span><br><span>💦 流量: 380 GB</span><br><span>📱 同时在线: 4个设备</span><br><span>🌟 尊享线路使用权限</span><br><span>🎮 包含游戏线路，适合上传/下载视频（演示数据）</span></div>'};
      }
    }
    if (endpoint === '/user/order/detail') data = {
      trade_no:'width-render-only',status:0,type:1,period:'month_price',total_amount:1000,created_at:1797552000,
      plan:{id:7,name:'Width Fixture Plan',transfer_enable:1000}
    };
    if (endpoint === '/passport/auth/login') data = { auth_data:'Bearer notice-fixture-not-a-real-secret', token:'notice-fixture', is_admin:0 };
    if (endpoint === '/user/getSubscribe') data = imports ?
      {plan_id:7, plan:{id:7,name:'Fixture Test Plan'}, u:fixtureVoucherCredits?1073741824:0,d:0,transfer_enable:1073741824000,expired_at:0,subscribe_url:SUB,allow_new_period:0} :
      {plan_id:null, u:0, d:0, transfer_enable:0, expired_at:0};
    if (endpoint === '/user/info') data = { id:42, email:'notice-fixture@example.test', plan_id:imports?7:null, balance:0, commission_balance:0, is_admin:0, traffic_reset:{available_credits:fixtureVoucherCredits} };
    if (endpoint === '/user/getStat') data = [0,0,0];
    if (endpoint === '/user/checkLogin') data = { is_login:true,is_admin:false };
    if (endpoint === '/guest/comm/config' || endpoint === '/user/comm/config') data = {
      currency: 'CNY', currency_symbol: '¥', is_email_verify: fixtureUiAuth?1:0, is_invite_force: 0,
      email_whitelist_suffix: 0, is_recaptcha: 0, tos_url: fixtureTosUrl??''
    };
    if (endpoint === '/user/notice/fetch') {
      data = imports ? [] : [A,B].map(n => fixtureDetailsArticle ? { ...n, content: fixtureDetailsArticle } : n);
      servedNotices++;
    }
    return route.fulfill({status:200,headers,body:JSON.stringify({data,total:data.length||0})});
  });
  const page = await ctx.newPage();
  try {
    if(fixtureGuestRoute){
      assert.equal(process.env.HARK_UI_ONLY,'1');
      assert(['/register','/login','/forgot-password'].includes(fixtureGuestRoute));
      await page.goto(base+'/#'+fixtureGuestRoute,{waitUntil:'domcontentloaded'});
      assert.deepEqual(errors,[]);
      return [ctx,page,errors,regReceipt];
    }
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
    return [ctx,page,errors];
  } catch (e) { await ctx.close(); throw e; }
}






const scopeDir=path.resolve('views'),engine=process.env.HARK_PARITY_ENGINE;
const oldIndex='f65c5abb7bf52a43c84fc8d37d3d478df2eb7731f27982b3b121f4528487e3cf',newIndex='22919f788608784afca7dd71f81f8a5808b3d8f58949a9ea4baf0164e8bcfbd6';
const cssOld='0e583f496c07f2d6af3dcc748738f34918294ad13c9a03b5099bb8b3544a094e',cssNew='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c';
const sha=buf=>crypto.createHash('sha256').update(buf).digest('hex');
const mime={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp','.ico':'image/x-icon','.woff':'font/woff','.woff2':'font/woff2','.ttf':'font/ttf','.mp4':'video/mp4','.webm':'video/webm','.gif':'image/gif','.avif':'image/avif'};
const rts=[
 ['dashboard','.dashboard-container','.dashboard-inner'],
 ['profile','.profile-container','.profile-inner'],
 ['more','.more-container','.more-inner'],
 ['shop','.shop-container','.shop-inner'],
 ['invite','.account-container','.account-inner'],
 ['docs','.docs-container','.docs-inner'],
 ['docs/71003','.doc-detail-container','.doc-detail-inner'],
 ['nodes','.nodes-container','.nodes-inner'],
 ['orders','.orders-container','.orders-inner'],
 ['order-confirm?id=7&period=month_price','.order-confirm-container','.order-confirm-inner'],
 ['payment?trade_no=width-render-only','.payment-container','.payment-inner'],
 ['trafficlog','.trafficlog-container','.trafficlog-inner'],
 ['wallet/deposit','.deposit-container','.deposit-inner'],
 ['tickets','.ticket-container','.ticket-container'],
 ['mobile/tickets','.mobile-ticket-container','.mobile-ticket-container'],
 ['lucky','.lucky-draw-page','.lucky-draw-container'],
 ['ios-account','.ios-account-container','.ios-account-inner']
];
function safeRoute(r){return r.split('?')[0].replace('/','-')}
let stage='init',sideName='-',entryName='-',sizeName='-';
async function serveCompat(side,entry){
 const root=path.join(scopeDir,side),manifest=JSON.parse(fs.readFileSync(path.join(scopeDir,side+'-manifest.json'),'utf8'));
 const file=path.join(scopeDir,entry,'index.html'),index=entry==='old'?oldIndex:newIndex;
 assert.equal(sha(fs.readFileSync(file)),index);assert.equal(Object.keys(manifest).length,357);
 assert.equal(manifest['index.html'].sha256,side==='old'?oldIndex:newIndex);
 assert.equal(manifest['css/hark-ios-fade.css'].sha256,side==='old'?cssOld:cssNew);
 const missing=[];let hits=0;
 const server=http.createServer((req,res)=>{
  let rel;
  try {
   const u=new URL(req.url,'http://127.0.0.1'),pathname=decodeURIComponent(u.pathname);
   if(!['GET','HEAD'].includes(req.method))throw Error('invalid method');
   rel=pathname==='/'?'index.html':pathname.replace(/^\//,'');
   if(!Object.hasOwn(manifest,rel)||!/^[-A-Za-z0-9_./]+$/.test(rel)||rel.split('/').some(x=>x.startsWith('.')))throw Error('unknown path');
   const p=pathname==='/'?file:path.join(root,rel),st=fs.lstatSync(p);
   if(!st.isFile()||st.isSymbolicLink())throw Error('file');
   hits++;
   res.writeHead(200,{'content-type':mime[path.extname(rel)]||'application/octet-stream','cache-control':'no-store','content-length':st.size});
   if(req.method==='HEAD')res.end();else fs.createReadStream(p).pipe(res);
  }catch{
   missing.push(typeof rel==='string'&&/^[-A-Za-z0-9_./]+$/.test(rel)?sha(Buffer.from(rel)):'unclassified');
   res.writeHead(404).end();
  }
 });
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 return {base:'http://127.0.0.1:'+server.address().port,manifest,missing,close:()=>new Promise(r=>server.close(r)),get hits(){return hits}};
}
async function getLocal(url){
 return new Promise((resolve,reject)=>{
  const req=http.get(url,r=>{
   let chunks=[],n=0;r.on('data',b=>{n+=b.length;if(n>16*1024*1024){req.destroy(Error('too large'));return;}chunks.push(b)});
   r.on('end',()=>resolve({status:r.statusCode,sha256:sha(Buffer.concat(chunks)),bytes:n}));r.on('error',reject);
  });req.setTimeout(5000,()=>req.destroy(Error('http timeout')));req.on('error',reject);
 });
}
async function verifyAll(s,entry){
 let paths=Object.keys(s.manifest).sort();
 for(let i=0;i<paths.length;i+=8){
  await Promise.all(paths.slice(i,i+8).map(async p=>{
   const r=await getLocal(s.base+'/'+p);assert.deepEqual(r,{status:200,...s.manifest[p]});
  }));
 }
 let doc=await getLocal(s.base+'/');assert.equal(doc.status,200);assert.equal(doc.sha256,entry==='old'?oldIndex:newIndex);assert.equal(doc.bytes,6391);
 assert.equal(s.missing.length,0);
}
function watch(s){
 const bad=[],visible=new Set();let sessionLogin=0,pageErrors=0;
 const isAsset=p=>p==='/'||Object.hasOwn(s.manifest,p.replace(/^\//,''))||/^\/(?:static|assets|theme|images|css)\//.test(p);
 return {bad,visible,get login(){return sessionLogin},get pageErrors(){return pageErrors},
  onResponse:r=>{
   const u=new URL(r.url());
   try{if(apiPath(r.request())==='/passport/auth/login'&&r.request().method()==='POST')sessionLogin++;}catch{}
   if(u.origin!==s.base||!isAsset(u.pathname))return;
   if(r.status()!==200)bad.push('status');else visible.add(u.pathname)
  },
  onRequestFailed:r=>{const u=new URL(r.url());if(u.origin===s.base&&isAsset(u.pathname))bad.push('failed')},
  onPageError:()=>{pageErrors++}
 };
}
const widthOf=(p,s)=>p.locator(s).evaluate(e=>e.getBoundingClientRect().width);
async function checkRuntime(browser,s,entry,w,h){
 let count=0;const observer=watch(s),opts={viewport:{width:w,height:h},fixtureInitialTheme:'light',fixtureEntrySearch:'christmas=1',colorScheme:'light',hasTouch:w===390,isMobile:w===390,deviceScaleFactor:1,serviceWorkers:'block',onResponse:observer.onResponse,onRequestFailed:observer.onRequestFailed,onPageError:observer.onPageError};
 const [ctx,p,errors]=await open(browser,s.base,opts,true);
 p.setDefaultTimeout(12000);
 try{
  stage='login';await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible'});assert.equal(observer.login,1);
  stage='session-reload';await p.reload({waitUntil:'domcontentloaded'});await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible'});assert.equal(observer.login,1);
  assert.equal(new URL(p.url()).search,'?christmas=1');
  stage='santa';const sleigh=p.locator('.winter-paper-scene > img.winter-scene-sleigh');
  await sleigh.waitFor({state:'visible',timeout:12000});assert.equal(await sleigh.count(),1);
  assert.equal(await p.locator('.winter-paper-sleigh-track,.winter-paper-sleigh-viewport').count(),0);
  assert.equal(await sleigh.evaluate(e=>getComputedStyle(e).animationName),'none');
  if(entry==='new')assert.equal(await sleigh.evaluate(e=>getComputedStyle(e).transitionProperty),'none');
  let widths={};
  for(const [r,view,inner] of rts){
   stage='route-'+safeRoute(r);
   await p.evaluate(x=>location.hash='/'+x,r);await p.locator(view).waitFor({state:'visible'});
   assert.equal(new URL(p.url()).hash.split('?')[0],'#/'+r.split('?')[0]);
   await p.locator(inner).waitFor({state:'visible'});
   if(r==='dashboard'||r==='profile')widths[r]=await widthOf(p,inner);
   count++;
  }
  if(entry==='new')assert(Math.abs(widths.dashboard-widths.profile)<=.5);
  for(const v of ['1','2']){
   stage='max-'+v;await p.evaluate(()=>location.hash='/dashboard');await p.locator('.dashboard-container').waitFor({state:'visible'});
   await p.evaluate(x=>location.hash='/order-confirm?id=5&period=month_price&order_max_visual_fixture='+x,v);
   const panel=p.locator('.order-confirm-container .plan-card'),body=panel.locator('.html-content');
   await body.waitFor({state:'visible'});await panel.locator('.card-title').filter({hasText:'演示数据'}).waitFor({state:'visible'});
   assert.match(await panel.locator('.card-title').innerText(),/𝑴𝒂𝒙/);const value=await body.innerText();
   for(const x of ['RMB 3.13 /天','380 GB','4个设备','尊享线路使用权限','包含游戏线路'])assert(value.includes(x));
   if(entry==='new'){
    assert(!value.includes('推荐'));
    assert.equal(await panel.locator('.synthetic-badge-ornament,.synthetic-empty-box,.shop-recommend-pill,.order-recommend-pill').count(),0);
   }
  }
  assert.deepEqual(errors,[]);assert.deepEqual(observer.bad,[]);assert.equal(observer.pageErrors,0);assert(observer.visible.size>=10);assert.equal(count,17);
 }finally{await ctx.close()}
 let guest=0;
 for(const route of ['/login','/register','/forgot-password']){
  stage='guest-'+route.slice(1);
  const obs=watch(s),[c,g,errors]=await open(browser,s.base,{...opts,fixtureEntrySearch:undefined,fixtureGuestRoute:route,fixtureUiAuth:true,onResponse:obs.onResponse,onRequestFailed:obs.onRequestFailed,onPageError:obs.onPageError});
  try{
   const field=route==='/register'?'#verificationCode':'#email';
   await g.locator(field).waitFor({state:'visible'});
   assert.equal(new URL(g.url()).hash,'#'+route);
   assert(await g.locator('button[type=submit]').isVisible());
   if(route==='/register'){
    const check=g.locator('input[type=checkbox]').first();assert(await check.isChecked());
    assert(await g.locator('button[type=submit]').isEnabled());
    assert.equal(await g.locator('.terms-link').first().getAttribute('href'),'#');
   }
   assert.deepEqual(errors,[]);assert.deepEqual(obs.bad,[]);assert.equal(obs.pageErrors,0);assert.equal(obs.login,0);guest++;
  }finally{await c.close()}
 }
 assert.equal(guest,3);
 assert.equal(s.missing.length,0);
 return {routes:count,guest,max:2,sessionReload:1,assets:observer.visible.size,failures:0,upstreamWrites:0};
}
(async()=>{
 assert(['chromium','webkit'].includes(engine));assert.equal(process.env.HARK_UI_ONLY,'1');
 const browser=await ({chromium,webkit})[engine].launch();
 try{
  for(const side of ['new','old'])for(const entry of ['new','old']){
   sideName=side;entryName=entry;sizeName='-';stage='http';
   const site=await serveCompat(side,entry);
   try{
    await verifyAll(site,entry);
    for(const [w,h] of [[1440,900],[390,844]]){
     sizeName=w+'x'+h;
     const row=await checkRuntime(browser,site,entry,w,h);
     console.log('HARK_SG_COMPAT '+JSON.stringify({engine,side,entry,viewport:sizeName,httpFiles:357,index:entry==='old'?oldIndex:newIndex,css:side==='old'?cssOld:cssNew,...row}));
    }
    assert.equal(site.missing.length,0)
   }finally{await site.close()}
  }
 }finally{await browser.close()}
})().catch(e=>{const kind=e?.name==='TimeoutError'?'timeout':e?.code==='ERR_ASSERTION'?'assert':e instanceof TypeError?'type':'other';console.error('HARK_SG_COMPAT_FAIL engine='+engine+' side='+sideName+' entry='+entryName+' viewport='+sizeName+' stage='+stage+' kind='+kind);process.exitCode=1});
