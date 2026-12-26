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

async function serve(dir) {
  if (online) {
    assert.equal(process.env.NOTICE_BASE_URL, demourl);
    return { base: demourl, close: () => {} };
  }
  assert(!process.env.NOTICE_BASE_URL, 'offline is local dist only');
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
  const { fixtureEntrySearch, fixtureDetailsArticle, fixtureInitialTheme, fixtureDocBody, fixtureAssetDelay=0, assetReceipt, fixtureVoucherCredits=0, fixtureGuestRoute, fixtureTosUrl, fixtureUiAuth=false, onResponse, ...browserOptions } = opts;
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', timezoneId:'Asia/Shanghai', ...browserOptions });
  if(onResponse) ctx.on('response',onResponse);
  let servedNotices = 0;
  const errors = [];
  if (fixtureInitialTheme) await ctx.addInitScript(theme=>{if(location.protocol==='http:'&&location.pathname!=='/__hark-notice-theme-peer.html')localStorage.setItem('theme',theme)},fixtureInitialTheme);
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
      if (u.origin===base && safeRead && /^\/theme\/metron\/img\/tutorial\//.test(u.pathname)){if(assetReceipt)assetReceipt.push(u.pathname);if(fixtureAssetDelay)await new Promise(r=>setTimeout(r,fixtureAssetDelay));}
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
      id:71003,title:'Width fixture documentation',category:'Fixture',body:fixtureDocBody || '<p>Rendered fixture article; no network write.</p>',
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








const OUT=path.join(runner,'hark-doc-carousel-evidence');
const fixture=JSON.parse(fs.readFileSync('/hark/doc-fixture.json','utf8'));
assert(process.env.GITHUB_ACTIONS==='true' && process.env.HARK_UI_ONLY==='1' && !online && !process.env.NOTICE_BASE_URL && !process.env.IMAGE_OUTPUT);
const cases=fixture.rows;const selectedEngine=process.env.HARK_DOC_ENGINE;assert(['chromium','webkit'].includes(selectedEngine));
const waitClean=async p=>{await p.waitForFunction(()=>document.querySelectorAll('.toast-container .toast').length===0,undefined,{timeout:12000});await p.waitForTimeout(500);assert.equal(await p.locator('.toast-container .toast').count(),0)};
const selector='.doc-body .special-img-scroll',SCROLLER='.img-scroll,[aria-label="img-scroll"]';
const images=g=>g.locator(SCROLLER).locator('img');let stage={};function mark(phase,extra={}){stage={...stage,phase,...extra};}
function pngdim(b){return [b.readUInt32BE(16),b.readUInt32BE(20)]}
function save(name,b,w,h){assert.deepEqual(pngdim(b),[w,h]);assert(b.length>=500&&b.length<=8388608);fs.writeFileSync(path.join(OUT,name+'.png'),b,{mode:0o600})}
async function snap(g){
 return g.evaluate(el=>{
 const viewport=el.querySelector('.img-scroll,[aria-label="img-scroll"]'),dots=[...el.querySelectorAll('.pagination-dot')],all=[...viewport.querySelectorAll('img')],box=e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom}};
 const v=box(viewport),s=getComputedStyle(viewport);return {gallery:box(el),viewport:v,overflow:s.overflowX,touch:s.touchAction,snap:s.scrollSnapType,scrollWidth:viewport.scrollWidth,clientWidth:viewport.clientWidth,scrollLeft:viewport.scrollLeft,dotCount:dots.length,dotStyles:dots.map(d=>{const cs=getComputedStyle(d),p=getComputedStyle(d,'::before'),r=d.getBoundingClientRect(),par=d.parentElement,ps=getComputedStyle(par),pr=par.getBoundingClientRect();
const pick=(style,keys)=>Object.fromEntries(keys.map(k=>[k,style.getPropertyValue(k)]));const layout={self:pick(cs,['width','height','min-width','min-height','max-width','max-height','flex','flex-basis','flex-shrink','flex-grow','padding','margin','border-width','box-sizing','display','position','align-self','transform','line-height']),parent:{w:pr.width,h:pr.height,...pick(ps,['width','height','display','flex-direction','flex-wrap','justify-content','align-items','gap','padding','margin','box-sizing','transform'])}};
return {layout,tag:d.tagName,localClass:d.classList.contains('ez-carousel-dot'),w:r.width,h:r.height,background:cs.backgroundColor,markerW:p.width,markerH:p.height,radius:p.borderRadius,aria:d.getAttribute('aria-current'),label:d.getAttribute('aria-label')};}),active:dots.flatMap((d,i)=>d.classList.contains('active')?[i]:[]),detailsOpen:[...function*(n){for(;n;n=n.parentElement)if(n.tagName==='DETAILS')yield n.open}(el)],images:all.map(e=>{
 const b=box(e),css=getComputedStyle(e);let ix=Math.max(0,Math.min(v.right,b.right,innerWidth)-Math.max(v.x,b.x,0)),iy=Math.max(0,Math.min(v.bottom,b.bottom,innerHeight)-Math.max(v.y,b.y,0));return {src:new URL(e.currentSrc||e.src,location.href).pathname,complete:e.complete,natural:[e.naturalWidth,e.naturalHeight],box:b,intersection:[ix,iy],display:css.display,visibility:css.visibility,opacity:css.opacity,loading:e.loading,decoding:e.decoding};
 })};
 });
}
const loaded=(r,i)=>{const a=r.images[i];return !!(a&&a.complete&&a.natural[0]>0&&a.natural[1]>0&&a.box.w>0&&a.box.h>0&&a.intersection[0]>20&&a.intersection[1]>20&&a.display!=='none'&&a.visibility==='visible'&&Number(a.opacity)>0.9)};

