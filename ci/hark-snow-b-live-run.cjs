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
const A = { id: 71001, title: '公告样式演示（合成数据）', content: '<p>演示正文，只验证详情滚动及关闭。</p>', created_at: Date.UTC(2026,10,26,4)/1000, tags: ['弹窗'], sort: 2 };
const B = { id: 71002, title: '第二条公告（合成数据）', content: '<p>演示正文，只验证详情滚动及关闭。</p>', created_at: Date.UTC(2026,6,25,4)/1000, tags: ['弹窗'], sort: 1 };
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

async function serve(dir,side) {
  assert(online&&['before','after'].includes(side));
  if (side==='after') {
    assert.equal(process.env.NOTICE_BASE_URL, demourl);
    return { base: demourl, close: () => {} };
  }
  assert.equal(process.env.NOTICE_BASE_URL,demourl);
  const root = path.resolve(dir);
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
  const { fixtureEntrySearch, fixtureDetailsArticle, fixtureInitialTheme, fixtureVoucherCredits=0, fixtureGuestRoute, fixtureTosUrl, fixtureUiAuth=false, fixtureClockDay, fixtureClearStorage=false, onResponse, ...browserOptions } = opts;
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', timezoneId:'Asia/Shanghai', ...browserOptions });
  if(onResponse) ctx.on('response',onResponse);
  if(fixtureClearStorage) await ctx.addInitScript(()=>{if(location.origin==='https://ez1105-hark-demo.vercel.app'){window.__freshSeasonalStorage=0;if(!sessionStorage.getItem('__syntheticSeasonReset')){localStorage.clear();sessionStorage.clear();window.__freshSeasonalStorage=Number(localStorage.length===0&&sessionStorage.length===0);sessionStorage.setItem('__syntheticSeasonReset','1')}}});
  if(fixtureClockDay) await ctx.addInitScript(day=>{const NativeDate=Date, ms=NativeDate.parse(day+(day==='2026-12-30'?'T23:59:59':day==='2026-12-31'?'T00:00:00':'T12:00:00')+'+08:00');window.Date=new Proxy(NativeDate,{construct(t,a){return new t(...(a.length?a:[ms]))},apply(){return new NativeDate(ms).toString()},get(t,k){return k==='now'?()=>ms:Reflect.get(t,k)}});},fixtureClockDay);
  let servedNotices = 0;
  const errors = [];
  if (fixtureInitialTheme) await ctx.addInitScript(theme=>{if((location.protocol==='http:'&&location.hostname==='127.0.0.1')||location.origin==='https://ez1105-hark-demo.vercel.app')localStorage.setItem('theme',theme)},fixtureInitialTheme);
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
      data=[{...data,id:7,name:'Air（演示数据）',capacity_limit:30,month_price:5400,quarter_price:16200,half_year_price:32400,year_price:61560,two_year_price:116640,three_year_price:165240,onetime_price:null,transfer_enable:90,device_limit:2,content:'<p>演示数据 / 90 GB · 2 台设备</p><p>月付・季度・半年・一年・两年・三年</p>'},{...data,id:8,name:'Plus（演示数据）',capacity_limit:30,month_price:6900,quarter_price:20700,half_year_price:41400,year_price:78660,two_year_price:null,three_year_price:211140,onetime_price:null,transfer_enable:160,device_limit:3,content:'<p>演示数据 / 160 GB · 3 台设备</p><p>两年周期不可用（X 校验）</p>'}];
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
      return [ctx,page,errors];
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








const OUT=path.join(runner,'hark-snow-b-evidence'), FRAMES=path.join(runner,'hark-snow-b-frames');
assert(process.env.GITHUB_ACTIONS==='true'&&process.env.HARK_UI_ONLY==='1'&&online&&process.env.NOTICE_BASE_URL===demourl);
const LIVE_INDEX='a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47', BEFORE_INDEX='df81d449137c8f278a86cf5146a3dad576707a3aa10839a085bf1215a05dfeda', SEAM='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c';
let livePages=0,beforePages=0;
fs.mkdirSync(OUT,{mode:0o700});fs.mkdirSync(FRAMES,{mode:0o700});
const active='.winter-snow-origin.is-active.is-paper-holiday', zone=active+' .winter-snow-fall-zone', flake=zone+' .winter-fall-flake';
const opts=(w,h,theme,extra={})=>({viewport:{width:w,height:h},isMobile:w<=768,hasTouch:w<=768,deviceScaleFactor:1,colorScheme:theme,reducedMotion:'no-preference',fixtureInitialTheme:theme,...extra});
async function page(browser,site,w,h,theme,extra={},christmas=true){
 const args=opts(w,h,theme,extra);if(christmas) args.fixtureEntrySearch='christmas=1';
 const responses={};args.onResponse=r=>{const u=new URL(r.url());if(u.origin!==site.base||r.status()!==200)return;if(u.pathname==='/'&&r.request().resourceType()==='document')responses.index??=r;if(u.pathname==='/css/hark-ios-fade.css')responses.seam??=r;};
 const [ctx,p,errors]=await open(browser,site.base,args,true);
 await p.bringToFront();await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible'});
 assert.equal(await p.evaluate(()=>document.visibilityState),'visible');assert.deepEqual(errors,[]);
 const side=site.base===demourl?'after':'before',expected=side==='after'?LIVE_INDEX:BEFORE_INDEX;
 for(const [name,sha] of [['index',expected],['seam',SEAM]]){const response=responses[name];assert(response,'missing exact page bytes '+name);assert.equal(crypto.createHash('sha256').update(await response.body()).digest('hex'),sha);}
 if(side==='after')livePages++;else beforePages++;
 console.log('HARK_SNOW_LIVE_PAGE_BYTES side='+side+' index='+expected+' seam='+SEAM+' w='+w+' h='+h+' theme='+theme);
 return [ctx,p,errors];
}
async function waitReady(p){
 await p.locator(active).waitFor({state:'attached',timeout:7000});
 await p.waitForFunction(sel=>document.querySelectorAll(sel).length>0,flake,{timeout:7000});
 await p.waitForFunction(()=>{const c=document.querySelector('.dashboard-container .welcome-card');const q=c&&getComputedStyle(c);return c&&q&&Number(q.opacity)>=.99&&c.getAnimations().filter(a=>a.animationName==='cardFadeUp').every(a=>a.playState==='finished'&&!a.pending)},null,{timeout:7000});
 await p.waitForTimeout(1000);
}
async function state(p){
 return p.evaluate(({active,zone,flake})=>{
  const root=document.querySelector(active),z=document.querySelector(zone),card=document.querySelector('.dashboard-container .welcome-card'),s=root?.querySelector('.winter-scene-sleigh');
  if(!root||!z||!card||!s)throw Error('snow active card or static santa missing');
  const box=e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height,r.bottom,r.right]};
  const css=e=>getComputedStyle(e),zc=css(z),cc=css(card),sc=css(s);
  const anchor=root.querySelector('.winter-snow-anchor'),wrapper=card.closest('.view-wrapper');
  let wrapperY=null;if(wrapper){try{const t=css(wrapper).transform;wrapperY=t==='none'?0:new DOMMatrixReadOnly(t).m42}catch{}}
  const anchorBox=anchor?box(anchor):null,wrapperBox=wrapper?box(wrapper):null;
  const flakes=[...document.querySelectorAll(flake)].map(e=>{
   const c=css(e),anim=e.getAnimations(),a=anim[0];
   return {far:e.classList.contains('is-far'),crystal:e.classList.contains('is-crystal'),w:parseFloat(c.width),h:parseFloat(c.height),
     alpha:parseFloat(c.getPropertyValue('--ws-fall-opacity')),mid:parseFloat(c.getPropertyValue('--ws-sway-mid')),end:parseFloat(c.getPropertyValue('--ws-sway-end')),
     dur:parseFloat(c.animationDuration),delay:parseFloat(c.animationDelay),name:c.animationName,ease:c.animationTimingFunction,play:c.animationPlayState,
     pe:c.pointerEvents,mask:([getComputedStyle(e,'::before').maskImage,getComputedStyle(e,'::before').webkitMaskImage].find(v=>v&&v!=='none')||'none'),radius:c.borderRadius,anim:anim.length,t:a?.currentTime??null,
     frames:a?.effect?.getKeyframes().map(k=>({opacity:Number(k.opacity),transform:k.transform,offset:k.computedOffset,keys:Object.keys(k).sort()}))||[]};
  });
  const title=card.querySelector('h1,h2,h3,.welcome-title,.card-title'),button=card.querySelector('button');
  // Only read hit targets; no sign-in or production mutation.
  const hit=e=>{if(!e)return false;const r=e.getBoundingClientRect();const x=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return x===e||e.contains(x)};
  return {anchorBox,wrapperBox,wrapperY,rootCount:document.querySelectorAll(active).length,zoneCount:document.querySelectorAll(zone).length,flakes,zone:box(z),card:box(card),title:title?box(title):null,button:button?box(button):null,buttonHit:hit(button),titleHit:hit(title),clip:[zc.overflowX,zc.overflowY],pointer:[css(root).pointerEvents,zc.pointerEvents],aria:root.getAttribute('aria-hidden'),santa:box(s),santaAnimation:s.getAnimations().length,santaCSS:[sc.animationName,sc.transitionProperty,sc.transform],paused:root.classList.contains('is-paused'),visibility:document.visibilityState,reduced:matchMedia('(prefers-reduced-motion: reduce)').matches,flakeDisplay:flakes.length?css(document.querySelector(flake)).display:null,zoneDisplay:zc.display};
 },{active,zone,flake});
}
function testSnow(r,w,profile) {
 assert.equal(r.rootCount,1);assert.equal(r.zoneCount,1);assert.equal(r.aria,'true');
 const cap=w<=768?11:22,min=w<=768?4:6,div=w<=768?26:28,limit=w<=768?8:12;
 const expected=Math.min(cap,Math.max(min,Math.round(r.zone[2]/div)));assert.equal(r.flakes.length,expected);
 if(w===1440||w===390)assert.equal(r.flakes.length,cap);
 assert(r.flakes.some(x=>x.crystal)&&r.flakes.some(x=>!x.crystal)&&r.flakes.some(x=>x.far)&&r.flakes.some(x=>!x.far));
 assert(r.flakes.filter(x=>x.crystal).length<r.flakes.filter(x=>!x.crystal).length);
 assert.deepEqual(r.clip,['hidden','hidden']);assert.deepEqual(r.pointer,['none','none']);
 if(!(r.zone[0]>=r.card[0]-.6&&r.zone[5]<=r.card[5]+.6&&r.zone[4]<=r.card[1]+4.1)){
  const safeBox=v=>v===null?null:v.map(x=>Number.isFinite(x)?x:null);
  console.log('HARK_SNOW_GEOMETRY_FAIL '+JSON.stringify({...profile,card:safeBox(r.card),zone:safeBox(r.zone),anchor:safeBox(r.anchorBox),wrapper:safeBox(r.wrapperBox),wrapperY:Number.isFinite(r.wrapperY)?r.wrapperY:null,
    delta:{left:r.zone[0]-r.card[0],right:r.zone[5]-r.card[5],bottom:r.zone[4]-r.card[1],anchorY:r.anchorBox?r.anchorBox[1]-r.card[1]:null},checks:{left:r.zone[0]>=r.card[0]-.6,right:r.zone[5]<=r.card[5]+.6,bottom:r.zone[4]<=r.card[1]+4.1}}));
 }
 assert(r.zone[0]>=r.card[0]-.6&&r.zone[5]<=r.card[5]+.6&&r.zone[4]<=r.card[1]+4.1);
 if(r.title)assert(r.zone[4]<r.title[1]);
 if(r.button){assert(r.zone[4]<r.button[1]);assert(r.buttonHit);}
 assert.equal(r.santaAnimation,0);assert.deepEqual(r.santaCSS,['none','none','none']);
 assert(!r.paused&&!r.reduced&&r.visibility==='visible');
 for(const x of r.flakes){
  assert(x.w===x.h&&x.w>0);
  assert(x.crystal?x.w>=7&&x.w<=11&&!x.far&&((decodeURIComponent(x.mask).match(/<path /g)||[]).length===6):x.w>=2&&x.w<=5);
  assert(x.far?x.alpha>=.28&&x.alpha<=.48:x.crystal?x.alpha>=.65&&x.alpha<=.88:x.alpha>=.46&&x.alpha<=.68);
  assert.equal(x.dur,x.far?9:6);assert.equal(x.ease,'linear');assert(x.delay<=0&&x.delay>=-x.dur);
  assert(Math.abs(x.mid)<=limit&&Math.abs(x.end)<=limit);
  assert.equal(x.pe,'none');assert.equal(x.name,'wxPaperSnowDrift');assert.equal(x.play,'running');assert.equal(x.anim,1);
  assert(x.frames.length>=3);assert(x.frames.every(k=>k.keys.every(n=>['offset','computedOffset','easing','composite','opacity','transform'].includes(n))));
  assert(x.frames[0].opacity<=.01&&x.frames.at(-1).opacity<=.01); // wrap hidden at both ends
 }
 assert(new Set(r.flakes.map(x=>x.delay)).size>1&&r.flakes.some(x=>x.delay<0));
}
async function perf(p,profile){
 const signature=()=>p.evaluate(()=>({visibility:document.visibilityState,theme:document.documentElement.dataset.theme,roots:[...document.querySelectorAll('.winter-snow-origin.is-active')].map(x=>({classes:x.className,particles:x.querySelectorAll('.winter-fall-flake').length,paused:x.classList.contains('is-paused'),santa:x.querySelectorAll('.winter-scene-sleigh').length}))}));
 const initial=await signature();assert.equal(initial.visibility,'visible');
 async function sample(){return p.evaluate(async()=>{
  const times=[],wallTimes=[],long=[];let obs=null, supported=typeof PerformanceObserver!=='undefined'&&Array.isArray(PerformanceObserver.supportedEntryTypes)&&PerformanceObserver.supportedEntryTypes.includes('longtask');
  if(supported){obs=new PerformanceObserver(l=>long.push(...l.getEntries().map(x=>x.duration)));obs.observe({entryTypes:['longtask']});}
  const start=performance.now();let first=null,last=null,firstWall=null,lastWall=null,nonpositive=0,timeout=false,rafId=null,visibilityLost=false;
  await new Promise(resolve=>{
   const fail=setTimeout(()=>{timeout=true;if(rafId!==null)cancelAnimationFrame(rafId);resolve()},15000);
   const step=t=>{
    const wall=performance.now();if(document.visibilityState!=='visible')visibilityLost=true;
    if(first===null){first=t;firstWall=wall}
    else {const d=t-last;if(d<=0)nonpositive++;times.push(d);wallTimes.push(wall-lastWall);}
    last=t;lastWall=wall;
    if(t-first>=9200){clearTimeout(fail);resolve();}else rafId=requestAnimationFrame(step);
   };
   rafId=requestAnimationFrame(step);
  });
  if(obs){long.push(...obs.takeRecords().map(x=>x.duration));obs.disconnect();}
  const elapsed=first===null?0:last-first,sort=[...times].sort((a,b)=>a-b),round=n=>Number.isFinite(n)?+n.toFixed(2):null;
  return {frames:times.length,elapsed:round(elapsed),firstDelay:firstWall===null?null:round(firstWall-start),wallSpan:firstWall===null?0:round(lastWall-firstWall),nonpositive,timeout,visibilityLost,rawIntervals:times.map((d,i)=>[d,wallTimes[i]]),
   fps:elapsed>0?round(1000*times.length/elapsed):null,median:sort.length?round(sort[Math.floor(sort.length*.5)]):null,p95:sort.length?round(sort[Math.min(sort.length-1,Math.floor(sort.length*.95))]):null,max:sort.length?round(sort.at(-1)):null,over33:times.filter(n=>n>33.3).length,over50:times.filter(n=>n>50).length,longTaskSupported:supported,longTasks:supported?long.filter(n=>n>50).length:null};
 });}
 const same=async()=>assert.deepEqual(await signature(),initial,'same active foreground state for complete frame measurement');
 const validExceptTimestamp=f=>!f.timeout&&!f.visibilityLost&&f.frames>0&&f.elapsed>=9200&&f.wallSpan>=9000&&f.firstDelay>=0&&f.median>0&&f.fps>0&&f.median<=f.p95&&f.p95<=f.max&&f.over50>=0&&f.over50<=f.over33&&f.over33<=f.frames&&f.rawIntervals.length===f.frames&&((f.longTaskSupported&&Number.isInteger(f.longTasks)&&f.longTasks>=0)||(!f.longTaskSupported&&f.longTasks===null))&&Math.abs(f.rawIntervals.reduce((s,z)=>s+z[0],0)-f.elapsed)<=.02&&Math.abs(f.rawIntervals.reduce((s,z)=>s+z[1],0)-f.wallSpan)<=.02;
 let result=await sample();await same();
 const {rawIntervals,...metrics}=result;
 console.log('HARK_SNOW_FRAME_SAMPLE '+JSON.stringify({...profile,...metrics,attempt:1}));
 if(!validExceptTimestamp(result)||result.nonpositive!==0)console.log('HARK_SNOW_INVALID_FRAME_SAMPLE '+JSON.stringify({...profile,...result,attempt:1}));
 assert(validExceptTimestamp(result),'exact first-to-last 9.2s frame sample');
 let invalidFirst=null;
 if(result.nonpositive!==0){
  // Equal compositor timestamps with independently advancing callback wall
  // timestamps invalidate a whole sample, never a single interval.
  // A negative delta, elapsed deadline or other invalidity is not retryable.
  assert(rawIntervals.every(([d,w])=>Number.isFinite(d)&&Number.isFinite(w)&&d>=0&&w>0)&&rawIntervals.filter(([d])=>d===0).length===result.nonpositive,'non-retryable frame clock anomaly');
  invalidFirst=result;
  console.log('HARK_SNOW_RETRY_AUTHORIZED '+JSON.stringify({...profile,reason:'equal_compositor_timestamp_positive_callback_wall',rawFrames:invalidFirst.frames}));
  result=await sample();await same();
  const {rawIntervals:retryRaw,...retryMetrics}=result;
  console.log('HARK_SNOW_FRAME_SAMPLE '+JSON.stringify({...profile,...retryMetrics,attempt:2}));
  if(!validExceptTimestamp(result)||result.nonpositive!==0)console.log('HARK_SNOW_RETRY_FRAME_FAILED '+JSON.stringify({...profile,...result,attempt:2}));
 }
 assert(validExceptTimestamp(result)&&result.nonpositive===0&&result.rawIntervals.every(([d,w])=>Number.isFinite(d)&&Number.isFinite(w)&&d>0&&w>0),'exact first-to-last 9.2s frame sample');
 return {...result,invalidFirst};
}
async function pause(p){
 const settle=async(mode)=>{
  await p.waitForFunction(({sel,mode})=>{
   const root=document.querySelector(sel),nodes=[...document.querySelectorAll(sel+' .winter-fall-flake')];
   return root&&root.classList.contains('is-paused')===(mode==='paused')&&nodes.length>0&&nodes.every(n=>{
    const a=n.getAnimations().filter(x=>x.animationName==='wxPaperSnowDrift');
    return getComputedStyle(n).animationPlayState===mode&&a.length===1&&a[0].playState===mode&&a[0].pending===false&&Number.isFinite(a[0].currentTime);
   });
  },{sel:active,mode},{timeout:7000});
  await p.evaluate(()=>new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('snow-settle-raf-timeout')),1500);requestAnimationFrame(()=>requestAnimationFrame(()=>{clearTimeout(timer);resolve()}))}));
 };
 const sample=async(mode,phase)=>{
  await settle(mode);
  await p.evaluate(({sel,mode})=>{
   const nodes=[...document.querySelectorAll(sel+' .winter-fall-flake')];
   const anims=nodes.map(n=>n.getAnimations().filter(a=>a.animationName==='wxPaperSnowDrift'));
   if(!nodes.length||anims.some(a=>a.length!==1||a[0].pending!==false||a[0].playState!==mode||!Number.isFinite(a[0].currentTime)))throw Error('snow-sample-not-settled');
   window.__snowHold={nodes,anims:anims.map(a=>a[0]),times:anims.map(a=>a[0].currentTime),start:performance.now()};
  },{sel:active,mode});
  await p.waitForTimeout(mode==='paused'?500:250);
  const proof=await p.evaluate(({sel,mode})=>{
   const hold=window.__snowHold,nodes=[...document.querySelectorAll(sel+' .winter-fall-flake')],anims=nodes.map(n=>n.getAnimations().filter(a=>a.animationName==='wxPaperSnowDrift'));
   const same=nodes.length===hold.nodes.length&&nodes.every((n,i)=>n===hold.nodes[i]&&n.isConnected&&anims[i].length===1&&anims[i][0]===hold.anims[i]);
   const finite=anims.every(a=>a.length===1&&Number.isFinite(a[0].currentTime));const pending=anims.filter(a=>a.length!==1||a[0].pending!==false).length;
   const wrong=anims.filter(a=>a.length!==1||a[0].playState!==mode).length;
   const deltas=same&&finite?anims.map((a,i)=>a[0].currentTime-hold.times[i]):[];
   const result={phase:'',mode,count:nodes.length,same,finite,pending,wrong,elapsed:performance.now()-hold.start,minDelta:deltas.length?Math.min(...deltas):null,maxAbsDelta:deltas.length?Math.max(...deltas.map(Math.abs)):null};
   delete window.__snowHold;return result;
  },{sel:active,mode});
  proof.phase=phase;console.log('HARK_SNOW_PAUSE_WITNESS '+JSON.stringify(proof));
  assert(proof.same&&proof.finite&&proof.pending===0&&proof.wrong===0&&proof.count>0);
  if(mode==='paused')assert(proof.elapsed>=450&&proof.maxAbsDelta<1);
  else assert(proof.elapsed>=200&&proof.minDelta>100);
  return proof;
 };
 const proofs=[];
 // Headless browser focus semantics are not physical tab visibility. Inject a
 // scoped document hidden getter + dispatch the app's real visibility handler.
 await p.evaluate(()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'));});
 proofs.push(await sample('paused','hidden-simulation'));
 await p.evaluate(()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'));});proofs.push(await sample('running','hidden-resume'));
 // Scroll the real card out of the actual intersection margin, adding an inert
 // synthetic tail only if the fixture otherwise cannot scroll far enough.
 const result=await p.evaluate(()=>{
  const c=document.querySelector('.dashboard-container .welcome-card');
  const list=[];for(let e=c.parentElement;e;e=e.parentElement){let s=getComputedStyle(e);if(/auto|scroll/.test(s.overflowY))list.push(e)}
  const target=list.find(x=>x.scrollHeight>x.clientHeight)||document.scrollingElement;
  const tail=document.createElement('div');tail.id='snow-fixture-scroll-tail';tail.style.cssText='height:2500px;min-height:2500px;flex:none;pointer-events:none';tail.setAttribute('aria-hidden','true');
  const dest=target===document.scrollingElement?document.querySelector('.dashboard-container'):target;dest.append(tail);window.__snowScroll={target,tail,top:target.scrollTop};
  target.scrollTop=target.scrollHeight;return true;
 });assert(result);
 await p.waitForFunction(()=>document.querySelector('.dashboard-container .welcome-card').getBoundingClientRect().bottom<-120,null,{timeout:7000});proofs.push(await sample('paused','offscreen-intersection'));
 await p.evaluate(()=>{const {target,tail,top}=window.__snowScroll;target.scrollTop=top;tail.remove();delete window.__snowScroll});proofs.push(await sample('running','offscreen-resume'));
 await p.emulateMedia({reducedMotion:'reduce'});
 await p.waitForFunction(sel=>{const r=document.querySelector(sel),z=r?.querySelector('.winter-snow-fall-zone');return r?.classList.contains('is-paused')&&z&&(getComputedStyle(z).display==='none'||getComputedStyle(z).visibility==='hidden'||Number(getComputedStyle(z).opacity)===0||[...z.children].every(e=>getComputedStyle(e).display==='none'||getComputedStyle(e).visibility==='hidden'||Number(getComputedStyle(e).opacity)===0))},active,{timeout:7000});
 await p.emulateMedia({reducedMotion:'no-preference'});proofs.push(await sample('running','reduced-resume'));
 return {hiddenSimPause:1,hiddenFreeze:1,offscreenActual:1,reducedHidden:1,resume:1,proofs};
}
(async()=>{
 const before=await serve(path.join(runner,'snow-period-before'),'before'),after=await serve(null,'after'),rows=[],dates=[],natural=[];
 try{for(const [ename,engine] of Object.entries({chromium,webkit})){
  const browser=await engine.launch();
  try{
   for(const [w,h] of [[1440,900],[390,844],[320,740]])for(const theme of ['light','dark']){
    const tag=ename+'-'+w+'x'+h+'-'+theme;
    let baseline, candidate;
    for(const [side,site] of [['before',before],['after',after]]){
     const [ctx,p,errors]=await page(browser,site,w,h,theme);
     try{await waitReady(p);const s=await state(p);
      if(side==='after')testSnow(s,w,{engine:ename,w,h,theme,side,phase:'initial'});
      const f=await perf(p,{engine:ename,w,h,theme,side});
      const end=await state(p);if(side==='after'){testSnow(end,w,{engine:ename,w,h,theme,side,phase:'post-perf'});assert(s.santa.every((v,i)=>Math.abs(v-end.santa[i])<.2));assert(s.flakes.some((x,i)=>Math.abs(x.t-end.flakes[i].t)>100));}
      if(w!==320)await p.screenshot({path:path.join(OUT,tag+'-'+side+'.png')});
      if(side==='before')baseline={count:s.flakes.length,perf:f};
      else{
       if(w!==320){
        const [x,y,ww,hh]=s.zone,top=Math.max(0,Math.floor(y-6)),left=Math.max(0,Math.floor(x)),width=Math.min(w-left,Math.ceil(ww)),height=Math.min(h-top,Math.ceil(hh+42));
        assert(width>0&&height>0);const dir=path.join(FRAMES,tag);fs.mkdirSync(dir);
        for(let i=0;i<13;i++){await p.screenshot({path:path.join(dir,String(i).padStart(3,'0')+'.png'),clip:{x:left,y:top,width,height}});if(i<12)await p.waitForTimeout(750);}
        candidate={count:s.flakes.length,crystals:s.flakes.filter(x=>x.crystal).length,far:s.flakes.filter(x=>x.far).length,zone:s.zone.slice(0,4),perf:f,gifSize:[width,height]};
       }else candidate={count:s.flakes.length,crystals:s.flakes.filter(x=>x.crystal).length,far:s.flakes.filter(x=>x.far).length,zone:s.zone.slice(0,4),perf:f,gifSize:null};
       // Trusted native pointer target on card content, no business mutation.
       if(w!==320){
        const hit=await p.evaluate(()=>{const c=document.querySelector('.dashboard-container .welcome-card'),t=c.querySelector('h1,h2,h3,.welcome-title,.card-title');if(!t)return null;const r=t.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;const el=document.elementFromPoint(x,y);if(!(el===t||t.contains(el)))return null;window.__snowNativeHit=0;t.addEventListener('click',e=>{if(e.isTrusted)window.__snowNativeHit++},{once:true});return [x,y]});
        assert(hit,'welcome text hit target');
        if(w<=768)await p.touchscreen.tap(hit[0],hit[1]);else await p.mouse.click(hit[0],hit[1]);
        assert.equal(await p.evaluate(()=>window.__snowNativeHit),1);
        candidate.trustedTextHit=1;
        candidate.pause=await pause(p);
       }
      }
      assert.deepEqual(errors,[]);
     }finally{await ctx.close();}
    }
    rows.push({engine:ename,w,h,theme,before:baseline,after:candidate});
    console.log('HARK_SNOW_B_ROW '+JSON.stringify({engine:ename,w,h,theme,beforeCount:baseline.count,afterCount:candidate.count,crystals:candidate.crystals,beforeFPS:baseline.perf.fps,afterFPS:candidate.perf.fps,p95:candidate.perf.p95,over50:candidate.perf.over50}));
   }
   // Actual host, real clock, fresh storage and no forced Christmas parameter.
   {
    const [ctx,p,errors]=await page(browser,after,390,844,'light',{fixtureClearStorage:true,timezoneId:'Asia/Shanghai'},false);
    try{
     await p.locator('.winter-snow-origin.is-active').waitFor({state:'attached',timeout:7000});await p.waitForTimeout(1000);
     const n=await p.evaluate(()=>{const d=new Date();return {day:[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-'),month:d.getMonth()+1,date:d.getDate(),query:location.search,forced:new URL(location.href).searchParams.has('christmas'),cleared:window.__freshSeasonalStorage}});
     assert.equal(n.query,'');assert.equal(n.forced,false);assert.equal(n.cleared,1);
     const expected=n.month===12&&n.date>=10&&n.date<=30?1:0,holiday=await p.locator(active).count();
     assert.equal(holiday,expected);assert.equal(await p.locator('.winter-snow-origin.is-active img.winter-scene-sleigh').count(),expected);assert.deepEqual(errors,[]);
     natural.push({engine:ename,day:n.day,holiday,query:'',storageCleared:1,forced:0,realClock:1});console.log('HARK_SNOW_NATURAL_LIVE '+JSON.stringify(natural.at(-1)));
    }finally{await ctx.close();}
   }
   for(const d of ['2026-12-09','2026-12-10','2026-12-26','2026-12-27','2026-12-30','2026-12-31','2027-01-01']){
    const [ctx,p,errors]=await page(browser,after,390,844,'light',{fixtureClockDay:d,timezoneId:'Asia/Shanghai'},false);
    try{await p.locator('.winter-snow-origin.is-active').waitFor({state:'attached',timeout:7000});await p.waitForTimeout(1000);
     const localDay=await p.evaluate(()=>{const d=new Date();return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')});assert.equal(localDay,d);const expected=['2026-12-10','2026-12-26','2026-12-27','2026-12-30'].includes(d)?1:0;const holiday=await p.locator(active).count();assert.equal(holiday,expected);assert.equal(await p.locator('.winter-snow-origin.is-active img.winter-scene-sleigh').count(),expected);assert.deepEqual(errors,[]);dates.push({engine:ename,day:d,holiday});
    }finally{await ctx.close();}
   }
  }finally{await browser.close();}
 }}finally{await before.close();await after.close();}
 assert(livePages===28&&beforePages===12);
 fs.writeFileSync(path.join(OUT,'receipt.json'),JSON.stringify({rows,dates,natural,synthetic:true,deployed:true,production:false,perFrameJSProductAdded:0,frameSamplingMs:9200,livePages,beforePages,liveIndex:LIVE_INDEX,beforeIndex:BEFORE_INDEX,source:'de8a5faba80e11a6c713b44f7e5b1cfab2129603',beforeSource:'323323c2a62addc12972ace3f5c255cb063d95de'},null,2));
 console.log('HARK_SNOW_B result=pass rows='+rows.length+' calendar='+dates.length+' production=0');
})().catch(e=>{console.error('HARK_SNOW_B_FAILED '+String(e.message).slice(0,500));process.exit(1)});
