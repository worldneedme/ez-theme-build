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
  const { fixtureEntrySearch, fixtureDetailsArticle, fixtureInitialTheme, fixtureVoucherCredits=0, fixtureGuestRoute, fixtureTosUrl, fixtureUiAuth=false, onResponse, ...browserOptions } = opts;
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









const OUT=path.join(runner,'hark-seam-evidence');
assert(process.env.GITHUB_ACTIONS==='true' && process.env.HARK_UI_ONLY==='1');
assert(!online && !process.env.NOTICE_BASE_URL && !process.env.IMAGE_OUTPUT);
const defs=[[1440,900,null],[390,1000,null],[390,1000,0],[390,1000,47],[430,932,59]], themes=['light','dark'], phases=['top','scrolled'];
const source='7b7318f5debc84ae59ad3f319092f1d4b35aea87', candidate='ee1bc542bbf825f4166ef8c40175b803b3b95829';
const themeHex={light:'#3f6fa6',dark:'#0f1c2e'}, themeRGB={light:[63,111,166],dark:[15,28,46]};
let stage='start',where={};
const pngdim=b=>[b.readUInt32BE(16),b.readUInt32BE(20)];
function save(n,b,w,h){assert.deepEqual(pngdim(b),[w,h]);assert(b.length>=500&&b.length<=8388608);fs.writeFileSync(path.join(OUT,n+'.png'),b,{mode:0o600});}
const calm=async p=>{await p.evaluate(async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));});await p.waitForTimeout(600)};
async function cleanVisual(p){
 await p.waitForFunction(()=>document.querySelectorAll('.toast-container .toast').length===0, undefined, { timeout:12000 });
 await p.waitForTimeout(500);
 assert.equal(await p.locator('.toast-container .toast').count(),0,'toast must remain detached');
}
function nameOf(engine,w,h,inset,theme,phase){return [engine,w+'x'+h,inset===null?'normal':'ios'+inset,theme,phase].join('-')}
async function forceIOS(p,inset){
 // Parse shipped CSS, force only real iOS rules in the isolated fixture, and substitute declared
 // safe-top environment values consistently (not merely fade height). No color/tint injected.
 const diag=await p.evaluate((inset)=>{
  const rules=[]; let iosCount=0,layoutCount=0,envCount=0;
  const rewrite=t=>t.replace(/env\(\s*safe-area-inset-top\s*(?:,\s*0(?:px)?\s*)?\)/gi,()=>{envCount++;return inset+'px'});
  function collect(list,ios=false){
   for(const r of list){
    if(r.type===4){if(matchMedia(r.conditionText).matches)collect(r.cssRules,ios);continue}
    if(r.type===12){const target=r.conditionText.includes('-webkit-touch-callout');if(target||CSS.supports(r.conditionText))collect(r.cssRules,ios||target);continue}
    if(!r.selectorText){if(r.cssRules)collect(r.cssRules,ios);continue}
    if(ios&&/hark-ios-fade|hark-sky:{1,2}(?:before|after)/.test(r.selectorText)){rules.push(rewrite(r.cssText));iosCount++;continue}
    if(/safe-area-inset-top/i.test(r.cssText)&&/site-logo|top-toolbar|content-area/.test(r.selectorText)){rules.push(rewrite(r.cssText));layoutCount++}
   }
  }
  for(const sheet of document.styleSheets){try{collect(sheet.cssRules)}catch{}}
  return {text:rules.join('\n'),iosCount,layoutCount,envCount,native:CSS.supports('-webkit-touch-callout','none')};
 },inset);
 assert(diag.iosCount>=8&&diag.layoutCount>=3&&diag.envCount>=4,'missing parsed iOS and safe-area UI declarations');
 assert(diag.text.includes('hark-ios-fade-top')&&!/env\(\s*safe-area-inset-top/.test(diag.text),'all top declarations must reflect the simulated inset');
 await p.addStyleTag({content:diag.text});
 return {mode:'forced-parsed-ios-synthetic-safe-area',iosCount:diag.iosCount,layoutCount:diag.layoutCount,envCount:diag.envCount,native:diag.native};
}
function delta(a,b){return Math.max(...a.map((v,i)=>Math.abs(v-b[i])))}
function parseStops(value,height){
 const start=value.indexOf('linear-gradient(');if(start<0)return [];
 const body=value.slice(start+16,-1),parts=[];let level=0,word='';
 for(const c of body){if(c===','&&!level){parts.push(word.trim());word='';continue}if(c==='(')level++;else if(c===')')level--;word+=c;}
 if(word.trim())parts.push(word.trim());
 return parts.flatMap(x=>{
  const m=x.match(/^rgba?\(([^()]*)\)\s*(.*)$/i);if(!m)return [];
  const nums=m[1].trim().split(/[\s,\/]+/).map(Number);
  if(![3,4].includes(nums.length)||!nums.every(Number.isFinite))return [];
  const pos=m[2].trim();
  let px=null;if(/^[+-]?(?:\d+\.?\d*|\.\d+)px$/i.test(pos))px=parseFloat(pos);
  else if(pos==='0')px=0;
  else if(/^[+-]?(?:\d+\.?\d*|\.\d+)%$/.test(pos)&&Number.isFinite(height))px=parseFloat(pos)*height/100;
  else if(/^calc\((?:\s*[+]?\s*(?:\d+\.?\d*|\.\d+)px\s*)+\)$/i.test(pos))px=[...pos.matchAll(/(?:\d+\.?\d*|\.\d+)px/gi)].reduce((n,m)=>n+parseFloat(m[0]),0);
  return [{rgb:nums.slice(0,3),alpha:nums.length===4?nums[3]:1,px,pos:pos.slice(0,96)}];
 });
}
function cascadeCheck(m,theme,inset,side,where){
 const target=themeRGB[theme],stops=parseStops(m.geometry.iosTopInk.background,m.geometry.iosTop[3]);
 if(stops[0]?.pos==='')stops[0].px=0;
 // Inspect actual computed CSS cascade, not the source text or injected color.
 const rgbOK=x=>x&&x.rgb.length===3&&x.rgb.every((v,i)=>v===target[i]);
 const first=stops[0]||null,second=stops[1]||null;
 const matches=Boolean(stops.length>=8&&rgbOK(first)&&rgbOK(second)&&first.alpha===1&&second.alpha===1&&first.px===0&&Number.isFinite(second.px)&&Math.abs(second.px-(inset+4))<=0.01);
 const diagnostic={stopCount:stops.length,first,second,plateauMatches:matches,target};
 console.log('HARK_TOPBAR_CASCADE '+JSON.stringify({...where,side,stopCount:stops.length,first,second,plateauMatches:matches,target}));
 if(side==='after')assert(matches,'candidate computed top plateau lost to cascade');
 return diagnostic;
}
function forcedReceipt(m,theme,inset,side,proof,cascade){
 const g=m.geometry,pixels=m.pixels,target=themeRGB[theme];
 const get=y=>{const v=pixels[y];assert(v&&v.n>=2&&v.rgb&&v.y===y,'missing sampled safety row '+y);return v};
 assert(g.iosTopCSS.display==='block'&&g.iosTopCSS.pointer==='none'&&g.before.display==='none'&&g.after.display==='none','forced branch visibility');
 assert.equal(g.iosTop[1],-2);assert.equal(g.iosTop[3],76+inset);assert.equal(g.edge,inset+74);
 assert.deepEqual(g.iosTopBlur.map(x=>x.display),['block','none','none','none','none']);assert.match(g.iosTopBlur[0].blur,/blur\(12px\).*saturate/);assert.match(g.iosTopBlur[0].mask,/88%/);
 assert.equal(g.nav.logoTop,inset+15);assert.equal(g.nav.toolbarTop,inset+12);assert.equal(g.nav.contentTop,Math.max(80,64+inset));
 assert.equal(g.themeColor,themeHex[theme]);
 const plateau=Array.from({length:inset+2},(_,y)=>get(y));
 const boundary=Array.from({length:inset===0?5:9},(_,i)=>get(inset===0?i:inset-4+i));
 const safeMax=Math.max(...plateau.map(x=>delta(x.rgb,target)));
 const boundaryMax=Math.max(0,...boundary.filter(x=>x.jump!==null).map(x=>x.jump));
 const top=get(0),insetRow=get(inset),end=get(inset+1);
 const bandRows=pixels.filter(x=>x.n>=2&&x.jump!==null&&x.y<=g.edge+3);
 assert(bandRows.length>=g.edge-5,'forced band too sparsely sampled');
 const bandMax=Math.max(...bandRows.map(x=>x.jump));
 if(side==='after'){
  assert(safeMax<=2,'candidate safe-area/meta mismatch '+safeMax);
  assert(boundaryMax<=2,'candidate inset jump '+boundaryMax);
  assert(bandMax<=2,'candidate new visible band jump '+bandMax);
  assert(m.stats.edgeMax<=2,'candidate tail edge exceeds old bound');
 }
 return {...proof,cascade,target,topRGB:top.rgb,insetRGB:insetRow.rgb,plateauEndRGB:end.rgb,topDiff:delta(top.rgb,target),insetDiff:delta(insetRow.rgb,target),safeMax,boundaryMax,bandMax,plateauRows:plateau.length,bandRows:bandRows.length};
}

async function measure(p,shot,w,h,inset=null){
 const geometry=await p.evaluate((inset)=>{
  const mb=document.querySelector('.main-board.hark-sky'),bg=mb?.querySelector('.hark-frost-bg'),top=mb?.querySelector('.hark-ios-fade-top'),bottom=mb?.querySelector('.hark-ios-fade-bottom');
  const rect=e=>{let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(n=>Math.round(n*100)/100)};
  const css=(e,pseudo)=>{const s=getComputedStyle(e,pseudo);return {display:s.display,height:s.height,top:s.top,bottom:s.bottom,opacity:s.opacity,background:s.backgroundImage,mask:s.maskImage||s.webkitMaskImage,blur:s.backdropFilter,pointer:s.pointerEvents,border:s.borderBottomWidth}};
  const styles={board:rect(mb),bg:rect(bg),before:css(mb,'::before'),after:css(mb,'::after'),iosTop:rect(top),iosBottom:rect(bottom),iosTopCSS:css(top),iosBottomCSS:css(bottom),iosTopInk:css(top.querySelector('b')),iosBottomInk:css(bottom.querySelector('b')),iosTopBlur:[...top.querySelectorAll('i')].map(e=>css(e)),nativeIOS:CSS.supports('-webkit-touch-callout','none'),scrollY:Math.max(window.scrollY,document.documentElement.scrollTop,document.body.scrollTop),scrolled:mb.classList.contains('is-scrolled'),dark:document.documentElement.classList.contains('dark-theme')||document.body.classList.contains('dark-theme')};
  const yedge=(styles.nativeIOS||inset!==null)?styles.iosTop[1]+styles.iosTop[3]:parseFloat(styles.before.top)+parseFloat(styles.before.height);styles.edge=Math.round(yedge); styles.inset=inset; styles.themeColor=document.querySelector('meta[name="theme-color"]')?.content||''; const logo=document.querySelector('.site-logo'),toolbar=document.querySelector('.top-toolbar'),main=mb.querySelector('.content-area'); styles.nav={logoTop:parseFloat(getComputedStyle(logo).top),toolbarTop:parseFloat(getComputedStyle(toolbar).top),contentTop:parseFloat(getComputedStyle(main).paddingTop)};
  const w=innerWidth,limit=Math.min(innerHeight-1,Math.max(180,styles.edge+28)), lanes=[w-3,w-5,w-9,w-13,w-17,w-21,3,5,9,13,17,21];
  // record only rows over structural, noninteractive app background; don't mistake card borders/text for a seam
  const eligible=(x,y)=>{const e=document.elementFromPoint(x,y);return Boolean(e&&e.closest('.main-board')&&!e.closest('button,a,input,img,svg,dialog,nav,header,.dashboard-card,.stats-card,.notice-card,.plan-card,.profile-card,.shop-container .plan-card,.winter-snow-origin,.eco-footer')&&e.matches('.main-board,.hark-frost-bg,.content-area,.view-wrapper,.dashboard-container,.dashboard-content,.dashboard-wrapper'));};
  styles.samples=Array.from({length:limit},(_,y)=>{return lanes.filter(x=>x>=0&&x<w&&eligible(x,y)&&eligible(x,Math.max(0,y-1)))});return styles;
 },inset);
 assert(Number.isFinite(geometry.edge)&&geometry.edge>=40&&geometry.edge<=220);
 // Untouched browser screenshot, decode to read pixels. Row samples restricted to background lanes.
 const pixels=await p.evaluate(async ({str,eligible})=>{
  const img=new Image();img.src='data:image/png;base64,'+str;await img.decode();const c=document.createElement('canvas');c.width=img.width;c.height=img.height;const g=c.getContext('2d');g.drawImage(img,0,0);const p=g.getImageData(0,0,c.width,c.height);
  const read=(x,y)=>Array.from(p.data.slice((y*c.width+x)*4,(y*c.width+x)*4+3));
  const median=a=>{const q=a.slice().sort((a,b)=>a-b);return q.length?q[Math.floor((q.length-1)/2)]:null};
  return eligible.map((xs,y)=>{if(!xs.length)return {y,n:0,rgb:null,jump:null}; if(!y)return {y,n:xs.length,rgb:[0,1,2].map(ch=>median(xs.map(x=>read(x,y)[ch]))),jump:null};const a=xs.map(x=>read(x,y)),b=xs.map(x=>read(x,y-1));return {y,n:xs.length,rgb:[0,1,2].map(ch=>median(a.map(t=>t[ch]))),jump:median(a.map((v,i)=>Math.max(...v.map((n,ch)=>Math.abs(n-b[i][ch])))))}});
 },{str:shot.toString('base64'),eligible:geometry.samples});
 delete geometry.samples;
 const valid=pixels.filter(r=>r.n>=2&&r.jump!==null);
 const edge=valid.filter(r=>Math.abs(r.y-geometry.edge)<=3);
 assert(valid.length>=20,'not enough real background rows');
 assert(edge.length>=3,'real edge is not measurable');
 const max=a=>Math.max(...a.map(r=>r.jump));return {geometry,pixels,stats:{valid:valid.length,edgeRows:edge.length,edgeMax:max(edge),scanMax:max(valid)}};
}

async function capture(browser,base,engine,w,h,inset,theme,side){
 let ctx,p,errs;
 try{
 stage='open';[ctx,p,errs]=await open(browser,base,{viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:w<=430,hasTouch:w<=430,colorScheme:theme,fixtureInitialTheme:theme,reducedMotion:'reduce',fixtureEntrySearch:'christmas=1'},true);
 stage='dashboard';await p.locator('.main-board.hark-sky .content-area').waitFor({state:'visible'});await calm(p);stage='wait-login-toast';await cleanVisual(p);
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 let proof=null;if(inset!==null){stage='force-parsed-ios';proof=await forceIOS(p,inset);await calm(p);}
 const res={};
 for(const phase of phases){stage='scroll-'+phase;where={engine,w,h,inset,theme,side,phase};
  if(phase==='top'){await p.evaluate(()=>{window.scrollTo(0,0);document.body.scrollTop=0;document.documentElement.scrollTop=0;});await calm(p);}
  else {await p.evaluate(()=>{const y=Math.min(160,Math.max(document.documentElement.scrollHeight-innerHeight,document.body.scrollHeight-document.body.clientHeight,0));window.scrollTo(0,y);if(Math.max(window.scrollY,document.documentElement.scrollTop,document.body.scrollTop)<=12){document.body.scrollTop=y;document.documentElement.scrollTop=y;}});await p.waitForFunction(()=>document.querySelector('.main-board')?.classList.contains('is-scrolled'));await calm(p);}
  stage='clean-screenshot';await cleanVisual(p);const shot=await p.screenshot({animations:'disabled',scale:'css',caret:'hide'});assert.equal(await p.locator('.toast-container .toast').count(),0,'toast after screenshot');stage='pixel-measure';const m=await measure(p,shot,w,h,inset);
  assert.equal(m.geometry.dark,theme==='dark');assert.equal(m.geometry.scrolled,phase==='scrolled');if(phase==='scrolled')assert(m.geometry.scrollY>12);else assert(m.geometry.scrollY<=12);
  stage='computed-cascade';const cascade=inset===null?null:cascadeCheck(m,theme,inset,side,where);stage='safe-area-metrics';const force=inset===null?null:forcedReceipt(m,theme,inset,side,proof,cascade);
  const cropHeight=Math.min(h,Math.max(180,m.geometry.edge+32,(inset||0)+110));const crop=Buffer.from(await p.evaluate(async ([s,w,h])=>{const img=new Image();img.src='data:image/png;base64,'+s;await img.decode();const c=document.createElement('canvas');c.width=w;c.height=h;c.getContext('2d').drawImage(img,0,0);return c.toDataURL('image/png').split(',')[1]},[shot.toString('base64'),w,cropHeight]),'base64');
  save(nameOf(engine,w,h,inset,theme,phase)+'-'+side,shot,w,h);
  if(force)console.log('HARK_TOPBAR_SAFE '+JSON.stringify({engine,w,h,inset,theme,side,phase,topDiff:force.topDiff,insetDiff:force.insetDiff,safeMax:force.safeMax,boundaryMax:force.boundaryMax,bandMax:force.bandMax,tail:m.stats.edgeMax}));
  res[phase]={shot,crop,cropHeight,m,force,toastDetached:1};
 }assert.deepEqual(errs,[]);return res;
 }finally{if(ctx)await ctx.close()}
}
async function pair(browser,baseName,w,h,a,b,label,inset,theme){
 // The colored 24px strip is explicitly a synthetic reference for browser chrome, not
 // an iPhone capture and not part of the untouched source screenshots or pixel gate.
 const strip=inset===null?0:24;
 const title=inset===null?'EZ | normal engine | '+label:'EZ | forced CSS / synthetic OS color strip / NOT iPhone | '+label;
 const width=2*w+24,height=h+80+strip,c=await browser.newContext({viewport:{width,height},deviceScaleFactor:1,serviceWorkers:'block'});
 try{
  await c.route('**/*',r=>r.abort());const p=await c.newPage(),data=x=>'data:image/png;base64,'+x.toString('base64');
  const band=strip?'<div class=band>synthetic OS color '+themeHex[theme]+'</div>':'';
  await p.setContent('<!doctype html><meta charset=utf-8><style>body{margin:0;background:#e9edf3;font:14px sans-serif;color:#172b4a}.title,.label{height:40px;line-height:40px;padding-left:10px}.row{display:flex;gap:24px}.band{height:24px;line-height:24px;text-align:center;color:white;background:'+themeHex[theme]+'}img{display:block;width:'+w+'px;height:'+h+'px}</style><div class=title>'+title+'</div><div class=row><section><div class=label>BEFORE: production source</div>'+band+'<img src="'+data(a)+'"></section><section><div class=label>AFTER: safe-area tint only</div>'+band+'<img src="'+data(b)+'"></section></div>',{waitUntil:'load'});
  await p.evaluate(()=>Promise.all([...document.images].map(x=>x.decode())));save(baseName,await p.screenshot({scale:'css'}),width,height);
 }finally{await c.close()}
}
function compare(a,b,phase,inset){
 const x=a.m.geometry,y=b.m.geometry;
 for(const k of ['board','bg','after','iosTop','iosBottom','iosTopCSS','iosBottomCSS','iosBottomInk','iosTopBlur','nativeIOS','scrollY','scrolled','dark','edge','inset','themeColor','nav','before']) assert.deepEqual(x[k],y[k],k);
 const omit=z=>Object.fromEntries(Object.entries(z).filter(([k])=>k!=='background'));assert.deepEqual(omit(x.iosTopInk),omit(y.iosTopInk),'iosTopInk non-paint');
 if(inset===null&&!x.nativeIOS)assert.equal(x.iosTopInk.background,y.iosTopInk.background,'actual normal CSS unchanged');
 if(inset!==null){assert.notEqual(x.iosTopInk.background,y.iosTopInk.background,'forced iOS paint must change');assert(a.force&&b.force);assert.equal(a.force.mode,b.force.mode);assert.deepEqual(a.force.target,b.force.target);}
 assert(a.cropHeight===b.cropHeight);
 assert(a.toastDetached===1&&b.toastDetached===1);assert(b.m.stats.edgeMax<=Math.max(2,a.m.stats.edgeMax),'new clipping line at edge');
 assert(b.m.stats.scanMax<=Math.max(2,a.m.stats.scanMax),'new background stripe');
 return {phase,before:a.m,after:b.m,cropHeight:a.cropHeight,topPaintChanged:x.iosTopInk.background!==y.iosTopInk.background,forcedBefore:a.force,forcedAfter:b.force,syntheticData:true,toastDetachedBefore:1,toastDetachedAfter:1};
}
(async()=>{
 assert(!fs.existsSync(OUT));fs.mkdirSync(OUT,{mode:0o700});
 for(const engine of ['chromium','webkit']){
  stage='old-stripe-pressure';
  const env={...process.env,HARK_PARITY_ENGINE:engine,SEAM_CSS:path.join(runner,'shop-period-after/css/hark-ios-fade.css')};
  const out=require('node:child_process').execFileSync(process.execPath,['/hark/seam-stripe.cjs'],{env,encoding:'utf8',timeout:120000});assert.equal(out.split('\n').filter(l=>/^HARK_SEAM .* result=pass$/.test(l)).length,4);console.log(out.trim());
 }
 const before=await serve(path.join(runner,'shop-period-before')),after=await serve(path.join(runner,'shop-period-after')),rows=[];
 try{for(const engine of ['chromium','webkit']){
  const browser=await ({chromium,webkit}[engine]).launch();
  try{for(const [w,h,inset] of defs)for(const theme of themes){
   where={engine,w,h,inset,theme};
   const a=await capture(browser,before.base,engine,w,h,inset,theme,'before'),b=await capture(browser,after.base,engine,w,h,inset,theme,'after');
   for(const phase of phases){stage='compare';where={engine,w,h,inset,theme,phase};const r=compare(a[phase],b[phase],phase,inset),n=nameOf(engine,w,h,inset,theme,phase);
    stage='pair-full';await pair(browser,n+'-comparison',w,h,a[phase].shot,b[phase].shot,inset===null?'full':'inset '+inset+'px full',inset,theme);
    stage='pair-closeup';await pair(browser,n+'-closeup',w,r.cropHeight,a[phase].crop,b[phase].crop,inset===null?'top crop':'inset '+inset+'px top crop',inset,theme);
    rows.push({...where,...r});console.log('HARK_TOPBAR_CASE '+JSON.stringify({...where,before:a[phase].m.stats,after:b[phase].m.stats,paint:r.topPaintChanged}));
   }
  }}finally{await browser.close()}
 }}finally{await before.close();await after.close()}
 assert.equal(rows.length,40);assert.equal(rows.filter(x=>x.inset!==null).length,24);
 const names=[];for(const engine of ['chromium','webkit'])for(const [w,h,inset] of defs)for(const theme of themes)for(const phase of phases)for(const side of ['before','after','comparison','closeup'])names.push(nameOf(engine,w,h,inset,theme,phase)+'-'+side+'.png');
 assert.deepEqual(fs.readdirSync(OUT).sort(),names.sort());
 fs.writeFileSync(path.join(OUT,'receipt.json'),JSON.stringify({source,candidate,rows,screenshots:names.length,synthetic:true,sourceDiffPaths:2,oldStripeCases:8,forcedIOSRows:24,normalRows:16,toastDetachedCases:80,deployed:false,production:false},null,2)+'\n',{mode:0o600});
 console.log('HARK_TOPBAR_PREVIEW rows=40 screenshots=160 oldStripe=8 clean_capture=80 forced_ios=24 normal=16 synthetic_data=1 deployed=0 production=0');
})().catch(e=>{console.error('HARK_TOPBAR_BLOCKED '+stage+' '+(e?.name||'error')+' '+JSON.stringify(where)+' '+(/^(?:candidate |missing sampled safety row|forced band too sparsely sampled|missing parsed iOS|all top declarations)/.test(String(e?.message||''))?String(e.message).split('\n')[0].slice(0,160):'assertion-or-runtime'));process.exitCode=1;});
