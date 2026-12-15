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
  const { fixtureEntrySearch, fixtureInitialTheme, fixtureLeadCard, fixtureInline, fixtureEditorial, fixtureArticleLong, ...browserOptions } = opts;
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
 ['phone-320',320,700,true], ['phone-375',375,812,true], ['phone-390',390,844,true], ['phone-430',430,932,true],
 ['tablet-820',820,1180,false], ['desktop-1280',1280,900,false], ['desktop-1440',1440,900,false], ['desktop-1920',1920,1080,false]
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
async function holidayPointerMatrix(br,base,engine){
  const pointsFor=(root)=>{
    const r=k=>root.querySelector('.winter-scene-'+k).getBoundingClientRect();
    const center=b=>[b.left+b.width*.5,b.top+b.height*.48];
    const c=r('cabin'),s=r('sleigh'),m=r('snowman'),t=r('tree');
    const card=document.querySelector('.dashboard-container .welcome-card').getBoundingClientRect();
    const strip=root.querySelector('.winter-snow-scenery').getBoundingClientRect();
    return {
      tree:t.width ? center(t) : null, cabin:center(c), sleigh:center(s), snowman:center(m),
      gapRight:[(s.right+m.left)*.5,s.top+s.height*.49],
      gap:[(c.right+s.left)*.5,s.top+s.height*.49],
      ridge:[(c.right+s.left)*.5,Math.min(card.top+2,strip.top+5)],
      outside:[card.left+card.width*.55,card.top+32],
    };
  };
  for(const [name,width,height,mobile] of sizes) for(const theme of ['light','dark']){
    const [ctx,page]=await open(br,base,{fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,viewport:{width,height},
      hasTouch:mobile,isMobile:mobile,deviceScaleFactor:1,colorScheme:theme,reducedMotion:'no-preference'},true);
    const active=page.locator('.winter-snow-origin.is-active.is-christmas');
    try{
      await active.locator('.winter-scene-sleigh').waitFor({state:'visible'});
      // Let the test login toast naturally dismiss. Do not click its close
      // button while it is already animating out in WebKit, or remove DOM.
      await page.waitForFunction(()=>![...document.querySelectorAll('.toast')].some(e=>Number(getComputedStyle(e).opacity)>.01&&e.getBoundingClientRect().height>0),undefined,{timeout:10000});
      const points=await active.evaluate(pointsFor);
      const click=([x,y])=>mobile?page.touchscreen.tap(x,y):page.mouse.click(x,y);
      const burst=active.locator('.winter-holiday-burst');
      await active.evaluate(root=>{
        window.__winterPointerProof={total:0,protect:0,stamp:0,items:[],contacts:[]};
        for(const type of ['pointerdown','pointerup','pointercancel','contextmenu','scroll']){
          document.addEventListener(type,e=>{
            if(window.__winterPointerProof.contacts.length>80)window.__winterPointerProof.contacts.shift();
            window.__winterPointerProof.contacts.push([type,e.clientX??null,e.clientY??null,e.isTrusted,e.target?.classList?.value??null]);
          },{capture:true,passive:true});
        }
        const state=window.__winterPointerProof;
        window.__winterPointerTapEvents=new MutationObserver(records=>{
          for(const rec of records) for(const n of rec.addedNodes) if(n.nodeType===1&&n.matches('.winter-holiday-burst')){
            state.total++;state.stamp=performance.now();
            state.items=[...n.querySelectorAll('svg')].map(svg=>({
              kind:svg.getAttribute('class'),pointer:getComputedStyle(svg).pointerEvents,aria:svg.getAttribute('aria-hidden')
            }));
          }
        });
        window.__winterPointerTapEvents.observe(root,{childList:true,subtree:true});
      });
      const scope=await active.evaluate(e=>{
        const art=e.querySelector('.winter-snow-scenery');
        return {pick:[...art.querySelectorAll('.winter-scene-tree,.winter-scene-cabin,.winter-scene-sleigh,.winter-scene-snowman')]
          .filter(n=>n.getBoundingClientRect().width>0)
          .map(n=>[n.classList[0],Number(getComputedStyle(n).opacity),!!n.closest('.is-forest-right')]), pointer:getComputedStyle(art).pointerEvents,
          aria:e.getAttribute('aria-hidden')};
      });
      assert.equal(scope.pointer,'none');assert.equal(scope.aria,'true');
      const weight={'winter-scene-cabin':.86,'winter-scene-sleigh':1,'winter-scene-snowman':.83};
      assert.equal(scope.pick.length,width<=480?3:4,'three separate phone subjects and one tree on wider screens');
      assert(scope.pick.every(([kind,a,far])=>!far&&Math.abs(a-(kind==='winter-scene-tree'?.66:weight[kind]))<.001),
        'sleigh stays at full contrast while the real forest and snowman recede: '+JSON.stringify(scope.pick));
      // Real fixed underlying button clipped to the selected gap + a neighboring
      // non-button banner fixture; both must receive trusted clicks without art.
      for(const protectedKind of ['button','banner']){
        const [x,y]=points.gap;
        await page.evaluate(({x,y,protectedKind})=>{
          const el=document.createElement(protectedKind==='button'?'button':'aside');
          el.id='winter-pointer-protected-probe';
          if(protectedKind==='banner') el.setAttribute('role','banner');
          el.style.cssText='position:fixed;z-index:9000;width:26px;height:22px;opacity:.06;left:'+(x-13)+'px;top:'+(y-11)+'px';
          el.addEventListener('click',ev=>{if(ev.isTrusted) window.__winterPointerProof.protect++;});
          document.body.append(el);
        },{x,y,protectedKind});
        // Cross the compositor boundary before injecting the trusted input.
        // Without this, WebKit may still click yesterday's hit-test tree
        // immediately after we append this test-only fixed layer.
        await page.waitForFunction(({x,y})=>{
          const probe=document.getElementById('winter-pointer-protected-probe');
          return probe&&document.elementFromPoint(x,y)?.closest('#winter-pointer-protected-probe')===probe;
        },{x,y},{timeout:4500});
        await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))));
        await click(points.gap);
        try{
          await page.waitForFunction(n=>window.__winterPointerProof.protect===n,protectedKind==='button'?1:2,{timeout:3800});
        }catch(error){
          const state=await page.evaluate(({x,y})=>({
            hit:document.elementFromPoint(x,y)?.outerHTML.slice(0,320),
            rect:document.getElementById('winter-pointer-protected-probe')?.getBoundingClientRect().toJSON(),
            protect:window.__winterPointerProof.protect,total:window.__winterPointerProof.total,
            contacts:window.__winterPointerProof.contacts.slice(-4)
          }),{x,y});
          throw new Error('trusted protected control missed: '+JSON.stringify({engine,name,theme,protectedKind,state}),{cause:error});
        }
        assert.equal(await page.evaluate(()=>window.__winterPointerProof.total),0);
        await page.locator('#winter-pointer-protected-probe').evaluate(e=>e.remove());
      }
      const originalCheckIn=page.locator('.dashboard-container .welcome-card .checkin-btn');
      if(await originalCheckIn.count()){
        await originalCheckIn.evaluate(e=>e.addEventListener('click',v=>{if(v.isTrusted)window.__winterPointerProof.checkIn=(window.__winterPointerProof.checkIn??0)+1;}));
        if(mobile) await originalCheckIn.tap();else await originalCheckIn.click();
        await page.waitForFunction(()=>window.__winterPointerProof.checkIn===1);
        assert.equal(await page.evaluate(()=>window.__winterPointerProof.total),0);
        const after=page.locator('.toast.toast-show .toast-close button').first();
        if(await after.isVisible()) await after.click();
      }
      if(width===320||width===1280){
        await page.evaluate(()=>{
          const d=document.createElement('dialog');
          d.id='winter-open-dialog-probe';
          document.body.append(d);d.showModal();
        });
        await click(points.gap);
        assert.equal(await page.evaluate(()=>window.__winterPointerProof.total),0);
        await page.locator('#winter-open-dialog-probe').evaluate(d=>{d.close();d.remove();});
      }
      if(!mobile){
        const [x,y]=points.gap;
        await page.mouse.move(x,y);await page.mouse.down();await page.mouse.move(x+20,y,{steps:3});
        await page.mouse.move(x,y,{steps:2});await page.mouse.up();
      } else if(engine==='chromium'){
        const cdp=await ctx.newCDPSession(page);const [x,y]=points.gap;
        try{
          await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y,id:1}]});
          await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x+20,y,id:1}]});
          await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x,y,id:1}]});
          await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
        }finally{await cdp.detach();}
      }
      assert.equal(await page.evaluate(()=>window.__winterPointerProof.total),0,'drag protection');
      await click(points.outside);
      assert.equal(await page.evaluate(()=>window.__winterPointerProof.total),0,'ordinary card body triggered the decoration');
      if((engine==='chromium'&&width===320&&theme==='light')||(width===1440&&theme==='light')){
        const spacer=await page.evaluateHandle(()=>{
          const e=document.createElement('div');e.style.cssText='height:1000px;pointer-events:none';
          e.setAttribute('aria-hidden','true');document.body.append(e);return e;
        });
        const [x,y]=points.gap;
        let cdp;
        try{
          if(mobile){
            cdp=await ctx.newCDPSession(page);
            await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y,id:2}]});
          }else{await page.mouse.move(x,y);await page.mouse.down();}
          const result=await page.evaluate(async()=>{
            const get=()=>Math.max(window.scrollY,document.body.scrollTop,document.documentElement.scrollTop);
            const before=get();
            let trusted=false;
            const scroll=e=>{trusted ||= e.isTrusted;};
            document.addEventListener('scroll',scroll,{capture:true,passive:true});
            window.scrollTo({top:before+48,behavior:'instant'});
            document.body.scrollTo({top:before+48,behavior:'instant'});
            await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
            const after=get();
            window.scrollTo({top:before,behavior:'instant'});
            document.body.scrollTo({top:before,behavior:'instant'});
            await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
            document.removeEventListener('scroll',scroll,true);
            return {before,after,trusted};
          });
          if(cdp)await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});else await page.mouse.up();
          assert(result.trusted&&result.after>=result.before+24,JSON.stringify({engine,width,scroll:result}));
          assert.equal(await page.evaluate(()=>window.__winterPointerProof.total),0,'scrolling during a press must cancel even after the page returns to the same pixel');
          console.log('[HARK WINTER REAL SCROLL PASS]',JSON.stringify({engine,width,theme,...result}));
        }finally{if(cdp)await cdp.detach();await spacer.evaluate(n=>n.remove());}
      }
      // Each view gets a real peripheral tap. At narrow/desktop extremes
      // cover every figure and the open snow between them in both themes.
      const names=width===320||width>=1440 ? ['tree','cabin','gap','gapRight','snowman','sleigh','ridge'].filter(k=>points[k]) : [theme==='light'?'gap':'gapRight'];
      const tested=[];
      for(const id of names){
        const stamp=await page.evaluate(()=>window.__winterPointerProof.stamp);
        if(stamp) await page.waitForFunction(()=>performance.now()-window.__winterPointerProof.stamp>750);
        const [x,y]=points[id];
        const underlying=await page.evaluate(([x,y])=>{
          const hit=document.elementFromPoint(x,y);
          return hit&&!hit.closest('a,button,nav,dialog,.toast,[role=banner],[data-winter-ignore]');
        },[x,y]);
        assert(underlying,'measured decorative point is shielded by a real element: '+JSON.stringify({engine,width,theme,id,x,y}));
        const count=await page.evaluate(()=>window.__winterPointerProof.total);
        await click(points[id]);
        try{await page.waitForFunction(n=>window.__winterPointerProof.total===n,count+1,{timeout:2200});}catch(error){
          const state=await active.evaluate(r=>({
            observed:window.__winterPointerProof.total, recent:window.__winterPointerProof.contacts.slice(-15),
            classes:r.classList.value,prefersReduced:matchMedia('(prefers-reduced-motion: reduce)').matches,
            card:document.querySelector('.dashboard-container .welcome-card').getBoundingClientRect().toJSON(),
            scene:r.querySelector('.winter-snow-scenery').getBoundingClientRect().toJSON(),
            visibility:document.visibilityState,windowScroll:window.scrollY
          }));
          throw new Error('trusted snow tap did not yield one batch: '+JSON.stringify({engine,width,theme,id,x,y,expected:count+1,state}),{cause:error});
        }
        const painted=await page.waitForFunction(()=>{
          const lb=document.querySelector('.winter-holiday-burst');
          if(!lb)return false;
          const clip=lb.getBoundingClientRect();
          const icons=[...lb.querySelectorAll('svg')];
          const visible=icons.filter(x=>{const r=x.getBoundingClientRect();
            return Number(getComputedStyle(x).opacity)>.4&&Math.min(r.bottom,clip.bottom)-Math.max(r.top,clip.top)>3&&
              Math.min(r.right,clip.right)-Math.max(r.left,clip.left)>3;});
          return visible.length>=2 ? visible.length : false;
        },undefined,{timeout:2000});
        const icons=await page.evaluate(()=>window.__winterPointerProof.items);
        assert.equal(icons.length,mobile?4:5);
        assert.deepEqual([...new Set(icons.map(x=>x.kind))].sort(),['is-cane','is-flake','is-sock']);
        assert(icons.every(x=>x.pointer==='none'&&x.aria==='true'));
        tested.push([id,await painted.jsonValue()]);
        if(!online && process.env.WINTER_TAP_CAPTURE && id==='gap' && (width===320||width===1440)){
          const crop=await page.evaluate(()=>{
            const s=document.querySelector('.winter-snow-scenery').getBoundingClientRect();
            const x=Math.max(0,Math.floor(s.x)-4),y=Math.max(0,Math.floor(s.y)-70);
            return {x,y,width:Math.min(innerWidth-x,Math.ceil(s.width)+8),height:Math.min(74,innerHeight-y)};
          });
          await page.screenshot({path:path.join(process.env.WINTER_TAP_CAPTURE,'tap-scene-'+engine+'-'+width+'-'+theme+'.png'),clip:crop});
        }
      }
      if(width===1920){
        const frames=[],samplerMisses=[];
        // Use separate trusted clicks for each observation time: at 1920px
        // a compositor may not draw four distinct frames within one short
        // effect. Never reuse a frame or choose it by visibility.
        for(const ms of [80,160,250,400]){
          let observed=null;
          for(let attempt=0;attempt<3&&!observed;attempt++){
            const seq=await page.evaluate(()=>window.__winterPointerProof.total);
            await page.waitForFunction(()=>performance.now()-window.__winterPointerProof.stamp>=480);
            await page.evaluate(({expected,ms})=>{
              const state=window.__winterPointerProof, started=performance.now();
              state.capture={frame:null,missed:null};
              let previous=null;
              const limit=ms===400?50:120;
              function tick(){
                const elapsed=performance.now()-state.stamp;
                if(performance.now()-started>2500){state.capture.missed='frame deadline';return;}
                if(state.total===expected){
                  const el=document.querySelector('.winter-holiday-burst');
                  let current=null;
                  if(el){
                    const clip=el.getBoundingClientRect();
                    const visible=[...el.querySelectorAll('svg,.winter-holiday-touch-mark')].map(n=>{
                      const s=getComputedStyle(n), r=n.getBoundingClientRect();
                      return {name:n.getAttribute('class'),opacity:Number(s.opacity),
                        pixels:Math.max(0,Math.min(clip.bottom,r.bottom)-Math.max(clip.top,r.top))*Math.max(0,Math.min(clip.right,r.right)-Math.max(clip.left,r.left))};
                    });
                    current={ms,time:elapsed,visible};
                  }
                  if(elapsed>=ms){
                    const closest=[previous,current].filter(x=>x&&Math.abs(x.time-ms)<=limit)
                      .sort((a,b)=>Math.abs(a.time-ms)-Math.abs(b.time-ms))[0];
                    if(closest)state.capture.frame=closest;
                    else state.capture.missed=JSON.stringify({ms,previous:previous?.time,actual:elapsed,limit});
                    return;
                  }
                  previous=current;
                }
                requestAnimationFrame(tick);
              }
              requestAnimationFrame(tick);
            },{expected:seq+1,ms});
            await click(points.gap);
            await page.waitForFunction(n=>window.__winterPointerProof.total===n,seq+1,{timeout:2200});
            assert.equal(await burst.count(),1,'retrigger replaced rather than layered');
            const capture=await page.waitForFunction(()=>{
              const c=window.__winterPointerProof.capture;
              return c?.frame||c?.missed ? c : false;
            },undefined,{timeout:2700}).then(x=>x.jsonValue());
            if(capture.frame){
              assert(capture.frame.visible.some(v=>v.opacity>.24&&v.pixels>9),
                'visible snowstrip feedback failed at '+ms+'ms '+JSON.stringify({engine,width,theme,frame:capture.frame}));
              observed=capture.frame;
            }else{
              samplerMisses.push(capture.missed);
              console.log('[HARK 1920 FRAME SAMPLER MISS]',JSON.stringify({engine,theme,ms,attempt:attempt+1,miss:capture.missed}));
            }
          }
          assert(observed,'browser did not sample a timed animation frame: '+JSON.stringify({engine,width,theme,ms,samplerMisses}));
          frames.push(observed);
        }
        const heldStart=await page.evaluate(()=>window.__winterPointerProof.total);
        await page.waitForFunction(()=>performance.now()-window.__winterPointerProof.stamp>760);
        await page.mouse.move(...points.gap);await page.mouse.down();await page.waitForTimeout(700);await page.mouse.up();
        await page.waitForFunction(n=>window.__winterPointerProof.total===n,heldStart+1,{timeout:2200});
        console.log('[HARK 1920 WINTER FEEDBACK PASS]',JSON.stringify({engine,theme,frames,protected:true,retrigger:true,hold:700,samplerMisses}));
      }
      await page.emulateMedia({reducedMotion:'reduce'});
      await burst.waitFor({state:'detached',timeout:1300});
      await page.waitForFunction(()=>performance.now()-window.__winterPointerProof.stamp>350);
      const count=await page.evaluate(()=>window.__winterPointerProof.total);
      await page.waitForFunction(()=>matchMedia('(prefers-reduced-motion: reduce)').matches&&!!document.querySelector('.winter-snow-origin.is-christmas.is-paused'));
      await click(points.gap);
      await active.locator('.winter-holiday-burst.is-still .winter-holiday-touch-mark').waitFor({state:'visible'});
      assert.equal(await page.evaluate(()=>window.__winterPointerProof.total),count+1,'reduced-motion tap must give a stationary visual cue');
      const still=await burst.evaluate(e=>[...e.querySelectorAll('svg,.winter-holiday-touch-mark')].map(x=>
        [getComputedStyle(x).animationName,Number(getComputedStyle(x).opacity),getComputedStyle(x).pointerEvents]));
      assert(still.length===2&&still.every(x=>x[0]==='none'&&x[1]>.9&&x[2]==='none'));
      await burst.waitFor({state:'detached',timeout:1600});
      console.log('[HARK WINTER FULL-STRIP INPUT PASS]',JSON.stringify({engine,name,theme,width,input:mobile?'trusted-touchscreen.tap':'mouse',
        tested,controls:true,banner:true,reduced:true,dialog:width===320||width===1280?true:'covered-other-width',drag:mobile&&engine==='webkit'?'covered-guard-only-in-notice-suite':'native'}));
    } finally {await ctx.close();}
  }
}
async function verifyWideNoticeHover(br,base,engine){
  for(const theme of ['light','dark']){
    for(const inline of [false]){
      const [ctx,p]=await open(br,base,{fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,fixtureInline:inline,
        viewport:{width:1920,height:1080},deviceScaleFactor:1,colorScheme:theme,reducedMotion:'no-preference'},inline);
      try{
        const target=inline?p.locator('.dashboard-container .notice-card'):p.locator('dialog[open] .notice-stack-card-0');
        await target.waitFor({state:'visible'});
        const toast=p.locator('.toast.toast-show .toast-close button').first();
        if(inline&&await toast.isVisible())await toast.click();
        if(inline)await target.scrollIntoViewIfNeeded();
        const box=await target.boundingBox();
        assert(box && box.height>75 && box.width>110);
        const left=[box.x+box.width*.29,box.y+box.height*.26],right=[box.x+box.width*.73,box.y+box.height*.35];
        const marker=inline?'data-inline-tilt':'data-notice-hover';
        const look=(side)=>p.waitForFunction(({marker,inline,side})=>{
          const el=document.querySelector(inline?'.dashboard-container .notice-card':'dialog[open] .notice-stack-card-0');
          if(!el?.hasAttribute(marker)) return false;
          const css=getComputedStyle(el), l=el.querySelector('.hark-inline-notice-gloss');
          const g=parseFloat(css.getPropertyValue(inline?'--hark-inline-notice-gloss-x':'--notice-gloss-x'));
          const a=Math.abs(parseFloat(css.getPropertyValue(inline?'--hark-inline-notice-ry':'--notice-ry')));
          const matrix=new DOMMatrixReadOnly(css.transform==='none'?undefined:css.transform);
          if(matrix.is2D || matrix.m13*side > -.025) return false;
          const opacity=Number(l?getComputedStyle(l).opacity:getComputedStyle(el,'::before').opacity);
          if((g-50)*side<8 || a<2.6 || opacity<.50) return false;
          return {angle:a,gloss:g,opacity,r:css.rotate,transform:css.transform,w:el.offsetWidth,h:el.offsetHeight};
        },{marker,inline,side},{timeout:3800}).then(x=>x.jsonValue());
        await p.mouse.move(...left,{steps:10});
        const first=await look(-1);
        await p.mouse.move(...right,{steps:12});
        const second=await look(1);
        assert.deepEqual([first.w,first.h],[second.w,second.h],'tilt may not affect layout size');
        assert.equal(await p.locator('dialog[open].notice-modal-layer').count(),0,'pointer sweep must not open details');
        await p.emulateMedia({reducedMotion:'reduce'});
        await p.mouse.move(...left,{steps:6});
        await p.waitForFunction(inline=>{
          const e=document.querySelector(inline?'.notice-card':'dialog[open] .notice-stack-card-0');
          const mark=e?.querySelector('.hark-inline-notice-gloss');
          const c=e&&getComputedStyle(e), o=inline?getComputedStyle(mark).opacity:getComputedStyle(e,'::before').opacity;
          if(!e||Number(o)>.02)return false;
          return inline ? new DOMMatrixReadOnly(c.transform==='none'?undefined:c.transform).is2D
            : (parseFloat(c.getPropertyValue('--notice-rx'))===0&&parseFloat(c.getPropertyValue('--notice-ry'))===0);
        },inline);
        if(inline){
          await target.locator('.btn-notice').nth(1).click();
          await p.locator('dialog[open].notice-modal-layer').waitFor({state:'visible'});
        }
        console.log('[HARK 1920 NOTICE HOVER PASS]',JSON.stringify({engine,theme,surface:inline?'dashboard-inline':'popup-stack',first,second,reduced:true,details:inline?'opened-by-actual-button':'no-accidental-open'}));
      }finally{await ctx.close();}
    }
  }
}


