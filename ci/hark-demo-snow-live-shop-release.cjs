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

async function serve(dir) {
  if (online && path.basename(dir)==='shop-period-after') {
    assert.equal(process.env.NOTICE_BASE_URL, demourl);
    return { base: demourl, close: () => {} };
  }
  assert(online && process.env.NOTICE_BASE_URL===demourl && path.basename(dir)==='shop-period-before', 'only pinned old local dist is allowed');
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
      if(u.origin===base&&safeRead&&base===demourl&&u.pathname==='/'&&req.resourceType()==='document'){
        const r=await route.fetch({maxRedirects:0});
        const bytes=await r.body();
        assert.equal(r.status(),200);
        assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),'a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47');
        return route.fulfill({response:r,body:bytes});
      }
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






const OUT=path.join(runner,'hark-shop-period-evidence');
assert(process.env.GITHUB_ACTIONS==='true' && process.env.HARK_UI_ONLY==='1');
assert(online && process.env.NOTICE_BASE_URL===demourl && !process.env.IMAGE_OUTPUT);
const source='e576d9ebaa8473ed5166ff199e1a25415aa2b616',defs=[[1440,900],[390,1000],[320,1000],[768,1024],[769,1024]],shotDefs=[[1440,900],[390,1000]],themes=['light','dark'];
const guardNames=['月付','季度','半年','一年','两年','三年'];
function checkPNG(p,w,h){
 const b=fs.readFileSync(p),s=fs.lstatSync(p);assert(s.isFile()&&!s.isSymbolicLink()&&b.length>500&&b.length<=8388608);
 assert.equal(b.subarray(0,8).toString('hex'),'89504e470d0a1a0a');assert.deepEqual([b.readUInt32BE(16),b.readUInt32BE(20)],[w,h]);return b;
}
async function take(p,name,w,h){const f=path.join(OUT,name+'.png');assert(!fs.existsSync(f));await p.screenshot({path:f,animations:'disabled',caret:'hide',scale:'css',timeout:15000});return checkPNG(f,w,h)}
async function settlePeriodStyles(p,w){
 if(w>390)await p.mouse.move(1,1);
 await p.waitForFunction(()=>new Promise(resolve=>{
  let last=null,stable=0,frames=0;
  function frame(){
   const nodes=[...document.querySelectorAll('.shop-container button.period-tag')];
   if(nodes.length!==12){resolve(false);return;}
   const next=nodes.map(e=>{const st=getComputedStyle(e),r=e.getBoundingClientRect();return [st.backgroundColor,st.color,st.borderColor,r.width,r.height].join('|')}).join(';');
   const active=nodes.some(e=>e.getAnimations().some(a=>a.playState==='running'||a.pending));
   stable=!active&&next===last?stable+1:0;last=next;
   if(stable>=3)resolve(true);else if(++frames>=12)resolve(false);else requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
 }),undefined,{timeout:3500,polling:50});
}
async function stableCards(p,side,w){await settlePeriodStyles(p,w);return readCards(p,side)}
async function readCards(p,side){
 const groups=await p.locator('.shop-container .plan-card').evaluateAll(cards=>cards.map(card=>{
  const price=card.querySelector('.price-display .amount')?.textContent?.trim();
  const buttons=[...card.querySelectorAll('button.period-tag')].map(e=>{
   const s=getComputedStyle(e),b=e.getBoundingClientRect();
   return {t:e.textContent.trim(),checked:e.getAttribute('aria-pressed'),active:e.classList.contains('active'),
      disabled:e.disabled,check:e.querySelectorAll('.tag-icon.check').length,err:e.querySelectorAll('.tag-icon.error').length,
      svg:e.querySelectorAll('svg').length,checkVisible:[...e.querySelectorAll('.tag-icon.check')].filter(i=>{const r=i.getBoundingClientRect(),st=getComputedStyle(i);return r.width>0&&r.height>0&&st.display!=='none'&&st.visibility!=='hidden'&&parseFloat(st.opacity)>0}).length,errVisible:[...e.querySelectorAll('.tag-icon.error')].filter(i=>{const r=i.getBoundingClientRect(),st=getComputedStyle(i);return r.width>0&&r.height>0&&st.display!=='none'&&st.visibility!=='hidden'&&parseFloat(st.opacity)>0}).length,bg:s.backgroundColor,fg:s.color,w:+b.width.toFixed(2),h:+b.height.toFixed(2)};
  });return {price,buttons}
 }));
 assert.equal(groups.length,2);
 for(const [i,g] of groups.entries()){
  assert.equal(g.buttons.length,6);assert.deepEqual(g.buttons.map(x=>x.t),guardNames);
  assert.equal(g.buttons.filter(x=>x.active).length,1);assert.equal(g.buttons.filter(x=>x.checked==='true').length,1);
  assert.equal(g.buttons.filter(x=>x.disabled).length,i);assert(g.price&&g.price!=='--');
  for(const x of g.buttons){
   assert.equal(x.active,x.checked==='true');assert(x.w>=63.85&&x.h>=43.85&&x.h<=100);
   assert.equal(x.err,+x.disabled);assert.equal(x.check,+(side==='before'?!x.disabled:!x.disabled&&x.active));
   assert.equal(x.svg,x.err+x.check);assert.equal(x.checkVisible,x.check);assert.equal(x.errVisible,x.err);
  }
 }
 return groups;
}
async function settled(p){await p.waitForFunction(()=>{
 const ds=[...document.querySelectorAll('dialog.shop-popup-layer')];
 return ds.every(e=>{const s=getComputedStyle(e),overlay=s.getPropertyValue('overlay').trim();return !e.open&&!e.matches(':modal')&&s.display==='none'&&(!overlay||overlay==='none')});
},undefined,{timeout:9000,polling:'raf'})}

async function layoutOf(p,side,w,engine,h,theme){
 const g=await p.locator('.shop-container .plan-card').evaluateAll(cards=>cards.map(card=>{
  const grid=card.querySelector('.period-labels'),gs=getComputedStyle(grid),gr=grid.getBoundingClientRect(),cr=card.getBoundingClientRect();
  const n=x=>+x.toFixed(2);
  const boxes=[...grid.querySelectorAll('button.period-tag')].map((e,i)=>{const r=e.getBoundingClientRect(),cs=getComputedStyle(e);return {i,x:n(r.left),y:n(r.top),w:n(r.width),h:n(r.height),right:n(r.right),bottom:n(r.bottom),outlineOffset:parseFloat(cs.outlineOffset)||0}});
  const rows=[];for(const b of boxes){let row=rows.find(row=>Math.abs(row[0].y-b.y)<=.75);if(!row){row=[];rows.push(row)}row.push(b)}
  const focusFit=boxes.every(b=>b.x>=cr.left+5-.5&&b.right<=cr.right-5+.5&&b.y>=cr.top+5-.5&&b.bottom<=cr.bottom-5+.5);
  return {display:gs.display,rows:rows.map(y=>y.map(b=>b.i)),rects:boxes,cardW:n(cr.width),cardH:n(cr.height),gridW:n(gr.width),gridH:n(gr.height),
   gapX:parseFloat(gs.columnGap),gapY:parseFloat(gs.rowGap),
   overflow:grid.scrollWidth>grid.clientWidth+1||boxes.some(b=>b.x<gr.left-1||b.right>gr.right+1||b.y<gr.top-1||b.bottom>gr.bottom+1),
   focusFit,gridOverflowVisible:gs.overflowX==='visible'&&gs.overflowY==='visible'};
 }));
 assert.equal(g.length,2);
 for(const [index,x] of g.entries()){try{
  assert.equal(x.rects.length,6);assert(!x.overflow);assert(x.focusFit&&x.gridOverflowVisible);
  assert.deepEqual(x.rows.flat(),[0,1,2,3,4,5]);
  assert(x.rects.every(b=>b.w>=63.85&&b.h>=43.85&&b.h<=100));
  for(const row of x.rows)for(let i=1;i<row.length;i++)assert(x.rects[row[i]].x>x.rects[row[i-1]].x);
  if(side==='after'){
   assert.equal(x.display,'grid');
   assert.deepEqual(x.rows,[[0,1,2],[3,4,5]]);
   const widths=x.rects.map(b=>b.w);assert(Math.max(...widths)-Math.min(...widths)<=1.01);
   for(let j=0;j<3;j++)assert(Math.abs(x.rects[j].x-x.rects[j+3].x)<=1.01);
  }else if(w===1440){assert.deepEqual(x.rows,[[0,1,2,3],[4,5]])}
  else if(w===390||w===320){assert.deepEqual(x.rows,[[0,1,2],[3,4,5]])}
  }catch(e){console.log('HARK_PERIOD_LAYOUT '+JSON.stringify({engine,w,h,theme,side,plan:index,rows:x.rows.map(r=>r.length),grid:[x.gridW,x.gridH],card:[x.cardW,x.cardH],widths:x.rects.map(b=>b.w),heights:x.rects.map(b=>b.h),focusFit:x.focusFit,gridOverflowVisible:x.gridOverflowVisible,overflow:x.overflow,display:x.display==='grid'?'grid':x.display==='flex'?'flex':'other'}));throw e;}
 }
 return g;
}
function compareLayout(a,b,engine,w,h,theme){
 assert.equal(a.length,b.length);
 for(let i=0;i<a.length;i++){
  const p=a[i],q=b[i];
  const diffs=[];
  if(Math.abs(p.cardW-q.cardW)>1.01)diffs.push('card-width');
  if(Math.abs(p.gridW-q.gridW)>1.01)diffs.push('grid-width');
  if(q.cardH>p.cardH+1.01)diffs.push('card-height-increase');
  if(q.gridH>p.gridH+1.01)diffs.push('grid-height-increase');
  if(p.gapX!==q.gapX||p.gapY!==q.gapY)diffs.push('gap');
  if(diffs.length)console.log('HARK_PERIOD_LAYOUT_COMPARE '+JSON.stringify({engine,w,h,theme,plan:i,fields:diffs,before:[p.cardW,p.cardH,p.gridW,p.gridH,p.gapX,p.gapY],after:[q.cardW,q.cardH,q.gridW,q.gridH,q.gapX,q.gapY]}));
  assert.equal(diffs.length,0);
 }
}
const compactLayout=g=>g.map(x=>({rows:x.rows.map(y=>y.length),card:[x.cardW,x.cardH],grid:[x.gridW,x.gridH],gap:[x.gapX,x.gapY],
 minWidth:Math.min(...x.rects.map(r=>r.w)),maxWidth:Math.max(...x.rects.map(r=>r.w)),minHeight:Math.min(...x.rects.map(r=>r.h)),focusFit:x.focusFit,overflow:x.overflow}));
let stage='init';
async function capture(browser,base,side,engine,w,h,theme){
 const opts={viewport:{width:w,height:h},locale:'zh-CN',colorScheme:theme,fixtureInitialTheme:theme,hasTouch:w<=390,isMobile:w<=390,deviceScaleFactor:1,serviceWorkers:'block'};
 let ctx,p,errors;stage='login';
 try{
  [ctx,p,errors]=await open(browser,base,opts,true);p.setDefaultTimeout(10000);
  stage='shop-route';await p.evaluate(()=>location.hash='/shop');
  const first=p.locator('.shop-container .plan-card').first(),tags=first.locator('button.period-tag');
  await tags.first().waitFor({state:'visible',timeout:15000});
  stage='notice';const m=p.locator('dialog.shop-popup-layer[open]');
  await m.waitFor({state:'visible',timeout:10000});await m.locator('.popup-action-btn').click();await settled(p);
  await p.evaluate(()=>document.fonts.ready);
  stage='first-geometry';await first.evaluate(e=>e.scrollIntoView({block:'start',inline:'nearest',behavior:'instant'}));
  await tags.first().scrollIntoViewIfNeeded();await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
  const initial=await stableCards(p,side,w);stage='layout';const layout=await layoutOf(p,side,w,engine,h,theme);
  await p.waitForFunction(()=>![...document.querySelectorAll('.toast')].some(e=>Number(getComputedStyle(e).opacity)>.01&&e.getBoundingClientRect().height>0),undefined,{timeout:12000});
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1),false);
  assert(await tags.evaluateAll(es=>es.every(e=>{let r=e.getBoundingClientRect();return r.width>0&&r.top>=0&&r.bottom<=innerHeight+1&&r.left>=0&&r.right<=innerWidth+1})));
  stage='screenshot';const name=[engine,w+'x'+h,theme,side].join('-'),image=shotDefs.some(([sw,sh])=>sw===w&&sh===h)?await take(p,name,w,h):null;
  stage='keyboard';await tags.first().focus();await p.keyboard.press('Tab');
  assert(await tags.nth(1).evaluate(e=>document.activeElement===e&&e.matches(':focus-visible')&&getComputedStyle(e).outlineStyle!=='none'&&parseFloat(getComputedStyle(e).outlineWidth)>=2));
  await p.keyboard.press('Enter');
  await p.waitForFunction(()=>document.querySelector('.shop-container .plan-card')?.querySelectorAll('button.period-tag')[1]?.getAttribute('aria-pressed')==='true',undefined,{timeout:6000});
  const entered=await stableCards(p,side,w);assert.notEqual(entered[0].price,initial[0].price);assert.deepEqual(entered[1],initial[1]);
  await p.keyboard.press('Tab');assert(await tags.nth(2).evaluate(e=>document.activeElement===e&&e.matches(':focus-visible')));
  await p.keyboard.press('Space');
  await p.waitForFunction(()=>document.querySelector('.shop-container .plan-card')?.querySelectorAll('button.period-tag')[2]?.getAttribute('aria-pressed')==='true',undefined,{timeout:6000});
  const spaced=await stableCards(p,side,w);assert.notEqual(spaced[0].price,entered[0].price);assert.deepEqual(spaced[1],initial[1]);
  stage='pointer';await settled(p);await tags.nth(3).scrollIntoViewIfNeeded();
  if(w<=390)await tags.nth(3).tap();else await tags.nth(3).click();
  await p.waitForFunction(()=>document.querySelector('.shop-container .plan-card')?.querySelectorAll('button.period-tag')[3]?.getAttribute('aria-pressed')==='true',undefined,{timeout:6000});
  const pointed=await stableCards(p,side,w);assert.notEqual(pointed[0].price,spaced[0].price);assert.deepEqual(pointed[1],initial[1]);
  stage='disabled';const denied=p.locator('.shop-container .plan-card').nth(1).locator('button.period-tag').nth(4);
  assert(await denied.isDisabled());await denied.evaluate(e=>e.click());assert.deepEqual((await stableCards(p,side,w))[1],initial[1]);
  assert.deepEqual(errors,[]);return {image,layout,initial,entered,spaced,pointed};
 }finally{if(ctx)await ctx.close()}
}
function compare(a,b,phase,engine,w,h,theme){
 assert(['initial','entered','spaced','pointed'].includes(phase));
 assert(['chromium','webkit'].includes(engine)&&[1440,390,320,768,769].includes(w)&&[900,1000,1024].includes(h)&&['light','dark'].includes(theme));
 const mismatches=[];
 function diagnostic(i,j,field,u,v){
  const allowed=['price','text','checked','active','disabled','error','background','foreground','width_floor','height_floor'];
  assert(allowed.includes(field));
  const safe=x=>{
   if(field==='price')return /^\d+(?:\.\d{1,2})?$/.test(String(x))?Number(x):-1;
   if(field==='text')return guardNames.indexOf(x);
   if(['checked','active','disabled','error'].includes(field))return (x===true||x==='true')?1:(x===false||x==='false')?0:Number.isFinite(x)?x:-1;
   if(['background','foreground'].includes(field)){
    const s=String(x);if(!/^rgba?\([\d.,\s]+\)$/.test(s))return [-1];
    const n=s.match(/[\d.]+/g).map(Number);return n.length===3||n.length===4?n:[-1];
   }
   return Number.isFinite(x)?x:-1;
  };
  mismatches.push({i,j,field,before:safe(u),after:safe(v)});
 }
 assert.equal(a.length,b.length);for(let i=0;i<a.length;i++){
  const x=a[i],y=b[i];if(x.price!==y.price)diagnostic(i,-1,'price',x.price,y.price);
  assert.equal(x.buttons.length,y.buttons.length);
  for(let j=0;j<x.buttons.length;j++){
   const u=x.buttons[j],v=y.buttons[j];
   for(const [k,field] of [['t','text'],['checked','checked'],['active','active'],['disabled','disabled'],['err','error'],['bg','background'],['fg','foreground']]){
    if(u[k]!==v[k])diagnostic(i,j,field,u[k],v[k]);
   }
   if(!(u.w>=63.85&&v.w>=63.85))diagnostic(i,j,'width_floor',u.w,v.w);
   if(!(u.h>=43.85&&v.h>=43.85))diagnostic(i,j,'height_floor',u.h,v.h);
  }
 }
 if(mismatches.length)for(const row of mismatches)console.log('HARK_PERIOD_COMPARE '+JSON.stringify({engine,w,h,theme,phase,...row}));
 assert.equal(mismatches.length,0);
}
async function pair(browser,engine,w,h,theme,pre,post){
 const wide=2*w+24,tall=h+80,c=await browser.newContext({viewport:{width:wide,height:tall},deviceScaleFactor:1,serviceWorkers:'block'});
 try{
  await c.route('**/*',r=>r.abort());const p=await c.newPage(),data=x=>'data:image/png;base64,'+x.toString('base64');
  await p.setContent('<!doctype html><meta charset=utf-8><style>body{margin:0;background:#e9edf3;font:22px sans-serif;color:#172b4a}.title{height:40px;padding-left:10px;line-height:40px;font-weight:600}.row{display:flex;gap:24px}.label{height:40px;line-height:40px;font-size:20px;padding-left:10px}img{display:block;width:'+w+'px;height:'+h+'px}</style><div class=title>EZ Shop billing period | synthetic preview | '+engine+' '+w+'x'+h+' '+theme+'</div><div class=row><section><div class=label>BEFORE: fixed DEMO e576d9eb / all available checks</div><img src="'+data(pre)+'"></section><section><div class=label>AFTER: live fixed DEMO / selected period check only</div><img src="'+data(post)+'"></section></div>',{waitUntil:'load'});
  await p.evaluate(()=>Promise.all([...document.images].map(x=>x.decode())));await take(p,[engine,w+'x'+h,theme,'comparison'].join('-'),wide,tall);
 }finally{await c.close()}
}
(async()=>{
 assert(!fs.existsSync(OUT));fs.mkdirSync(OUT,{mode:0o700});
 const before=await serve(path.join(runner,'shop-period-before')),after=await serve(path.join(runner,'shop-period-after')),rows=[];
 try{for(const engine of ['chromium','webkit']){
   stage='browser';const browser=await ({chromium,webkit}[engine]).launch();
   try{for(const [w,h] of defs)for(const theme of themes){
    const a=await capture(browser,before.base,'before',engine,w,h,theme),b=await capture(browser,after.base,'after',engine,w,h,theme);
    stage='compare';for(const k of ['initial','entered','spaced','pointed'])compare(a[k],b[k],k,engine,w,h,theme);
    stage='layout-compare';compareLayout(a.layout,b.layout,engine,w,h,theme);stage='pair';if(a.image&&b.image)await pair(browser,engine,w,h,theme,a.image,b.image);else assert(!a.image&&!b.image);
    rows.push({engine,w,h,theme,documentOverflow:false,layoutBefore:compactLayout(a.layout),layoutAfter:compactLayout(b.layout),checksBefore:a.initial.map(x=>x.buttons.reduce((n,b)=>n+b.check,0)),checksAfter:b.initial.map(x=>x.buttons.reduce((n,b)=>n+b.check,0)),
     disabled:b.initial.map(x=>x.buttons.filter(y=>y.disabled).length),keyboard:2,pointer:1,priceChanged:true,otherPlanUnchanged:true,
     minBefore:[Math.min(...a.initial.flatMap(x=>x.buttons.map(y=>y.w))),Math.min(...a.initial.flatMap(x=>x.buttons.map(y=>y.h)))],
     minAfter:[Math.min(...b.initial.flatMap(x=>x.buttons.map(y=>y.w))),Math.min(...b.initial.flatMap(x=>x.buttons.map(y=>y.h)))]});
   }}finally{await browser.close()}
  }}finally{await before.close();await after.close()}
 assert.equal(rows.length,20);
 const names=[];for(const e of ['chromium','webkit'])for(const [w,h] of shotDefs)for(const t of themes)for(const s of ['before','after','comparison'])names.push([e,w+'x'+h,t,s].join('-')+'.png');names.sort();
 assert.deepEqual(fs.readdirSync(OUT).sort(),names);
 fs.writeFileSync(path.join(OUT,'receipt.json'),JSON.stringify({source,rows,screenshots:names.length,synthetic:true,candidateScopePaths:4,candidate:"de8a5faba80e11a6c713b44f7e5b1cfab2129603",comparisonBaseline:"historical-e576d9eb",layoutGrid:'3+3',deployed:true,production:false},null,2)+'\n',{mode:0o600});
 console.log('HARK_SHOP_PERIOD_PREVIEW '+JSON.stringify({rows:rows.length,screenshots:names.length,synthetic:1,deployed:0,production:0}));
})().catch(e=>{const kind=e?.name==='TimeoutError'?'timeout':e?.code==='ERR_ASSERTION'?'assert':e instanceof TypeError?'type':'other';console.error('HARK_PERIOD_BLOCKED '+stage+' '+kind);process.exitCode=1;});
