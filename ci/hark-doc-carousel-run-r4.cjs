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


async function stableImage(g,i,p){
 const before=await snap(g),b=before.images[i];
 await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
 const after=await snap(g),a=after.images[i];
 return {stable:Math.abs(before.scrollLeft-after.scrollLeft)<=.1&&['x','y','w','h'].every(k=>Math.abs(a.box[k]-b.box[k])<=.1),before:before.scrollLeft,after:after.scrollLeft,box:a.box};
}
async function centerVisibleImage(g,i,p){
 // Use normal vertical scroll only to bring the already-selected image into
 // the viewable screen, never change carousel scrollLeft or author styles.
 const a=await snap(g),rect=a.images[i]?.box,view=p.viewportSize();
 if(!rect||rect.h<=0||rect.h>view.height-180)return {performed:false,before:a.scrollLeft,after:a.scrollLeft};
 const dy=rect.y+rect.h/2-view.height/2;
 if(Math.abs(dy)<4)return {performed:false,before:a.scrollLeft,after:a.scrollLeft};
 const y=await p.evaluate(dy=>{
  const before=Math.max(window.scrollY,document.documentElement.scrollTop,document.body.scrollTop);
  window.scrollTo({top:before+dy,behavior:'auto'});
  if(Math.abs(Math.max(window.scrollY,document.documentElement.scrollTop,document.body.scrollTop)-before)<1&&document.body.scrollHeight>document.body.clientHeight)document.body.scrollTop+=dy;
  return {before,after:Math.max(window.scrollY,document.documentElement.scrollTop,document.body.scrollTop)};
 },dy);
 await p.waitForTimeout(450);const after=await snap(g);assert(Math.abs(after.scrollLeft-a.scrollLeft)<=.1,'vertical centering changed horizontal position');assert.deepEqual(after.active,a.active,'vertical centering changed active selection');
 return {performed:true,before:a.scrollLeft,after:after.scrollLeft,vertical:y};
}
async function painted(g,i,p,shot,reference,side,preCapture){
 const img=images(g).nth(i);
 const spec=await img.evaluate(el=>{
  if(!el.complete||!el.naturalWidth||!el.naturalHeight)return null;
  const box=el.getBoundingClientRect(),cs=getComputedStyle(el),sc=el.closest('.img-scroll,[aria-label="img-scroll"]').getBoundingClientRect();
  const left=box.left+parseFloat(cs.borderLeftWidth)+parseFloat(cs.paddingLeft),top=box.top+parseFloat(cs.borderTopWidth)+parseFloat(cs.paddingTop);
  const width=box.width-parseFloat(cs.borderLeftWidth)-parseFloat(cs.borderRightWidth)-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight),height=box.height-parseFloat(cs.borderTopWidth)-parseFloat(cs.borderBottomWidth)-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom);
  if(width<=0||height<=0||!['fill','contain'].includes(cs.objectFit))return null;
  const board=el.closest('.main-board'),fadeTop=board?.querySelector('.hark-ios-fade-top'),fadeBottom=board?.querySelector('.hark-ios-fade-bottom');const bounds=e=>{const r=e?.getBoundingClientRect();if(!r)return null;const st=getComputedStyle(e),ink=e.querySelector('b'),paint=ink&&getComputedStyle(ink);return {y:r.y,h:r.height,display:st.display,opacity:Number(st.opacity)*Number(paint?.opacity??0),gradient:paint?.backgroundImage||'none'};};
  const pseudo=n=>{const c=getComputedStyle(board,n);return {display:c.display,height:c.height,top:c.top,bottom:c.bottom,opacity:c.opacity,gradient:c.backgroundImage}};
  const points=[];for(let iy=1;iy<9;iy++)for(let ix=1;ix<9;ix++){const x=Math.floor(left+width*ix/9),y=Math.floor(top+height*iy/9);if(x<0||y<0||x>=innerWidth||y>=innerHeight||x<sc.left+2||x>=sc.right-2||y<sc.top+2||y>=sc.bottom-2)continue;if(document.elementFromPoint(x,y)!==el)continue;points.push([x,y]);}
  const scroll=el.closest('.img-scroll,[aria-label="img-scroll"]').scrollLeft;
  return {viewportHeight:innerHeight,src:new URL(el.currentSrc||el.src,location.href).pathname,dims:[el.naturalWidth,el.naturalHeight],box:{x:box.x,y:box.y,w:box.width,h:box.height},scroll,left,top,width,height,fit:cs.objectFit,position:cs.objectPosition,rendering:cs.imageRendering,transform:cs.transform,points,overlay:{fadeTop:bounds(fadeTop),fadeBottom:bounds(fadeBottom),before:pseudo('::before'),after:pseudo('::after')}};
 });
 if(!spec)return {samples:0,median:null,p90:null,match:false,legacy:{samples:0,median:null,p90:null,match:false}};
 assert(spec.transform==='none','unexpected actual image transform; cannot claim exact raster reference');assert(Math.abs(preCapture.scrollLeft-spec.scroll)<=.1&&['x','y','w','h'].every(k=>Math.abs(preCapture.images[i].box[k]-spec.box[k])<=.1),'screenshot geometry changed after capture');
 const asset=fixture.assets.find(x=>x.path===spec.src);assert(asset&&asset.dims[0]===spec.dims[0]&&asset.dims[1]===spec.dims[1],'reference source identity');
 const root=path.join(runner,side==='before'?'shop-period-before':'shop-period-after');
 const raw=fs.readFileSync(path.join(root,spec.src.replace(/^\//,'')));assert.equal(raw.length,asset.size);assert.equal(crypto.createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex'),asset.git);
 await reference.setContent('<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><style>html,body{margin:0;overflow:hidden;background:#fff}</style><img id="source">');
 const refRect=await reference.locator('#source').evaluate(async(el,d)=>{
  Object.assign(el.style,{position:'fixed',left:d.left+'px',top:d.top+'px',width:d.width+'px',height:d.height+'px',boxSizing:'content-box',objectFit:d.fit,objectPosition:d.position,imageRendering:d.rendering,margin:'0',border:'none',padding:'0'});
  el.src=d.url;await el.decode();const r=el.getBoundingClientRect();return {left:r.left,top:r.top,width:r.width,height:r.height,dims:[el.naturalWidth,el.naturalHeight]};
 },{...spec,url:'data:image/webp;base64,'+raw.toString('base64')});
 for(const k of ['left','top','width','height'])assert(Math.abs(refRect[k]-spec[k])<=.1,'native CSS reference geometry '+k);assert.deepEqual(refRect.dims,spec.dims);
 const refShot=await reference.screenshot({animations:'disabled',caret:'hide',scale:'css'});
 const out=await img.evaluate(async(el,{actual,ref,spec})=>{
  const read=async str=>{const im=new Image();im.src='data:image/png;base64,'+str;await im.decode();const cn=document.createElement('canvas');cn.width=im.width;cn.height=im.height;const g=cn.getContext('2d');g.drawImage(im,0,0);return g;};
  const a=await read(actual),b=await read(ref),legacy=document.createElement('canvas');legacy.width=Math.max(1,Math.round(spec.width));legacy.height=Math.max(1,Math.round(spec.height));const l=legacy.getContext('2d');l.drawImage(el,0,0,legacy.width,legacy.height);
  const rgb=(ctx,x,y)=>Array.from(ctx.getImageData(x,y,1,1).data.slice(0,3));
  const diff=(a,b)=>Math.max(...a.map((n,i)=>Math.abs(n-b[i])));
  const points=spec.points.map(([x,y])=>{const c=rgb(a,x,y),n=rgb(b,x,y),u=Math.min(legacy.width-1,Math.max(0,Math.round(x-spec.left))),v=Math.min(legacy.height-1,Math.max(0,Math.round(y-spec.top))),old=rgb(l,u,v);return {x,y,actual:c,native:n,legacy:old,nativeDelta:diff(c,n),legacyDelta:diff(c,old)}});
  const metrics=key=>{const s=points.map(x=>x[key]).sort((a,b)=>a-b),n=s.length,median=n?s[Math.floor(n*.5)]:null,p90=n?s[Math.min(n-1,Math.floor(n*.9))]:null;return {samples:n,median,p90,match:n>=8&&median<=16&&p90<=64};};
  return {native:metrics('nativeDelta'),legacy:metrics('legacyDelta'),points};
 },{actual:shot.toString('base64'),ref:refShot.toString('base64'),spec});
 

 const activeBands=[];const o=spec.overlay;
 const addBand=(paint,start,end)=>{
   if(paint.display==='none'||!(paint.opacity>0)||!Number.isFinite(start)||!Number.isFinite(end)||end<=start)return;
   const grad=paint.gradient||'';
   if(!grad.startsWith('linear-gradient(')||grad.includes('calc('))return;
   const colorRe=/rgba?\(([^)]+)\)\s+([+-]?\d+(?:\.\d+)?)%/g;
   const stops=[];
   for(const m of grad.matchAll(colorRe)){
    let alpha=1;const val=m[1];
    if(val.includes('/')){const a=val.split('/').at(-1).trim();alpha=a.endsWith('%')?parseFloat(a)/100:Number(a);}
    else {const pieces=val.split(',').map(x=>x.trim());if(pieces.length===4)alpha=pieces[3].endsWith('%')?parseFloat(pieces[3])/100:Number(pieces[3]);}
    stops.push([Number(m[2]),alpha]);
   }
   // Conservative: an unknown/computed non-percent gradient, multiple gradients,
   // or missing positions is never evidence for exempting a sample.
   if(stops.length<2||stops[0][0]!==0||stops.at(-1)[0]!==100||!stops.every((v,i)=>Number.isFinite(v[1])&&v[1]>=0&&v[1]<=1&&(i===0||v[0]>stops[i-1][0])))return;
   if((grad.match(/linear-gradient\(/g)||[]).length!==1)return;
   const direction=/to top|\b0deg\b/.test(grad)?'up':(/to bottom|\b180deg\b/.test(grad)?'down':null);if(!direction)return;
   activeBands.push({start,end,opacity:Number(paint.opacity),direction,stops,gradient:grad});
 };
 if(o.fadeTop)addBand(o.fadeTop,o.fadeTop.y,o.fadeTop.y+o.fadeTop.h);
 if(o.fadeBottom)addBand(o.fadeBottom,o.fadeBottom.y,o.fadeBottom.y+o.fadeBottom.h);
 if(Number.isFinite(parseFloat(o.before.top)))addBand(o.before,parseFloat(o.before.top),parseFloat(o.before.top)+parseFloat(o.before.height));
 if(Number.isFinite(parseFloat(o.after.bottom))){const end=spec.viewportHeight-parseFloat(o.after.bottom);addBand(o.after,end-parseFloat(o.after.height),end);}
 const alphaAt=(band,y)=>{
  if(y+.5<band.start||y+.5>band.end)return 0;
  let pct=100*(y+.5-band.start)/(band.end-band.start);if(band.direction==='up')pct=100-pct;
  for(let j=1;j<band.stops.length;j++){const [a,aa]=band.stops[j-1],[b,bb]=band.stops[j];if(pct>=a&&pct<=b)return band.opacity*(aa+(bb-aa)*(pct-a)/(b-a));}
  return 0;
 };
 for(const q of out.points)q.overlayAlpha=activeBands.map(b=>alphaAt(b,q.y)).filter(a=>a>.005&&a<1);
 const bad=out.points.filter(q=>q.nativeDelta>64);
 const overlayConflict=bad.length>0&&bad.every(q=>q.overlayAlpha.length>0);
 const diag={stage,side,spec,reference:refRect,metrics:{native:out.native,legacy:out.legacy},overlayConflict,activeBands,points:out.points};
 if(!out.native.match)console.log('HARK_DOC_PIXEL_DIAG '+JSON.stringify(diag));
 else if(!out.legacy.match)console.log('HARK_DOC_LEGACY_DIFF '+JSON.stringify({stage,side,native:out.native,legacy:out.legacy}));
 return {...out.native,legacy:out.legacy,reference:'native-css-raster-exact-fractional-box',geometry:{...spec,points:undefined,refRect},overlayConflict,activeBands,diagnosticPoints:(!out.native.match||!out.legacy.match)?out.points:[]};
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
 let ctx,p,errs,reference;stage={engine,w,h,theme,side,delay,phase:'login'};const assetReceipt=[],responseReceipt=[];
 try{
 [ctx,p,errs]=await open(browser,base,{viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:true,hasTouch:true,colorScheme:theme,fixtureInitialTheme:theme,fixtureDocBody:fixture.body,fixtureAssetDelay:delay,assetReceipt,onResponse:r=>{const u=new URL(r.url());if(u.pathname.startsWith('/theme/metron/img/tutorial/'))responseReceipt.push({path:u.pathname,status:r.status()})}},true);
 mark('route');await waitClean(p);await p.goto(base+'/#/docs/71003',{waitUntil:'domcontentloaded'});await p.locator('.doc-body.legacy-knowledge-base').waitFor({state:'visible'});await p.waitForFunction(()=>document.querySelectorAll('.doc-body .special-img-scroll').length===7);
 await waitClean(p);
 assert.equal(await p.locator(selector).count(),7);
 mark('initial-cascade');const initial=[];for(const c of cases){const g=p.locator(selector).nth(c.target);const r=await snap(g);assert.deepEqual(r.images.map(x=>x.src),c.paths);initial.push({id:c.id,...r});}
 const positive=side==='after',runs=[];reference=await ctx.newPage();await p.bringToFront();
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
    
    mark('slide-pixel-capture');await p.bringToFront();
    const stability=await stableImage(g,i,p);if(positive)assert(stability.stable,'actual native scroll not settled before screenshot');
    const pre=await snap(g);let shot=await p.screenshot({animations:'disabled',caret:'hide',scale:'css'}),paint=await painted(g,i,p,shot,reference,side,pre),original=null,rawFile=null;
    if(positive&&!paint.match&&paint.overlayConflict){
      // Retain exact original state, no omitted bad points. Natural vertical
      // scroll is the only intervention; horizontal position and active dot stay fixed.
      original={paint,scrollLeft:pre.scrollLeft,active:pre.active,box:pre.images[i].box};
      rawFile=[engine,w+'x'+h,theme,'delay'+delay,phase,c.id,'original-overlay-slide'+i].join('-');
      save(rawFile,shot,w,h);mark('native-vertical-center');
      await p.bringToFront();const center=await centerVisibleImage(g,i,p);assert(center.performed,'overlay diagnosis requires real vertical scroll');original.center=center;
      const centered=await stableImage(g,i,p);assert(centered.stable,'centered state not settled');const centeredPre=await snap(g);
      assert.deepEqual(centeredPre.active,pre.active);assert(Math.abs(centeredPre.scrollLeft-pre.scrollLeft)<=.1);
      shot=await p.screenshot({animations:'disabled',caret:'hide',scale:'css'});
      paint=await painted(g,i,p,shot,reference,side,centeredPre);assert.equal(paint.samples,64,'all 64 centered samples required');
    }
    if(positive)assert(paint.match,'visible decoded image pixels not proved: '+JSON.stringify({samples:paint.samples,median:paint.median,p90:paint.p90,legacy:paint.legacy,original:!!original}));
    if(record&&phase==='cold'&&c.kind==='aria-only'&&(i===0||i===c.paths.length-1)){
      save([engine,w+'x'+h,theme,c.id,side,'slide'+i].join('-'),shot,w,h);
    }
    states.push({index:i,...s,paint,originalPaint:original,rawFile});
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
 // New combined release route-return gate: verify genuine first/last of aria-only #44,
 // not just recreated dots, after actual hash navigation away and back.
 const rc=cases[0],rg=p.locator(selector).nth(rc.target),routeReturn=[];
 await rg.scrollIntoViewIfNeeded();await waitClean(p);
 if(positive){for(const i of [0,rc.paths.length-1]){
  mark('route-return-image',{group:rc.id,index:i});
  await rg.locator('.pagination-dot').nth(i).tap();await p.waitForFunction(({sel,i})=>[...document.querySelectorAll(sel)[0].querySelectorAll('.pagination-dot')].findIndex(d=>d.classList.contains('active'))===i,{sel:selector,i},{timeout:4500});await p.waitForTimeout(500);await rg.scrollIntoViewIfNeeded();
  const z=await observeVisible(rg,i,true);assert.deepEqual(z.active,[i]);assert.equal(z.dotStyles.filter(d=>d.aria==='true').length,1);assert.equal(z.dotStyles[i].aria,'true');assert(z.dotStyles.every(d=>d.tag==='BUTTON'&&d.localClass&&Math.abs(d.w-44)<=1&&Math.abs(d.h-44)<=1&&d.markerW==='8px'&&d.markerH==='8px'));
  const want=fixture.assets.find(x=>x.path===z.images[i].src);assert.deepEqual(z.images[i].natural,want.dims);assert(z.decoded);
  await p.bringToFront();assert((await stableImage(rg,i,p)).stable,'route return image unstable');
  const pre=await snap(rg),shot=await p.screenshot({animations:'disabled',caret:'hide',scale:'css'}),paint=await painted(rg,i,p,shot,reference,side,pre);
  assert(paint.match,'route return image native raster must pass in natural view');routeReturn.push({index:i,active:z.active,natural:z.images[i].natural,decoded:z.decoded,paint,dotStyles:z.dotStyles});
 }}
 // Browser-routed assets disable HTTP cache: warm here is already-decoded same-page image revisit.
 return {initial,runs,ordinary,revisit,routeReturn,assetReceipt,responseReceipt,warmMode:'same-document-decoded-revisit-not-http-cache'};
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
 assert.equal(rows.length,4);assert.equal(desktopRows.length,2);const names=[];for(const row of rows)for(const cycle of row.after.runs)for(const group of cycle.groups)for(const state of group.states)if(state.rawFile)names.push(state.rawFile+'.png');for(const e of [selectedEngine])for(const t of ['light','dark'])for(const c of cases.filter(x=>x.kind==='aria-only'))for(const i of [0,c.paths.length-1])for(const side of ['before','after','comparison'])names.push([e,'390x1000',t,c.id,side,'slide'+i].join('-')+'.png');
 assert.deepEqual(fs.readdirSync(OUT).sort(),names.sort());
 fs.writeFileSync(path.join(OUT,'receipt.json'),JSON.stringify({source:'7b7318f5debc84ae59ad3f319092f1d4b35aea87',candidate:'30b41888af7080c6dff8793ecd0c6e49819456c1',rows,desktopRows,wheelRows,screenshots:names.length,syntheticAccount:true,actualWebP:18,deployed:false,production:false},null,2)+'\n',{mode:0o600});console.log('HARK_DOC_PREVIEW rows=4 png='+names.length+' actualWebP=18 production=0');
})().catch(e=>{console.error('HARK_DOC_BLOCKED '+JSON.stringify(stage)+' '+(e?.name||'error')+' '+String(e?.message||'').slice(0,1800));process.exitCode=1});