async function verifyPopupScope(br,base,engine){
 const baseline=false,compareOnly=false;
 const capture=!online&&process.env.POPUP_SHOTS;
 const inputs=sizes;
 const settleToast=p=>p.waitForFunction(()=>![...document.querySelectorAll('.toast')].some(e=>Number(getComputedStyle(e).opacity)>.01&&e.getBoundingClientRect().height>0),undefined,{timeout:10000});
 const picture=(p,loc,role,theme,width,height)=>!capture?Promise.resolve():loc.boundingBox().then(r=>{
   assert(r,'missing real viewport subject');
   const pad=role==='popup-stack' ? 14 : 6;
   const x=Math.max(0,Math.floor(r.x)-pad),y=Math.max(0,Math.floor(r.y)-pad);
   return p.screenshot({path:path.join(capture,engine+'-'+width+'-'+theme+'-'+role+'.png'),
     clip:{x,y,width:Math.min(width-x,Math.ceil(r.width+2*pad)),height:Math.min(height-y,Math.ceil(r.height+2*pad))},animations:'allow'});
 });
 for(const [name,width,height,mobile] of inputs)for(const theme of ['light','dark']){
  const opts={fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,fixtureEditorial:compareOnly,
    viewport:{width,height},isMobile:mobile,hasTouch:mobile,deviceScaleFactor:1,colorScheme:theme,reducedMotion:'no-preference'};
  const [plain,app]=await open(br,base,{...opts,fixtureInline:true},true);
  let permanent;
  try{
   await settleToast(app);
   const card=app.locator('.dashboard-container .notice-card');
   await card.locator('.btn-notice').last().waitFor({state:'visible'});
   await card.scrollIntoViewIfNeeded();
   await card.evaluate(el=>Promise.all(el.getAnimations().map(a=>a.finished.catch(()=>{}))));
   const rect=await card.boundingBox();
   if(!mobile){
    await app.mouse.move(rect.x+rect.width*.24,rect.y+rect.height*.28,{steps:4});
    await app.mouse.move(rect.x+rect.width*.76,rect.y+rect.height*.33,{steps:10});
    await app.waitForTimeout(170);
   }
   permanent=await card.evaluate(n=>{
     const css=getComputedStyle(n), panel=n.querySelector('.notice-item');
     const t=new DOMMatrixReadOnly(css.transform==='none'?undefined:css.transform);
     return {tiltOwned:n.matches('[data-inline-tilt],.hark-inline-notice-face')||!!n.querySelector('.hark-inline-notice-gloss'),
       is2D:t.is2D,cardHeight:n.offsetHeight,insetFill:getComputedStyle(panel).backgroundColor,
       insetPad:parseFloat(getComputedStyle(panel).paddingInlineStart),
       controls:[...n.querySelectorAll('.btn-notice')].map(b=>({bg:getComputedStyle(b).backgroundColor,
        width:b.getBoundingClientRect().width,height:b.getBoundingClientRect().height,disabled:b.disabled}))};
   });
   if(!baseline){
    assert(!permanent.tiltOwned && permanent.is2D,'permanent notice must not own tilt: '+JSON.stringify({engine,name,theme,permanent}));
    assert(permanent.insetFill!=='rgba(0, 0, 0, 0)'&&permanent.insetPad===18&&permanent.controls.length===3,
      'original permanent notice surface is restored');
    assert(permanent.controls.every(b=>b.bg!=='rgba(0, 0, 0, 0)'&&b.width>=44&&b.height>=44),
      'permanent card uses original filled large controls');
    assert(permanent.controls[0].disabled&&!permanent.controls[1].disabled&&!permanent.controls[2].disabled);
    if(width<=470)assert(permanent.controls[1].width>permanent.controls[0].width*1.8,
      'permanent card must keep prior full-width primary button / pager row');
   }
   if(capture&&!mobile){await app.mouse.move(4,4);await app.waitForTimeout(180);}
   await picture(app,card,'permanent',theme,width,height);
   const b=card.locator('.btn-notice').nth(1);
   if(mobile)await b.tap();else{await b.focus();await app.keyboard.press('Enter');}
   const modal=app.locator('dialog[open].notice-modal-layer .notice-modal');
   await modal.waitFor({state:'visible'});
   await app.keyboard.press('Escape');
   await modal.waitFor({state:'hidden'});
  }finally{await plain.close();}
  const [deck,p]=await open(br,base,opts,false);
  try{
   const stack=p.locator('dialog[open].notice-stack-layer .notice-stack');
   const cards=stack.locator('.notice-stack-card');
   await cards.last().waitFor({state:'visible'});
   assert.equal(await cards.count(),2,'keep two cards in original order');
   assert.deepEqual(await cards.evaluateAll(es=>es.map(e=>e.classList.contains('notice-stack-card-0')?0:1)),[0,1]);
   await p.mouse.move(4,4);
   await p.waitForTimeout(300);
   const deckShape=await cards.evaluateAll(es=>es.map(n=>{
    const r=n.getBoundingClientRect();
    const a=n.querySelector('.notice-stack-media');
    const title=n.querySelector('.notice-stack-title');
    return {rect:[r.x,r.y,r.width,r.height],faceHeight:n.offsetHeight,heroHeight:a.offsetHeight,ctatext:n.querySelector('.notice-stack-read')?.textContent.trim(),
      surface:getComputedStyle(a).backgroundColor,focusable:n.tabIndex===0,native:n.tagName==='BUTTON',titlePx:parseFloat(getComputedStyle(title).fontSize)};
   }));
   if(!baseline)assert(deckShape.every(o=>o.native&&o.focusable&&o.ctatext&&o.heroHeight<=36&&o.titlePx>=14&&o.faceHeight>=132&&o.faceHeight<=174&&o.rect[0]>=4&&o.rect[0]+o.rect[2]<=width-4),
    'compact popup stack has legible native cards and safe viewport: '+JSON.stringify({engine,name,theme,deckShape}));
   await picture(p,stack,'popup-stack',theme,width,height);
   const first=cards.first();
   if(mobile)await first.tap();else{await first.focus();await p.keyboard.press('Enter');}
   const modal=p.locator('dialog[open].notice-modal-layer .notice-modal');
   await modal.waitFor({state:'visible'});
   await modal.evaluate(el=>Promise.allSettled([...el.getAnimations(),...el.parentElement.getAnimations()].map(a=>a.finished)));
   const dialog=await modal.evaluate(m=>{
     const b=m.getBoundingClientRect(), head=m.querySelector('.popup-title'), date=m.querySelector('.notice-modal-date');
     const x=m.querySelector('.popup-close-btn'),cta=m.querySelector('.popup-action-btn');
     const rc=cta.getBoundingClientRect(),rx=x.getBoundingClientRect(),body=m.querySelector('.notice-modal-content');
     return {x:b.x,y:b.y,w:b.width,h:b.height,title:head.textContent.trim(),label:m.parentElement.getAttribute('aria-labelledby'),
       titleId:head.id,date:date?.textContent.trim()??null,close:[rx.width,rx.height],cta:[rc.width,rc.height,cta.type],
       bodyOverflow:getComputedStyle(body).overflowY,headingPx:parseFloat(getComputedStyle(head).fontSize),ctaBG:getComputedStyle(cta).backgroundColor};
   });
   if(!baseline){
    assert(dialog.label&&dialog.label===dialog.titleId&&dialog.date&&dialog.headingPx>=17&&dialog.title&&dialog.bodyOverflow==='auto',
     'label/date/scroll of the opened announcement details: '+JSON.stringify({engine,name,theme,dialog}));
    assert(dialog.close.every(n=>n>=44)&&dialog.cta[0]>=44&&dialog.cta[1]>=44&&dialog.cta[2]==='button','open and close targets remain 44px');
    assert(dialog.ctaBG===(theme==='dark'?'rgb(185, 214, 237)':'rgb(40, 76, 104)'),
     'primary action follows the explicit day/night palette: '+JSON.stringify({engine,name,theme,dialog}));
    assert(dialog.x>=12&&dialog.x+dialog.w<=width-12&&dialog.y>=12&&dialog.y+dialog.h<=height-12,'popup stays in the safe viewport');
   }
   await picture(p,modal,'popup-detail',theme,width,height);
   if(theme==='dark')await p.keyboard.press('Escape');
   else await modal.locator('.popup-action-btn').click();
   await modal.waitFor({state:'hidden'});
   const seen=await p.evaluate(()=>window.__noticeWrites);
   assert.deepEqual(seen,[[seenKey(A),'1'],[seenKey(B),'1']],
    'preserve existing behavior: opening one card marks both shown stack cards exactly once');
   console.log('[HARK POPUP SCOPE PASS]',JSON.stringify({engine,name,width,theme,baseline,permanent,deckShape,dialog}));
  }finally{await deck.close();}
 }
}