async function reportDotFailure(g,index,record){
 const diagnostics=await g.locator('.pagination-dot').nth(index).evaluate(d=>{
  // Read only matching CSSOM selectors and size/paint declarations, never dump
  // an entire stylesheet or any content, URL, identity or fixture session.
  const allowed=/^(?:width|height|min-width|min-height|max-width|max-height|flex(?:-basis|-shrink|-grow)?|padding(?:-top|-right|-bottom|-left)?|margin(?:-top|-right|-bottom|-left)?|border(?:-width|-top-width|-right-width|-bottom-width|-left-width|-radius)?|box-sizing|display|position|align-self|align-items|justify-content|gap|row-gap|column-gap|transform|line-height|background(?:-color)?|box-shadow|opacity|appearance|-webkit-appearance)$/;
  const matches=(el,s)=>{try{return el.matches(s);}catch{return false}};
  const results=[];let order=0,blockedSheets=0;
  function walk(rules,conditions=[]){for(const rule of rules){
   if(rule.selectorText&&rule.style){
    order++;const targets=['dot','parent'].filter(k=>matches(k==='dot'?d:d.parentElement,rule.selectorText));
    if(!targets.length)continue;
    const selector=rule.selectorText;if(selector.length>800||/(?:https?:|token|auth|password)/i.test(selector))continue;
    const declarations={};for(let k=0;k<rule.style.length;k++){const property=rule.style[k];if(!allowed.test(property))continue;const value=rule.style.getPropertyValue(property);if(value.length>160||/url\(|https?:|token|auth|password/i.test(value))continue;declarations[property]={value,important:rule.style.getPropertyPriority(property)==='important'};}
    if(Object.keys(declarations).length)results.push({order,selector,targets,conditions,declarations});
   }else if(rule.cssRules){
    let active=true,label='group';const cond=rule.conditionText;
    if(cond&&rule.constructor.name==='CSSMediaRule'){active=matchMedia(cond).matches;label=cond;}
    else if(cond&&rule.constructor.name==='CSSSupportsRule'){try{active=CSS.supports(cond);}catch{active=false;}label=cond;}
    if(active)walk(rule.cssRules,[...conditions,label]);
   }
  }}
  for(const sheet of document.styleSheets){try{walk(sheet.cssRules);}catch{blockedSheets++;}}
  return {matchingRules:results.slice(-35),matchedTotal:results.length,blockedSheets};
 });
 console.log('HARK_DOC_DOT_GEOMETRY '+JSON.stringify({stage,dotIndex:index,record,diagnostics}));
}
async function observeVisible(g,i,positive){
 // Poll natural dimensions without changing lazy-loading strategy or invoking decode before observed.
 const end=Date.now()+(positive?6000:2500);let s=await snap(g);while(!loaded(s,i)&&Date.now()<end){await new Promise(r=>setTimeout(r,120));s=await snap(g);}
 const ready=loaded(s,i);
 if(positive)assert(ready,'candidate current slide not naturally rendered: '+JSON.stringify(s));
 if(ready){
  const result=await images(g).nth(i).evaluate(async el=>{try{await el.decode();return true}catch{return false}});
  if(positive)assert(result,'candidate visible image decode failed');s.decoded=result;
 }else{s.decoded=false;}
 return s;
}
async function swipe(page,g,engine,direction){
 const v=g.locator(SCROLLER);const b=await v.boundingBox();assert(b&&b.width>40&&b.height>40);
 const low=Math.max(4,b.y+4),high=Math.min(page.viewportSize().height-4,b.y+b.height-4);assert(high-low>20,'visible swipe aperture');const y=(low+high)/2,min=Math.max(4,b.x+20),max=Math.min(page.viewportSize().width-4,b.x+b.width-20);assert(max-min>40);
 const s=direction>0?max:min,e=direction>0?min:max;
 if(engine==='chromium'){const c=await page.context().newCDPSession(page);try{await c.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:s,y}]});for(let i=1;i<=12;i++){await c.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:s+(e-s)*i/12,y}]});await page.waitForTimeout(18)}await c.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});}finally{await c.detach()}}
 else throw Error('CDP touch only on Chromium');
 await page.waitForTimeout(650);
 return 'trusted-CDP-touch';
}

