const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const crypto = require('node:crypto');
const { chromium, webkit } = require(process.env.NOTICE_PLAYWRIGHT ||
  path.join(process.env.RUNNER_TEMP, 'ez-faq-playwright/node_modules/playwright'));

const STACK = 'dialog[open].notice-stack-layer .notice-stack--tactile';
const DETAILS = 'dialog[open].notice-modal-layer .popup-title';
const A = { id: 71001, title: 'Fixture notice A', content: '<p>Fixture A</p>', created_at: 1797000000, tags: ['弹窗'], sort: 2 };
const B = { id: 71002, title: 'Fixture notice B', content: '<p>Fixture B</p>', created_at: 1797000001, tags: ['弹窗'], sort: 1 };
const seenKey = n => `hark_notice_seen_${n.id}_${n.created_at}`;
const online = process.env.NOTICE_ONLINE === '1';
const baseline = process.env.NOTICE_BASELINE === '1';
const SUB = 'https://subscription-fixture.example.test/example-config';
const demourl = 'https://ez1105-hark-demo.vercel.app';

// Use the already-public browser transport codec defined by the existing DEMO
// smoke harness, not deployment secrets or real credentials. Never emit it.
const workflow = fs.readFileSync(process.env.NOTICE_DEPLOY_WORKFLOW, 'utf8');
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
  const root = path.resolve(process.env.HARK_PARTICLE_DIST || 'dist');
  const mime = { '.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.json':'application/json', '.svg':'image/svg+xml', '.png':'image/png', '.webp':'image/webp' };
  const server = http.createServer((req,res)=>{
    const p = path.resolve(root, '.' + (new URL(req.url, 'http://fixture').pathname === '/' ? '/index.html' : new URL(req.url, 'http://fixture').pathname));
    if (!p.startsWith(root + path.sep) || !fs.existsSync(p) || !fs.statSync(p).isFile()) { res.writeHead(404).end(); return; }
    res.writeHead(200, {'content-type':mime[path.extname(p)] || 'application/octet-stream'});
    const candidate = process.env.HARK_PARTICLE_OVERRIDE && /^seasonal-pointer\.(?:js|css)$/.test(path.basename(p)) ? path.resolve(process.env.HARK_PARTICLE_OVERRIDE,path.basename(p)) : p;
    fs.createReadStream(candidate).pipe(res);
  });
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  return { base: `http://127.0.0.1:${server.address().port}`, close: () => new Promise(r=>server.close(r)) };
}
async function open(browser, base, opts, imports = false) {
  const { fixtureEntrySearch, fixtureInitialTheme, fixtureDate, fixtureLeadCard, fixtureInline, fixtureEditorial, fixtureArticleLong, ...browserOptions } = opts;
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', ...browserOptions });
  if (fixtureInitialTheme) await ctx.addInitScript(theme=>localStorage.setItem('theme',theme),fixtureInitialTheme);
  if (fixtureLeadCard) await ctx.addInitScript(kind=>{
    const insert=()=>{
      const welcome=document.querySelector('.dashboard-container .welcome-card');
      if (!welcome || !welcome.parentElement || !welcome.isConnected) return;
      const lead=document.createElement('div');
      lead.className='dashboard-card '+kind;
      lead.setAttribute('data-winter-fixture-lead',kind);
      lead.style.cssText='position:relative;min-height:112px;overflow:visible';
      lead.textContent='Synthetic preceding dashboard card';
      welcome.before(lead);
      observer.disconnect();
    };
    const observer=new MutationObserver(insert);
    observer.observe(document,{childList:true,subtree:true});
    insert();
  },fixtureLeadCard);
  let servedNotices = 0;
  const errors = [];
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
      return u.origin === base && ['GET','HEAD'].includes(req.method()) ? route.continue() : route.abort();
    }
    const headers = { 'access-control-allow-origin':base, 'access-control-allow-methods':'GET, POST, OPTIONS',
      'access-control-allow-credentials':'true',
      'access-control-allow-headers':req.headers()['access-control-request-headers'] || 'authorization, content-type, x-iv, x-ez',
      'content-type':'application/json' };
    if (req.method() === 'OPTIONS') return route.fulfill({status:204,headers});
    let data = [];
    if (endpoint === '/passport/auth/login') data = { auth_data:'Bearer notice-fixture-not-a-real-secret', token:'notice-fixture', is_admin:0 };
    if (endpoint === '/user/getSubscribe') data = imports ?
      {plan_id:7, plan:{id:7,name:'Fixture Test Plan'}, u:0,d:0,transfer_enable:1073741824000,expired_at:0,subscribe_url:SUB,allow_new_period:0} :
      {plan_id:null, u:0, d:0, transfer_enable:0, expired_at:0};
    if (endpoint === '/user/info') data = { id:42, email:'notice-fixture@example.test', plan_id:imports?7:null, balance:0, commission_balance:0, is_admin:0 };
    if (endpoint === '/user/getStat') data = [0,0,0];
    if (endpoint === '/user/checkLogin') data = { is_login:true,is_admin:false };
    if (endpoint === '/guest/comm/config' || endpoint === '/user/comm/config') data = {
      currency: 'CNY', currency_symbol: '¥', is_email_verify: 0, is_invite_force: 0,
      email_whitelist_suffix: 0, is_recaptcha: 0, tos_url: ''
    };
    if (endpoint === '/user/notice/fetch') {
      let set=[A,B];
      if(fixtureEditorial||fixtureArticleLong){
        const paragraph='<p>维护示例：周日 03:00–03:20，部分连接可能短暂中断。</p><p>恢复后可直接重新连接，无需重新导入订阅。</p>';
        const sample=fixtureArticleLong?paragraph.repeat(22):paragraph;
        set=[{...A,title:'演示公告｜周日维护窗口',content:sample},{...B,title:'演示公告｜订阅更新提醒',content:'<p>这是仅用于验收版式的演示内容。</p>'}];
      }
      data = fixtureInline ? set.map(n=>({...n,tags:[]})) : imports ? [] : set; servedNotices++;
    }
    return route.fulfill({status:200,headers,body:JSON.stringify({data,total:data.length||0})});
  });
  const page = await ctx.newPage();
  page.__particleAssets=[];
  page.on('request',req=>{
    const u=new URL(req.url());
    if(u.origin===base && /^\/seasonal-pointer(?:-[\w-]+)?\.js$/.test(u.pathname))
      page.__particleAssets.push(u.pathname);
  });
  try {
    if (fixtureDate) await page.addInitScript(iso=>{
      // Offset the calendar while preserving real elapsed time. Freezing
      // Date.now() can stall the application's real route timing gates.
      const NativeDate=window.Date, offset=NativeDate.parse(iso)-NativeDate.now();
      const dateNow=()=>NativeDate.now()+offset;
      function FixtureDate(...args){
        if(!new.target)return new NativeDate(dateNow()).toString();
        return Reflect.construct(NativeDate,args.length?args:[dateNow()],new.target);
      }
      Object.setPrototypeOf(FixtureDate,NativeDate);
      FixtureDate.prototype=NativeDate.prototype;
      Object.defineProperty(FixtureDate,'now',{value:dateNow});
      window.Date=FixtureDate;
    },fixtureDate);
    await page.goto(base + (fixtureEntrySearch ? '/?'+fixtureEntrySearch+'#/dashboard' : '/#/login'), {waitUntil:'domcontentloaded'});
    if (fixtureEntrySearch) {
      await page.waitForURL(/#\/login(?:\?|$)/);
      assert.equal(new URL(page.url()).search,'?'+fixtureEntrySearch);
    }
    await page.locator('#email').fill('notice-fixture@example.test');
    await page.locator('#password').fill('FixtureOnlyNoServicePassword!1');
    await page.locator('button[type=submit]').click();
    await page.waitForURL(/#\/dashboard(?:\?|$)/,{timeout:20000});
    if (fixtureEntrySearch) assert.equal(new URL(page.url()).search,'?'+fixtureEntrySearch);
    if (!imports) {
      await page.locator(STACK+' .notice-stack-card-1').waitFor({state:'visible'});
      assert(servedNotices > 0, 'actual app must get both notices from its normal endpoint');
    }
    assert.deepEqual(errors,[]);
    return [ctx,page];
  } catch (e) { await ctx.close(); throw e; }
}
const sizes=[
 ['phone-320',320,700,true], ['phone-375',375,812,true], ['phone-390',390,844,true], ['phone-430',430,932,true],
 ['tablet-820',820,1180,false], ['desktop-1280',1280,900,false], ['desktop-1440',1440,900,false], ['desktop-1920',1920,1080,false]
];
const version=process.env.WINTER_MATRIX_VERSION || 'candidate';
const captures=process.env.WINTER_MATRIX_CAPTURES;

  const pointsFor=(root)=>{
    const rect=k=>root.querySelector('.winter-scene-'+k)?.getBoundingClientRect();
    const c=rect('cabin'),s=rect('sleigh'),m=rect('snowman'),t=rect('tree');
    const cardEl=document.querySelector('.more-container .welcome-card, .dashboard-container .welcome-card');
    const card=cardEl.getBoundingClientRect();
    const strip=root.querySelector('.winter-snow-scenery').getBoundingClientRect();
    const top=Math.max(0,card.top-42,Math.min(...[c,t,s,m].filter(Boolean).map(b=>b.top))-4);
    const bottom=Math.min(card.top+3,strip.top+6,innerHeight);
    const excluded='a,button,input,select,textarea,header,nav,dialog,.toast,[role="banner"],[role="alert"],[role="button"],[data-winter-ignore]';
    const ok=([x,y])=>y>=top&&y<=bottom&&document.elementFromPoint(x,y)&&!document.elementFromPoint(x,y).closest(excluded);
    const within=(b,id)=>{
      if(!b)return null;
      for(const y of [.48,.66,.82,.32])for(const x of [.5,.63,.37]){
        const p=[b.left+b.width*x,b.top+b.height*y];
        if(ok(p))return p;
      }
      throw new Error('no safe real hit inside '+id);
    };
    const gapX=(t.right+s.left)*.5;
    const gapBox={left:gapX-8,top,width:16,height:bottom-top};
    const ridge=[gapX,bottom-1];
    const ridgeBox=root.querySelector('.winter-snow-ridge').getBoundingClientRect();
    const front=root.querySelector('.winter-paper-front');
    let edge=null;
    // Choose the lower physically filled SVG pixels, independent of the
    // application's old card/scene-derived cutoff. No coordinates are faked.
    for(const pos of [.89,.97,.72,.48,.27,.12,.03]){
      for(let y=Math.ceil(ridgeBox.bottom)-1;y>ridgeBox.top;y--){
        const x=ridgeBox.left+ridgeBox.width*pos,hit=document.elementFromPoint(x,y);
        if(!hit || hit.closest(excluded)) continue;
        if(front.isPointInFill(new DOMPoint(x,y).matrixTransform(front.getScreenCTM().inverse()))){
          if(!edge)edge=[x,y];
          break;
        }
      }
    }
    let content=null;
    for(const oy of [32,45,20,55,12]) for(const ox of [.55,.35,.25,.65,.45,.75]){
      const point=[card.left+card.width*ox,card.top+oy];
      const el=document.elementFromPoint(...point);
      if(!content && cardEl.contains(el) && !el.closest(excluded)) content=point;
    }
    if(!content) throw Error('no safe noninteractive content point inside the welcome card');
    return {tree:within(t,'tree'),cabin:within(c,'cabin'),sleigh:within(s,'sleigh'),snowman:within(m,'snowman'),
      gap:within(gapBox,'gap'),ridge:ok(ridge)?ridge:within(gapBox,'ridge-adjacent'),
      edge,content,
    };
  };
const parse=v=>v.match(/\d+/g)?.slice(0,3).map(Number)||[];
const lightness=(value)=>parse(value).map(c=>{const v=c/255;return v<=.04045 ? v/12.92 : ((v+.055)/1.055)**2.4;}).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);
function contrast(a,b){const [lo,hi]=[lightness(a),lightness(b)].sort((a,b)=>a-b);return (hi+.05)/(lo+.05);}
const colors={
  light:{flake:'rgb(20, 82, 115)',sock:'rgb(156, 35, 64)',cane:'rgb(255, 241, 215)',ring:'rgb(32, 84, 116)'},
  dark:{flake:'rgb(233, 250, 255)',sock:'rgb(255, 135, 155)',cane:'rgb(255, 230, 175)',ring:'rgb(229, 248, 255)'},
};
const sleepRAF=page=>page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
async function waitTheme(page,theme){
  await page.waitForFunction(t=>document.documentElement.dataset.theme===t && !document.body.classList.contains('theme-switching'),theme);
}
async function instrument(page){
  return page.evaluate(()=>{
    const seen=new WeakSet(), state={paints:[],trusted:[],hit:[],sample:[]};
    window.__themeProof=state;
    const snap=layer=>{
      const paths={flake:'.ws-festive-flake',sock:'.ws-festive-sock',cane:'.ws-festive-trim'};
      return {variant:layer.classList.contains('is-snowstrip')?'strip':'global',theme:document.documentElement.dataset.theme,
        dark:layer.classList.contains('is-dark'), pointer:getComputedStyle(layer).pointerEvents, input:layer.dataset.input,
        ring:getComputedStyle(layer.querySelector('.winter-holiday-touch-mark')).borderColor,
        icons:[...layer.querySelectorAll('svg')].map(svg=>{
          const k=svg.getAttribute('class').slice(3), c=getComputedStyle(svg.querySelector(paths[k]));
          return {k,main:k==='sock'?c.fill:c.stroke, edge:getComputedStyle(svg.querySelector('.ws-festive-edge')).stroke,
            pointer:getComputedStyle(svg).pointerEvents, aria:svg.getAttribute('aria-hidden'), opacity:+getComputedStyle(svg).opacity};
        })
      };
    };
    window.__themeSnap=snap;
    new MutationObserver(ms=>{for(const m of ms)for(const node of m.addedNodes){
      if(node.nodeType===1 && node.matches('.winter-holiday-burst') && !seen.has(node)){
        seen.add(node);
        const i=state.paints.length;
        state.paints.push(snap(node));
        const record=()=>{
          (state.sample[i]??=[]).push({connected:node.isConnected,svg:[...node.querySelectorAll('svg')].map(n=>{
            const r=n.getBoundingClientRect(); return [+getComputedStyle(n).opacity,r.width,r.height];
          })});
        };
        // Measure while the page owns the animation clock, not after waiting
        // for the browser protocol to reply on a busy WebKit worker.
        for(const delay of [50,90,150,220])setTimeout(record,delay);
      }
    }}).observe(document.body,{childList:true,subtree:true});
    document.addEventListener('click',e=>{if(e.isTrusted) state.trusted.push([e.clientX,e.clientY,e.detail]);},true);
  });
}
function assertPaint(s,theme,variant,mobile){
  assert.equal(s.theme,theme);assert.equal(s.dark,theme==='dark');assert.equal(s.variant,variant);
  assert.equal(s.pointer,'none');assert.equal(s.input,mobile?'touch':'mouse');assert.equal(s.ring,colors[theme].ring);
  assert.equal(s.icons.length,mobile?6:8);
  const kinds=[...new Set(s.icons.map(i=>i.k))].sort();
  assert.deepEqual(kinds,variant==='strip'?['flake']:['cane','flake','sock']);
  for(const i of s.icons){
    assert.equal(i.main,colors[theme][i.k]);
    assert(contrast(i.edge,i.main)>=4.5,'main/halo contrast is below 4.5:1 '+JSON.stringify(i));
    assert.equal(i.pointer,'none');assert.equal(i.aria,'true');
  }
}
const probe=async (browser,base,engine,width,theme,day,options={})=>{
 const mobile=width<=768, active=options.active??true;
 const [ctx,page]=await open(browser,base,{fixtureDate:`2026-12-${String(day).padStart(2,'0')}T14:00:00+08:00`,timezoneId:'Asia/Singapore',fixtureEntrySearch:options.force,
 fixtureInitialTheme:theme,viewport:{width,height:900},hasTouch:mobile,isMobile:mobile,deviceScaleFactor:1,
 colorScheme:theme==='dark'?'light':'dark',reducedMotion:options.reduce?'reduce':'no-preference'},true);
 try {
  assert.deepEqual([...new Set(page.__particleAssets)],[
    process.env.HARK_MORE_BASELINE==='1'?'/seasonal-pointer.js':'/seasonal-pointer-20261210-demo-overlap-r7.js'
  ],'entry must fetch only the expected versioned script');
  for(const route of (options.routes||['more'])){
   const hash='#/'+route+(options.routeQuery||'');
   if(options.direct){
     // Start from a blank document, preserving the fixture context's
     // authenticated session but forcing a fresh app entry by URL.
     await page.goto('about:blank');
     await page.goto(base+'/'+hash,{waitUntil:'domcontentloaded'});
   }else if(options.routeQuery){
     // This exercises an explicit per-route override, separate from the
     // normal native navigation cases below.
     await page.evaluate(async h=>{
       const router=document.getElementById('app').__vue_app__.config.globalProperties.$router;
       await router.isReady(); await router.push(h.slice(1));
     },hash);
   }else if(new URL(page.url()).hash!==hash){
     const tab=page.locator('.slide-tabs-container .nav-item[href$="/'+route+'"]').first();
     await tab.waitFor({state:'visible',timeout:15000});
     if(mobile)await tab.tap();else await tab.click();
     await page.waitForURL(u=>u.hash===hash,{timeout:15000});
   }
   const host=page.locator((route==='more'?'.more-container':'.dashboard-container')+' .welcome-card');
   try { await host.waitFor({state:'visible',timeout:9000}); }
   catch(e){ throw new Error('route mount '+JSON.stringify(await page.evaluate(()=>({hash:location.hash,
     titles:[...document.querySelectorAll('h1,h2')].map(e=>e.textContent).slice(0,6),more:document.querySelectorAll('.more-container').length,
     panels:document.querySelectorAll('.main-board').length,body:document.documentElement.dataset.theme}))),{cause:e}); }
   const winter=page.locator('.winter-snow-origin.is-active');
   const art=winter.locator('.winter-snow-scenery');
   await art.waitFor({state:'attached',timeout:9000});
   if(active){
    // SPA routes reuse this zero-height scenery container during Teleport and ResizeObserver
    // handoff. Wait for the actual painted child, not the stale mounted container.
    const sleigh=art.locator('img.winter-scene-sleigh');
    await sleigh.waitFor({state:'visible',timeout:9000});
    await sleigh.evaluate(e=>e.decode());
    await art.locator('.winter-paper-star-light').waitFor({state:'attached',timeout:9000});
   }
   await page.waitForFunction(()=>![...document.querySelectorAll('.toast')].some(e=>Number(getComputedStyle(e).opacity)>.01&&e.getBoundingClientRect().height>0),undefined,{timeout:10000});
   await page.waitForFunction(t=>document.documentElement.dataset.theme===t&&!document.body.classList.contains('theme-switching'),theme);
   const state=await winter.evaluate(el=>({
    date:new Date().getDate(),holiday:el.classList.contains('is-christmas'),sleigh:!!el.querySelector('.winter-scene-sleigh'),
    star:!!el.querySelector('.winter-paper-star-light'),flake:!!el.querySelector('.winter-fall-flake'),
    path:location.hash,query:location.search
   }));
   assert.equal(state.date,day);assert.equal(state.holiday,active,JSON.stringify({engine,width,theme,state,options}));assert.equal(state.sleigh,active);
   if(active)assert.ok(state.star);
   if(active&&!options.reduce)assert.ok(state.flake);
   const click=([x,y])=>mobile?page.touchscreen.tap(x,y):page.mouse.click(x,y);
   const burst=page.locator('.winter-holiday-burst');
   const list=[];
   await burst.waitFor({state:'detached',timeout:2400});
   if(active&&!options.reduce){
    const points=await winter.evaluate(pointsFor);
    await instrument(page);
    for(const [kind,point] of [['strip',points.gap],['global',points.content]]){
     const last=await page.evaluate(()=>window.__themeProof.paints.length);await click(point);
     await page.waitForFunction(n=>window.__themeProof.paints.length>n,last,{timeout:3000});
     const paint=await page.evaluate(n=>window.__themeProof.paints[n],last);assertPaint(paint,theme,kind,mobile);
     if(await page.evaluate(()=>Array.isArray(window.__themeProof.sample))){
      await page.waitForFunction(n=>window.__themeProof.sample[n]?.length>=4,last,{timeout:3000});
      const samples=await page.evaluate(n=>window.__themeProof.sample[n],last);
      assert(samples.some(s=>s.connected&&s.svg.some(([a,w,h])=>a>.65&&w>12&&h>12)));
     }
     list.push([kind,paint.input,paint.icons.length,[...new Set(paint.icons.map(i=>i.k))].sort()]);
     await burst.waitFor({state:'detached',timeout:2400});
    }
   }else{
    const h=await host.boundingBox();await click([h.x+h.width*.43,h.y+h.height*.4]);
    if(options.reduce){
     const still=page.locator('.winter-holiday-burst.is-still');await still.waitFor({state:'visible',timeout:3000});
     const out=await still.evaluate(n=>[n.querySelectorAll('svg').length,getComputedStyle(n.querySelector('svg')).animationName]);
     assert.deepEqual(out,[1,'none']);list.push(['static',...out]);
    }else{
     await page.waitForTimeout(250);assert.equal(await burst.count(),0);list.push(['off']);
    }
   }
   let nav='';
   if(active&&!options.reduce&&route==='more'&&options.navigate){
    const control=page.locator('.more-container .stats-card').first();
    await control.waitFor({state:'visible'});if(mobile)await control.tap();else await control.click();
    await page.waitForURL(u=>u.hash!=='#/more');
    nav=new URL(page.url()).hash;
   }
   console.log(JSON.stringify({pass:true,engine,width,theme,route,...state,effects:list,nav}));
  }
 }finally{await ctx.close();}
};
async function checkLanding(b,base,engine){
 const ctx=await b.newContext({viewport:{width:390,height:900},isMobile:true,hasTouch:true});
 try{
  await ctx.route('**/*',r=>new URL(r.request().url()).origin===base?r.continue():r.abort());
  const page=await ctx.newPage(), requests=[];
  page.on('request',req=>{
    const u=new URL(req.url());
    if(u.origin===base && /^\/seasonal-pointer(?:-[\w-]+)?\.js$/.test(u.pathname))requests.push(u.pathname);
  });
  await page.goto(base+'/landing01.html?christmas=1',{waitUntil:'domcontentloaded'});
  assert.deepEqual([...new Set(requests)],['/seasonal-pointer-20261210-demo-overlap-r7.js'],'standalone landing must not fetch the old immutable script');
  await page.locator('#watch').tap();
  await page.locator('#film[open]').waitFor();
  const burst=page.locator('.winter-holiday-burst.is-global-festive');
  await burst.waitFor();
  assert.equal(await burst.evaluate(el=>el.dataset.input),'touch');
  console.log(JSON.stringify({pass:true,engine,landing:true,assets:requests,modal:'native opened'}));
 }finally{await ctx.close();}
}
(async()=>{
 const site=await serve(), old=process.env.HARK_MORE_BASELINE==='1';
 try{
  for(const [engine,launch] of (old?[['chromium',chromium]]:[['chromium',chromium],['webkit',webkit]])){
   if(process.env.HARK_MORE_ENGINE&&process.env.HARK_MORE_ENGINE!==engine)continue;
   const b=await launch.launch();try{
    if(old){
     await probe(b,site.base,engine,390,'dark',10,{active:false});
     await probe(b,site.base,engine,390,'dark',10,{force:'christmas=1',navigate:true});
    }else{
     if(process.env.HARK_MORE_ONLY_GATES!=='1')for(const w of [390,1440])for(const t of ['light','dark'])await probe(b,site.base,engine,w,t,10,{routes:['more','dashboard'],navigate:true});
     if(process.env.HARK_MORE_ONLY_GATES!=='1'){
       await probe(b,site.base,engine,390,'dark',10,{direct:true});
       await checkLanding(b,site.base,engine);
     }
     if(engine==='chromium'){
      for(const day of [9,27])await probe(b,site.base,engine,390,'dark',day,{active:false});
      await probe(b,site.base,engine,390,'dark',26);
      await probe(b,site.base,engine,390,'dark',10,{active:false,routeQuery:'?christmas=0'});
      await probe(b,site.base,engine,390,'dark',10,{reduce:true});
     }
    }
   }finally{await b.close();}
  }
 }finally{await site.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