async function verifyLongPopup(br,base,engine){
 for(const mobile of [true,false]){
 const [ctx,p]=await open(br,base,{fixtureEntrySearch:'christmas=1',fixtureInitialTheme:'dark',fixtureArticleLong:true,
  viewport:{width:320,height:540},hasTouch:mobile,isMobile:mobile,deviceScaleFactor:1,colorScheme:'dark',reducedMotion:'reduce'},false);
 try{
  const front=p.locator('dialog[open].notice-stack-layer .notice-stack-card-0');
  if(mobile)await front.tap();else await front.click();
  const m=p.locator('dialog[open].notice-modal-layer .notice-modal');
  await m.waitFor({state:'visible'});
  const body=m.locator('.notice-modal-content'),close=m.locator('.popup-action-btn');
  const item=await body.evaluate(el=>({height:el.clientHeight,required:el.scrollHeight,overflow:getComputedStyle(el).overflowY}));
  const prior=await close.boundingBox();
  assert(item.required>item.height+300 && item.height>=100 && item.overflow==='auto' && prior.y+prior.height<=528,
    'long article must scroll internally while keeping Close in the narrow safe viewport: '+JSON.stringify({engine,item,prior}));
  if(mobile){
   // Playwright WebKit does not expose native mobile wheel/touch pan.
   // The touch profile tests real opening Tap and scrollable content, and
   // the same 320px layout independently tests a trusted desktop wheel.
   await body.evaluate(el=>el.scrollBy(0,360));
  } else {
   const a=await body.boundingBox();
   await p.mouse.move(a.x+a.width*.5,a.y+a.height*.55);
   await p.evaluate(()=>document.addEventListener('wheel',e=>window.__harkTrustedPopupWheel=e.isTrusted,{once:true,capture:true,passive:true}));
   await p.mouse.wheel(0,360);
   await p.waitForFunction(()=>window.__harkTrustedPopupWheel===true);
  }
  await p.waitForFunction(()=>document.querySelector('dialog[open].notice-modal-layer .notice-modal-content')?.scrollTop>35);
  const after=await close.boundingBox();
  assert(Math.abs(after.y-prior.y)<.5,'only the article, not the action bar, scrolls');
  await close.focus();
  assert(await close.evaluate(el=>el===document.activeElement),'the visible close action remains focusable');
  await p.keyboard.press('Escape');
  await m.waitFor({state:'hidden'});
  console.log('[HARK LONG POPUP SCROLL PASS]',JSON.stringify({engine,width:320,height:540,profile:mobile?'real-tap-and-scrollable-container':'trusted-wheel',...item,ctaStable:true}));
 }finally{await ctx.close();}
 }
}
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
        // Anchor dimensions to approved 48ec5aed, not to the old full-size
        // art. This release disperses subjects without enlarging them.
        const w=x.scene.w,clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
        const prior=mobile ? [clamp(.088*w,27,34),clamp(.2185*w,64,86),clamp(.06*w,19,23)] :
          [clamp(.067*w,35,46),clamp(.1675*w,70,109),clamp(.0405*w,21,26)];
        const inkWidthFactor=[.860,.932,.846],inkHeightFactor=[.619,.282,.927];
        for(const [i,prop] of x.points.entries()){
          const motion=[prop.width/prior[i],prop.inkWidth/(prior[i]*inkWidthFactor[i]),prop.inkHeight/(prior[i]*inkHeightFactor[i])];
          assert(motion.every(n=>i===1?Math.abs(n-1)<=.035:n>=.89&&n<=1.025),
            'hero must stay the shipped size and supporting art cannot enlarge: '+JSON.stringify({prop,motion,prior,w,name,theme}));
        }
        assert(c.width*1.75<s.width && m.width<c.width*.82,'sleigh leads; cabin bigger than snowman');
        assert(c.height<m.height*1.75 && s.height<m.height*1.3, 'avoid oversized character beside the snowman');
        assert(gap.every(n=>n>=24),'painted props need genuinely separate silhouettes: '+JSON.stringify(gap));
        const visibleTrees=x.trees.filter(r=>r[1]>r[0]);
        assert.equal(visibleTrees.length,width<=480?0:1,'only the intentional tree remains visible on wide screens');
        const left=Math.min(c.paintLeft,...visibleTrees.map(r=>r[0])),right=m.paintRight;
        const span=(right-left)/x.scene.w;
        if(width<=480) {
          assert(left-x.scene.x>=45&&x.scene.x+x.scene.w-right>=40,'room at both mobile ends');
          assert(span>=.60&&span<=.72,'disperse, but do not fill the whole mobile line');
          assert(c.relativeCenter>=22.8&&c.relativeCenter<=23.2&&m.relativeCenter>=80.3&&m.relativeCenter<=80.7,'measured mobile anchors');
        }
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
   await holidayPointerMatrix(br,site.base,engine);
   await verifyWideNoticeHover(br,site.base,engine);
   await verifyPopupScope(br,site.base,engine);
   await verifyLongPopup(br,site.base,engine);
  }finally{await br.close();}
 }
 }finally{await site.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

