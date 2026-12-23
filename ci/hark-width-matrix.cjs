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
  const { fixtureEntrySearch, fixtureDetailsArticle, fixtureInitialTheme, fixtureVoucherCredits=0, fixtureGuestRoute, fixtureTosUrl, fixtureUiAuth=false, fixtureProdRegistration, onResponse, ...browserOptions } = opts;
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', timezoneId:'Asia/Shanghai', ...browserOptions });
  if(onResponse) ctx.on('response',onResponse);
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





// Adds desktop/mobile P1 interactions to the established exact Hark fixture above.
// Synthetic subscription and notices only; no real user, copy, payment or production call.
const cases=[[320,700],[390,844],[576,900],[577,900],[768,1024],[769,1024],[904,900],[905,900],[1024,850],[1440,900],[1920,1080]].map(([w,h])=>[w,h,'light']).concat([[390,844,'dark'],[1440,900,'dark']]);
const routes=[
 ['dashboard','.dashboard-container','.dashboard-inner','.welcome-card'],
 ['profile','.profile-container','.profile-inner','.welcome-card'],
 ['more','.more-container','.more-inner','.welcome-card'],
 ['shop','.shop-container','.shop-inner','.welcome-card'],
 ['invite','.account-container','.account-inner','.welcome-card'],
 ['docs','.docs-container','.docs-inner','.welcome-card'],
 ['docs/71003','.doc-detail-container','.doc-detail-inner','.doc-content'],
 ['nodes','.nodes-container','.nodes-inner','.welcome-card'],
 ['orders','.orders-container','.orders-inner','.welcome-card'],
 ['order-confirm?id=7&period=month_price','.order-confirm-container','.order-confirm-inner','.welcome-card'],
 ['payment?trade_no=width-render-only','.payment-container','.payment-inner','.title-card'],
 ['trafficlog','.trafficlog-container','.trafficlog-inner','.welcome-card'],
 ['wallet/deposit','.deposit-container','.deposit-inner','.welcome-card'],
 ['tickets','.ticket-container','.ticket-container','.welcome-card'],
 ['mobile/tickets','.mobile-ticket-container','.mobile-ticket-container','.welcome-card'],
 ['lucky','.lucky-draw-page','.lucky-draw-container','.header-card'],
 ['ios-account','.ios-account-container','.ios-account-inner','.welcome-card']
];
const CSS_DIGEST='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c';
const BASELINE='1a56282ac697fe4ae3b75dea18c47f285ae2bfeda0cbc8a37559f74124306c1e';
const digest=x=>crypto.createHash('sha256').update(x).digest('hex');
function reader([rq,wq,cq]){
  const root=document.querySelector(rq),wrap=root?.matches(wq)?root:root?.querySelector(wq),card=root?.querySelector(cq);
  if(!root||!wrap||!card)return null;
  const n=x=>Math.round(x*100)/100;
  function read(el){
    const r=el.getBoundingClientRect(),s=getComputedStyle(el);
    return {x:n(r.left),right:n(r.right),center:n((r.left+r.right)/2),width:n(r.width),top:n(r.top),pt:n(parseFloat(s.paddingTop)),pb:n(parseFloat(s.paddingBottom))};
  }
  return {root:read(root),wrap:read(wrap),card:read(card),scroll:document.documentElement.scrollWidth,client:document.documentElement.clientWidth};
}
const same=(a,b,keys,tol=1)=>keys.every(k=>Number.isFinite(a[k])&&Number.isFinite(b[k])&&Math.abs(a[k]-b[k])<=tol);
const xKeys=['x','right','center','width'];
const engine=process.env.HARK_PARITY_ENGINE;
const mode=process.env.HARK_WIDTH_ONLINE==='1'?'online':'prepost';
const output=path.join(runner,'hark-width-visual');
const safeName=id=>id.split('?')[0].replaceAll('/','-');

const progressStarted=performance.now();
function widthProgress(identity,stage,width=0,height=0,theme='light',route='-'){
 console.log('HARK_WIDTH_PROGRESS side='+identity+' stage='+stage+' view='+width+'/'+height+'/'+theme+
  ' route='+route+' elapsed_ms='+Math.round(performance.now()-progressStarted));
}