async function painted(g,i,p,shot){
 // Compare untouched screenshot to decoded source at several corresponding interior pixels.
 const img=images(g).nth(i);
 return img.evaluate(async (el,str)=>{
  if(!el.complete||!el.naturalWidth||!el.naturalHeight)return {samples:0,median:null,p90:null,match:false};
  const box=el.getBoundingClientRect(),cs=getComputedStyle(el),sc=el.closest('.img-scroll,[aria-label="img-scroll"]').getBoundingClientRect();
  const left=box.left+parseFloat(cs.borderLeftWidth)+parseFloat(cs.paddingLeft),top=box.top+parseFloat(cs.borderTopWidth)+parseFloat(cs.paddingTop);
  const width=box.width-parseFloat(cs.borderLeftWidth)-parseFloat(cs.borderRightWidth)-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight),height=box.height-parseFloat(cs.borderTopWidth)-parseFloat(cs.borderBottomWidth)-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom);
  if(width<=0||height<=0||cs.objectFit!=='fill'&&cs.objectFit!=='contain')return {samples:0,median:null,p90:null,match:false};
  const source=document.createElement('canvas');source.width=Math.max(1,Math.round(width));source.height=Math.max(1,Math.round(height));const a=source.getContext('2d');a.drawImage(el,0,0,source.width,source.height);
  const snap=new Image();snap.src='data:image/png;base64,'+str;await snap.decode();const screen=document.createElement('canvas');screen.width=snap.width;screen.height=snap.height;const b=screen.getContext('2d');b.drawImage(snap,0,0);
  const sample=[];for(let iy=1;iy<9;iy++)for(let ix=1;ix<9;ix++){const x=Math.floor(left+width*ix/9),y=Math.floor(top+height*iy/9);if(x<0||y<0||x>=innerWidth||y>=innerHeight||x<sc.left+2||x>=sc.right-2||y<sc.top+2||y>=sc.bottom-2)continue;const hit=document.elementFromPoint(x,y);if(hit!==el)continue;const u=Math.min(source.width-1,Math.max(0,Math.round(x-left))),v=Math.min(source.height-1,Math.max(0,Math.round(y-top)));const ap=a.getImageData(u,v,1,1).data,bp=b.getImageData(x,y,1,1).data;sample.push(Math.max(...[0,1,2].map(i=>Math.abs(ap[i]-bp[i]))));}
  sample.sort((a,b)=>a-b);const n=sample.length,median=n?sample[Math.floor(n*.5)]:null,p90=n?sample[Math.min(n-1,Math.floor(n*.9))]:null;
  return {samples:n,median,p90,match:n>=8&&median<=16&&p90<=64};
 },shot.toString('base64'));
}
async function reveal(g){let ancestors=await g.evaluate(el=>{const a=[];for(let p=el.parentElement;p;p=p.parentElement)if(p.tagName==='DETAILS'&&!p.open)a.push(1);return a.length});if(ancestors){const summaries=g.locator('xpath=ancestor::details[not(@open)]/summary');while(await summaries.count())await summaries.last().tap();}return ancestors;}
async function nativeScrollTo(page,g,i){
 // Explicit diagnostic only: inspect exact image by standard browser scrolling primitive;
 // not a touch gesture, never claim this for positive dot/touch proof.
 const d=await g.locator(SCROLLER).evaluate((el,i)=>{
  const image=el.querySelectorAll('img')[i];if(!image)return {performed:false};
  const b=el.getBoundingClientRect(),a=image.getBoundingClientRect();if(!a.width||!b.width)return {performed:false};
  const padding=parseFloat(getComputedStyle(el).paddingLeft)||0;
  const left=Math.max(0,Math.min(el.scrollWidth-el.clientWidth,a.left-b.left-el.clientLeft+el.scrollLeft-padding));
  el.scrollTo({left,behavior:'auto'});return {performed:true,left,method:'native-scrollTo-diagnostic'};
 },i);await page.waitForTimeout(350);return d;
}
async function userGesture(page,g,engine,positive,dots){
 if(engine==='chromium')return swipe(page,g,engine,1);
 // Mobile WebKit has no Playwright mouse.wheel. Positive uses a real touch tap
 // on the application's own dot button; resulting horizontal scroll is verified.
 const dot=dots>=2?g.locator('.pagination-dot').nth(1):null;
 if(dot){const b=await dot.boundingBox();if(b&&b.width>2&&b.height>2){
  if(positive){await dot.tap();await page.waitForTimeout(550);return 'trusted-mobile-dot-tap-native-scroll';}
  try{await dot.tap({timeout:2500});await page.waitForTimeout(550);return 'trusted-mobile-dot-tap-native-scroll';}catch{}
 }}
 if(positive)assert.fail('candidate second dot unavailable for mobile WebKit');
 const result=await nativeScrollTo(page,g,1);return result.performed?'native-scrollTo-diagnostic':'not-performed';
}
async function capture(browser,base,engine,w,h,theme,side,delay,record){
 let ctx,p,errs;stage={engine,w,h,theme,side,delay,phase:'login'};const assetReceipt=[],responseReceipt=[];
 try{
 [ctx,p,errs]=await open(browser,base,{viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:true,hasTouch:true,colorScheme:theme,fixtureInitialTheme:theme,fixtureDocBody:fixture.body,fixtureAssetDelay:delay,assetReceipt,onResponse:r=>{const u=new URL(r.url());if(u.pathname.startsWith('/theme/metron/img/tutorial/'))responseReceipt.push({path:u.pathname,status:r.status()})}},true);
 mark('route');await waitClean(p);await p.goto(base+'/#/docs/71003',{waitUntil:'domcontentloaded'});await p.locator('.doc-body.legacy-knowledge-base').waitFor({state:'visible'});await p.waitForFunction(()=>document.querySelectorAll('.doc-body .special-img-scroll').length===7);
 await waitClean(p);
 assert.equal(await p.locator(selector).count(),7);
 mark('initial-cascade');const initial=[];for(const c of cases){const g=p.locator(selector).nth(c.target);const r=await snap(g);assert.deepEqual(r.images.map(x=>x.src),c.paths);initial.push({id:c.id,...r});}
 const positive=side==='after',runs=[];
 const ordinary=await p.locator('#fixture-ordinary-image').evaluate(e=>({loading:e.loading,decoding:e.decoding}));assert.deepEqual(ordinary,{loading:'lazy',decoding:'async'});
 if(positive){for(const group of initial){if(group.detailsOpen.some(x=>!x)||group.gallery.y>h+201)assert(group.images.every(x=>x.loading==='lazy'),'hidden/far carousel image was promoted');}}
 for(const phase of ['cold','warm-decoded-revisit']){
  mark('cycle',{cycle:phase});const cycle=[];
  for(const c of cases){
   mark('group-entry',{group:c.id,index:-1});const g=p.locator(selector).nth(c.target);const detailsOpened=await reveal(g);await g.scrollIntoViewIfNeeded();await waitClean(p);
   const dots=await g.locator('.pagination-dot').count(),v=g.locator(SCROLLER);assert.equal(await v.count(),1);if(positive)assert.equal(dots,c.paths.length,'one dot per image');
   const states=[];
   // Start a real gesture from first slide (no style/programmatic assignment of scrollLeft).
   mark('reset-first');let m=await snap(g);if(m.scrollLeft>2){if(positive)await g.locator('.pagination-dot').first().tap();else {const firstDot=dots?await g.locator('.pagination-dot').first().boundingBox():null;if(firstDot&&firstDot.width>2&&firstDot.height>2)await g.locator('.pagination-dot').first().tap({timeout:3000}).catch(()=>nativeScrollTo(p,g,0));else await nativeScrollTo(p,g,0);}await p.waitForTimeout(500);}
   mark('first-image-natural');let a=await snap(g);const beforeGesture=await observeVisible(g,0,positive);
   mark('user-gesture');let method='not-performed';if(a.viewport.h>40&&a.viewport.w>40&&a.scrollWidth>a.clientWidth+5){method=await userGesture(p,g,engine,positive,dots);}
   let afterGesture=await snap(g);if(positive)assert(afterGesture.scrollLeft>a.scrollLeft+5,'gesture must move current carousel');
   for(let i=0;i<c.paths.length;i++){
    mark('slide-navigation',{index:i});const beforeSlide=await snap(g);
    const dotBox=dots?await g.locator('.pagination-dot').nth(i).boundingBox():null;if(positive||(dotBox&&dotBox.width>2&&dotBox.height>2)){if(positive)await g.locator('.pagination-dot').nth(i).tap();else await g.locator('.pagination-dot').nth(i).tap({timeout:3000}).catch(()=>nativeScrollTo(p,g,i));if(positive){await p.waitForFunction(({sel,group,i})=>{const el=document.querySelectorAll(sel)[group];return [...el.querySelectorAll('.pagination-dot')].findIndex(d=>d.classList.contains('active'))===i},{sel:selector,group:c.target,i},{timeout:4500});}await p.waitForTimeout(500);}
    else if(i!==0||beforeSlide.scrollLeft>2)await nativeScrollTo(p,g,i);
    await g.scrollIntoViewIfNeeded();await p.waitForTimeout(180);
    mark('slide-natural-decode');const s=await observeVisible(g,i,positive);
    mark('slide-dot-geometry');if(positive){assert.deepEqual(s.active,[i]);assert.equal(s.dotStyles.filter(d=>d.aria==='true').length,1);assert.equal(s.dotStyles[i].aria,'true');for(const [j,d] of s.dotStyles.entries()){assert.equal(d.tag,'BUTTON');assert.equal(d.localClass,true);assert.equal(d.label,String(j+1));if(!(Math.abs(d.w-44)<=1&&Math.abs(d.h-44)<=1)){await reportDotFailure(g,j,d);assert.fail('44px dot hit target');}if(!(['rgba(0, 0, 0, 0)','transparent'].includes(d.background)&&d.markerW==='8px'&&d.markerH==='8px'&&d.radius==='50%')){await reportDotFailure(g,j,d);assert.fail('transparent 8px dot paint');}}const image=s.images[i],want=fixture.assets.find(x=>x.path===image.src);assert.deepEqual(image.natural,want.dims);assert(s.decoded);}
    mark('slide-pixel-capture');const shot=await p.screenshot({animations:'disabled',caret:'hide',scale:'css'});const paint=await painted(g,i,p,shot);if(positive)assert(paint.match,'visible decoded image pixels not proved: '+JSON.stringify(paint));
    if(record&&phase==='cold'&&c.kind==='aria-only'&&(i===0||i===c.paths.length-1)){
      save([engine,w+'x'+h,theme,c.id,side,'slide'+i].join('-'),shot,w,h);
    }
    states.push({index:i,...s,paint});
   }
   cycle.push({id:c.id,dots,detailsOpened,gesture:{method,before:a.scrollLeft,after:afterGesture.scrollLeft},beforeGesture,states});
  }
  runs.push({phase,groups:cycle});
 }
 mark('asset-receipt');assert.deepEqual(errs,[]);assert(assetReceipt.every(p=>fixture.assets.some(x=>x.path===p)));assert(responseReceipt.every(q=>fixture.assets.some(x=>x.path===q.path)&&q.status===200));if(positive)assert(fixture.assets.every(x=>responseReceipt.some(y=>y.path===x.path&&y.status===200)),'missing actual asset 200 receipt');
 // Real client-side navigation away and back, not a full-page reload.
 mark('route-revisit');await p.evaluate(()=>{location.hash='#/dashboard'});await p.locator('.doc-body').waitFor({state:'detached'});
 await p.evaluate(()=>{location.hash='#/docs/71003'});await p.locator('.doc-body.legacy-knowledge-base').waitFor({state:'visible'});await p.waitForFunction(()=>document.querySelectorAll('.doc-body .special-img-scroll').length===7);
 const revisit=[];if(positive){await p.waitForFunction(()=>document.querySelectorAll('.doc-body .special-img-scroll .img-scroll-pagination[data-ez-generated-pagination]').length===7);}
 for(const c of cases){const g=p.locator(selector).nth(c.target);const s=await snap(g);if(positive){assert.equal(s.dotCount,c.paths.length);assert.deepEqual(s.active,[0]);}revisit.push({id:c.id,dots:s.dotCount,active:s.active});}
 // Browser-routed assets disable HTTP cache: warm here is already-decoded same-page image revisit.
 return {initial,runs,ordinary,revisit,assetReceipt,responseReceipt,warmMode:'same-document-decoded-revisit-not-http-cache'};
 }finally{if(ctx)await ctx.close()}
}

