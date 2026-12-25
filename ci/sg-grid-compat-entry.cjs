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
  const { fixtureEntrySearch, fixtureDetailsArticle, fixtureInitialTheme, fixtureVoucherCredits=0, fixtureGuestRoute, fixtureTosUrl, fixtureUiAuth=false, fixtureProdRegistration, fixtureHoldShop, onResponse, onRequest, onRequestFinished, onRequestFailed, onPageError, ...browserOptions } = opts;
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', timezoneId:'Asia/Shanghai', ...browserOptions });
  if(onResponse) ctx.on('response',onResponse);
  if(onRequest)ctx.on('request',onRequest);
  if(onRequestFinished)ctx.on('requestfinished',onRequestFinished);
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
  if (fixtureInitialTheme) await ctx.addInitScript(({base,theme})=>{
    if(location.origin!==base || window!==window.top)return;
    localStorage.setItem('theme',theme);
    window.__sgCompatInitialTheme=localStorage.getItem('theme');
  },{base,theme:fixtureInitialTheme});
  await ctx.addInitScript(base => {
    if(location.origin!==base || window!==window.top)return;
    window.__noticeWrites = [];
    const orig = Storage.prototype.setItem;
    Storage.prototype.setItem = function(k,v) {
      if (this === localStorage && /^hark_notice_seen_7100[12]_/.test(k)) window.__noticeWrites.push([k,v]);
      return orig.call(this,k,v);
    };
  },base);
  await ctx.route('**/*', async route => {
    const req = route.request();
    const u = new URL(req.url());
    // Pause only the exact real E2 Shop module GET; never abort, synthesize or rewrite it.
    if(fixtureHoldShop&&u.origin===base&&req.method()==='GET'&&u.pathname===fixtureHoldShop.path)
      await fixtureHoldShop.wait(req);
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
        data={id:5,name:'𝑴𝒂𝒙（演示数据）',capacity_limit:30,month_price:9400,quarter_price:28200,half_year_price:56400,year_price:107160,two_year_price:203040,three_year_price:287820,onetime_price:null,transfer_enable:380,device_limit:4,content:'<div style="line-height:1.5">'+badge+'<span style="font-size:1rem">✅ RMB 3.13 /天</span><br><span>💦 流量: 380 GB</span><br><span>📱 同时在线: 4个设备</span><br><span>🌟 尊享线路使用权限</span><br><span>🎮 包含游戏线路，适合上传/下载视频（演示数据·'+(variant==='1'?'direct':'ornament')+'）</span></div>'};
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
      if(fixtureInitialTheme)assert.equal(await page.evaluate(()=>window.__sgCompatInitialTheme),fixtureInitialTheme,'actual same-origin init theme completed');
      assert.deepEqual(errors,[]);
      return [ctx,page,errors,regReceipt];
    }
    await page.goto(base + (fixtureEntrySearch ? '/?'+fixtureEntrySearch+'#/dashboard' : '/#/login'), {waitUntil:'domcontentloaded'});
    if(fixtureInitialTheme)assert.equal(await page.evaluate(()=>window.__sgCompatInitialTheme),fixtureInitialTheme,'actual same-origin init theme completed');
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
const scope=JSON.parse(fs.readFileSync(path.join(scopeDir,'compat-scope.json'),'utf8'));
assert(Number.isSafeInteger(scope.files)&&scope.files>=424&&scope.files<=700);
assert.deepEqual(Object.keys(scope.index).sort(),['current','new','old','previous']);
assert.deepEqual(Object.keys(scope.indexBytes).sort(),['current','new','old','previous']);
assert.deepEqual(Object.keys(scope.css).sort(),['current','new']);
for(const d of [...Object.values(scope.index),...Object.values(scope.css)])assert(/^[a-f0-9]{64}$/.test(d));
for(const n of Object.values(scope.indexBytes))assert(Number.isSafeInteger(n)&&n>0&&n<=131072);
assert.equal(scope.index.old,'f65c5abb7bf52a43c84fc8d37d3d478df2eb7731f27982b3b121f4528487e3cf');
assert.equal(scope.index.previous,'22919f788608784afca7dd71f81f8a5808b3d8f58949a9ea4baf0164e8bcfbd6');
assert.equal(scope.index.current,'000ff4c7c70220e87338210c6c6c58e37086a8f02fe7afe1300ee7d2248f0231');
assert.equal(scope.css.current,'1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c');
assert.equal(scope.css.new,scope.css.current);
assert.notEqual(scope.index.current,scope.index.new);
const modern=entry=>entry==='new'||entry==='current'||entry==='previous';
const cacheProof=JSON.parse(fs.readFileSync(path.join(scopeDir,'CACHE_COMPAT.json'),'utf8'));
assert.equal(cacheProof.source,'2afa1e2e92ea78de552cabcb848e5b036c9f4680');
for(const e of ['old','previous','current','new'])assert.equal(cacheProof.index[e],scope.index[e]);
const shopJs=Object.keys(cacheProof.candidate_shop).filter(p=>/^static\/js\/Shop\.[A-Za-z0-9_-]{8,}\.js$/.test(p));
assert.equal(shopJs.length,1);
const exactShopPath='/'+shopJs[0],exactShopMeta=cacheProof.candidate_shop[shopJs[0]];
assert(/^[a-f0-9]{64}$/.test(exactShopMeta.sha256)&&Number.isSafeInteger(exactShopMeta.bytes)&&exactShopMeta.bytes>0);
const sha=buf=>crypto.createHash('sha256').update(buf).digest('hex');
const opaqueStorageMessage="Failed to read the 'localStorage' property from 'Window': Access is denied for this document.";
assert.equal(opaqueStorageMessage.length,93);assert.equal(sha(Buffer.from(opaqueStorageMessage)),'e0ce408de329aa3d76d5933b37b0d30f20a6d6aaf6750af5c5300c579b6464a5');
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
 let root,manifest,file,omitExact=false;
 const verified=new Set(),transports=[];
 const assign=(nextSide,nextEntry)=>{
  assert(['current','new'].includes(nextSide)&&['old','previous','current','new'].includes(nextEntry));
  root=path.join(scopeDir,nextSide);
  manifest=JSON.parse(fs.readFileSync(path.join(scopeDir,nextSide+'-manifest.json'),'utf8'));
  file=path.join(scopeDir,nextEntry,'index.html');
  const bytes=fs.readFileSync(file);
  assert.equal(sha(bytes),scope.index[nextEntry]);assert.equal(bytes.length,scope.indexBytes[nextEntry]);
  assert.equal(Object.keys(manifest).length,scope.files);
  assert.equal(manifest['index.html'].sha256,scope.index[nextSide]);
  assert.equal(manifest['css/hark-ios-fade.css'].sha256,scope.css[nextSide]);
  side=nextSide;entry=nextEntry;verified.delete('/');verified.delete('/index.html');
 };
 assign(side,entry);
 const missing=[],witness=[];let hits=0;
 const server=http.createServer((req,res)=>{
  let rel;
  try {
   const u=new URL(req.url,'http://127.0.0.1'),pathname=decodeURIComponent(u.pathname);
   if(!['GET','HEAD'].includes(req.method))throw Error('invalid method');
   rel=pathname==='/'?'index.html':pathname.replace(/^\//,'');
   if(!Object.hasOwn(manifest,rel)||!/^[-A-Za-z0-9_./]+$/.test(rel)||rel.split('/').some(x=>x.startsWith('.')))throw Error('unknown path');
   const browser=Boolean(req.headers['user-agent']);
   if(omitExact&&pathname===exactShopPath){
    const track={pathname,browser,method:req.method,status:404,expected:0,bytes:0,finished:false,closed:false};transports.push(track);
    res.once('finish',()=>{track.finished=true});res.once('close',()=>{track.closed=!track.finished});
    res.writeHead(404,{'cache-control':'no-store','content-length':0}).end();return;
   }
   const p=pathname==='/'?file:path.join(root,rel),st=fs.lstatSync(p);
   if(!st.isFile()||st.isSymbolicLink())throw Error('file');
   hits++;
   if(req.method==='GET'&&(pathname==='/'||/^static\/js\/Shop\.[A-Za-z0-9_-]{8,}\.js$/.test(rel)))
      witness.push({side,entry,kind:pathname==='/'?'index':'shop',path:pathname,pathHash:sha(Buffer.from(rel)),browser});
   const track={pathname,browser,method:req.method,status:200,expected:req.method==='HEAD'?0:st.size,bytes:0,finished:false,closed:false};transports.push(track);
   res.once('finish',()=>{track.finished=true});res.once('close',()=>{track.closed=!track.finished});
   res.writeHead(200,{'content-type':mime[path.extname(rel)]||'application/octet-stream','cache-control':'no-store','content-length':st.size});
   if(req.method==='HEAD')res.end();else {
    const stream=fs.createReadStream(p);stream.on('data',b=>{track.bytes+=b.length});stream.pipe(res);
   }
  }catch{
   missing.push(typeof rel==='string'&&/^[-A-Za-z0-9_./]+$/.test(rel)?sha(Buffer.from(rel)):'unclassified');
   res.writeHead(404).end();
  }
 });
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 return {base:'http://127.0.0.1:'+server.address().port,get manifest(){return manifest},get entry(){return entry},missing,witness,transports,verified,switchRoot:assign,omitShop(){assert(side==='current'&&entry==='current');omitExact=true;verified.delete(exactShopPath)},close:()=>new Promise(r=>server.close(r)),get hits(){return hits}};
}
async function getLocal(url){
 return new Promise((resolve,reject)=>{
  const req=http.get(url,r=>{
   let chunks=[],n=0;r.on('data',b=>{n+=b.length;if(n>16*1024*1024){req.destroy(Error('too large'));return;}chunks.push(b)});
   r.on('end',()=>resolve({status:r.statusCode,sha256:sha(Buffer.concat(chunks)),bytes:n,mime:r.headers['content-type']}));r.on('error',reject);
  });req.setTimeout(5000,()=>req.destroy(Error('http timeout')));req.on('error',reject);
 });
}
async function verifyAll(s,entry){
 let paths=Object.keys(s.manifest).sort();
 for(let i=0;i<paths.length;i+=8){
  await Promise.all(paths.slice(i,i+8).map(async p=>{
   const r=await getLocal(s.base+'/'+p);assert.deepEqual(r,{status:200,...s.manifest[p],mime:mime[path.extname(p)]||'application/octet-stream'});s.verified.add('/'+p);
  }));
 }
 let doc=await getLocal(s.base+'/');assert.equal(doc.status,200);assert.equal(doc.sha256,scope.index[entry]);assert.equal(doc.bytes,scope.indexBytes[entry]);assert.equal(doc.mime,mime['.html']);s.verified.add('/');
 assert.equal(s.missing.length,0);
}
function watch(s){
 const faults=[],visible=new Set(),pageEvents=[],pending=new Map(),renderedRoutes=new Set();let sessionLogin=0,lastActivity=Date.now(),normalCancelled=0;
 const isAsset=p=>p==='/'||Object.hasOwn(s.manifest,p.replace(/^\//,''))||/^\/(?:static|assets|theme|images|css)\//.test(p);
 const methodNames=['GET','HEAD'];
 const pathOf=r=>{try{const u=new URL(r.url());return u.origin===s.base&&isAsset(u.pathname)?u.pathname:null;}catch{return null}};
 const routeOf=r=>{try{const h=new URL(r.frame().url()).hash.split('?')[0];return /^#\/[A-Za-z0-9/-]{1,80}$/.test(h)?h:null}catch{return null}};
 const kindOf=raw=>{
  if(/^(?:net::ERR_ABORTED|ERR_ABORTED|Request cancelled|Request canceled|Load cancelled|Load canceled|Cancelled|Canceled|NS_BINDING_ABORTED)$/i.test(raw.trim()))return 'browser-cancelled';
  if(/ERR_FAILED/i.test(raw))return 'browser-failed';
  if(/TIMED_OUT|timeout/i.test(raw))return 'timeout';
  if(/ERR_CONNECTION|connection reset|connection refused/i.test(raw))return 'connection';
  if(/ERR_NAME_NOT_RESOLVED|resolve host/i.test(raw))return 'dns';
  if(/blocked/i.test(raw))return 'blocked';
  return 'other';
 };
 const pageCause=m=>{
  if(m===opaqueStorageMessage)return 'opaque-storage-denied';
  if(/dynamically imported module|Importing a module script failed|ChunkLoadError/i.test(m))return 'dynamic-import';
  if(/ResizeObserver/i.test(m))return 'resize-observer';
  if(/Cannot read properties|undefined is not an object/i.test(m))return 'undefined-property';
  if(/Failed to fetch|NetworkError/i.test(m))return 'fetch';
  if(/^(?:undefined|null|\[object Object\])$/.test(m))return 'primitive';
  if(/navigation.*(?:abort|cancel)|AbortError/i.test(m))return 'navigation-cancel';
  if(/^Script error\.?$/i.test(m))return 'script-error';
  return 'other';
 };
 const allowedName=n=>['Error','TypeError','ReferenceError','SyntaxError','RangeError','EvalError','URIError','AbortError','DOMException','AggregateError','UnhandledPromiseRejection','TimeoutError'].includes(n)?n:'other';
 function details(e){
  const message=String(e?.message??e??'');
  const stack=String(e?.stack??'');
  let assetHash='none',method='none',line=0,column=0;
  for(const l of stack.split('\n')){
   const match=l.match(/(?:https?:\/\/127\.0\.0\.1:[0-9]+)?(\/static\/js\/[A-Za-z0-9_.-]+\.js):([1-9][0-9]{0,7}):([1-9][0-9]{0,7})/);
   if(!match||!Object.hasOwn(s.manifest,match[1].slice(1)))continue;
   assetHash=sha(Buffer.from(match[1]));line=Number(match[2]);column=Number(match[3]);
   const m=l.match(/^\s*at ([A-Za-z_$][A-Za-z0-9_$.]{0,20}) \(/);
   if(m)method=m[1];break;
  }
  return {name:allowedName(String(e?.name??'')),cause:pageCause(message),msgSha:sha(Buffer.from(message)),msgLength:message.length,assetHash,method,line,column,when:stage}
 }
 const knownPath=p=>Boolean(p==='/'||Object.hasOwn(s.manifest,p.replace(/^\//,'')));
 const record=(r,kind,status,raw)=>{
  const p=pathOf(r);if(!p)return;
  let from=pending.get(r)??{stage:'unobserved',route:null};
  let resource=String(r.resourceType());if(!['document','stylesheet','image','script','font','media','manifest','other','xhr','fetch','texttrack'].includes(resource))resource='other';
  faults.push({path:p,pathHash:sha(Buffer.from(p)),kind,status,rawSha:raw?sha(Buffer.from(raw)):'none',resource,begin:from.stage,end:stage,from:from.route,to:routeOf(r),known:knownPath(p),independent:s.verified.has(p)?200:0});
 };
 return {faults,visible,pageEvents,pending,renderedRoutes,get lastActivity(){return lastActivity},get login(){return sessionLogin},get pageErrors(){return pageEvents.length},get normalCancelled(){return normalCancelled},
  markRoute:p=>{renderedRoutes.add('#/'+p.replace(/^#?\/?/,'').split('?')[0])},
  onRequest:r=>{const p=pathOf(r);if(!p)return;lastActivity=Date.now();pending.set(r,{stage,route:routeOf(r)})},
  onRequestFinished:r=>{if(pathOf(r)){lastActivity=Date.now();pending.delete(r)}},
  onResponse:r=>{
   const u=new URL(r.url());
   try{if(apiPath(r.request())==='/passport/auth/login'&&r.request().method()==='POST')sessionLogin++;}catch{}
   if(u.origin!==s.base||!isAsset(u.pathname))return;
   lastActivity=Date.now();
   if(r.status()!==200)record(r.request(),'http-status',r.status(),'');else visible.add(u.pathname)
  },
  onRequestFailed:r=>{if(pathOf(r)){lastActivity=Date.now();const raw=String(r.failure()?.errorText??'');record(r,kindOf(raw),0,raw);pending.delete(r)}},
  onPageError:e=>{pageEvents.push(details(e))},
  classify(){
   normalCancelled=0;let real=[];
   for(const f of faults){
    const crossed=Boolean(f.from&&f.to&&f.from!==f.to&&renderedRoutes.has(f.from)&&renderedRoutes.has(f.to));
    const actualCancelled=f.kind==='browser-cancelled'&&f.known&&f.independent===200&&crossed&&f.begin!=='unobserved';
    f.unloaded=crossed;f.browser200=visible.has(f.path);f.normal=actualCancelled;
    if(actualCancelled)normalCancelled++;else real.push(f);
   }
   return real;
  }
 };
}
async function quiesce(p,o,label,held=new Set()){
 stage='settle-'+label;
 await p.evaluate(()=>document.fonts.ready);
 const deadline=Date.now()+9000;
 do{
  if([...o.pending.keys()].every(req=>held.has(req))&&Date.now()-o.lastActivity>=250)return;
  await new Promise(r=>setTimeout(r,25));
 }while(Date.now()<deadline);
 throw Error('compat-static-inflight-deadline');
}
function staticCategory(p){
 if(p==='/')return 'entry';
 if(/^\/static\/js\/Shop\./.test(p))return 'shop-js';
 if(/^\/static\/js\//.test(p))return 'other-js';
 if(/^\/static\/css\//.test(p))return 'hashed-css';
 if(/^\/css\//.test(p))return 'css';
 if(/^\/theme\//.test(p))return 'theme';
 if(/^\/(?:static\/img|images)\//.test(p))return 'image';
 return 'other';
}
async function staticFailureDiagnostics(s,actual,phase){
 for(const f of actual.slice(0,16)){
  const rel=f.path==='/'?'index.html':f.path.replace(/^\//,'');
  const expect=f.path==='/'?{sha256:scope.index[s.entry],bytes:scope.indexBytes[s.entry]}:s.manifest[rel];
  const actualTransfers=s.transports.filter(t=>t.pathname===f.path&&t.browser&&t.method==='GET');
  const last=actualTransfers.at(-1);
  let independentStatus=-1,shaMatch=-1,mimeMatch=-1,bytesMatch=-1,recheckBytes=-1;
  if(expect&&f.known&&/^[-A-Za-z0-9_./]+$/.test(rel)){
   try{
    const got=await getLocal(s.base+f.path);independentStatus=got.status;recheckBytes=got.bytes;
    shaMatch=Number(got.sha256===expect.sha256);bytesMatch=Number(got.bytes===expect.bytes);
    mimeMatch=Number(got.mime===(mime[path.extname(rel)]||'application/octet-stream'));
   }catch{independentStatus=0;}
  }
  console.log('HARK_SG_GRID_STATIC_DIAG '+JSON.stringify({engine,side:sideName,entry:entryName,viewport:sizeName,phase,pathHash:f.pathHash,category:staticCategory(f.path),kind:f.kind,status:f.status,resource:f.resource,begin:f.begin,end:f.end,known:Number(f.known),browser200:Number(f.browser200),unloaded:Number(f.unloaded),independentStatus,shaMatch,mimeMatch,bytesMatch,recheckBytes,
   serverCount:actualTransfers.length,serverCompleted:actualTransfers.filter(t=>t.finished).length,
   serverLastStatus:last?.status??-1,serverLastBytes:last?.bytes??-1,serverLastExpected:last?.expected??-1,
   serverLastTransport:last?(last.finished?'completed':last.closed?'closed':'pending'):'not-seen'}));
 }
}
async function safeEvidence(s,o,errors,phase){
 const actual=o.classify();
 for(const f of o.faults){
  const {path,from,to,...safe}=f;
  console.log('HARK_SG_COMPAT_EVENT '+JSON.stringify({engine,side:sideName,entry:entryName,viewport:sizeName,phase,event:'request-failed',...safe}));
 }
 for(const p of o.pageEvents)console.log('HARK_SG_COMPAT_EVENT '+JSON.stringify({engine,side:sideName,entry:entryName,viewport:sizeName,phase,event:'page-error',...p}));
 console.log('HARK_SG_COMPAT_NETWORK '+JSON.stringify({engine,side:sideName,entry:entryName,viewport:sizeName,phase,staticFailures:actual.length,browserCancelled:o.normalCancelled,pageErrors:o.pageErrors,fixtureErrors:errors.length,pending:o.pending.size}));
 await staticFailureDiagnostics(s,actual,phase);
 return actual;
}

 const selector='.winter-snow-origin.is-paper-holiday.is-active .winter-paper-scene > img.winter-scene-sleigh';
 const acceptedProbe=async(p,profile,entryBase)=>{
   console.log('HARK_STATIC_OPEN '+JSON.stringify({...profile,stage:'atomic-ready-start'}));
   const result=await p.evaluate(async ({selector,profile,expectedBase})=>{
   const routeExact=()=>location.origin===expectedBase&&/^#\/dashboard(?:\?|$)/.test(location.hash)&&location.search==='?christmas=1';
   const nextFrame=deadline=>new Promise((resolve,reject)=>{
     const remaining=deadline-performance.now();
     if(remaining<=0){reject(Error('static scene frame deadline'));return;}
     let timer,id;id=requestAnimationFrame(()=>{clearTimeout(timer);resolve();});
     timer=setTimeout(()=>{cancelAnimationFrame(id);reject(Error('static scene frame deadline'));},remaining);
   });
   const cardState=n=>{
     const cards=[...document.querySelectorAll('.dashboard-container .welcome-card')],card=cards[0],origin=n?.closest('.winter-snow-origin'),anchor=origin?.querySelector('.winter-snow-anchor');
     if(cards.length!==1||!card||!card.isConnected)return {loaded:false,fadeDone:false,identity:false,opacity:0,portal:false,aligned:false};
     const q=getComputedStyle(card),rect=card.getBoundingClientRect();
     const fadeDone=card.getAnimations().filter(a=>a.animationName==='cardFadeUp').every(a=>a.playState==='finished'&&!a.pending);
     let identity=q.transform==='none';if(!identity){try{identity=new DOMMatrixReadOnly(q.transform).isIdentity;}catch{}}
     const mobile=innerWidth<=768&&q.position!=='static',expectedPortal=mobile?card:(card.closest('.main-board')||document.body);
     const box=anchor?.getBoundingClientRect(),y=rect.top-(mobile&&innerWidth<=360?4:0);
     const aligned=Boolean(box&&Math.abs(box.width-rect.width)<=.2&&Math.abs(box.left-rect.left)<=.2&&Math.abs(box.top-y)<=.2);
     return {loaded:card.classList.contains('card-animate'),fadeDone,identity,opacity:Number(q.opacity),portal:origin?.parentElement===expectedPortal,aligned};
   };
   const cardOK=x=>x.loaded&&x.fadeDone&&x.identity&&x.opacity>=.99&&x.portal&&x.aligned;
   const initial=profile.mode==='cold-reduced'||profile.mode==='normal';
   const readyStart=performance.now(),readyDeadline=readyStart+2500;
   const ready={initialCount:null,frames:0,zeroFrames:0,nodeChanges:0,readyFrames:0,maxCount:0,readyMs:0,cardUnreadyFrames:0,lastCard:null};
   let node=null,h=null,bootStable=0,readyPose=null;
   const readyFail=reason=>{throw Error('static-atomic-ready '+JSON.stringify({profile,reason,...ready,readyMs:performance.now()-readyStart}));};
   do{
     const nodes=[...document.querySelectorAll(selector)];const count=nodes.length;
     if(ready.initialCount===null)ready.initialCount=count;
     ready.frames++;ready.maxCount=Math.max(ready.maxCount,count);if(!count)ready.zeroFrames++;
     if(!routeExact())readyFail('route-or-search');
     if(count>1)readyFail('duplicate-active-sleigh');
     const n=nodes[0]||null;
     if(!initial&&(!n||n!==window.__harkStaticWitnessElement))readyFail('live-toggle-node-changed');
     if(n!==node){if(node)ready.nodeChanges++;node=n;bootStable=0;readyPose=null;}
     let eligible=false;
     if(n){
       const r=n.getBoundingClientRect(),style=getComputedStyle(n);
       eligible=n.isConnected&&r.width>0&&r.height>0&&style.visibility==='visible'&&Number(style.opacity)>=.99&&n.complete&&n.naturalWidth===220&&n.naturalHeight===114;
     }
     const card=cardState(n);ready.lastCard=card;if(!cardOK(card))ready.cardUnreadyFrames++;
     if(eligible){
       const scene=n.parentElement,shadow=n.previousElementSibling;
       if(!shadow?.classList.contains('winter-paper-shadow'))readyFail('missing-original-shadow');
       const rect=e=>{const q=e.getBoundingClientRect();return [q.x,q.y,q.width,q.height]};
       const a=rect(n),b=rect(scene),z=rect(shadow),cs=[n,scene,shadow].map(x=>getComputedStyle(x));
       const pose={image:[a[0]-b[0],a[1]-b[1],a[2],a[3]],shadow:[z[0]-b[0],z[1]-b[1],z[2],z[3]]};
       const drift=(x,y)=>Math.max(...x.map((v,i)=>Math.abs(v-y[i])));
       const ph=(a[0]+a[2]/2-b[0])/b[2];
       const valid=[n,scene,shadow].every(x=>x.isConnected&&x.getAnimations().length===0)&&cs.every(q=>q.animationName==='none'&&q.transitionProperty==='none'&&q.transform==='none'&&(!q.translate||q.translate==='none'))&&n.alt===''&&n.closest('.winter-snow-origin')?.getAttribute('aria-hidden')==='true'&&cs[0].pointerEvents==='none'&&cs[2].pointerEvents==='none'&&cs[2].backgroundImage.includes('gradient')&&z[2]>5&&z[3]>0&&a[0]>=b[0]-.5&&a[0]+a[2]<=b[0]+b[2]+.5&&ph>.49&&ph<.55&&document.querySelectorAll('.winter-paper-sleigh-track,.winter-paper-sleigh-viewport').length===0;
       if(!valid)readyFail('art-violated-static-contract-during-entry');
       if(cardOK(card)){
         if(readyPose&&(drift(pose.image,readyPose.image)>=.2||drift(pose.shadow,readyPose.shadow)>=.2))readyFail('art-drift-during-entry');
         readyPose??=pose;
       }else readyPose=null;
     }
     if(!initial&&(!eligible||!cardOK(card)))readyFail('live-toggle-inactive-or-card-unready');
     // Rescan is explicitly scheduled at 120/420/900ms. Count all frames
     // from entry but start the six-frame stable streak after 1000ms
     // of actual DOM monitoring, not before the last scheduled rescan.
     const elapsed=performance.now()-readyStart;
     bootStable=eligible&&cardOK(card)&&(!initial||elapsed>=1000)?bootStable+1:0;ready.readyFrames=bootStable;
     if(eligible&&cardOK(card)&&(!initial||bootStable>=6)){h=n;break;}
     if(performance.now()>=readyDeadline)readyFail('deadline');
     await nextFrame(readyDeadline).catch(()=>readyFail('frame-deadline'));
   }while(true);
   ready.readyMs=performance.now()-readyStart;
   if(initial)window.__harkStaticWitnessElement=h;
   const scene=h.parentElement,origin=h.closest('.winter-snow-origin'),shadow=h.previousElementSibling;
   if(!shadow?.classList.contains('winter-paper-shadow'))throw Error('missing original sleigh shadow');
   const box=e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
   const read=()=>{
     const a=box(h),b=box(scene),s=box(shadow),c=getComputedStyle(h),d=getComputedStyle(scene),e=getComputedStyle(shadow);
     const details=[h,scene,shadow].map((node,i)=>{
       const q=[c,d,e][i],an=node.getAnimations();
       return {target:['image','scene','shadow'][i],connected:node.isConnected,
         animationName:q.animationName,transitionProperty:q.transitionProperty,transform:q.transform,translate:q.translate||'none',
         rotate:q.rotate||'none',scale:q.scale||'none',opacity:Number(q.opacity),
         visibility:q.visibility,pointerEvents:q.pointerEvents,
         backgroundGradient:q.backgroundImage.includes('gradient'),
         animations:an.map(x=>({type:x.constructor.name,name:typeof x.animationName==='string'?x.animationName:null,property:typeof x.transitionProperty==='string'?x.transitionProperty:null,playState:x.playState,pending:x.pending}))};
     });
     return {activeCount:document.querySelectorAll(selector).length,sameActive:document.querySelector(selector)===h,routeExact:routeExact(),card:cardState(h),details,mediaReduced:matchMedia('(prefers-reduced-motion: reduce)').matches,paused:origin?.classList.contains('is-paused')??false,ariaHidden:origin?.getAttribute('aria-hidden')==='true',altEmpty:h.alt==='',absolute:a,scene:b,relative:[a[0]-b[0],a[1]-b[1],a[2],a[3]],shadow:[s[0]-b[0],s[1]-b[1],s[2],s[3]],phase:(a[0]+a[2]/2-b[0])/b[2],animation:h.getAnimations().length+scene.getAnimations().length+shadow.getAnimations().length,css:[c,d,e].every(x=>x.animationName==='none'&&x.transform==='none'&&(!x.translate||x.translate==='none')),width:b[2],visible:a[0]>=b[0]-.5&&a[0]+a[2]<=b[0]+b[2]+.5&&a[2]>0&&a[3]>0&&Number(c.opacity)>=.99&&c.visibility==='visible',shadowOk:s[2]>5&&s[3]>0&&e.backgroundImage.includes('gradient'),inert:c.pointerEvents==='none'&&e.pointerEvents==='none'&&h.alt===''&&origin?.getAttribute('aria-hidden')==='true',wrappers:document.querySelectorAll('.winter-paper-sleigh-track,.winter-paper-sleigh-viewport').length};
   };
   const delta=(a,b)=>Math.max(...a.map((v,i)=>Math.abs(v-b[i])));
   const flags=r=>({animation:r.animation===0,css:r.css,transition:r.details.every(x=>x.transitionProperty==='none'),visible:r.visible,shadow:r.shadowOk,inert:r.inert,wrappers:r.wrappers===0,center:r.phase>.49&&r.phase<.55,connected:r.details.every(x=>x.connected),active:r.activeCount===1&&r.sameActive&&r.routeExact,card:cardOK(r.card)});
   const staticOK=r=>Object.values(flags(r)).every(Boolean);
   const explain=r=>({flags:flags(r),card:r.card,mediaReduced:r.mediaReduced,paused:r.paused,ariaHidden:r.ariaHidden,altEmpty:r.altEmpty,details:r.details});
   const first=read(),settleStart=performance.now();
   const settledRows=[first];let prev=first,stable=0;
   // A card can enter as a whole. During entrance enforce stationary sleigh
   // relative to its scene, static CSS, no wrappers, and unchanged shadow.
   // Absolute pose is measured only after six stable scene frames.
   do{
     if(performance.now()-settleStart>2500)throw Error('static scene settle deadline');
     await nextFrame(settleStart+2500);const row=read();settledRows.push(row);
     if(!staticOK(row)||delta(row.relative,first.relative)>=.2||delta(row.shadow,first.shadow)>=.2)
       throw Error('static sleigh entrance '+JSON.stringify({diagnostic:explain(row),relative:delta(row.relative,first.relative),shadow:delta(row.shadow,first.shadow)}));
     stable=delta(row.scene,prev.scene)<.05?stable+1:0;
     prev=row;
   }while(stable<6);
   const settleMs=performance.now()-settleStart;
   const rows=[prev],start=performance.now();
   do{
     await nextFrame(start+1500);rows.push(read());
   }while(performance.now()-start<180||rows.length<3);
   const span=(series,key)=>Math.max(...series.map(r=>delta(r[key],series[0][key])));
   const all=[...settledRows,...rows];
   return {ready,frames:rows.length,ms:performance.now()-start,settleFrames:settledRows.length,settleMs,settleAbsolute:span(settledRows,'absolute'),settleRelative:span(settledRows,'relative'),settleShadow:span(settledRows,'shadow'),maxAbsolute:span(rows,'absolute'),maxRelative:span(all,'relative'),maxShadow:span(all,'shadow'),minCenter:Math.min(...all.map(r=>r.phase)),maxCenter:Math.max(...all.map(r=>r.phase)),static:all.every(staticOK),failedFrameCount:all.filter(r=>!staticOK(r)).length,firstFailure:all.find(r=>!staticOK(r))?explain(all.find(r=>!staticOK(r))):null,lastFailure:all.some(r=>!staticOK(r))?explain(all.filter(r=>!staticOK(r)).at(-1)):null,wrappers:Math.max(...all.map(r=>r.wrappers))};
  },{selector,profile,expectedBase:entryBase});
   console.log('HARK_STATIC_ATOMIC_READY '+JSON.stringify({...profile,...result.ready}));
   return result;
 };
 const acceptedVerify=(q,width,theme,mode)=>assert(q.frames>=3&&q.ms>=180&&q.settleFrames>=7&&q.settleMs<=2500&&q.settleRelative<.2&&q.settleShadow<.2&&q.maxAbsolute<.2&&q.maxRelative<.2&&q.maxShadow<.2&&q.minCenter>.49&&q.maxCenter<.55&&q.static&&q.wrappers===0,'static sleigh pose failed '+JSON.stringify({width,theme,mode,...q}));


async function oldSleighProbe(p,entryBase){
 const q=await p.evaluate(async({selector,entryBase})=>{
 const readyStart=performance.now(),deadline=readyStart+6500;
 const frame=()=>new Promise((resolve,reject)=>{let left=deadline-performance.now();if(left<=0){reject(Error('old-static-deadline'));return}let timer,id;id=requestAnimationFrame(()=>{clearTimeout(timer);resolve()});timer=setTimeout(()=>{cancelAnimationFrame(id);reject(Error('old-static-deadline'))},left)});
 const rect=e=>{const r=e.getBoundingClientRect();return[r.x,r.y,r.width,r.height]};
 const delta=(x,y)=>Math.max(...x.map((v,i)=>Math.abs(v-y[i])));
 let prev=null,stable=0,h=null,poses=[];
 while(performance.now()<deadline){
  if(location.origin!==entryBase||location.hash.split('?')[0]!=='#/dashboard'||location.search!=='?christmas=1')throw Error('old-static-route');
  const matches=[...document.querySelectorAll(selector)];if(matches.length>1)throw Error('old-static-duplicate');
  const n=matches[0],card=document.querySelector('.dashboard-container .welcome-card');
  if(n&&card&&n.complete&&n.naturalWidth===220&&n.naturalHeight===114){
   const c=getComputedStyle(n),r=rect(n),scene=rect(n.parentElement),box=[r[0]-scene[0],r[1]-scene[1],r[2],r[3]];
   if(c.animationName!=='none'||document.querySelectorAll('.winter-paper-sleigh-track,.winter-paper-sleigh-viewport').length!==0)throw Error('old-static-motion');
   const ready=r[2]>0&&r[3]>0&&c.visibility==='visible'&&Number(c.opacity)>=.99&&Number(getComputedStyle(card).opacity)>=.99;
   if(n===h&&ready&&performance.now()-readyStart>=1000&&prev&&delta(box,prev)<.2){stable++;poses.push(box)}else{stable=0;poses=[]}
   h=n;prev=box;
   if(stable>=6){
    const first=poses[0],start=performance.now();let samples=0,drift=0;
    while(performance.now()-start<180||samples<3){
     await frame();const m=[...document.querySelectorAll(selector)];
     if(m.length!==1||m[0]!==h||!h.isConnected||getComputedStyle(h).animationName!=='none')throw Error('old-static-changed');
     const a=rect(h),z=rect(h.parentElement),rel=[a[0]-z[0],a[1]-z[1],a[2],a[3]];
     drift=Math.max(drift,delta(first,rel));samples++;
     if(drift>=.2||document.querySelectorAll('.winter-paper-sleigh-track,.winter-paper-sleigh-viewport').length!==0)throw Error('old-static-drift');
    }
    return {samples,drift,ready:performance.now()-readyStart};
   }
  }else{stable=0;poses=[];prev=null;h=null}
  await frame()
 }
 throw Error('old-static-deadline');
 },{selector,entryBase});
 assert(q.samples>=3&&q.drift<.2&&q.ready>=1000);
}

const widthOf=(p,s)=>p.locator(s).evaluate(e=>e.getBoundingClientRect().width);
function observerOptions(o){return{onResponse:o.onResponse,onRequest:o.onRequest,onRequestFinished:o.onRequestFinished,onRequestFailed:o.onRequestFailed,onPageError:o.onPageError}}
async function checkShop(p,entry,prefix='shop-period'){
 if(!modern(entry))return null; // E0 retains its original R11 route proof unchanged.
 stage=prefix+'-visible';
 await p.locator('.shop-container .plan-card .period-tag').first().waitFor({state:'visible'});
 stage=prefix+'-fonts';await p.evaluate(()=>document.fonts.ready);
 // Allow layout to settle as in the independent grid preview before measuring.
 await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
 stage=prefix+'-measure';
 const q=await p.locator('.shop-container .plan-card').evaluateAll(cards=>cards.map(card=>{
  const labels=card.querySelector('.period-labels'),buttons=[...card.querySelectorAll('button.period-tag')];
  if(!labels)return null;
  const rects=buttons.map(e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height}});
  const rows=[];
  for(const b of rects){let r=rows.find(r=>Math.abs(r.y-b.y)<1);if(!r){r={y:b.y,n:0};rows.push(r)}r.n++}
  return {buttons:buttons.length,active:buttons.filter(b=>b.classList.contains('active')).length,
   pressed:buttons.filter(b=>b.getAttribute('aria-pressed')==='true').length,disabled:buttons.filter(b=>b.disabled).length,
   checks:buttons.reduce((n,b)=>n+b.querySelectorAll('.tag-icon.check').length,0),
   checkedInactive:buttons.filter(b=>!b.classList.contains('active')&&b.querySelector('.tag-icon.check')).length,
   xIcons:buttons.reduce((n,b)=>n+b.querySelectorAll('.tag-icon.error').length,0),
   minWidth:Math.min(...rects.map(b=>b.w)),maxWidth:Math.max(...rects.map(b=>b.w)),minHeight:Math.min(...rects.map(b=>b.h)),
   rows:rows.map(r=>r.n),grid:getComputedStyle(labels).display==='grid',
   overflow:labels.scrollWidth>labels.clientWidth+1,
   labels:buttons.map(b=>b.textContent.trim()),ariaMatch:buttons.every(b=>(b.getAttribute('aria-pressed')==='true')===b.classList.contains('active'))};
 }));
 stage=prefix+'-card-count';
 const d=q.length===1?q[0]:null;
 const safeInt=v=>Number.isSafeInteger(v)&&v>=0&&v<=1000?v:-1;
 const safeNum=v=>Number.isFinite(v)&&v>=0&&v<=1000?+v.toFixed(2):-1;
 const diag={engine,side:sideName,entry:entryName,viewport:sizeName,phase:prefix,actualEntry:entry,cards:safeInt(q.length),
  buttons:safeInt(d?.buttons),active:safeInt(d?.active),pressed:safeInt(d?.pressed),disabled:safeInt(d?.disabled),
  checks:safeInt(d?.checks),inactiveChecks:safeInt(d?.checkedInactive),xIcons:safeInt(d?.xIcons),
  grid:d?Number(d.grid):-1,overflow:d?Number(d.overflow):-1,ariaMatch:d?Number(d.ariaMatch):-1,
  labelMatch:d?Number(JSON.stringify(d.labels)===JSON.stringify(['月付','季度','半年','一年','两年','三年'])):-1,
  minWidth:safeNum(d?.minWidth),maxWidth:safeNum(d?.maxWidth),minHeight:safeNum(d?.minHeight),
  rows:Array.isArray(d?.rows)&&d.rows.length<=6?d.rows.map(safeInt):[]};
 console.log('HARK_SG_GRID_SHOP_DIAG '+JSON.stringify(diag));
 assert.equal(q.length,1);const r=q[0];assert(r);
 stage=prefix+'-labels';assert.deepEqual(r.labels,['月付','季度','半年','一年','两年','三年']);
 stage=prefix+'-button-count';assert.equal(r.buttons,6);
 stage=prefix+'-active';assert.equal(r.active,1);assert.equal(r.pressed,1);
 stage=prefix+'-disabled';assert.equal(r.disabled,0);assert.equal(r.xIcons,0);
 stage=prefix+'-aria';assert(r.ariaMatch);
 stage=prefix+'-overflow';assert(!r.overflow);
 stage=prefix+'-touch-size';assert(r.minWidth>=63.85&&r.minHeight>=43.85);
 if(entry==='new'||entry==='current'){
  stage=prefix+'-check';assert(r.checks===1&&r.checkedInactive===0);
  stage=prefix+'-grid';assert(r.grid);
  stage=prefix+'-rows';assert.deepEqual(r.rows,[3,3]);
  stage=prefix+'-column-width';assert(r.maxWidth-r.minWidth<=1);
 }else{
  stage=prefix+'-legacy-check';assert(r.checks===6&&r.checkedInactive===5);
  stage=prefix+'-legacy-responsive';
  if(sizeName==='390x844'){
    assert(r.grid);assert.deepEqual(r.rows,[3,3]);assert(r.maxWidth-r.minWidth<=1);
  }else{
    assert.equal(sizeName,'1440x900');assert(!r.grid);assert.deepEqual(r.rows,[4,2]);
  }
 }
 return {buttons:r.buttons,active:r.active,pressed:r.pressed,checks:r.checks,inactiveChecks:r.checkedInactive,grid:r.grid,rows:r.rows,
         minWidth:+r.minWidth.toFixed(2),maxWidth:+r.maxWidth.toFixed(2),minHeight:+r.minHeight.toFixed(2),overflow:r.overflow,ariaMatch:r.ariaMatch};
}
async function checkRuntime(browser,s,entry,w,h){
 let count=0,maxCount=0,guest=0,cancelled=0,good=true,shop=null;
 const observer=watch(s),opts={viewport:{width:w,height:h},fixtureInitialTheme:'light',fixtureEntrySearch:'christmas=1',colorScheme:'light',hasTouch:w===390,isMobile:w===390,deviceScaleFactor:1,serviceWorkers:'block'};
 let ctx,p,errors=[];
 try{
  stage='member-open';
  [ctx,p,errors]=await open(browser,s.base,{...opts,...observerOptions(observer)},true);
  p.setDefaultTimeout(12000);
  stage='login';await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible'});assert.equal(observer.login,1);
  observer.markRoute('/login');observer.markRoute('/dashboard');
  await quiesce(p,observer,'pre-reload');
  stage='session-reload';await p.reload({waitUntil:'domcontentloaded'});await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible'});assert.equal(observer.login,1);
  assert.equal(new URL(p.url()).search,'?christmas=1');
  await quiesce(p,observer,'post-reload');
  if(modern(entry)){
   stage='santa-new-atomic-ready';
   const profile={engine,width:w,theme:'light',mode:'normal'};
   const result=await acceptedProbe(p,profile,s.base);
   stage='santa-new-atomic-sample';acceptedVerify(result,w,'light','normal');
  }else{
   stage='santa-old-atomic';await oldSleighProbe(p,s.base);
  }
  let widths={};
  for(const [r,view,inner] of rts){
   await quiesce(p,observer,'before-'+safeRoute(r));
   stage='route-'+safeRoute(r);
   await p.evaluate(x=>location.hash='/'+x,r);await p.locator(view).waitFor({state:'visible'});
   assert.equal(new URL(p.url()).hash.split('?')[0],'#/'+r.split('?')[0]);
   await p.locator(inner).waitFor({state:'visible'});
   if(r==='dashboard'||r==='profile')widths[r]=await widthOf(p,inner);
   if(r==='shop'&&modern(entry)){stage='shop-period';shop=await checkShop(p,entry)}
   observer.markRoute(r);await quiesce(p,observer,'after-'+safeRoute(r));count++;
  }
  stage='width';if(modern(entry))assert(Math.abs(widths.dashboard-widths.profile)<=.5);
  for(const v of ['1','2']){
   await quiesce(p,observer,'before-max-'+v);
   stage='max-'+v+'-exit';await p.evaluate(()=>location.hash='/dashboard');await p.locator('.dashboard-container').waitFor({state:'visible'});
   await p.locator('.order-confirm-container').waitFor({state:'hidden'});
   observer.markRoute('/dashboard');await quiesce(p,observer,'max-exit-'+v);
   stage='max-'+v+'-route';await p.evaluate(x=>location.hash='/order-confirm?id=5&period=month_price&order_max_visual_fixture='+x,v);
   const panel=p.locator('.order-confirm-container .plan-card'),body=panel.locator('.html-content'),sentinel='演示数据·'+(v==='1'?'direct':'ornament');
   stage='max-'+v+'-fixture';await body.filter({hasText:sentinel}).waitFor({state:'visible'});
   assert.equal(new URLSearchParams(new URL(p.url()).hash.split('?')[1]).get('order_max_visual_fixture'),v);
   stage='max-'+v+'-title';await panel.locator('.card-title').filter({hasText:'演示数据'}).waitFor({state:'visible'});
   assert.match(await panel.locator('.card-title').innerText(),/𝑴𝒂𝒙/);
   const value=await body.innerText();
   for(const [i,x] of ['RMB 3.13 /天','380 GB','4个设备','尊享线路使用权限','包含游戏线路'].entries()){stage='max-'+v+'-copy-'+i;assert(value.includes(x));}
   stage='max-'+v+'-price';assert.match(await p.getByTestId('summary-total').innerText(),/94\.00/);
   if(modern(entry)){
    stage='max-'+v+'-period';assert.equal(await p.locator('fieldset.period-selection input:checked').getAttribute('value'),'month_price');
    stage='max-'+v+'-recommend';assert(!value.includes('推荐'));
    stage='max-'+v+'-ornament';assert.equal(await panel.locator('.synthetic-badge-ornament,.synthetic-empty-box,.shop-recommend-pill,.order-recommend-pill').count(),0);
    stage='max-'+v+'-overflow';assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1),false);
   }
   observer.markRoute('/order-confirm');await quiesce(p,observer,'after-max-'+v);maxCount++;
  }
  stage='route-count';assert.equal(count,17);assert.equal(maxCount,2);
 }catch(e){fail(e);good=false}
 finally{
  const remaining=await safeEvidence(s,observer,errors,'member');
  cancelled+=observer.normalCancelled;
  try{
   stage='fixture-route-contract';assert.deepEqual(errors,[]);
   stage='network-responses';assert.equal(remaining.length,0);
   stage='browser-page-errors';assert.equal(observer.pageErrors,0);
   stage='network-inflight';assert.equal(observer.pending.size,0);
   stage='network-asset-count';assert(observer.visible.size>=10);
  }catch(e){fail(e);good=false}
  if(ctx)await ctx.close()
 }
 console.log('HARK_SG_COMPAT_SUBCASE '+JSON.stringify({engine,side:sideName,entry:entryName,viewport:sizeName,phase:'member',routes:count,max:maxCount,sessionLogin:observer.login,assets:observer.visible.size}));
 for(const route of ['/login','/register','/forgot-password']){
  const obs=watch(s);let c,g,guestErrors=[],passed=false;
  try{
   stage='guest-'+route.slice(1)+'-open';
   [c,g,guestErrors]=await open(browser,s.base,{...opts,...observerOptions(obs),fixtureEntrySearch:undefined,fixtureGuestRoute:route,fixtureUiAuth:true});
   const field=route==='/register'?'#verificationCode':'#email';
   stage='guest-'+route.slice(1)+'-mount';await g.locator(field).waitFor({state:'visible'});
   stage='guest-'+route.slice(1)+'-route';assert.equal(new URL(g.url()).hash,'#'+route);
   stage='guest-'+route.slice(1)+'-submit-visible';assert(await g.locator('button[type=submit]').isVisible());
   if(route==='/register'){
    stage='guest-register-consent';const check=g.locator('input[type=checkbox]').first();assert(await check.isChecked());
    stage='guest-register-enabled';assert(await g.locator('button[type=submit]').isEnabled());
    stage='guest-register-link';const link=entry==='old'?g.locator('.agreement-checkbox .checkbox-label a[target="_blank"]'):g.locator('.terms-link');
    assert.equal(await link.count(),1);assert(await link.isVisible());assert.equal(await link.getAttribute('href'),'#');
   }
   obs.markRoute(route);await quiesce(g,obs,'guest-'+route.slice(1));passed=true;
  }catch(e){fail(e);good=false}
  finally{
   const remaining=await safeEvidence(s,obs,guestErrors,'guest-'+route.slice(1));
   cancelled+=obs.normalCancelled;
   try{
    stage='guest-'+route.slice(1)+'-fixture';assert.deepEqual(guestErrors,[]);
    stage='guest-'+route.slice(1)+'-network';assert.equal(remaining.length,0);
    stage='guest-'+route.slice(1)+'-page-errors';assert.equal(obs.pageErrors,0);
    stage='guest-'+route.slice(1)+'-inflight';assert.equal(obs.pending.size,0);
    stage='guest-'+route.slice(1)+'-login';assert.equal(obs.login,0);
   }catch(e){fail(e);good=false;passed=false}
   if(c)await c.close()
  }
  if(passed)guest++;
 }
 console.log('HARK_SG_COMPAT_SUBCASE '+JSON.stringify({engine,side:sideName,entry:entryName,viewport:sizeName,phase:'guest',guest}));
 stage='guest-count';if(guest!==3){good=false;fail(new assert.AssertionError({message:'guest count'}))}
 stage='server-missing';if(s.missing.length!==0){good=false;fail(new assert.AssertionError({message:'server missing'}))}
 if(!good)return null;
 return {routes:count,guest,max:maxCount,sessionReload:1,assets:observer.visible.size,failures:0,upstreamWrites:0,cancelled,shop};
}
function fail(e){
 const kind=e?.name==='TimeoutError'?'timeout':e?.code==='ERR_ASSERTION'?'assert':e instanceof TypeError?'type':'other';
 const text=String(e?.message||'');
 const known=['route-or-search','duplicate-active-sleigh','live-toggle-node-changed','missing-original-shadow','art-violated-static-contract-during-entry','art-drift-during-entry','live-toggle-inactive-or-card-unready','deadline','frame-deadline','old-static-deadline','old-static-route','old-static-duplicate','old-static-motion','old-static-changed','old-static-drift'];
 let detail=known.find(k=>text.includes('"reason":"'+k+'"')||text===k)||'none';
 if(text.startsWith('static sleigh entrance'))detail='entrance-contract';
 else if(text.startsWith('static sleigh pose failed'))detail='sample-contract';
 console.error('HARK_SG_COMPAT_FAIL engine='+engine+' side='+sideName+' entry='+entryName+' viewport='+sizeName+' stage='+stage+' kind='+kind+' detail='+detail)
}

// Test the actual init-script failure in a completely empty app-free document.
// The intentional sandboxed iframe has an opaque origin; baseline is not a
// compatibility pass. The guarded harness must still be error-free and write
// the requested fixture theme in the real top-level local origin.
async function proveInitBoundary(browser){
 const server=http.createServer((req,res)=>{
  if(req.url==='/positive')res.writeHead(200,{'content-type':'text/html; charset=utf-8'}).end('<!doctype html><meta charset="utf-8"><p id="sg-init-top">top fixture</p>');
  else if(req.url==='/'){res.writeHead(200,{'content-type':'text/html; charset=utf-8'}).end('<!doctype html><meta charset="utf-8"><title>init-boundary fixture</title><iframe sandbox="allow-scripts" src="/opaque"></iframe><p id="sg-init-top">top fixture</p>')}
  else if(req.url==='/opaque')res.writeHead(200,{'content-type':'text/html; charset=utf-8'}).end('<!doctype html><meta charset="utf-8"><p id="sg-init-opaque">opaque fixture</p>');
  else res.writeHead(404).end();
 });
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const base='http://127.0.0.1:'+server.address().port,expect=sha(Buffer.from(opaqueStorageMessage));
 let baselineErrors=0,exactOpaque=0,guardedErrors=0,theme=0,notice=0,directDenial=0,directExact=0,fixtureReady=0,baselineStored=0,guardedStored=0,required=1;
 try{
  let bare=[],challenge=[];
  for(const mode of ['baseline','bare-opaque','guarded-opaque','guarded']){
   const guarded=mode.startsWith('guarded'),positive=mode==='guarded';
   const c=await browser.newContext({serviceWorkers:'block'});const errs=[];
   let check='context';
   try{
    c.on('page',p=>p.on('pageerror',e=>{
      const m=String(e?.message??e??''),stack=String(e?.stack??''),hash=sha(Buffer.from(m));
      errs.push(hash);
      const kind=m===opaqueStorageMessage?'opaque-storage':m==="Failed to read the 'localStorage' property from 'Window': The document is sandboxed and lacks the 'allow-same-origin' flag."?'sandbox-storage':m==='The operation is insecure.'?'insecure':m==='Script error.'?'script-error':'other';
      console.log('HARK_SG_COMPAT_INIT_EVENT engine='+engine+' mode='+mode+' stage='+check+' kind='+kind+' sha='+hash+' len='+m.length+' stack='+sha(Buffer.from(stack))+' stacklen='+stack.length);
    }));
    if(guarded){
     await c.addInitScript(({base,theme})=>{
       if(location.origin!==base || window!==window.top)return;
       localStorage.setItem('theme',theme);
       window.__sgCompatInitialTheme=localStorage.getItem('theme');
     },{base,theme:'light'});
     await c.addInitScript(base=>{
       if(location.origin!==base || window!==window.top)return;
       window.__noticeWrites=[];
       const orig=Storage.prototype.setItem;
       Storage.prototype.setItem=function(k,v){if(this===localStorage&&/^hark_notice_seen_7100[12]_/.test(k))window.__noticeWrites.push([k,v]);return orig.call(this,k,v)}
     },base);
    }else if(mode==='baseline')await c.addInitScript(theme=>localStorage.setItem('theme',theme),'light');
    check='page-create';const p=await c.newPage();
    check='empty-document';await p.goto(base+(positive?'/positive':'/'),{waitUntil:'load'});
    check='top-document';const top=await p.locator('#sg-init-top').isVisible();
    check='opaque-document';const opaqueFrame=p.frames().find(f=>f!==p.mainFrame()&&new URL(f.url()).pathname==='/opaque');
    const opaque=!!opaqueFrame&&await opaqueFrame.locator('#sg-init-opaque').isVisible();
    if(positive||mode==='baseline')fixtureReady+=Number(top&&(positive?!opaque:opaque));
    check='frame-direct-probe';
    if(opaqueFrame&&mode==='baseline'){
     // Only synthetic control catches the security exception. Real app errors
     // are still observed and strictly rejected. No arbitrary text is logged.
     const r=await opaqueFrame.evaluate(()=>{try{localStorage.setItem('theme','light');return {denied:false,msg:''}}catch(e){return {denied:e?.name==='SecurityError',msg:String(e?.message??'')}}});
     directDenial=Number(r.denied);directExact=Number(sha(Buffer.from(r.msg))===expect);
    }
    check='event-drain';await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
    check='top-state';const state=await p.evaluate(()=>({stored:localStorage.getItem('theme')==='light',marker:window.__sgCompatInitialTheme==='light',notice:Array.isArray(window.__noticeWrites)}));
    if(positive){
      guardedStored=Number(state.stored);theme=Number(state.marker);notice=Number(state.notice);guardedErrors=errs.length;
      if(!top||opaque||!guardedStored||!theme||!notice||guardedErrors!==0)required=0;
    }else if(mode==='baseline'){baselineStored=Number(state.stored);baselineErrors=errs.length;exactOpaque=errs.filter(h=>h===expect).length}
    else if(mode==='bare-opaque'){if(!top||!opaque)required=0;bare=errs.slice().sort()}
    else {if(!top||!opaque||!state.stored||!state.marker||!state.notice)required=0;challenge=errs.slice().sort()}
   }catch(e){
    console.log('HARK_SG_COMPAT_INIT_CHECK engine='+engine+' mode='+mode+' stage='+check+' result=fail kind='+(e?.name==='TimeoutError'?'timeout':e?.code==='ERR_ASSERTION'?'assert':'other'));
    if(mode!=='baseline')required=0;
    if(positive)guardedErrors=errs.length;else if(mode==='baseline'){baselineErrors=errs.length;exactOpaque=errs.filter(h=>h===expect).length}
   }finally{await c.close()}
  }
  const matched=challenge.every((x,i)=>i<bare.length&&x===bare[i])&&challenge.length===bare.length;
  // The negative sandbox challenge is distinct from the clean positive
  // document. Any unexplained new guarded error still blocks; only identical
  // browser-origin evidence without our init scripts establishes a fixture
  // artifact (not a suppression of real application errors).
  if(challenge.length!==0&&!matched)required=0;
  console.log('HARK_SG_COMPAT_INIT_OPAQUE engine='+engine+' bare='+bare.length+' challenge='+challenge.length+' exactMatch='+Number(matched)+' result='+(challenge.length===0||matched?'pass':'fail'));
  console.log('HARK_SG_COMPAT_INIT engine='+engine+' baselineErrors='+baselineErrors+' exactOpaque='+exactOpaque+' directDenial='+directDenial+' directExact='+directExact+' fixtureReady='+fixtureReady+' baselineStored='+baselineStored+' guardedErrors='+guardedErrors+' guardedStored='+guardedStored+' theme='+theme+' notice='+notice+' result='+(required?'pass':'fail'));
  return Boolean(required);
 }finally{await new Promise(r=>server.close(r))}
}

// Independent warm and cold E2 tabs, neither mounted Shop before the swap.
// Warm consumes real module bytes; cold holds only the exact E2 module GET.
function shopRequests(site){return site.witness.filter(e=>e.kind==='shop'&&e.path===exactShopPath&&e.browser)}
function indexRequests(site){return site.witness.filter(e=>e.kind==='index'&&e.browser)}
function makeShopHold(){
 const held=new Set();let release,opened=false,n=0;
 const latch=new Promise(r=>{release=r});
 return {path:exactShopPath,held,get count(){return n},get opened(){return opened},
   async wait(req){
    if(opened)return;
    assert.equal(new URL(req.url()).pathname,exactShopPath);assert.equal(req.method(),'GET');
    n++;assert(n<=3);held.add(req);await latch;held.delete(req);
   },release(){if(!opened){opened=true;release()}}
 };
}
async function rollbackLane(browser,w,h,lane){
 const site=await serveCompat('new','new'),obs=watch(site),hold=lane==='cold'?makeShopHold():null;
 const opts={viewport:{width:w,height:h},fixtureInitialTheme:'light',fixtureEntrySearch:'christmas=1',colorScheme:'light',hasTouch:w===390,isMobile:w===390,deviceScaleFactor:1,serviceWorkers:'block'};
 if(hold)opts.fixtureHoldShop=hold;
 let ctx,p,errors=[],warmMode=0;
 try{
  stage='rollback-http-preflight';await verifyAll(site,'new');
  stage='rollback-open';[ctx,p,errors]=await open(browser,site.base,{...opts,...observerOptions(obs)},true);
  await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible'});
  obs.markRoute('/login');obs.markRoute('/dashboard');
  stage='rollback-shop-asset-identity';assert.deepEqual(site.manifest[shopJs[0]],exactShopMeta);
  if(lane==='warm'){
   // Prefer the real ResourcePreloader; if late, evaluate the identical
   // same-origin module explicitly. This performs a real GET, not a mock.
   stage='rollback-warm-prefetch';
   const deadline=Date.now()+12000;
   while(!shopRequests(site).length&&Date.now()<deadline)await new Promise(r=>setTimeout(r,100));
   warmMode=shopRequests(site).length?1:2;
   assert(await p.evaluate(async u=>Boolean((await import(u)).default),exactShopPath));
  }
  await quiesce(p,obs,'rollback-before-switch',hold?hold.held:new Set());
  stage='rollback-initial-origin';assert.equal(new URL(p.url()).origin,site.base);
  const documents=indexRequests(site),initialRequests=shopRequests(site);
  const initialMounted=await p.locator('.shop-container').count();
  console.log('HARK_SG_GRID_LAZY_DIAG '+JSON.stringify({engine,viewport:sizeName,lane,phase:'before-switch',documents:documents.length,shop:initialRequests.length,mounted:initialMounted,held:hold?hold.count:0}));
  stage='rollback-initial-index';assert(documents.length>0&&documents.every(e=>e.entry==='new'&&e.side==='new'));
  stage='rollback-premount';assert.equal(initialMounted,0);
  stage=lane==='warm'?'rollback-warm-loaded':'rollback-cold-unfetched';
  if(lane==='warm'){
   assert(initialRequests.length>0&&initialRequests.every(e=>e.side==='new'&&e.entry==='new'));
   assert(obs.visible.has(exactShopPath));
  }else{
   assert.equal(initialRequests.length,0);assert(!obs.visible.has(exactShopPath));
   assert(!hold.opened&&hold.count===hold.held.size);
  }
  const heldBefore=hold?hold.count:0;
  stage='rollback-switch';site.switchRoot('current','current');
  stage='rollback-http-entry';const doc=await getLocal(site.base+'/index.html');assert.equal(doc.status,200);assert.equal(doc.sha256,scope.index.current);assert.equal(doc.bytes,scope.indexBytes.current);assert.equal(doc.mime,mime['.html']);site.verified.add('/index.html');
  const rootDoc=await getLocal(site.base+'/');assert.deepEqual(rootDoc,doc);site.verified.add('/');
  stage='rollback-first-lazy';await p.evaluate(()=>location.hash='/shop');
  if(hold)hold.release();
  await p.locator('.shop-container .shop-inner').waitFor({state:'visible'});
  stage='rollback-lazy-route';assert.equal(new URL(p.url()).origin,site.base);assert.equal(new URL(p.url()).hash,'#/shop');
  const retained=await checkShop(p,'new','rollback-retained');obs.markRoute('/shop');await quiesce(p,obs,'rollback-lazy');
  const newLazy=shopRequests(site);
  console.log('HARK_SG_GRID_LAZY_DIAG '+JSON.stringify({engine,viewport:sizeName,lane,phase:'after-lazy',documents:indexRequests(site).length,shop:newLazy.length,mounted:await p.locator('.shop-container').count(),held:hold?hold.count:0}));
  stage='rollback-lazy-witness';
  if(lane==='warm'){
   assert.equal(newLazy.length,initialRequests.length); // actually reused evaluated module
  }else{
   assert(newLazy.length>0&&newLazy.every(e=>e.side==='current'&&e.entry==='current'));
   assert(obs.visible.has(exactShopPath));assert.equal(hold.held.size,0);
  }
  stage='rollback-no-document-reload';assert.equal(indexRequests(site).length,documents.length);
  stage='rollback-refresh';const response=await p.reload({waitUntil:'domcontentloaded'});
  stage='rollback-refresh-status';assert(response&&response.status()===200);
  stage='rollback-refresh-bytes';assert.equal(sha(await response.body()),scope.index.current);
  stage='rollback-refresh-mount';await p.locator('.shop-container .shop-inner').waitFor({state:'visible'});
  stage='rollback-refresh-route';assert.equal(new URL(p.url()).origin,site.base);assert.equal(new URL(p.url()).hash,'#/shop');
  const refreshed=await checkShop(p,'current','rollback-refreshed');await quiesce(p,obs,'rollback-refreshed');
  stage='rollback-session';assert.equal(obs.login,1);
  stage='rollback-fixture';assert.deepEqual(errors,[]);
  stage='rollback-missing';assert.equal(site.missing.length,0);
  const failures=obs.classify();
  console.log('HARK_SG_GRID_LAZY_DIAG '+JSON.stringify({engine,viewport:sizeName,lane,phase:'after-refresh',documents:indexRequests(site).length,shop:shopRequests(site).length,mounted:await p.locator('.shop-container').count(),held:hold?hold.count:0}));
  stage='rollback-network';await staticFailureDiagnostics(site,failures,'rollback-'+lane);assert.equal(failures.length,0);
  stage='rollback-page-errors';assert.equal(obs.pageErrors,0);
  stage='rollback-inflight';assert.equal(obs.pending.size,0);
  const docs=indexRequests(site);
  stage='rollback-refresh-witness';assert(docs.length>documents.length&&docs.slice(documents.length).every(e=>e.side==='current'&&e.entry==='current'));
  return {heldPrefetch:heldBefore,warmMode,preSwitchServerShopRequests:initialRequests.length,postSwitchServerShopRequests:newLazy.length,
   sameOrigin:true,retained,refreshed,staticFailures:0,pageErrors:0,fixtureErrors:0,pending:0,upstreamWrites:0,login:obs.login};
 }finally{if(hold)hold.release();if(ctx)await ctx.close();await site.close()}
}
async function missingShopControl(browser,w,h){
 // This third, disposable context omits the exact E2 Shop response from
 // the switched E1 test server, without modifying any real artifact file.
 const site=await serveCompat('new','new'),obs=watch(site),hold=makeShopHold();
 const opts={viewport:{width:w,height:h},fixtureInitialTheme:'light',fixtureEntrySearch:'christmas=1',colorScheme:'light',hasTouch:w===390,isMobile:w===390,deviceScaleFactor:1,serviceWorkers:'block',fixtureHoldShop:hold};
 let ctx,p,errors=[];
 try{
  stage='rollback-negative-preflight';await verifyAll(site,'new');
  [ctx,p,errors]=await open(browser,site.base,{...opts,...observerOptions(obs)},true);
  await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible'});
  obs.markRoute('/login');obs.markRoute('/dashboard');await quiesce(p,obs,'rollback-before-switch',hold.held);
  stage='rollback-negative-cold';assert.equal(shopRequests(site).length,0);assert(!obs.visible.has(exactShopPath));assert.equal(await p.locator('.shop-container').count(),0);
  const beforeDocs=indexRequests(site).length,heldBefore=hold.count;
  assert(beforeDocs>0);assert(!hold.opened&&heldBefore===hold.held.size);
  stage='rollback-negative-omit';site.switchRoot('current','current');site.omitShop();
  assert.equal(site.verified.has(exactShopPath),false);
  const responsePromise=p.waitForResponse(r=>new URL(r.url()).origin===site.base&&new URL(r.url()).pathname===exactShopPath,{timeout:15000});
  await p.evaluate(()=>location.hash='/shop');hold.release();
  stage='rollback-negative-response';const response=await responsePromise;assert.equal(response.status(),404);
  await quiesce(p,obs,'rollback-negative-settle');
  await p.waitForTimeout(500);await quiesce(p,obs,'rollback-negative-settle');
  stage='rollback-negative-wire';const wire=site.transports.filter(t=>t.browser&&t.method==='GET'&&t.pathname===exactShopPath);
  assert(wire.length>0&&wire.every(t=>t.status===404&&t.expected===0&&t.bytes===0)&&wire.some(t=>t.finished));
  stage='rollback-negative-no-mount';assert.equal(await p.locator('.shop-container').count(),0);assert(!obs.visible.has(exactShopPath));
  assert.equal(indexRequests(site).length,beforeDocs);
  stage='rollback-negative-network';
  const faults=obs.classify();assert(faults.length>0&&faults.every(f=>f.path===exactShopPath));
  assert(faults.some(f=>f.kind==='http-status'&&f.status===404));
  assert(obs.pageEvents.every(e=>e.cause==='dynamic-import'));assert.equal(obs.pending.size,0);assert.deepEqual(errors,[]);assert.equal(site.missing.length,0);
  return {heldPrefetch:heldBefore,preSwitchServerShopRequests:0,postSwitch404:wire.length,serverCompleted404:wire.filter(t=>t.finished).length,
   serverResponseBytes:0,shopMounted:0,unexpectedStatic:0,expectedDynamicErrors:obs.pageEvents.length,upstreamWrites:0};
 }finally{hold.release();if(ctx)await ctx.close();await site.close()}
}
async function lazyRollback(browser,w,h){
 const rows={};
 for(const lane of ['warm','cold','negative']){
  try{rows[lane]=lane==='negative'?await missingShopControl(browser,w,h):await rollbackLane(browser,w,h,lane)}
  catch(e){
   const kind=e?.name==='TimeoutError'?'timeout':e?.code==='ERR_ASSERTION'?'assert':e instanceof TypeError?'type':'other';
   console.log('HARK_SG_GRID_LANE_FAIL engine='+engine+' viewport='+sizeName+' lane='+lane+' stage='+stage+' kind='+kind);
   fail(e);
  }
 }
 stage='rollback-lane-count';assert(rows.warm&&rows.cold&&rows.negative);
 console.log('HARK_SG_GRID_ROLLBACK '+JSON.stringify({engine,viewport:w+'x'+h,initialIndex:scope.index.new,refreshIndex:scope.index.current,warm:rows.warm,cold:rows.cold,negative:rows.negative}));
}
(async()=>{
 assert(['chromium','webkit'].includes(engine));assert.equal(process.env.HARK_UI_ONLY,'1');
 const browser=await ({chromium,webkit})[engine].launch();let failures=0;
 try{
  stage='init-boundary';try{if(!await proveInitBoundary(browser))failures++}catch(e){fail(e);failures++}
  for(const side of ['new','current'])for(const entry of ['new','current','previous','old']){
   sideName=side;entryName=entry;sizeName='-';stage='http';let site;
   try{
    site=await serveCompat(side,entry);await verifyAll(site,entry);
    console.log('HARK_SG_COMPAT_HTTP engine='+engine+' side='+side+' entry='+entry+' files='+scope.files+' result=pass');
    for(const [w,h] of [[1440,900],[390,844]]){
     sizeName=w+'x'+h;
     try{
      const row=await checkRuntime(browser,site,entry,w,h);
      if(row)console.log('HARK_SG_COMPAT '+JSON.stringify({engine,side,entry,viewport:sizeName,httpFiles:scope.files,index:scope.index[entry],css:scope.css[side],...row}));else failures++;
     }catch(e){fail(e);failures++}
    }
    stage='server-missing-final';assert.equal(site.missing.length,0)
   }catch(e){fail(e);failures++}
   finally{if(site)await site.close()}
  }
  for(const [w,h] of [[1440,900],[390,844]]){
   sideName='current';entryName='new';sizeName=w+'x'+h;
   try{await lazyRollback(browser,w,h)}catch(e){fail(e);failures++}
  }
 }finally{await browser.close()}
 if(failures)process.exitCode=1;
})().catch(e=>{fail(e);process.exitCode=1});