async function capture(browser,base,index,identity){
 const rows=new Map();
 for(const [width,height,theme] of cases){
  const responses={};const touch=width<=576;
  const options={viewport:{width,height},colorScheme:theme,fixtureInitialTheme:theme,fixtureEntrySearch:'christmas=1',
     hasTouch:touch,isMobile:touch,deviceScaleFactor:touch?2:1,serviceWorkers:'block',
     reducedMotion:'no-preference',onResponse:r=>{
       const u=new URL(r.url());
       if(u.origin!==base||r.status()!==200)return;
       if(u.pathname==='/'&&r.request().resourceType()==='document')responses.index??=r;
       if(u.pathname==='/css/hark-ios-fade.css')responses.seam??=r;
     }};
  let ctx,p,errors;
  try{
   widthProgress(identity,'view_start',width,height,theme);
   [ctx,p,errors]=await open(browser,base,options,true);
   widthProgress(identity,'login_ok',width,height,theme);
   for(const [key,sha] of [['index',index],['seam',CSS_DIGEST]]){
      const actual=responses[key]?digest(await responses[key].body()):'missing';
      if(actual!==sha)console.log('HARK_WIDTH_ASSET side='+identity+' asset='+key+' expected='+sha+' actual='+actual);
      assert(actual===sha,'artifact');
   }
   widthProgress(identity,'assets_ok',width,height,theme);
   await p.evaluate(()=>document.fonts.ready);
   await p.waitForFunction(()=>![...document.querySelectorAll('.toast')].some(e=>Number(getComputedStyle(e).opacity)>.01&&e.getBoundingClientRect().height>0),null,{timeout:12000});
   widthProgress(identity,'ready',width,height,theme);
   const targets=routes.filter(x=>x[0]!==(width<905?'tickets':'mobile/tickets'));
   const samples=Object.create(null);
   for(const [route,rq,wq,cq] of targets){
    try{
     widthProgress(identity,'route_start',width,height,theme,safeName(route));
     const expected=base+'/?christmas=1#/'+route;
     if(p.url()!==expected)await p.evaluate(hash=>{location.hash=hash}, '#/'+route);
     await p.waitForURL(expected,{timeout:6000});
     const root=p.locator(rq);
     await root.waitFor({state:'visible',timeout:6000});
     if(['tickets','mobile/tickets'].includes(route))assert.equal(await root.locator('.screen-size-notice').count(),0,'ticket fallback rendered');
     await root.locator(cq).first().waitFor({state:'visible',timeout:6000});
     let last=await p.evaluate(reader,[rq,wq,cq]);let settled=false;
     for(let attempt=0;attempt<12;attempt++){
       await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
       const next=await p.evaluate(reader,[rq,wq,cq]);
       if(last&&next&&next.card.width>0&&next.wrap.width>0&&same(last.card,next.card,[...xKeys,'top'],.2)){last=next;settled=true;break}
       last=next;
     }
     assert(settled,'no stable route measurements');
     samples[route]=last;
     widthProgress(identity,'route_ok',width,height,theme,safeName(route));
     if([390,1024,1440].includes(width)&&theme==='light'&&['dashboard','profile'].includes(route)){
       widthProgress(identity,'shot_start',width,height,theme,safeName(route));
       await p.screenshot({path:path.join(output,[identity,width,safeName(route)].join('-')+'.png'),timeout:6000});
       widthProgress(identity,'shot_ok',width,height,theme,safeName(route));
     }
    }catch{ throw new Error('route '+width+' '+theme+' '+safeName(route)); }
   }
   assert.deepEqual(errors,[]); assert.equal(Object.keys(samples).length,16);
   rows.set([width,height,theme].join('/'),samples);
  } finally {
   if(ctx){
     widthProgress(identity,'ctx_close',width,height,theme);
     await ctx.close();
     widthProgress(identity,'ctx_closed',width,height,theme);
   }
  }
 }
 return rows;
}
function compare(pre,post){
 let rows=0,fixes=0; const geometry=[];
 for(const [view,samples] of post){
  const old=pre?.get(view),home=samples.dashboard;
  assert(home&&(!pre||old?.dashboard),'reference');
  if(old) assert(same(home.card,old.dashboard.card,[...xKeys,'top']),'unchanged Home geometry');
  for(const [route,newSample] of Object.entries(samples)){
   const prior=old?.[route];
   const horizontal=same(newSample.card,home.card,xKeys);
   const bounds=newSample.scroll<=newSample.client+1;
   // Width normalization may reflow text; preserve root and inner vertical padding, not resulting height.
   const vertical=!old||(prior&&same(prior.root,newSample.root,['pt','pb'])&&same(prior.wrap,newSample.wrap,['pt','pb']));
   assert(horizontal&&bounds&&vertical,'width '+view+' '+safeName(route)+' '+JSON.stringify({got:newSample.card,home:home.card,prior:prior?.card,horizontal,bounds,vertical}));
   if(prior&&!same(prior.card,old.dashboard.card,xKeys)) fixes++;
   rows++;
   const box=a=>[a.x,a.right,a.width];
   const clean=[...box(newSample.card),...box(home.card),...(prior?box(prior.card):[])];
   assert(clean.every(x=>Number.isFinite(x)&&x>=0&&x<=4096),'safe geometry');
   geometry.push({view,route:safeName(route),old:prior?box(prior.card):null,new:box(newSample.card),home:box(home.card),overflow:0});
  }
 }
 assert.equal(rows,cases.length*16);
 if(pre)assert.equal(fixes,0,'published edce width regression');
 return {rows,fixes,geometry};
}
(async()=>{
 assert(['chromium','webkit'].includes(engine)&&!online&&!process.env.NOTICE_BASE_URL);
 assert.equal(process.env.HARK_WIDTH_ONLINE==='1'||process.env.HARK_WIDTH_ONLINE===undefined,true);
 assert.match(process.env.HARK_WIDTH_EXPECTED_INDEX||'',/^[a-f0-9]{64}$/);
 if(process.env.HARK_UI_ONLY!=='1'){
  assert(!fs.existsSync(output));
  fs.mkdirSync(output,{mode:0o700}); assert.equal(fs.realpathSync(output),output);
 }
 widthProgress('driver','browser_launch');
 const browser=await ({chromium,webkit}[engine]).launch();
 widthProgress('driver','browser_ready');
 let local;
 try{
  if(process.env.HARK_UI_ONLY==='1'){
   assert.equal(process.env.GITHUB_ACTIONS,'true');
   assert.equal(digest(fs.readFileSync(path.resolve('dist/index.html'))),process.env.HARK_WIDTH_EXPECTED_INDEX);
   local=await serve();
   await require('./hark-ui-gates.cjs')({
    browser,base:local.base,open,engine,index:process.env.HARK_WIDTH_EXPECTED_INDEX,
    seam:CSS_DIGEST,digest,runTemp:runner
   });
   return;
  }
  let pre,post;
  if(mode==='prepost'){
   assert.equal(digest(fs.readFileSync(path.resolve('dist/index.html'))),process.env.HARK_WIDTH_EXPECTED_INDEX);
   local=await serve();
   pre=await capture(browser,demourl,BASELINE,'before');
   post=await capture(browser,local.base,process.env.HARK_WIDTH_EXPECTED_INDEX,'after');
  }else{
   post=await capture(browser,demourl,process.env.HARK_WIDTH_EXPECTED_INDEX,'online');
  }
  widthProgress('driver','compare_start');
  const {rows,fixes,geometry}=compare(pre,post);
  const summary={engine,mode,rows,fixes,widths:11,baseline:mode==='prepost'?BASELINE:null,index:process.env.HARK_WIDTH_EXPECTED_INDEX};
  const files=fs.readdirSync(output).sort();
  const expected=(mode==='prepost'?['before','after']:['online']).flatMap(v=>[390,1024,1440].flatMap(w=>['dashboard','profile'].map(r=>[v,w,r].join('-')+'.png'))).sort();
  assert.deepEqual(files,expected);
  for(const name of files){
   const f=path.join(output,name),stat=fs.lstatSync(f),b=fs.readFileSync(f);
   assert(stat.isFile()&&!stat.isSymbolicLink()&&b.length<=8*1024*1024);
   assert.equal(b.subarray(0,8).toString('hex'),'89504e470d0a1a0a');
   const mobile=name.includes('-390-');
   assert.deepEqual([b.readUInt32BE(16),b.readUInt32BE(20)],mobile?[780,1688]:name.includes('-1024-')?[1024,850]:[1440,900]);
  }
  for(const row of geometry) console.log('HARK_WIDTH_RECT '+JSON.stringify(row));
  console.log('HARK_WIDTH_RESULT '+JSON.stringify(summary));
 }finally{
  widthProgress('driver','browser_close');
  await browser.close();
  widthProgress('driver','browser_closed');
  if(local){
   widthProgress('driver','server_close');
   await local.close();
   widthProgress('driver','server_closed');
  }
 }
})().catch(e=>{if(/^HARK_UI_BLOCKED (init|dashboard|menu-focus|menu-open|menu-tab-first|menu-tab-next|menu-esc|menu-restore|shop-mount|shop-notice-open|shop-notice-dismiss|shop-notice-settle|shop-targets|shop-tab|shop-activate|shop-scroll|shop-hit|shop-input|shop-events|shop-state|shop-price|billing|max-direct|max-ornament|contrast|register-prod-(?:center|split)-(?:present|missing)-(?:mount|config|placeholder|eye|layout|consent|link|size|toggle|fields|submit|receipt)|auth-eye) (stage|timeout|assert|type|other)$/.test(e.message))console.error(e.message);else if(/^route [0-9]+ (dark|light) [a-z0-9-]{1,24}$/.test(e.message))console.error('HARK_WIDTH_BLOCKED '+e.message);else if(e.message.startsWith('width '))console.error('HARK_WIDTH_GEOMETRY '+e.message.split(' ').slice(0,3).join(' '));else console.error('HARK_WIDTH_BLOCKED phase=bootstrap_or_proof');process.exitCode=1;});