async function desktop(browser,base,engine,side){
 let ctx,p,errs;stage={engine,side,phase:'desktop'};
 try{[ctx,p,errs]=await open(browser,base,{viewport:{width:1440,height:900},deviceScaleFactor:1,colorScheme:'light',fixtureInitialTheme:'light',fixtureDocBody:fixture.body},true);
 await waitClean(p);await p.goto(base+'/#/docs/71003',{waitUntil:'domcontentloaded'});await p.locator('.doc-body.legacy-knowledge-base').waitFor({state:'visible'});await p.waitForFunction(()=>document.querySelectorAll('.doc-body .special-img-scroll').length===7);
 const result=await p.locator(selector).evaluateAll(es=>es.map(e=>{const imgs=[...e.querySelectorAll('img')];return {hidden:getComputedStyle(e).display==='none',imgRects:imgs.map(i=>[i.getBoundingClientRect().width,i.getBoundingClientRect().height]),loading:imgs.map(i=>i.loading)}}));
 assert(result.every(g=>g.hidden&&g.imgRects.every(b=>b[0]===0&&b[1]===0)&&g.loading.every(x=>x==='lazy')),'desktop hidden carousel must stay hidden/lazy');
 const img=p.locator('.ez-tut-img-col img').first();await img.scrollIntoViewIfNeeded();await p.waitForFunction(()=>{const e=document.querySelector('.ez-tut-img-col img');return e&&e.complete&&e.naturalWidth>0&&e.getBoundingClientRect().width>0});
 const ordinary=await p.locator('#fixture-ordinary-image').evaluate(e=>({loading:e.loading,decoding:e.decoding}));assert.deepEqual(ordinary,{loading:'lazy',decoding:'async'});
 assert.deepEqual(errs,[]);return {engine,side,hiddenGroups:result.length,desktopImageVisible:1,ordinary};
 }finally{if(ctx)await ctx.close()}
}
async function wheelCalibration(browser,base,side){
 let ctx,p,errs;stage={engine:'webkit',side,phase:'desktop-mode-390px-wheeling-calibration'};
 try{[ctx,p,errs]=await open(browser,base,{viewport:{width:390,height:1000},deviceScaleFactor:1,isMobile:false,hasTouch:false,colorScheme:'light',fixtureInitialTheme:'light',fixtureDocBody:fixture.body},true);
 await waitClean(p);await p.goto(base+'/#/docs/71003',{waitUntil:'domcontentloaded'});await p.locator('.doc-body.legacy-knowledge-base').waitFor({state:'visible'});await p.waitForFunction(()=>document.querySelectorAll('.doc-body .special-img-scroll').length===7);
 const g=p.locator(selector).first();await g.scrollIntoViewIfNeeded();await waitClean(p);const s=await snap(g),v=await g.locator(SCROLLER).boundingBox();let performed=false;
 if(v&&v.height>40&&v.width>40&&s.scrollWidth>s.clientWidth+5){const low=Math.max(4,v.y+4),high=Math.min(996,v.y+v.height-4);assert(high-low>20);await p.mouse.move(v.x+v.width/2,(low+high)/2);await p.mouse.wheel(240,0);await p.waitForTimeout(500);performed=true;}
 const after=await snap(g);if(side==='after')assert(performed&&after.scrollLeft>s.scrollLeft+5,'desktop-mode wheel must move mobile-width carousel');
 return {side,mode:'webkit-desktop-mode-390px-trusted-wheel-not-mobile-touch',performed,before:s.scrollLeft,after:after.scrollLeft};
 }finally{if(ctx)await ctx.close()}
}
async function pair(browser,n,w,h,a,b){
 const c=await browser.newContext({viewport:{width:2*w+24,height:h+80},deviceScaleFactor:1,serviceWorkers:'block'});
 try{await c.route('**/*',r=>r.abort());const p=await c.newPage(),u=x=>'data:image/png;base64,'+fs.readFileSync(path.join(OUT,x+'.png')).toString('base64');
 await p.setContent('<meta charset=utf-8><style>body{margin:0;background:#eef2f7;color:#102742;font:16px sans-serif}.title,.label{height:40px;line-height:40px;padding-left:10px}.row{display:flex;gap:24px}img{display:block;width:'+w+'px;height:'+h+'px}</style><div class=title>Doc #44 carousel | synthetic account, genuine public WebP</div><div class=row><section><div class=label>BEFORE: production source</div><img src="'+u(a)+'"></section><section><div class=label>AFTER: candidate</div><img src="'+u(b)+'"></section></div>',{waitUntil:'load'});
 await p.evaluate(()=>Promise.all([...document.images].map(x=>x.decode())));save(n,await p.screenshot({scale:'css'}),2*w+24,h+80);
 }finally{await c.close()}
}
(async()=>{
 assert(!fs.existsSync(OUT));fs.mkdirSync(OUT,{mode:0o700});
 const before=await serve(path.join(runner,'shop-period-before')),after=await serve(path.join(runner,'shop-period-after')),rows=[],desktopRows=[],wheelRows=[];
 try{for(const engine of [selectedEngine]){
  const browser=await ({chromium,webkit}[engine]).launch();
  try{desktopRows.push(await desktop(browser,before.base,engine,'before'));desktopRows.push(await desktop(browser,after.base,engine,'after'));if(engine==='webkit'){wheelRows.push(await wheelCalibration(browser,before.base,'before'));wheelRows.push(await wheelCalibration(browser,after.base,'after'));}for(const theme of ['light','dark'])for(const delay of [0,350]){
   const [w,h]=[390,1000],where={engine,w,h,theme,delay};
   const a=await capture(browser,before.base,engine,w,h,theme,'before',delay,delay===0),b=await capture(browser,after.base,engine,w,h,theme,'after',delay,delay===0);
   if(delay===0){for(const c of cases.filter(x=>x.kind==='aria-only'))for(const i of [0,c.paths.length-1]){const n=[engine,w+'x'+h,theme,c.id].join('-');await pair(browser,n+'-comparison-slide'+i,w,h,n+'-before-slide'+i,n+'-after-slide'+i);}}
   rows.push({...where,before:a,after:b});const tally=q=>q.runs.map(z=>({phase:z.phase,groups:z.groups.length,images:z.groups.reduce((n,g)=>n+g.states.length,0),paint:z.groups.reduce((n,g)=>n+g.states.filter(s=>s.paint.match).length,0)}));
   console.log('HARK_DOC_CASE '+JSON.stringify({...where,before:tally(a),after:tally(b)}));
  }}finally{await browser.close()}
 }}finally{await before.close();await after.close()}
 assert.equal(rows.length,4);assert.equal(desktopRows.length,2);const names=[];for(const e of [selectedEngine])for(const t of ['light','dark'])for(const c of cases.filter(x=>x.kind==='aria-only'))for(const i of [0,c.paths.length-1])for(const side of ['before','after','comparison'])names.push([e,'390x1000',t,c.id,side,'slide'+i].join('-')+'.png');
 assert.deepEqual(fs.readdirSync(OUT).sort(),names.sort());
 fs.writeFileSync(path.join(OUT,'receipt.json'),JSON.stringify({source:'2afa1e2e92ea78de552cabcb848e5b036c9f4680',candidate:'39743d7a6f68c3541c91239691e6037299939535',rows,desktopRows,wheelRows,screenshots:names.length,syntheticAccount:true,actualWebP:18,deployed:false,production:false},null,2)+'\n',{mode:0o600});console.log('HARK_DOC_PREVIEW rows=4 png='+names.length+' actualWebP=18 production=0');
})().catch(e=>{console.error('HARK_DOC_BLOCKED '+JSON.stringify(stage)+' '+(e?.name||'error')+' '+String(e?.message||'').slice(0,1800));process.exitCode=1});
