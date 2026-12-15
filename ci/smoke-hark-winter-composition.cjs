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
  const root = path.resolve('dist');
  const mime = { '.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.json':'application/json', '.svg':'image/svg+xml', '.png':'image/png' };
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
  const { fixtureEntrySearch, fixtureInitialTheme, fixtureLeadCard, ...browserOptions } = opts;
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
    if (endpoint === '/user/notice/fetch') { data = imports ? [] : [A,B]; servedNotices++; }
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
 ['phone-320',320,700,true], ['phone-375',375,812,true], ['phone-430',430,932,true],
 ['tablet-820',820,1180,false], ['desktop-1280',1280,900,false], ['desktop-1440',1440,900,false]
];
const version=process.env.WINTER_MATRIX_VERSION || 'candidate';
const captures=process.env.WINTER_MATRIX_CAPTURES;
const composition=(area,screen)=>{
  const props=['tree','cabin','sleigh','snowman'];
  const round=n=>+n.toFixed(2), a=area.getBoundingClientRect();
  const pick=k=>area.querySelector('.winter-scene-'+k);
  const outline=document.querySelector('.winter-snow-origin.is-christmas .winter-snow-fill');
  const len=outline.getTotalLength(),ctm=outline.getScreenCTM();
  const ridge=[];
  for(let i=0;i<=600;i++){
    const point=outline.getPointAtLength(len*i/600); if(point.x>=598)break;
    ridge.push(point.matrixTransform(ctm));
  }
  const ink = (svg) => {
    const projections=[];
    for(const el of svg.querySelectorAll('path,rect,circle,line,polyline,polygon,ellipse,text,use')){
      const css=getComputedStyle(el);
      if(css.display==='none'||css.visibility!=='visible'||Number(css.opacity)===0)continue;
      const fill=css.fill!=='none'&&Number(css.fillOpacity)>0 && el.tagName!=='line';
      const stroke=css.stroke!=='none'&&Number(css.strokeOpacity)>0;
      if(!fill&&!stroke)continue;
      const b=el.getBBox(),t=el.getScreenCTM();
      if(!t || (b.width===0&&b.height===0))continue;
      const half=stroke ? (parseFloat(css.strokeWidth)||0)*.5 : 0;
      // A conservative stroke envelope around visible SVG paths, excluding transparent viewBox margins.
      const padX=Math.hypot(t.a,t.c)*half,padY=Math.hypot(t.b,t.d)*half;
      for(const X of [b.x,b.x+b.width]) for(const Y of [b.y,b.y+b.height]){
        const p=new DOMPoint(X,Y).matrixTransform(t);
        projections.push([p.x-padX,p.y-padY],[p.x+padX,p.y+padY]);
      }
    }
    if(!projections.length)throw Error('no visible SVG geometry');
    const xs=projections.map(p=>p[0]),ys=projections.map(p=>p[1]);
    return {left:Math.min(...xs),right:Math.max(...xs),top:Math.min(...ys),bottom:Math.max(...ys)};
  };
  const points = ['cabin','sleigh','snowman'].map(k=>{
    const item=pick(k), css=getComputedStyle(item), r=item.getBoundingClientRect(), b=item.getBBox();
    const ctm=item.getScreenCTM();
    const p=(x,y)=>new DOMPoint(x,y).matrixTransform(ctm);
    const g=ink(item);
    const foot=p(b.x+b.width/2,b.y+b.height), ground=ridge.reduce((v,cur)=>Math.abs(cur.x-foot.x)<Math.abs(v.x-foot.x)?cur:v);
    return {k,left:r.left,right:r.right,width:round(r.width),height:round(r.height),paintLeft:g.left,
      paintRight:g.right,paintTop:g.top,paintBottom:g.bottom,inkWidth:round(g.right-g.left),inkHeight:round(g.bottom-g.top),delta:round(foot.y-ground.y),
      relativeCenter:round(((r.left+r.right)/2-a.left)*100/a.width),animation:css.animationName};
  });
  const wrap=area.closest('.winter-snow-cap-wrap');
  const layer=area.closest('.winter-snow-origin');
  const trees=[...area.querySelectorAll('.winter-scene-tree')].map(item=>{
    const r=item.getBoundingClientRect();
    return [r.left,r.right];
  });
  const closestHeader = [...document.querySelectorAll('.dashboard-container .welcome-card,.dashboard-container .header-card,.dashboard-container .alert-card')].map(e=>({className:e.className,y:e.getBoundingClientRect().y})).sort((a,b)=>a.y-b.y)[0];
  return {scene:{x:round(a.x),y:round(a.y),w:round(a.width)},points,trees,width:innerWidth,
    palette:getComputedStyle(layer).getPropertyValue('--ws-xmas-red').trim(),
    fits:document.documentElement.scrollWidth<=innerWidth+1,
    decorative: layer.getAttribute('aria-hidden')==='true'&&getComputedStyle(wrap).pointerEvents==='none',
    darkClass:document.documentElement.classList.contains('dark-theme'), closestHeader,
    viewport:screen};
};
(async()=>{
 const site=await serve();
 try {
 for(const [engine,launch] of [['chromium',chromium],['webkit',webkit]]){
  const br=await launch.launch();
  try{
   for(const [name,width,height,mobile] of sizes){
    for(const [theme,fixtureLeadCard] of ['light','dark'].flatMap(theme=>(width===320?['','header-card','alert-card']:['']).map(lead=>[theme,lead]))){
     const [ctx,page]=await open(br,site.base,{fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,fixtureLeadCard,viewport:{width,height},hasTouch:mobile,isMobile:mobile,colorScheme:theme,reducedMotion:'reduce'},true);
     try{
      await page.waitForURL(/#\/dashboard/);
      await page.waitForFunction((dark)=>document.documentElement.classList.contains('dark-theme')===dark,theme==='dark');
      const scenery=page.locator('.winter-snow-origin.is-christmas .winter-snow-scenery');
      await scenery.locator('.winter-scene-sleigh').waitFor({state:'visible'});
      await page.waitForFunction(()=>{
        const area=document.querySelector('.winter-snow-origin.is-active .winter-snow-scenery');
        if(!area || area.getBoundingClientRect().width<=220) {window.__winterStableFrames=0;return false;}
        window.__winterStableFrames=window.__winterLastElement===area? (window.__winterStableFrames||0)+1:0;
        window.__winterLastElement=area;
        return window.__winterStableFrames>=3;
      });
      const x=await scenery.evaluate(composition,name);
      const [c,s,m]=x.points;
      if(fixtureLeadCard) assert(x.closestHeader?.className.split(' ').includes(fixtureLeadCard),JSON.stringify(x.closestHeader));
      const gap=[+(s.paintLeft-c.paintRight).toFixed(2),+(m.paintLeft-s.paintRight).toFixed(2)];
      const checks=version==='baseline'?false:true;
      if(checks){
        assert.deepEqual([x.darkClass,x.palette],[theme==='dark',theme==='dark'?'#c16872':'#a84b53']);
        assert(x.decorative&&x.fits&&x.closestHeader,'must render on original dashboard, without overflow or intercepting clicks');
        // Independent check against the exact currently shipped CSS and its measured path envelope.
        // These are the prior version's measurements, not computed from the new SVG's outer width.
        const w=x.scene.w;
        const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
        const before=mobile ? [clamp(.105*w,32,40),clamp(.26*w,76,102),clamp(.071*w,22,27)] :
          [clamp(.08*w,42,55),clamp(.20*w,84,130),clamp(.048*w,25,31)];
        const inkWidthFactor=[.860,.932,.846],inkHeightFactor=[.619,.282,.927];
        for(const [i,prop] of x.points.entries()){
          const movement=[prop.width/before[i],prop.inkWidth/(before[i]*inkWidthFactor[i]),prop.inkHeight/(before[i]*inkHeightFactor[i])];
          assert(movement.every(value=>value>=.78&&value<=.9),
            'each actual subject must visibly shrink on both axes without becoming unreadable: '+JSON.stringify({prop,movement,before,w,name,theme}));
        }
        assert(c.width*1.75<s.width && m.width<c.width*.82,'sleigh leads; cabin bigger than snowman');
        assert(c.height<m.height*1.75 && s.height<m.height*1.3, 'avoid oversized character beside the snowman');
        assert(gap.every(n=>n>=9),'painted props need separated silhouettes: '+JSON.stringify(gap));
        assert(x.points.every(v=>v.delta>=-1.75 && v.delta<=4.5 && v.paintBottom<=x.closestHeader.y+3&&v.paintTop>=0),
          'feet and original content clearance '+JSON.stringify({engine,name,theme,scene:x.scene,card:x.closestHeader,points:x.points}));
        assert(x.points.every(v=>v.paintLeft>=16&&v.paintRight<=width-16),'conservative narrow-device viewport safe-edge clearance exceeded');
        assert.equal(s.animation,'none');
      }
      if(checks && mobile){
        const telemetry=await scenery.evaluate(async (area)=>{
          const target=[...document.querySelectorAll('.dashboard-container .welcome-card,.dashboard-container .header-card,.dashboard-container .alert-card')]
            .sort((a,b)=>a.getBoundingClientRect().top-b.getBoundingClientRect().top)[0];
          const anchor=area.closest('.winter-snow-origin');
          if (!target || anchor.parentElement!==target) throw Error('mobile scene not bound to the real card');
          const stamp=()=>({card:target.getBoundingClientRect().y,scene:area.getBoundingClientRect().y,
            candidates:[...document.querySelectorAll('.dashboard-container .welcome-card,.dashboard-container .header-card,.dashboard-container .alert-card')]
              .map(el=>({className:el.className,y:el.getBoundingClientRect().y,height:el.getBoundingClientRect().height,transform:getComputedStyle(el).transform,translate:getComputedStyle(el).translate})),scroll:window.scrollY});
          const frames=[];
          const base=stamp(), oldTranslate=target.style.translate, oldTransition=target.style.transition;
          target.style.transition='none';
          try {
            // Pure translation moves the card without resizing it. Read the very first
            // layout and next two painted frames; do not give observers time to catch up.
            for(const dy of [-8, 4, 0]) {
              target.style.translate='0 '+dy+'px';
              const immediate=stamp();
              const after=await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(stamp()))));
              frames.push({dy,immediate,after});
            }
          } finally {
            target.style.translate=oldTranslate;
            target.style.transition=oldTransition;
          }
          return {base,frames};
        });
        for(const {dy,immediate,after} of telemetry.frames) for(const stamp of [immediate,after]){
          assert(Math.abs(stamp.card-telemetry.base.card-dy)<=.25 &&
            Math.abs((stamp.scene-stamp.card)-(telemetry.base.scene-telemetry.base.card))<=.25,
            'mobile Christmas card/scene moved independently '+JSON.stringify({engine,name,theme,telemetry}));
        }
        console.log('[HARK WINTER NARROW FOLLOW PASS]',JSON.stringify({engine,name,theme,telemetry}));
      }
      if(captures&&!online&&!fixtureLeadCard){
        const top=Math.max(0,Math.floor(Math.min(...x.points.map(v=>v.paintTop))-16));
        const clip={x:Math.max(0,Math.floor(x.scene.x)-3), y:top, width:Math.min(width-Math.max(0,Math.floor(x.scene.x)-3),Math.ceil(x.scene.w)+6),height:Math.min(height-top,Math.round(x.scene.y-top+48))};
        await page.screenshot({ path:path.join(captures,version+'-'+engine+'-'+name+'-'+theme+'.png'), clip, animations:'disabled'});
      }
      console.log(fixtureLeadCard?'[HARK WINTER PRECEDING CARD PASS]':'[HARK WINTER COMPOSITION PASS]',JSON.stringify({engine,name,theme,fixtureLeadCard,mode:online?'online':version,scene:x.scene,props:x.points.map(v=>[v.k,v.width,v.height,v.relativeCenter,v.delta,v.inkWidth,v.inkHeight]),gap,decorative:x.decorative,cssViewport:x.width,anchor:x.closestHeader?.className,viewportSafe:Math.round(Math.min(c.paintLeft,width-m.paintRight))}));
     }finally{await ctx.close();}
    }
   }
  }finally{await br.close();}
 }
 }finally{await site.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
