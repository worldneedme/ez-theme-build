const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const crypto = require('node:crypto');
const { inspectPaperArt, assertPaperMetrics } = require('./paper-winter-inspect.cjs');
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
  const { fixtureEntrySearch, fixtureDetailsArticle, fixtureInitialTheme, fixtureVoucherCredits=0, ...browserOptions } = opts;
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', ...browserOptions });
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
      return u.origin === base && ['GET','HEAD'].includes(req.method()) ? route.continue() : route.abort();
    }
    const headers = { 'access-control-allow-origin':base, 'access-control-allow-methods':'GET, POST, OPTIONS',
      'access-control-allow-credentials':'true',
      'access-control-allow-headers':req.headers()['access-control-request-headers'] || 'authorization, content-type, x-iv, x-ez',
      'content-type':'application/json' };
    if (req.method() === 'OPTIONS') return route.fulfill({status:204,headers});
    let data = [];
    if (endpoint === '/user/traffic-reset/use') { errors.push('fixture may not consume reset credits'); return route.abort(); }
    if (endpoint === '/passport/auth/login') data = { auth_data:'Bearer notice-fixture-not-a-real-secret', token:'notice-fixture', is_admin:0 };
    if (endpoint === '/user/getSubscribe') data = imports ?
      {plan_id:7, plan:{id:7,name:'Fixture Test Plan'}, u:fixtureVoucherCredits?1073741824:0,d:0,transfer_enable:1073741824000,expired_at:0,subscribe_url:SUB,allow_new_period:0} :
      {plan_id:null, u:0, d:0, transfer_enable:0, expired_at:0};
    if (endpoint === '/user/info') data = { id:42, email:'notice-fixture@example.test', plan_id:imports?7:null, balance:0, commission_balance:0, is_admin:0, traffic_reset:{available_credits:fixtureVoucherCredits} };
    if (endpoint === '/user/getStat') data = [0,0,0];
    if (endpoint === '/user/checkLogin') data = { is_login:true,is_admin:false };
    if (endpoint === '/guest/comm/config' || endpoint === '/user/comm/config') data = {
      currency: 'CNY', currency_symbol: '¥', is_email_verify: 0, is_invite_force: 0,
      email_whitelist_suffix: 0, is_recaptcha: 0, tos_url: ''
    };
    if (endpoint === '/user/notice/fetch') {
      data = imports ? [] : [A,B].map(n => fixtureDetailsArticle ? { ...n, content: fixtureDetailsArticle } : n);
      servedNotices++;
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
    // SPA routing may finish while optional resources hold the page load event.
    // The normal synthetic login, exact route and mounted app are still required.
    await page.waitForURL(/#\/dashboard(?:\?|$)/,{timeout:20000,waitUntil:'domcontentloaded'});
    await page.locator('.dashboard-container').waitFor({state:'visible',timeout:12000});
    if (fixtureEntrySearch) assert.equal(new URL(page.url()).search,'?'+fixtureEntrySearch);
    if (!imports) {
      await page.locator(STACK+' .notice-stack-card-1').waitFor({state:'visible'});
      assert(servedNotices > 0, 'actual app must get both notices from its normal endpoint');
    }
    assert.deepEqual(errors,[]);
    return [ctx,page];
  } catch (e) { await ctx.close(); throw e; }
}

async function verifyTrafficVoucherLabel(browser,base,engine){
  for(const [credits,width] of [[0,390],[2,1440]]){
    const [ctx,page]=await open(browser,base,{fixtureEntrySearch:'christmas=0',fixtureVoucherCredits:credits,viewport:{width,height:900}},true);
    try {
      const button=page.getByRole('button',{name:new RegExp('^流量重置券\\s*[（(]'+credits+'[）)]$')});
      await button.waitFor({state:'visible'});
      assert.equal(await button.isDisabled(),credits===0);
      if(credits){
        await button.click();
        const title=page.getByRole('heading',{name:'使用流量重置券',exact:true});
        await title.waitFor();
        await page.keyboard.press('Escape');
        await title.waitFor({state:'hidden'});
      }
      console.log('[HARK VOUCHER LABEL PASS]',JSON.stringify({engine,width,credits,couponNotConsumed:true,label:(await button.innerText()).trim()}));
    } finally { await ctx.close(); }
  }
}
const q = i => STACK+' .notice-stack-card-'+i;
const oldTitleTarget = i => q(i)+' .notice-stack-title'; // approved two-card legacy layout only
async function center(page,s) {
  const target=page.locator(s);
  const title=target.locator('.notice-stack-title');
  const tt=await title.count()===1 ? await title.boundingBox() : null;
  const bb=tt || await target.boundingBox();
  assert(bb);
  const point={x:bb.x+bb.width/2,y:bb.y+bb.height/2};
  assert(await page.evaluate(({point,s})=>Boolean(document.elementFromPoint(point.x,point.y)?.closest(s)),{point,s}), 'target should be topmost at physical pointer');
  return point;
}
async function probe(page,s,kind) {
  await page.waitForFunction(({s,kind})=>{
    const el=document.querySelector(s); if(!el) return false;
    const c=getComputedStyle(el), m=new DOMMatrixReadOnly(c.transform);
    const scale=Math.hypot(m.m11,m.m12,m.m13);
    if(kind==='hover')return m.m42>=1.3&&m.m42<=4.7&&Math.abs(scale-.983)<.004&&Number(getComputedStyle(el,'::after').opacity)<.69;
    if(kind==='peer')return Number(c.opacity)<.79&&Math.abs(m.m41)>6;
    if(kind==='press')return m.m42>=6&&scale<=.955;
    if(kind==='rest')return Math.abs(m.m42)<.35&&Math.abs(scale-1)<.006;
    if(kind==='follow')return m.m41>=1&&Math.abs(m.m13)>.015;
    return false;
  },{s,kind},{timeout:4500});
}
async function watchFrames(page,s) {
  await page.evaluate(({s,stack,details})=>{
    const el=document.querySelector(s);
    window.__noticeMotion = { frames:[], events:[], releasedAt:0, openedAt:0, animationEnds:0 };
    const trace = window.__noticeMotion;
    const onFrame = () => {
      if (!el.closest('dialog')?.open) return;
      const m = new DOMMatrixReadOnly(getComputedStyle(el).transform);
      if(trace.releasedAt) trace.frames.push({y:m.m42,scale:Math.hypot(m.m11,m.m12,m.m13), at:performance.now()-trace.releasedAt, animation:getComputedStyle(el).animationName, releasing:el.hasAttribute('data-notice-releasing')});
      requestAnimationFrame(onFrame);
    };
    el.addEventListener('pointerup',()=>{trace.releasedAt=performance.now();},{once:true,capture:true});
    for (const name of ['animationstart','animationend','animationcancel','click','pointerup','pointercancel']) el.addEventListener(name,e=>{
      if (e.currentTarget!==el || (e.animationName && e.target!==el)) return;
      const style=getComputedStyle(el);
      const matrix=new DOMMatrixReadOnly(style.transform==='none'?undefined:style.transform);
      trace.events.push({type:name, animation:e.animationName||'', detail:e.detail||0, attr:el.hasAttribute('data-notice-releasing'), computed:style.animationName, duration:style.animationDuration, at:performance.now()-trace.releasedAt, y:matrix.m42, scale:Math.hypot(matrix.m11,matrix.m12,matrix.m13)});
      if(name==='animationend'&&e.animationName==='hark-notice-rebound-settle')trace.animationEnds++;
    });
    const observer = new MutationObserver(()=>{
      if (document.querySelector(details)) {
        trace.openedAt=performance.now();
        trace.stackClosed = !document.querySelector(stack);
        observer.disconnect();
      }
    });
    observer.observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['open']});
    requestAnimationFrame(onFrame);
  },{s,stack:STACK,details:DETAILS});
}
async function verifyOpened(page, chosen, animate, input) {
  await page.locator(DETAILS).waitFor({state:'visible'});
  assert.equal(await page.locator(DETAILS).count(),1);
  assert.equal(await page.locator(DETAILS).innerText(),chosen.title);
  assert.equal(await page.locator(STACK).count(),0);
  await page.waitForFunction(()=>window.__noticeMotion?.openedAt>0);
  const r=await page.evaluate(()=>({ ...window.__noticeMotion, writes:window.__noticeWrites }));
  assert.equal(r.stackClosed,true);
  assert.deepEqual(r.writes,[ [seenKey(A),'1'],[seenKey(B),'1'] ]);
  if (!animate) {
    assert.equal(r.animationEnds,0);
    if (r.releasedAt) assert(r.openedAt-r.releasedAt<100,'reduced motion should open promptly');
    return;
  }
  const finished=r.events.find(e=>e.type==='animationend'&&e.animation==='hark-notice-rebound-settle');
  const release=r.events.find(e=>e.type==='pointerup');
  const peakEnd=r.events.find(e=>e.type==='animationend'&&e.animation==='hark-notice-rebound-peak');
  const settleStart=r.events.find(e=>e.type==='animationstart'&&e.animation==='hark-notice-rebound-settle');
  const peak=finished&&peakEnd&&settleStart&&r.frames.filter(f=>f.animation==='hark-notice-rebound-peak' && f.at>=peakEnd.at-.6 && f.y<finished.y-1.45 && f.scale>finished.scale+.0135)
    .sort((a,b)=>a.y-b.y)[0];
  const overshoot=Boolean(peak);
  const isSettled=finished&&finished.y>=-.6&&finished.y<=4.7&&finished.scale>=.976&&finished.scale<=1.005;
  if (r.animationEnds !== 1 || !release || !overshoot || !isSettled)
    console.error('[NOTICE REBOUND TRACE]', JSON.stringify({when:r.openedAt-r.releasedAt, events:r.events, frames:r.frames, chosen:chosen.id}));
  assert.equal(r.animationEnds,1,'actual CSS animation must complete before the details open');
  assert(r.openedAt-r.releasedAt>=195, 'did not let the rebound finish before opening');
  assert(r.openedAt-r.releasedAt >= finished.at, 'opened before callback for final visual pose');
  assert(release&&release.y>3.8&&release.scale<.984 || r.frames.some(f=>f.y>3.8&&f.scale<.984),'initial compressed release position not sampled');
  assert(peakEnd && settleStart && settleStart.at>=peakEnd.at, 'CSS must paint its peak before the genuine settle phase');
  assert.equal(release.duration,'0.09s');
  assert.equal(finished.duration,'0.12s');
  assert(overshoot,'did not paint enough overshoot before the settle phase');
  assert(isSettled,'did not return to resting scale and position on completion');
  const ms=value=>Number(value.toFixed(1));
  const gaps=r.frames.slice(1).map((f,i)=>f.at-r.frames[i].at);
  console.log('[HARK NOTICE MOTION MEASURE]',JSON.stringify({
    mode:online?'online':'compiled', engine:page.context().browser().browserType().name(), input, card:chosen.id,
    cssPhasesMs:[90,120], paintBridgeMs:ms(settleStart.at-peakEnd.at), pointerToPeakMs:ms(peakEnd.at), pointerToEndMs:ms(finished.at), pointerToDetailsMs:ms(r.openedAt-r.releasedAt),
    maxFrameGapMs:ms(Math.max(0,...gaps)), overshootPx:ms(finished.y-peak.y), overshootScalePct:ms((peak.scale-finished.scale)*100)
  }));
}
async function verifyNoticeTilt(page,s,mode,signX,signY) {
  const data=await page.waitForFunction(({s,mode,signX,signY})=>{
    const card=document.querySelector(s);
    if(!card) return false;
    const c=getComputedStyle(card), m=new DOMMatrixReadOnly(c.transform);
    const light=getComputedStyle(card,'::before');
    const rx=parseFloat(c.getPropertyValue('--notice-cursor-rx'));
    const ry=parseFloat(c.getPropertyValue('--notice-cursor-ry'));
    const lx=parseFloat(c.getPropertyValue('--notice-gloss-x'));
    const ly=parseFloat(c.getPropertyValue('--notice-gloss-y'));
    const active=card.hasAttribute(mode==='mouse'?'data-notice-hover':'data-notice-touch-tilt');
    if (!active || !Number.isFinite(rx) || !Number.isFinite(ry) ||
        rx*signY > -.23 || ry*signX < .55 || (lx-50)*signX < 5 || (ly-50)*signY < 2 ||
        Math.abs(m.m13)<.009 || Math.abs(m.m23)<.004 || m.is2D ||
        Number(light.opacity)<.45 || light.pointerEvents!=='none' ||
        !light.backgroundImage.includes('radial-gradient') || c.filter!=='none') return false;
    return {rx,ry,lx,ly,hasPerspective:!m.is2D,glossOpacity:Number(light.opacity)};
  },{s,mode,signX,signY},{timeout:5500});
  return await data.jsonValue();
}
async function verifyTouchTilt(ctx,page,name,s) {
  // The old overlap places the rear title below the card midpoint. Title
  // centers remain good tap targets, but are not an upper-right drag origin.
  const path=await page.locator(s).evaluate(card=>{
    const r=card.getBoundingClientRect();
    const hit=({x,y})=>x>2&&x<innerWidth-2&&y>2&&y<innerHeight-2&&
      document.elementFromPoint(x,y)?.closest('.notice-stack-card')===card;
    for(const fy of [.50,.49,.48,.47,.46]){
      for(const fx of [.50,.52,.54,.56,.48,.46,.44,.42]){
        const start={x:r.left+r.width*fx,y:r.top+r.height*fy};
        const move1={x:start.x+42,y:start.y-5}, move2={x:start.x+58,y:start.y-8};
        const nx=(move2.x-r.left)/r.width*2-1,ny=(move2.y-r.top)/r.height*2-1;
        if(nx>=.13&&ny<=-.08&&[start,move1,move2].every(hit))return {start,move1,move2,nx,ny};
      }
    }
    return null;
  });
  assert(path,'actual card has no unobstructed upper-right trajectory at native drag distances');
  const point=path.start;
  let proof;
  if(name==='chromium') {
    const cdp=await ctx.newCDPSession(page);
    const t=(type,coords)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:coords?[{...coords,id:1}]:[]});
    try {
      await t('touchStart',point);
      await t('touchMove',path.move1);
      await t('touchMove',path.move2);
      proof=await verifyNoticeTilt(page,s,'touch',1,-1);
      await t('touchCancel');
    } finally { await cdp.detach(); }
  } else {
    // Playwright WebKit exposes a genuine native tap, not a continuous touch.
    // Verify the app's real pointer handler and CSS with explicit simulated drag separate from that tap.
    await page.locator(s).evaluate((card,{start,move1,move2})=>{
      const emit=(type,{x,y})=>card.dispatchEvent(new PointerEvent(type,{
        bubbles:true,cancelable:true,isPrimary:true,pointerType:'touch',pointerId:97,
        button:type==='pointerdown'?0:-1,clientX:x,clientY:y
      }));
      emit('pointerdown',start); emit('pointermove',move1); emit('pointermove',move2);
    },path);
    proof=await verifyNoticeTilt(page,s,'touch',1,-1);
    await page.locator(s).evaluate(card=>card.dispatchEvent(new PointerEvent('pointercancel',{
      bubbles:true,isPrimary:true,pointerType:'touch',pointerId:97
    })));
  }
  await page.waitForFunction(s=>{
    const el=document.querySelector(s);
    return el && !el.hasAttribute('data-notice-touch-tilt') &&
           !el.hasAttribute('data-notice-hover') && !el.hasAttribute('data-notice-releasing') &&
           parseFloat(getComputedStyle(el,'::before').opacity)<.08;
  },s,{timeout:5000});
  assert.equal(await page.locator(DETAILS).count(),0,'finger-follow drag/cancel must not open');
  assert.deepEqual(await page.evaluate(()=>window.__noticeWrites),[],'finger-follow drag/cancel must not mark read');
  console.log('[HARK NOTICE 3D TILT PASS]',JSON.stringify({
    mode:online?'online':'compiled',engine:name,input:name==='chromium'?'native-touch-drag/cancel':'synthetic-pointer-drag/cancel, native tap separate',
    proof
  }));
}
async function verifyNativeVerticalHandoff(ctx,page,s) {
  await page.locator(s).evaluate(el=>{
    const dlg=el.closest('dialog');
    const saved=dlg.getAttribute('style');
    dlg.style.overflowY='auto';
    dlg.scrollTop=0;
    const runway=document.createElement('span');
    runway.setAttribute('aria-hidden','true');
    runway.style.cssText='display:block;position:absolute;top:calc(100% + 320px);width:1px;height:1px;pointer-events:none';
    dlg.append(runway);
    window.__noticeVerticalProbe={cancel:false,initial:dlg.scrollTop,
      cleanup(){runway.remove();dlg.scrollTop=0;if(saved===null)dlg.removeAttribute('style');else dlg.setAttribute('style',saved);}};
    el.addEventListener('pointercancel',e=>{if(e.isTrusted&&e.pointerType==='touch') window.__noticeVerticalProbe.cancel=true;},{once:true});
  });
  const point=await center(page,s);
  const cdp=await ctx.newCDPSession(page);
  const t=(type,coords)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:coords?[{...coords,id:1}]:[]});
  try {
    await t('touchStart',point); await probe(page,s,'press');
    for(let i=1;i<=6;i++) await t('touchMove',{x:point.x,y:point.y-i*13});
    // Probe before touchEnd: the UA, not our synthetic cleanup, took the gesture.
    await page.waitForFunction(s=>{
      const el=document.querySelector(s), f=window.__noticeVerticalProbe;
      return f.cancel && el.closest('dialog').scrollTop>f.initial &&
             !el.hasAttribute('data-notice-pressed')&&!el.hasAttribute('data-notice-touch-tilt')&&
             !el.hasAttribute('data-notice-releasing');
    },s,{timeout:4500});
    assert.equal(await page.locator(DETAILS).count(),0,'native vertical gesture must not open');
    assert.deepEqual(await page.evaluate(()=>window.__noticeWrites),[]);
    console.log('[HARK NOTICE 3D TILT SCROLL PASS]',JSON.stringify({mode:online?'online':'compiled',
      engine:'chromium',input:'native-touch',handoff:'trusted-pointercancel-before-touchend',scroll:'isolated-scroll-probe',click:false}));
  } finally {
    await t('touchEnd').catch(()=>{});
    await cdp.detach();
    await page.evaluate(()=>{window.__noticeVerticalProbe.cleanup();delete window.__noticeVerticalProbe;});
  }
  await probe(page,s,'rest');
}
async function desktop(b,base,i) {
  const [ctx,p]=await open(b,base,{});
  try {
    const s=q(i), hoverPoint=await center(p,s);
    const before=await p.locator(s).evaluate(el=>[el.offsetWidth,el.offsetHeight,el.offsetTop]);
    // Legacy visual intentionally does not move or gloss on hover-only.
    // Keep active press, follow, drag, release timing and detail witnesses.
    await p.mouse.move(hoverPoint.x,hoverPoint.y);
    await probe(p,s,'rest'); await probe(p,q(1-i),'rest');
    const hoverCalm=await p.locator(s).evaluate(el=>({hover:el.hasAttribute('data-notice-hover'),
      gloss:getComputedStyle(el,'::before').content==='none'?0:Number(getComputedStyle(el,'::before').opacity)}));
    assert(hoverCalm.hover&&hoverCalm.gloss<.05,'legacy resting hover must stay optically calm');
    assert.equal(await p.locator(DETAILS).count(),0);
    await p.mouse.move(hoverPoint.x,hoverPoint.y);
    await p.mouse.down();
    await probe(p,s,'press');
    assert.deepEqual(await p.locator(s).evaluate(el=>[el.offsetWidth,el.offsetHeight,el.offsetTop]),before);
    await p.mouse.move(hoverPoint.x+32,hoverPoint.y,{steps:3}); await p.mouse.up();
    await p.waitForTimeout(290);
    assert.equal(await p.locator(DETAILS).count(),0,'a mouse drag must not open details');
    assert.equal(await p.locator(STACK+' [data-notice-releasing]').count(),0,'drag must not arm a delayed open');
    assert.deepEqual(await p.evaluate(()=>window.__noticeWrites),[]);
    const dragStart=await center(p,s);
    await p.mouse.move(dragStart.x,dragStart.y); await p.mouse.down();
    await probe(p,s,'press');
    await p.mouse.move(3,3,{steps:6});
    await p.waitForTimeout(800); // intentionally hold past the former 700 ms expiry
    await p.mouse.up();
    await p.waitForTimeout(280);
    assert.equal(await p.locator(STACK).count(),1,'drag released on backdrop dismissed the notice stack');
    assert.equal(await p.locator(DETAILS).count(),0);
    assert.deepEqual(await p.evaluate(()=>window.__noticeWrites),[]);
    const clickPoint=await center(p,s);
    await p.mouse.move(clickPoint.x,clickPoint.y);
    await watchFrames(p,s);
    await p.mouse.down(); await probe(p,s,'press'); await p.mouse.up();
    await verifyOpened(p,i?B:A,true,'mouse');
  } finally {await ctx.close();}
}
async function touch(b,base,name,i) {
  const [ctx,p]=await open(b,base,{viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1});
  try {
    const s=q(i);
    await verifyTouchTilt(ctx,p,name,s);
    await probe(p,s,'rest');
    const tapPoint=await center(p,s);
    await watchFrames(p,s);
    await p.touchscreen.tap(tapPoint.x,tapPoint.y);
    await verifyOpened(p,i?B:A,true,'touch');
  } finally {await ctx.close();}
  if (name==='chromium') {
    // Separate session: compositor fling from native scroll must not pollute the tap/tilt proof.
    const [vertical, vp]=await open(b,base,{viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1});
    try { await verifyNativeVerticalHandoff(vertical,vp,q(i)); }
    finally { await vertical.close(); }
  }
}
async function instant(b,base,kind,i) {
  const [ctx,p]=await open(b,base,kind==='keyboard'?{}:{reducedMotion:'reduce'});
  try {
    const s=q(i);
    await watchFrames(p,s);
    if (kind==='keyboard') {
      await p.locator(s).focus();
      await p.keyboard.press('Enter');
    } else {
      const point=await center(p,s);
      await p.mouse.move(point.x,point.y);
      await p.mouse.move(point.x+37,point.y+15);
      await probe(p,s,'rest');
      const calm=await p.locator(s).evaluate(el=>({
        hover:el.hasAttribute('data-notice-hover'),
        touch:el.hasAttribute('data-notice-touch-tilt'),
        gloss:getComputedStyle(el,'::before').content==='none'?0:Number(getComputedStyle(el,'::before').opacity)
      }));
      assert.deepEqual(calm,{hover:false,touch:false,gloss:0});
      await p.mouse.move(point.x,point.y);
      await p.mouse.down(); await probe(p,s,'rest'); await p.mouse.up();
    }
    await verifyOpened(p,i?B:A,false);
  } finally {await ctx.close();}
}
async function deliberateBackdrop(b,base) {
  const [ctx,p]=await open(b,base,{});
  try {
    await p.mouse.click(3,3);
    await p.locator(STACK).waitFor({state:'hidden'});
    assert.equal(await p.locator(DETAILS).count(),0);
    assert.deepEqual(await p.evaluate(()=>window.__noticeWrites),[[seenKey(A),'1'],[seenKey(B),'1']]);
  } finally {await ctx.close();}
}
async function imports(b,base) {
  const [ctx,p]=await open(b,base,{},true);
  try {
    await p.locator('.subscription-actions button').filter({hasText:/导入订阅|Import\s+Subscription/i}).click();
    const card=p.locator('.import-card');
    await card.waitFor({state:'visible'});
    assert.equal(await card.locator('.copy-action').count(),1);
    assert.equal(await card.locator('.qrcode-action').count(),1);
    const pick=(name)=>card.locator('.platform-selector').getByRole('button',{name,exact:true});
    const section = card.locator('.platform-section');
    const names=()=>section.locator('.platform-option > span').allTextContents();
    await pick(/^iOS$/i).click();
    if (baseline) {
      const previous=await names();
      assert.deepEqual(previous,['Shadowrocket','Singbox','Loon']);
      console.log('[HARK IMPORT BASELINE] iOS visible before release: '+previous.join(', '));
      return;
    }
    const openImport=p.locator('.subscription-actions button[aria-expanded]').first();
    const widgets = [card.locator('button.copy-action'), card.locator('button.qrcode-action'),
      card.locator('.platform-section button.platform-option').filter({hasText:/^Shadowrocket$/})];
    assert.equal(await openImport.getAttribute('aria-expanded'),'true');
    assert.equal(await openImport.getAttribute('aria-controls'),'dashboard-import-options');
    assert.deepEqual(await Promise.all(widgets.map(c=>c.count())),[1,1,1]);
    await p.evaluate(()=>{
      window.__fixtureCopy='';
      Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:v=>{window.__fixtureCopy=v;return Promise.resolve();}}});
      window.__shadowrocketKeyClicks=0;
      document.querySelector('.platform-section').addEventListener('click',e=>{
        if(!e.target.closest('button')?.innerText.trim().startsWith('Shadowrocket')) return;
        if(e.isTrusted) window.__shadowrocketKeyClicks++;
        e.preventDefault();e.stopImmediatePropagation(); // No client launch.
      },true);
    });
    await widgets[0].focus(); await p.keyboard.press('Enter');
    await p.waitForFunction(expected=>window.__fixtureCopy===expected,SUB);
    await p.evaluate(() => {
      const qr = document.querySelector('dialog.qrcode-modal-layer');
      const trace = (window.__fixtureQrTrace = []);
      const snapshot = () => ({
        open: qr.open, modal: qr.matches(':modal'),
        focusInside: qr.contains(document.activeElement),
        atTrigger: document.activeElement?.matches('button.qrcode-action') === true,
        focusedTag: document.activeElement?.tagName
      });
      window.__fixtureQrState = () => ({...snapshot(), trace});
      const record = event => trace.push({event, ...snapshot(), t: Math.round(performance.now())});
      document.addEventListener('keydown', e => { if (e.key === 'Escape' && e.isTrusted) record('trusted-Escape'); }, true);
      qr.addEventListener('cancel', () => record('native-cancel'));
      qr.addEventListener('close', () => record('native-close'));
    });
    await widgets[1].focus(); await p.keyboard.press('Space');
    await p.locator('dialog.qrcode-modal-layer[open]').waitFor({state:'visible'});
    let qrDeadline = Date.now() + 30_000;
    const qrGate = async (label, check) => {
      try {
        await p.waitForFunction(check, undefined, {timeout: Math.max(1, qrDeadline - Date.now())});
      } catch (e) {
        const trace = await p.evaluate(() => window.__fixtureQrState()).catch(() => null);
        throw new Error('QR Escape ' + label + ' ' + JSON.stringify(trace), {cause:e});
      }
    };
    await qrGate('modal not ready', () => {
      const s = window.__fixtureQrState();
      return s.open && s.modal && s.focusInside;
    });
    await p.keyboard.press('Escape');
    await qrGate('trusted Escape not observed', () => window.__fixtureQrState().trace.some(({event}) => event === 'trusted-Escape'));
    await qrGate('no native cancel', () => window.__fixtureQrState().trace.some(({event}) => event === 'native-cancel'));
    await qrGate('modal stayed open', () => {
      const s = window.__fixtureQrState();
      return !s.open && s.trace.some(({event}) => event === 'native-close');
    });
    await qrGate('focus not restored', () => window.__fixtureQrState().atTrigger);
    // Reproduce the real WebKit failure even when its focus restoration happens
    // to work on this runner: native close falls back to BODY. No code in this
    // test ever focuses the opener after Escape; the product must restore it.
    await p.evaluate(() => {
      const qr = document.querySelector('dialog.qrcode-modal-layer');
      window.__fixtureQrFocusLoss = false;
      qr.addEventListener('close', () => {
        document.activeElement?.blur();
        window.__fixtureQrFocusLoss = document.activeElement === document.body;
      }, { once: true });
    });
    await widgets[1].focus();
    await p.keyboard.press('Space');
    qrDeadline = Date.now() + 30_000;
    await qrGate('focus-loss case modal not ready', () => {
      const s = window.__fixtureQrState();
      return s.open && s.modal && s.focusInside;
    });
    await p.keyboard.press('Escape');
    await qrGate('focus-loss case no native cancel', () => {
      const t = window.__fixtureQrState().trace;
      return t.filter(({event}) => event === 'trusted-Escape').length===2 &&
        t.filter(({event}) => event === 'native-cancel').length===2;
    });
    await qrGate('focus-loss case no native close or BODY fallback', () => {
      const s = window.__fixtureQrState();
      return !s.open && window.__fixtureQrFocusLoss &&
        s.trace.filter(({event}) => event === 'native-close').length===2;
    });
    await qrGate('focus-loss case did not return to QR opener', () => window.__fixtureQrState().atTrigger);
    // A different focus target selected during close remains in charge. The
    // fixture emulates the unrelated focus action, never invoking QR focus.
    await p.evaluate(() => {
      const qr = document.querySelector('dialog.qrcode-modal-layer');
      const other = document.createElement('button');
      other.type = 'button';
      other.id = 'ci-qr-other-focus';
      other.textContent = 'Unrelated focus fixture';
      document.body.append(other);
      window.__fixtureQrOtherSettled = false;
      qr.addEventListener('close', () => {
        other.focus({preventScroll:true});
        requestAnimationFrame(() => requestAnimationFrame(() => {
          window.__fixtureQrOtherSettled = true;
        }));
      }, {once:true});
    });
    try {
      await widgets[1].focus();
      await p.keyboard.press('Space');
      qrDeadline = Date.now() + 30_000;
      await qrGate('no-steal case modal not ready', () => {
        const s=window.__fixtureQrState(); return s.open&&s.modal&&s.focusInside;
      });
      await p.keyboard.press('Escape');
      await qrGate('no-steal case did not close', () => {
        const s=window.__fixtureQrState();
        return !s.open && s.trace.filter(({event})=>event==='native-close').length===3;
      });
      await qrGate('no-steal case did not settle', () => window.__fixtureQrOtherSettled);
      assert.equal(await p.evaluate(()=>document.activeElement?.id),'ci-qr-other-focus');
    } finally {
      await p.evaluate(()=>document.querySelector('#ci-qr-other-focus')?.remove());
    }
    // Replay a reopen during the previous native event, preserving one
    // trusted Esc per close. The test clicks the actual launcher; it never
    // calls focus() to make either reopen or return pass.
    await p.evaluate(() => {
      const qr=document.querySelector('dialog.qrcode-modal-layer');
      qr.addEventListener('close', () => {
        queueMicrotask(()=>document.querySelector('button.qrcode-action')?.click());
      }, {once:true});
    });
    await widgets[1].focus();
    await p.keyboard.press('Space');
    qrDeadline = Date.now()+30_000;
    await qrGate('reopen case first modal not ready', () => {
      const s=window.__fixtureQrState(); return s.open&&s.modal&&s.focusInside;
    });
    await p.keyboard.press('Escape');
    await qrGate('rapidly reopened dialog established its own focus', () => {
      const s=window.__fixtureQrState();
      return s.open && s.modal && s.focusInside &&
        s.trace.filter(({event})=>event==='native-close').length===4;
    });
    await p.keyboard.press('Escape');
    await qrGate('reopened QR did not close or return focus', () => {
      const s=window.__fixtureQrState();
      return !s.open && s.atTrigger && s.trace.filter(({event})=>event==='native-close').length===5 &&
        s.trace.filter(({event})=>event==='trusted-Escape').length===5;
    });
    // Opening focus loss differs from closing BODY fallback. Exercise early
    // transition-time, and post-transition loss separately using real Space and Escape. Only
    // the product is allowed to move focus into the modal after injected blur.
    for (const [idx,delay] of [4,105,520].entries()) {
      await p.evaluate(delay=>{
        const qr = document.querySelector('dialog.qrcode-modal-layer');
        window.__fixtureQrOpenFault={fired:false,body:false};
        const watch = new MutationObserver(()=>{
          if(!qr.open)return;
          watch.disconnect();
          setTimeout(()=>{
            if(!qr.open)return;
            window.__fixtureQrOpenFault.fired = true;
            document.activeElement?.blur();
            window.__fixtureQrOpenFault.body = document.activeElement===document.body;
          },delay);
        });
        watch.observe(qr,{attributes:true,attributeFilter:['open']});
      },delay);
      await widgets[1].focus();
      await p.keyboard.press('Space');
      qrDeadline=Date.now()+30_000;
      await qrGate('open-focus fault did not reach native modal and BODY', () => {
        const s=window.__fixtureQrState(), f=window.__fixtureQrOpenFault;
        return s.open && s.modal && f.fired && f.body;
      });
      await qrGate('opened modal did not recover the designated internal control', () => {
        const s=window.__fixtureQrState();
        return s.open && s.modal && s.focusInside &&
          document.activeElement?.matches('[data-hark-dialog-initial-focus]');
      });
      await p.keyboard.press('Escape');
      const target = 6+idx;
      try {
        await p.waitForFunction(expected=>{
          const s=window.__fixtureQrState();
          return !s.open && s.atTrigger &&
            s.trace.filter(({event})=>event==='trusted-Escape').length===expected &&
            s.trace.filter(({event})=>event==='native-cancel').length===expected &&
            s.trace.filter(({event})=>event==='native-close').length===expected;
        },target,{timeout:Math.max(1,qrDeadline-Date.now())});
      } catch(e) {
        const trace=await p.evaluate(()=>window.__fixtureQrState()).catch(()=>null);
        throw new Error('QR post-open-fault Escape failed '+JSON.stringify(trace),{cause:e});
      }
    }
    await widgets[2].focus(); await p.keyboard.press('Space');
    assert.equal(await p.evaluate(()=>window.__shadowrocketKeyClicks),1);
    const more=section.locator('button.platform-option[aria-expanded]');
    const iosCollapsed=await names();
    assert.equal(iosCollapsed.length,2);
    assert.equal(iosCollapsed[0],'Shadowrocket');
    assert.equal(await more.getAttribute('aria-expanded'),'false');
    await more.click();
    assert.equal(await more.getAttribute('aria-expanded'),'true');
    const expanded=await names();
    assert.deepEqual(expanded.slice(0,-1),['Shadowrocket','Singbox','Loon']); // exact active Hark config; four false flags stay hidden
    assert.equal(await section.getByText(/^(Surge|Stash|Quantumult X|Hiddify)$/).count(),0);
    // Capture safe, fixture-derived native link clicks before any handler/OS can
    // open a client. Check the original schemes and URLs, not a successful launch.
    await section.evaluate(el=>{
      window.__importSchemes=[];
      el.addEventListener('click',e=>{
        const a=e.target.closest('a.ios-import-link');
        if (!a) return;
        e.preventDefault();
        window.__importSchemes.push(a.getAttribute('href'));
      },true);
    });
    await section.getByRole('link',{name:'Singbox',exact:true}).click();
    await section.getByRole('link',{name:'Loon',exact:true}).click();
    const actual=(await p.evaluate(()=>window.__importSchemes)).map(s=>new URL(s));
    assert.equal(actual.length,2);
    assert.equal(actual[0].protocol,'sing-box:');
    assert.equal(actual[0].hostname,'import-remote-profile');
    assert.equal(actual[0].searchParams.get('url'),SUB);
    assert(actual[0].hash.length>1,'Singbox keeps configured profile name');
    assert.equal(actual[1].protocol,'loon:');
    assert.equal(actual[1].hostname,'import');
    assert.equal(actual[1].searchParams.get('nodelist'),SUB);
    assert(actual[1].searchParams.get('name'),'Loon keeps configured profile name');
    await more.focus();
    await p.keyboard.press('Space');
    assert.deepEqual(await names(),iosCollapsed);
    assert.equal(await more.getAttribute('aria-expanded'),'false');
    await more.focus();
    await p.keyboard.press('Enter');
    assert.equal(await more.getAttribute('aria-expanded'),'true');
    await pick(/^Android$/i).click();
    assert.equal((await names())[0],'WONDERX V1');
    assert.equal((await names()).length,2);
    assert.equal(await more.getAttribute('aria-expanded'),'false');
    await more.click();
    assert((await names()).includes('V2rayNG'));
    assert((await names()).includes('Singbox'));
    assert.equal(await more.getAttribute('aria-expanded'),'true');
    await more.click();
    assert.equal((await names()).length,2);
    await pick(/^iOS$/i).click();
    assert.deepEqual(await names(),iosCollapsed,'switching platform resets iOS expansion');
    await more.click();
    await card.locator('.close-btn').focus();
    await p.keyboard.press('Enter');
    await card.waitFor({state:'hidden'});
    await p.waitForFunction(()=>document.activeElement?.matches('.subscription-actions button[aria-expanded="false"]'));
    await p.locator('.subscription-actions button').filter({hasText:/导入订阅|Import\s+Subscription/i}).click();
    assert.deepEqual(await names(),iosCollapsed,'reopening resets iOS expansion');
  } finally {await ctx.close();}
}
async function keyboardNav(b,base,round) {
  const [ctx,p]=await open(b,base,{viewport:{width:390,height:720},isMobile:true,hasTouch:true,reducedMotion:round===2?'reduce':'no-preference'},true);
  try {
    const root=p.locator('.slide-tabs-container');
    await root.locator('a.nav-item').first().waitFor({state:'visible'});
    await p.evaluate(round=>{
      document.documentElement.classList.toggle('dark-theme', round%2===0);
      const spacer=document.createElement('div');
      spacer.setAttribute('aria-hidden','true');
      spacer.style.cssText='display:block;height:2200px;min-height:2200px;flex:0 0 2200px;pointer-events:none';
      document.body.append(spacer);
      const before=document.createElement('button');before.textContent='Keyboard probe before bottom navigation';
      before.id='kb-before-nav';before.style.cssText='position:fixed;top:0;left:0';
      document.querySelector('.slide-tabs-container').before(before);
      window.scrollTo(0,0);
    },round);
    await p.locator('#kb-before-nav').focus();
    const scrollAndObserve=async(top)=>{
      const measured=await p.evaluate(async top=>{
        const y=()=>Math.max(window.scrollY,document.body.scrollTop,document.documentElement.scrollTop);
        const start=performance.now();
        do {
          // The dashboard can restore scroll while mounting. Use real instant
          // scroll events, and only accept an observed offset, never a fake hide class.
          window.scrollTo({top,behavior:'instant'});
          document.body.scrollTo({top,behavior:'instant'});
          await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
          const state={y:y(),hidden:document.querySelector('.slide-tabs-container').classList.contains('mobile-hidden')};
          if(state.y>=top-20&&(top>240||state.hidden)) return state;
        } while(performance.now()-start<5000);
        return {y:y(),hidden:document.querySelector('.slide-tabs-container').classList.contains('mobile-hidden'),
          sizes:[document.body.clientHeight,document.body.scrollHeight,document.documentElement.scrollHeight],
          scrollOwner:document.scrollingElement?.tagName};
      },top);
      assert(measured.y>=top-20,`Fixture must scroll the actual page: ${JSON.stringify(measured)}`);
      return measured;
    };
    assert.equal((await scrollAndObserve(240)).hidden,true,'real downward scroll hides mobile navigation');
    await p.keyboard.press('Tab');
    assert(await p.evaluate(()=>{
      const e=document.activeElement, r=e?.getBoundingClientRect();
      return e?.closest('.slide-tabs-container') && r.top>=0 && r.bottom<=innerHeight && e.matches(':focus-visible');
    }),'native Tab from hidden nav must immediately reveal the focused link');
    assert.equal((await scrollAndObserve(410)).hidden,false,'real scroll must not hide a keyboard-focused navigation');
    await p.evaluate(()=>{
      window.__keyboardNavTrusted=0;
      document.activeElement.addEventListener('click',e=>{
        if(e.isTrusted&&e.detail===0) window.__keyboardNavTrusted++;
      },{once:true});
    });
    await p.keyboard.press('Enter');
    await p.waitForFunction(()=>window.__keyboardNavTrusted===1);
    await p.waitForURL('**/#/dashboard');
  } finally { await ctx.close(); }
}
async function verifyHolidayPointer(ctx,p,enabled,{mobile,reduce,engine}) {
  const sleigh=enabled.locator('.winter-scene-sleigh');
  const hero=await sleigh.evaluate(async img=>{
    await img.decode();
    return {file:new URL(img.currentSrc).pathname,width:img.naturalWidth,height:img.naturalHeight,kind:img.tagName};
  });
  assert.match(hero.file,/\/static\/img\/B-hero\.[A-Za-z0-9_-]+\.webp$/);
  assert.deepEqual([hero.width,hero.height,hero.kind],[220,114,'IMG']);

  const targetWidth=mobile ? 220 * (24.3 / 112) : 220 * (35 / 112) * 1.10;
  await p.waitForFunction(expected=>{
    const a=document.querySelector('.winter-snow-origin.is-christmas img.winter-scene-sleigh');
    if(!a)return false;
    const r=a.getBoundingClientRect();
    const x=r.left+r.width*.52,y=r.top+r.height*.48;
    const hit=document.elementFromPoint(x,y);
    return Math.abs(r.width-expected)<.22 && y>12 && hit &&
      !document.querySelector('dialog[open]') && !hit.closest('button,a,input,[role="button"]');
  },targetWidth,{timeout:10000});
  const r=await sleigh.boundingBox();
  assert(r && Math.abs(r.width-targetWidth)<.22,
    'encoded box scaled to approved painted sleigh width: '+JSON.stringify({actual:r?.width,targetWidth,mobile}));
  const x=r.x+r.width*.52,y=r.y+r.height*.48;
  const clickIt=async (px=x,py=y)=> mobile ? p.touchscreen.tap(px,py) : p.mouse.click(px,py);
  const burst=p.locator('body > .winter-holiday-burst');
  // Previous login/nav inputs are allowed to animate; drain that batch first.
  await burst.waitFor({state:'detached',timeout:2200});
  // The actual site is running, but the API and underlay probes are isolated.
  await p.evaluate(({x,y})=>{
    window.__hxEffect={count:0,at:0,protectedClicks:0,latest:[]};
    const unique=new WeakSet();
    window.__hxObserver=new MutationObserver(records=>{
      for(const record of records) for(const node of record.addedNodes)
        if(node instanceof Element && node.matches('.winter-holiday-burst')) {
          if(unique.has(node)) continue;
          unique.add(node);
          window.__hxEffect.count++;
          window.__hxEffect.at=performance.now();
          const rect=node.getBoundingClientRect();
          window.__hxEffect.protectedMount={
            global:node.classList.contains('is-global-festive'),
            inert:getComputedStyle(node).pointerEvents==='none',
            visible:rect.width>0&&rect.height>0,
          };
          const mark=node.querySelector('.winter-holiday-touch-mark');
          window.__hxEffect.origin=[parseFloat(mark?.style.getPropertyValue('--ws-h-x')),parseFloat(mark?.style.getPropertyValue('--ws-h-y'))];
          window.__hxEffect.latest=[...node.querySelectorAll('svg')].map(n=>({
            kind:n.getAttribute('class'), pointer:getComputedStyle(n).pointerEvents, aria:n.getAttribute('aria-hidden')
          }));
        }
    });
    window.__hxObserver.observe(document.body,{childList:true,subtree:true});
    const hit=document.createElement('button');
    hit.type='button';hit.id='ci-hx-hit';hit.textContent='Decoration overlap hit test';
    hit.style.cssText='position:fixed;z-index:9000;width:26px;height:22px;opacity:.06;left:'+(x-13)+'px;top:'+(y-11)+'px';
    hit.addEventListener('click',e=>{if(e.isTrusted) window.__hxEffect.protectedClicks++;});
    document.body.appendChild(hit);
  },{x,y});
  try {
    try {
      await p.waitForFunction(({x,y})=>document.elementFromPoint(x,y)?.id==='ci-hx-hit',{x,y},{timeout:2000});
    } catch (e) {
      const probe = await p.evaluate(({x,y})=>{
        const hit=document.elementFromPoint(x,y), button=document.querySelector('#ci-hx-hit');
        return {x,y,hit:hit&&[hit.tagName,hit.id,hit.classList.value],probe:button?.getBoundingClientRect().toJSON(),
          scope:document.querySelector('.winter-snow-origin.is-christmas .winter-scene-sleigh')?.getBoundingClientRect().toJSON(),
          modal:document.querySelector('dialog:modal')?.classList.value||null, viewport:[innerWidth,innerHeight]};
      },{x,y});
      throw new Error('Existing protected winter click must hit its own real button: '+JSON.stringify(probe),{cause:e});
    }
    await clickIt();
    await p.waitForFunction(()=>window.__hxEffect.protectedClicks===1,undefined,{timeout:3000});
    await p.waitForFunction(()=>window.__hxEffect.count===1,undefined,{timeout:2200});
    // Snapshot in the browser as the layer mounts. A slow CI protocol
    // roundtrip may arrive after the finite cue legitimately expires.
    const protectedEvent=await p.evaluate(()=>({mount:window.__hxEffect.protectedMount,icons:window.__hxEffect.latest,origin:window.__hxEffect.origin}));
    assert(protectedEvent.origin?.every((v,i)=>Math.abs(v-[x,y][i])<=2),
      'the first counted batch belongs to the protected click, not an earlier paint');
    assert.deepEqual(protectedEvent.mount,{global:true,inert:true,visible:true},
      'a real interactive click also emits one visible inert global effect');
    assert(protectedEvent.icons.some(i=>i.kind==='is-sock'));
    await burst.waitFor({state:'detached',timeout:2200});
    const button=p.locator('#ci-hx-hit');
    await button.focus(); await p.keyboard.press('Enter');
    await p.waitForFunction(()=>window.__hxEffect.protectedClicks===2,undefined,{timeout:3000});
    assert.equal(await burst.count(),0,'keyboard activation should not animate decorative art');
    assert.equal(await p.evaluate(()=>window.__hxEffect.count),1);
    await button.evaluate(b=>b.remove());
    if(!mobile) {
      await p.mouse.move(x,y);
      await p.evaluate(()=>{
        const witness={id:null,x:0,max:0};
        const eligible=e=>e.isTrusted&&e.pointerType==='mouse'&&(e.buttons&1)!==0;
        const down=e=>{if(eligible(e)){witness.id=e.pointerId;witness.x=e.clientX;}};
        const move=e=>{
          if(!eligible(e)||e.pointerId!==witness.id) return;
          for(const sample of [e,...(e.getCoalescedEvents?.()||[])])
            witness.max=Math.max(witness.max,Math.abs(sample.clientX-witness.x));
        };
        window.__hxDragWitness=witness;
        document.addEventListener('pointerdown',down,{capture:true,passive:true});
        document.addEventListener('pointermove',move,{capture:true,passive:true});
        window.__hxClearDragWitness=()=>{
          document.removeEventListener('pointerdown',down,true);
          document.removeEventListener('pointermove',move,true);
          delete window.__hxDragWitness;delete window.__hxClearDragWitness;
        };
      });
      try {
        await p.mouse.down();
        await p.mouse.move(x+18,y,{steps:3});
        await p.waitForFunction(()=>window.__hxDragWitness.max>=12,undefined,{timeout:2500});
        await p.mouse.move(x,y,{steps:2});
      } finally {
        await p.mouse.up();
        await p.evaluate(()=>window.__hxClearDragWitness());
      }
    } else if(engine==='chromium') {
      const cdp=await ctx.newCDPSession(p);
      try {
        await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y,id:1}]});
        await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x+22,y,id:1}]});
        await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x,y,id:1}]});
        await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
      } finally { await cdp.detach(); }
    } else {
      // WebKit's Playwright transport exposes real taps, not touch drags.
      // This additional guard check does not count as native mobile gesture evidence.
      await p.evaluate(({x,y})=>{
        const hit=document.elementFromPoint(x,y);
        const emit=(type,clientX)=>hit.dispatchEvent(new PointerEvent(type,{
          bubbles:true,isPrimary:true,pointerType:'touch',pointerId:97,button:0,clientX,clientY:y
        }));
        for(const [type,dx] of [['pointerdown',0],['pointermove',22],['pointermove',0],['pointerup',0]]) emit(type,x+dx);
      },{x,y});
    }
    await p.evaluate(()=>new Promise(resolve=>setTimeout(resolve,200)));
    assert.equal(await p.evaluate(()=>window.__hxEffect.count),1,'drag before returning to the original pixel must not emit');
    if(reduce) {
      await clickIt();
      await p.locator('body > .winter-holiday-burst.is-still .winter-holiday-touch-mark').waitFor({state:'visible'});
      const still=await burst.evaluate(e=>({static:e.classList.contains('is-still'),items:[...e.querySelectorAll('svg,.winter-holiday-touch-mark')]
        .map(x=>[getComputedStyle(x).animationName,Number(getComputedStyle(x).opacity),getComputedStyle(x).pointerEvents])}));
      assert(still.static&&still.items.length===2&&still.items.every(i=>i[0]==='none'&&i[1]>=.9&&i[2]==='none'),
        'reduced-motion tap gives a single visibly static cue, never animated '+JSON.stringify(still));
      assert.equal(await p.evaluate(()=>window.__hxEffect.count),2);
      await burst.waitFor({state:'detached',timeout:1600});
      return {variant:'reindeer',particles:0,staticCue:true,reduce:true,controls:true,drag:mobile&&engine==='webkit'?'pointer-guard':'native'};
    }
    // Two immediate genuine releases => one batch, not a synthetic double trigger.
    if (mobile) { await clickIt(); await clickIt(); }
    else await p.mouse.dblclick(x,y);
    await p.waitForFunction(()=>window.__hxEffect.count>=2,undefined,{timeout:3000});
    assert.equal(await p.evaluate(()=>window.__hxEffect.count),2,'one burst per cooldown');
    const icons=await p.evaluate(()=>window.__hxEffect.latest);
    assert.equal(icons.length,mobile?6:8);
    assert.equal(await burst.evaluate(e=>e.classList.contains('is-snowstrip')),true);
    assert.deepEqual([...new Set(icons.map(i=>i.kind))],['is-flake']);
    assert(icons.every(i=>i.pointer==='none'&&i.aria==='true'));
    await burst.waitFor({state:'detached',timeout:2300});
    await p.waitForFunction(()=>performance.now()-window.__hxEffect.at>755,undefined,{timeout:2300});
    await clickIt();
    await p.waitForFunction(()=>window.__hxEffect.count===3,undefined,{timeout:3000});
    await p.emulateMedia({reducedMotion:'reduce'});
    await burst.waitFor({state:'detached',timeout:1200});
    await p.emulateMedia({reducedMotion:'no-preference'});
    return {variant:'reindeer',particles:icons.length,reduce:false,controls:true,cooldown:true,cleanup:true,drag:mobile&&engine==='webkit'?'pointer-guard':'native'};
  } finally {
    await p.evaluate(()=>{document.querySelector('#ci-hx-hit')?.remove();window.__hxObserver?.disconnect();});
  }
}
async function winterScene(browser,base,engine,round) {
  for (const mobile of [false,true]) {
    const reduce = round===2;
    const dark = mobile ? round%2===0 : round%2!==0;
    const [ctx,p] = await open(browser,base,{
      viewport: mobile ? {width:390,height:844} : {width:1200,height:900},
      isMobile:mobile,hasTouch:mobile,deviceScaleFactor:1,
      colorScheme:dark?'dark':'light',reducedMotion:reduce?'reduce':'no-preference',
      fixtureEntrySearch:round===3?'christmas=0':'christmas=1'
    },true);
    try {
      await p.clock.setFixedTime(new Date(2026,11,14,12,0));
      const winter=p.locator('.winter-snow-origin.is-active');
      const enabled=p.locator('.winter-snow-origin.is-active.is-christmas');
      async function pickRoute(route,query) {
        await p.evaluate(({route,query})=>{location.hash='/'+route+query;},{route,query});
        await p.waitForFunction(({route,query})=>location.hash==='#/'+route+query,{route,query});
        await p.locator('.main-board .content-area').waitFor({state:'visible'});
        if(route==='shop') await p.locator('.shop-container').waitFor({state:'visible'});
      }
      async function calibrate() {
        // Vue can update the hash before the async MainBoard view is mounted.
        // Wait on the actual authenticated content container, not the hash alone.
        const host=p.locator('.main-board .content-area[role="main"]');
        await host.waitFor({state:'visible',timeout:15000});
        await host.evaluate(content=>{
          document.querySelector('#ci-winter-card')?.remove();
          window.__winterTap=0;
          const card=document.createElement('section');
          card.id='ci-winter-card';
          card.setAttribute('data-winter-anchor','');
          card.style.cssText='display:block;position:relative;width:100%;min-height:106px;border-radius:15px;margin:30px 0 18px';
          const button=document.createElement('button');
          button.type='button';button.id='ci-winter-underlay';
          button.textContent='Winter click-through fixture';
          button.style.cssText='position:absolute;left:38%;top:0;width:48px;height:24px;overflow:hidden';
          button.addEventListener('click',(e)=>{if(e.isTrusted) window.__winterTap++;});
          card.append(button);content.prepend(card);
          document.scrollingElement?.scrollTo(0,0);document.body.scrollTop=0;
        });
        // The fixture is inserted after the authenticated view mounts. A
        // query-only navigation keeps that view and fixture, and asks the
        // real route watcher to rescan instead of racing its initial timers.
        await p.evaluate(()=>{
          const [route,query='']=location.hash.slice(1).split('?');
          const params=new URLSearchParams(query);
          params.set('_hark_winter_fixture','1');
          location.hash=route+'?'+params.toString();
        });
        // A fixture-defined safe backing surface in the real app. This
        // deliberately puts a native button under the decorated cap.
        await enabled.locator('.winter-scene-snowman').waitFor({state:'visible'});
        await p.waitForFunction(()=>{
          const cap=document.querySelector('.winter-snow-origin.is-christmas .winter-snow-cap-wrap');
          const b=document.querySelector('#ci-winter-underlay');
          if(!cap||!b)return false;
          const r=cap.getBoundingClientRect(),t=b.getBoundingClientRect();
          return r.bottom>t.top+2&&r.top<=t.top+5&&r.left<t.right&&r.right>t.left;
        });
      }
      if (round===3) {
        assert.equal(new URL(p.url()).search,'?christmas=0');
        // Rescan through the real router after the content view exists.
        // No Christmas override here: top-level christmas=0 still drives this baseline.
        await pickRoute('dashboard','?_hark_off_baseline=1');
        assert.equal(new URL(p.url()).search,'?christmas=0');
        try { await winter.waitFor({state:'attached'}); }
        catch(error) {
          const state=await p.evaluate(()=>({route:location.hash,search:location.search,width:innerWidth,roots:[...document.querySelectorAll('.winter-snow-origin')].map(el=>el.className),anchors:document.querySelectorAll('.dashboard-container .welcome-card,.dashboard-container .header-card,.dashboard-container .alert-card').length,scrollY}));
          throw Error('initial winter route did not attach after real off-mode rescan: '+JSON.stringify(state),{cause:error});
        }
        assert.equal(await enabled.count(),0);
        // Explicit route override can preview this route even when the pre-login URL was off.
        await pickRoute('dashboard','?christmas=1');
      }
      await calibrate();
      assert.equal(await enabled.getAttribute('aria-hidden'),'true');
      assert.equal(await enabled.locator('img.winter-scene-snowman').count(),1);
      assert.equal(await enabled.locator('img.winter-scene-tree').count(),1);
      assert.equal(await enabled.locator('img.winter-paper-art').count(),mobile?3:4);
      assert.equal(await enabled.locator('.winter-scene-sleigh').count(),1);
      assert.equal(await enabled.locator('.winter-scene-lantern').count(),0);
      assert.equal(await enabled.locator('.winter-scene-sleigh').evaluate(e=>getComputedStyle(e).animationName),'none');
      const snapshot=await enabled.evaluate((el,reduce)=>{
        const cap=el.querySelector('.winter-snow-cap-wrap');
        const b=document.querySelector('#ci-winter-underlay');
        const c=getComputedStyle(el), tree=getComputedStyle(el.querySelector('img.winter-scene-tree'));
        const starEl=el.querySelector('.winter-paper-star-light');
        const star=getComputedStyle(starEl);
        const r=b.getBoundingClientRect();
        const point={x:r.left+r.width/2,y:r.top+2};
        const item=document.elementFromPoint(point.x,point.y)?.closest('button');

        return {point, target:item?.id, pointer:getComputedStyle(cap).pointerEvents,
          palette:c.getPropertyValue('--ws-xmas-red').trim(),
          treeAnimation:tree.animationName, starAnimation:star.animationName,
          starDisplay:getComputedStyle(starEl).display,starPointer:getComputedStyle(starEl).pointerEvents,
          flakes:el.querySelectorAll('.winter-fall-flake').length,
          fallDisplays:getComputedStyle(el.querySelector('.winter-snow-fall-zone')).display,
          anchorY:r.top,
          reduce};
      },reduce);
      assert.equal(snapshot.target,'ci-winter-underlay');
      assert.equal(snapshot.pointer,'none');
      assert.equal(snapshot.treeAnimation,'none');
      assert.equal(snapshot.starAnimation,reduce?'none':'wxPaperStarBreath');
      assert.equal(snapshot.starDisplay,reduce?'none':'block');
      assert.equal(snapshot.starPointer,'none');
      assert(snapshot.flakes>=(mobile?4:6)&&snapshot.flakes<=(mobile?6:12));
      if(reduce) assert.equal(snapshot.fallDisplays,'none');
      const photos=enabled.locator('.winter-paper-scene');
      const measured=await photos.evaluate(inspectPaperArt);
      const theme=measured.darkClass?'dark':'light';
      assertPaperMetrics(measured,theme,measured.width,snapshot.anchorY);
      const toggle = p.locator('.static-layout .theme-toggle');
      await toggle.click();
      await p.waitForFunction(d=>document.documentElement.classList.contains('dark-theme')===d,!measured.darkClass);
        await p.waitForFunction(()=>{
          const paper=document.querySelector('.winter-paper-scene');
          const active=paper?.closest('.winter-snow-origin');
          return paper?.querySelectorAll('img').length===(innerWidth<=768?3:4)&&active.classList.contains('is-dark')===document.documentElement.classList.contains('dark-theme')&&
            !document.body.classList.contains('theme-switching');
        },undefined,{timeout:7000});
      const after=await photos.evaluate(inspectPaperArt);
      assertPaperMetrics(after,theme==='dark'?'light':'dark',after.width,snapshot.anchorY);
      const rgba = v => (v.match(/-?(?:\d+\.?\d*|\.\d+)/g)||[]).map(Number);
      const palettes={light:theme==='light'?measured:after,dark:theme==='dark'?measured:after};
      assert.deepEqual([rgba(palettes.light.contact),rgba(palettes.dark.contact)],[[43,64,83,.17],[8,24,44,.3]]);
      await toggle.click();
      await p.waitForFunction(d=>document.documentElement.classList.contains('dark-theme')===d,measured.darkClass);
      const grounding={distances:measured.points.map(o=>({kind:o.k,delta:o.delta}))};
      // Queued visual paints are asynchronous. "No attached layer yet" does not
      // mean the preceding legitimate click has painted and drained. Witness
      // its actual coordinates before the next observer starts counting.
      await p.evaluate(({x,y})=>{
        window.__winterUnderlayCue=null;
        const samePosition = el => {
          const mark=el.querySelector('.winter-holiday-touch-mark');
          return mark && Math.abs(parseFloat(mark.style.getPropertyValue('--ws-h-x'))-x)<=2 &&
            Math.abs(parseFloat(mark.style.getPropertyValue('--ws-h-y'))-y)<=2;
        };
        const observer=new MutationObserver(records=>{
          for(const record of records) for(const el of record.addedNodes){
            if(el instanceof Element && el.matches('.winter-holiday-burst.is-global-festive') && samePosition(el)){
              window.__winterUnderlayCue=el;
              observer.disconnect();
              return;
            }
          }
        });
        observer.observe(document.body,{childList:true,subtree:true});
      },snapshot.point);
      if (mobile) await p.touchscreen.tap(snapshot.point.x,snapshot.point.y);
      else await p.mouse.click(snapshot.point.x,snapshot.point.y);
      await p.waitForFunction(()=>window.__winterTap===1);
      await p.waitForFunction(()=>!!window.__winterUnderlayCue,undefined,{timeout:3000});
      await p.waitForFunction(()=>!window.__winterUnderlayCue.isConnected,undefined,{timeout:2400});
      assert.equal(await enabled.locator('.winter-burst-particle').count(),0);
      const festiveTap = await verifyHolidayPointer(ctx,p,enabled,{mobile,reduce,engine});
      await pickRoute('dashboard','?christmas=0');
      await enabled.waitFor({state:'hidden'});
      await winter.locator('.winter-scene-snowman').waitFor({state:'visible'});
      assert.equal(await winter.locator('.ws-xmas-snowman').count(),0);
      assert.equal(await winter.locator('.winter-scene-lantern').count(),1);
      assert.equal(await winter.locator('.winter-scene-sleigh').count(),0);
      assert.equal(await p.evaluate(()=>localStorage.getItem('ez_christmas_mode')),null);
      if (!mobile) {
        await pickRoute('shop',round===3?'?christmas=1':'');
        assert.equal(new URL(p.url()).search,round===3?'?christmas=0':'?christmas=1');
        await calibrate();
        assert.equal(await enabled.locator('img.winter-scene-snowman').count(),1);
        await pickRoute('docs','?christmas=1');
        await enabled.waitFor({state:'hidden'});
      }
      console.log('[HARK CHRISTMAS PASS]',JSON.stringify({mode:online?'online':'compiled',engine,round,mobile,reduce,star:reduce?'reduced-off':'breath',
        palettes: {light:palettes.light.contact,dark:palettes.dark.contact},grounding:grounding.distances,flakes:snapshot.flakes,festiveTap,sourceRoute:mobile?'dashboard':'dashboard→shop→docs',offPersists:false,searchRetainedAcrossLogin:true,clickThrough:true}));
    } finally { await ctx.close(); }
  }
}
async function verifyGlobalHoliday(browser,base,engine) {
  for(const touch of [false,true]){
    const opts={viewport:touch?{width:390,height:844}:{width:1440,height:900},hasTouch:touch,isMobile:touch,reducedMotion:'no-preference'};
    const [ctx,page]=await open(browser,base,{...opts,fixtureEntrySearch:'christmas=1'},true);
    const fire=locator=>touch?locator.tap():locator.click();
    const layer=page.locator('.winter-holiday-burst');
    const sword=layer.locator('svg.is-sock').first();
    try{
      await layer.waitFor({state:'detached',timeout:2400});
      const nav=page.locator('.static-layout a.nav-item[href="#/invite"]');
      await fire(nav);
      await page.waitForURL(/#\/invite(?:\?|$)/);
      await sword.waitFor({state:'visible'});
      assert.equal(await layer.evaluate(el=>getComputedStyle(el).pointerEvents),'none');
      await layer.waitFor({state:'detached',timeout:2400});
      const outside=await page.evaluate(()=>{
        const target=[...document.querySelectorAll('.dashboard-container, .content-area, .main-board')].find(e=>{
          const r=e.getBoundingClientRect(); return r.width>80&&r.height>100;
        });
        return Boolean(target);
      });
      assert(outside,'navigation must render site content');
      // Use the actual return nav, then verify URL suppression on the Invite route.
      const home=page.locator('.static-layout a.nav-item[href="#/dashboard"]');
      await fire(home); await page.waitForURL(/#\/dashboard(?:\?|$)/); await sword.waitFor({state:'visible'});
      await layer.waitFor({state:'detached',timeout:2400});
      await page.evaluate(()=>{location.hash='#/invite?christmas=0';});
      await page.waitForURL(/#\/invite\?christmas=0$/);
      const homeOff=page.locator('.static-layout a.nav-item[href="#/dashboard"]');
      // The disabled state is checked on a stationary control, not a navigation
      // which could remove the explicit route override before pointer delivery.
      await page.evaluate(()=>{
        const b=document.createElement('button'); b.type='button'; b.id='ci-global-disabled';
        b.textContent='Off sample'; b.style.cssText='position:fixed;left:30px;top:115px;z-index:9900';
        b.onclick=()=>{window.__globalOff=(window.__globalOff||0)+1;};
        document.body.append(b);
      });
      await fire(page.locator('#ci-global-disabled'));
      assert.equal(await page.evaluate(()=>window.__globalOff),1);
      assert.equal(await layer.count(),0);
      assert.equal(await homeOff.count(),1);
      console.log('[HARK GLOBAL HOLIDAY PASS]',JSON.stringify({engine,input:touch?'touch':'mouse',navigation:true,disabled:true}));
    }finally{await ctx.close();}
    const extra=await browser.newContext({...opts,colorScheme:'light'});
    try{
      await extra.route('**/*',route=>new URL(route.request().url()).origin===base?route.continue():route.abort());
      const p=await extra.newPage();
      await p.goto(base+'/?christmas=1#/login',{waitUntil:'domcontentloaded'});
      const field=p.locator('#email');
      await fire(field);
      await p.locator('.winter-holiday-burst svg.is-sock').first().waitFor({state:'visible'});
      assert.equal(await field.evaluate(e=>e===document.activeElement),true,'login field still focused');
      await p.goto(base+'/landing01.html?christmas=1',{waitUntil:'domcontentloaded'});
      const scene=p.locator('.scenes [data-scene="work"]');
      await scene.waitFor({state:'visible'});
      await p.bringToFront();
      assert.equal(await p.evaluate(()=>document.documentElement.dataset.theme),'light','standalone Work scene is the light theme control');
      await p.evaluate(()=>{
        const selector='.scenes [data-scene="work"]';
        const work=document.querySelector(selector);
        if(!work||document.querySelector('.winter-holiday-burst'))throw new Error('standalone probe precondition');
        const q=window.__harkWorkProof={down:0,up:0,click:0,insert:0,painted:0,removed:0,hidden:document.hidden,matched:false,xy:null,clickXY:null,markXY:null,origin:false,inert:false};
        let owned=null,last=0;
        const paints=(n)=>{
          const r=n.getBoundingClientRect();
          if(r.width<=0||r.height<=0||r.right<=0||r.bottom<=0||r.left>=innerWidth||r.top>=innerHeight)return false;
          for(let e=n;e instanceof Element;e=e.parentElement){
            const s=getComputedStyle(e);
            if(s.display==='none'||s.visibility!=='visible'||Number(s.opacity)<=.01)return false;
          }
          return true;
        };
        document.addEventListener('pointerdown',e=>{
          if(e.isTrusted&&!document.hidden&&e.composedPath().includes(work)){
            q.down=performance.now();
            q.xy=[Math.round(e.clientX),Math.round(e.clientY)];
            q.matched=document.elementFromPoint(e.clientX,e.clientY)?.closest(selector)===work;
          }
        },true);
        document.addEventListener('pointerup',e=>{
          if(e.isTrusted&&q.down&&e.composedPath().includes(work))q.up=performance.now();
        },true);
        document.addEventListener('click',e=>{
          if(e.isTrusted&&e.detail>=1&&e.button===0&&q.down&&q.up&&e.composedPath().includes(work)){
            q.click=performance.now();q.clickXY=[e.clientX,e.clientY];
          }
        },true);
        const sample=t=>{
          last=0;
          if(!q.painted&&owned?.isConnected){
            if(waitsOwnedSock()){
              q.painted=performance.now();
              q.inert=getComputedStyle(owned).pointerEvents==='none';
            }
            else schedule();
          }
        };
        const waitsOwnedSock=()=>[...owned.querySelectorAll('svg.is-sock')].some(paints);
        const schedule=()=>{if(!last)last=requestAnimationFrame(sample);};
        new MutationObserver(rs=>{
          for(const r of rs){
            for(const n of r.addedNodes)if(q.click&&!owned&&n instanceof Element&&n.matches('.winter-holiday-burst.is-global-festive')){
              const mark=n.querySelector('.winter-holiday-touch-mark');
              if(!mark||!q.clickXY)continue;
              const mx=parseFloat(mark.style.getPropertyValue('--ws-h-x')),my=parseFloat(mark.style.getPropertyValue('--ws-h-y'));
              const ex=Math.max(17,Math.min(innerWidth-17,q.clickXY[0])),ey=Math.max(18,Math.min(innerHeight-18,q.clickXY[1]));
              q.markXY=[mx,my];
              q.origin=Math.hypot(mx-ex,my-ey)<=2;
              if(!q.origin)continue;
              owned=n;q.insert=performance.now();schedule();
            }
            for(const n of r.removedNodes)if(n===owned){q.removed=performance.now();q.remaining=document.querySelectorAll('.winter-holiday-burst').length;}
          }
        }).observe(document.body,{subtree:true,childList:true});
      });
      const workProof=()=>p.evaluate(()=>window.__harkWorkProof);
      try{
        await fire(scene);
        // The paint is transient and the runner can poll late. Keep the 30s outer
        // bound, and measure both appearance and cleanup in the same page clock.
        await p.waitForFunction(()=>window.__harkWorkProof.painted>0&&window.__harkWorkProof.removed>0,null,{timeout:30000});
        const proof=await workProof();
        assert(proof.matched&&proof.origin&&proof.inert&&proof.down&&proof.up>=proof.down&&proof.click>=proof.up&&proof.insert>=proof.click&&proof.painted>=proof.insert&&!proof.hidden,'native Work input or painted sock proof missing');
        assert.equal(await scene.getAttribute('aria-selected'),'true');
        assert(proof.painted-proof.click<=30000,'paint deadline');
        assert(proof.removed>=proof.painted&&proof.removed-proof.insert<=2400&&proof.remaining===0,'real cleanup exceeded the original 2400ms bound');
        console.log('HARK_RECOVERY_WORK '+JSON.stringify({engine,input:touch?'touch':'mouse',result:'pass',proof:await workProof()}));
      }catch(error){
        console.error('HARK_RECOVERY_WORK '+JSON.stringify({engine,input:touch?'touch':'mouse',result:'fail',kind:error.name,proof:await workProof()}));
        throw error;
      }
      if (online && new URL(base).hostname==='ez1105-hark-demo.vercel.app') {
        await p.goto(base+'/#/login',{waitUntil:'domcontentloaded'});
        await fire(p.locator('#email'));
        await p.locator('.winter-holiday-burst svg.is-sock').first().waitFor({state:'visible',timeout:3500});
        await p.goto(base+'/landing01.html?christmas=0',{waitUntil:'domcontentloaded'});
        const work=p.locator('.scenes [data-scene="work"]');
        await fire(work);
        assert.equal(await work.getAttribute('aria-selected'),'true','opt-out leaves the normal control intact');
        assert.equal(await p.locator('.winter-holiday-burst').count(),0,'explicit opt-out must override exact DEMO-host default');
      }
      console.log('[HARK GLOBAL ENTRY POINTS PASS]',JSON.stringify({engine,input:touch?'touch':'mouse',login:true,standaloneLanding:true,
        fixedDemoDefault:online,explicitOptOut:online}));
    }finally{await extra.close();}
  }
}

async function verifyThemedNoticeClose(browser, base, engine) {
  const short = '<p>站点营业时间已更新，您可以通过个人面板查看最新服务安排。</p>';
  const paragraph = '请在使用服务前核对版本与操作说明，保留配置备份。若升级后遇到异常，可从个人面板查看修复进度，或参考帮助中心的常见问题。';
  const long = '<div style="width: 925px; max-width: 500px"><h3>公告说明与操作指南</h3><p>' + paragraph + '</p><ol>' +
    ('<li><strong>使用说明：</strong>' + paragraph + paragraph + '</li>').repeat(10) +
    '</ol><div style="background: #eef4fa;padding: 18px"><p>' + paragraph + '</p></div></div>';
  // A 1152 CSS-px viewport also represents a 1440-pixel screen at 125% scaling.
  for (const [width,height,dpr] of [[390,844,3],[1152,720,1.25],[1440,900,1],[1536,864,1.25],[1920,1080,1]]) {
    const touch=width<=640;
    const expectedWidth=touch?width-28:Math.max(540,Math.min(800,width*.525));
    for (const theme of ['light','dark']) for (const [length,article] of [['short',short],['long',long]]) {
      const [ctx,page]=await open(browser,base,{
        fixtureDetailsArticle:article,fixtureInitialTheme:theme,viewport:{width,height},
        hasTouch:touch,isMobile:touch,colorScheme:theme,deviceScaleFactor:dpr,reducedMotion:touch?'reduce':'no-preference'
      });
      const panel=page.locator('dialog[open].notice-modal-layer .notice-modal');
      const cta=panel.locator('.popup-action-btn');
      const submit=target=>touch?target.tap():target.click();
      async function inspect(entry) {
        await panel.waitFor({state:'visible'});
        await page.waitForFunction(theme=>document.documentElement.classList.contains('dark-theme')===(theme==='dark'),theme);
        await panel.evaluate(el=>Promise.all(el.getAnimations().map(a=>a.finished.catch(()=>{}))));
        const x=await panel.evaluate(el=>{
          const b=el.querySelector('.popup-action-btn'), c=el.querySelector('.notice-modal-content');
          const p=c.querySelector('.notice-content'), a=p.firstElementChild, r=el.getBoundingClientRect();
          const token=document.createElement('span');
          token.style.cssText='position:absolute;visibility:hidden;background-color:var(--theme-color);color:var(--btn-text-color,#fff)';
          b.parentElement.append(token);
          const expected=[getComputedStyle(token).backgroundColor,getComputedStyle(token).color];
          token.remove();
          const actual=[getComputedStyle(b).backgroundColor,getComputedStyle(b).color];
          return {w:r.width,h:r.height,left:r.left,dpr:devicePixelRatio,layoutW:innerWidth,close:[b.offsetWidth,b.offsetHeight],
            body:[c.clientWidth,c.scrollWidth,c.clientHeight,c.scrollHeight],inner:p.offsetWidth,article:a.getBoundingClientRect().width,actual,expected};
        });
        assert.deepEqual(x.actual,x.expected,'Close must use the global theme in '+theme+' via '+entry);
        assert(Math.abs(x.w-expectedWidth)<1.25&&x.inner>=expectedWidth-42&&x.article>=x.inner-1&&x.body[1]<=x.body[0]+1,
          'reading column cannot keep a second fixed width: '+JSON.stringify({width,entry,x}));
        assert(x.close[1]>=43);
        assert(length==='long'?x.body[3]>=x.body[2]+300:x.h<height*.4,
          'long articles scroll internally and short articles stay content-sized: '+JSON.stringify({entry,width,length,x}));
        if(!touch){
          await cta.hover();
          assert.equal(await cta.evaluate(b=>getComputedStyle(b).backgroundColor),x.expected[0]);
          const tilt=await panel.evaluate(el=>{const m=new DOMMatrixReadOnly(getComputedStyle(el).transform);return [m.m13,m.m23];});
          assert.deepEqual(tilt,[0,0],'detail dialog must not inherit pointer Tilt');
        }
        console.log('[HARK NOTICE THEMED CLOSE PASS]',JSON.stringify({engine,width,height,theme,length,entry,...x}));
      }
      try {
        await submit(page.locator(oldTitleTarget(0)));
        await inspect('opening-popup');
        await submit(cta);
        await panel.waitFor({state:'hidden'});
        await submit(page.locator('.notice-card').getByRole('button',{name:/查看详情|View Details/i}));
        await inspect('permanent-card');
        if(touch) await submit(cta); else await page.keyboard.press('Escape');
        await panel.waitFor({state:'hidden'});
        assert.equal(await page.locator(STACK).count(),0);
      } finally { await ctx.close(); }
    }
  }
}

async function verifyResponsiveDetails(browser, base, engine) {
  const article = '<p>' + '2026ChristmasNoticeUnbrokenToken'.repeat(14) + '</p>' +
    '<p>Long announcement content: actual overflow should remain inside the reading body.</p>'.repeat(45);
  const cases = [[320,540],[390,844],[640,700],[641,700],[768,768],[769,768],[820,1180],
    [1023,700],[1024,700],[1440,900],[1920,1080]];
  for (const [width,height] of cases) {
    const touch=width<=640;
    const [ctx,page]=await open(browser,base,{
      fixtureDetailsArticle:article, viewport:{width,height}, hasTouch:touch, isMobile:touch,
      colorScheme:width%2===0?'dark':'light',reducedMotion:'reduce'
    });
    const layer=page.locator('dialog[open].notice-modal-layer');
    const panel=layer.locator('.notice-modal');
    const cta=panel.locator('.popup-action-btn');
    const close=panel.locator('.popup-close-btn');
    const articlePane=panel.locator('.notice-modal-content');
    async function measure(w,h,rotated=false) {
      const wantedWidth=w<=640?w-28:w<=1023?Math.min(540,w*.86):Math.max(540,Math.min(800,w*.525));
      const wantedHeight=h*(w<=768?.75:.8);
      // Wait for the app to update its published height on resize, not for a good geometry assertion.
      await panel.evaluate((el,wanted)=>new Promise((resolve,reject)=>{
        const since=performance.now();
        function sample() {
          if (Math.abs(parseFloat(getComputedStyle(el).maxHeight)-wanted)<1) return resolve();
          if (performance.now()-since>2500) return reject(Error('details max-height did not follow the live viewport'));
          requestAnimationFrame(sample);
        }
        sample();
      }),wantedHeight);
      const x=await panel.evaluate(el=>{
        const box=e=>{const b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,end:b.bottom,right:b.right}};
        const c=el.querySelector('.notice-modal-content'), f=el.querySelector('.notice-modal-footer');
        const b=el.querySelector('.popup-action-btn'), a=el.querySelector('.popup-close-btn');
        return {panel:box(el),article:box(c),footer:box(f),button:box(b),close:box(a),
          articleW:c.clientWidth,articleScrollW:c.scrollWidth,articleH:c.clientHeight,articleScrollH:c.scrollHeight,
          overflow:getComputedStyle(c).overflowY,
          footerPad:parseFloat(getComputedStyle(f).paddingLeft)+parseFloat(getComputedStyle(f).paddingRight),
          viewport:[innerWidth,innerHeight],maxHeight:parseFloat(getComputedStyle(el).maxHeight)};
      });
      assert.deepEqual(x.viewport,[w,h]);
      assert(Math.abs(x.panel.w-wantedWidth)<1.25&&Math.abs(x.panel.h-wantedHeight)<2,
        'release viewport tiers not applied: '+JSON.stringify({engine,w,h,wantedWidth,wantedHeight,x}));
      assert(x.panel.x>=13&&x.panel.right<=w-13&&x.panel.y>=12&&x.panel.end<=h-12,
        'details panel must fit with viewport gutters: '+JSON.stringify({engine,w,h,x}));
      assert(x.overflow==='auto'&&x.articleScrollH>x.articleH+300&&x.articleScrollW<=x.articleW+1&&x.articleH>=70,
        'long and unbroken notice must wrap and scroll internally: '+JSON.stringify({engine,w,h,x}));
      assert(x.close.h>=43&&x.close.y>=x.panel.y-1&&x.button.h>=43&&x.button.end<=x.panel.end+1);
      if (w<=640) assert(Math.abs(x.button.w-(x.footer.w-x.footerPad))<1.25,'mobile Close spans the safe footer width');
      // Same layout snapshot: during a live rotation, unrelated viewport recentering
      // between remote browser calls must not be counted as the footer scrolling.
      const bodyScroll=await panel.evaluate(el=>{
        const body=el.querySelector('.notice-modal-content');
        const button=el.querySelector('.popup-action-btn');
        body.scrollTop=0;
        const from=button.getBoundingClientRect().y;
        body.scrollTop=400;
        return {from,to:button.getBoundingClientRect().y,top:body.scrollTop};
      });
      assert(bodyScroll.top>100&&Math.abs(bodyScroll.to-bodyScroll.from)<.7,
        'footer moves with body scroll: '+JSON.stringify({engine,w,h,bodyScroll}));
      console.log('[HARK RESPONSIVE DETAILS PASS]',JSON.stringify({engine,w,h,rotated,
        panel:[x.panel.w,x.panel.h],gutter:x.panel.x,body:[x.articleH,x.articleScrollH],
        bodyWidths:[x.articleW,x.articleScrollW],footerButton:[x.button.w,x.button.h]}));
    }
    try {
      if(touch) await page.locator(oldTitleTarget(0)).tap();
      else await page.locator(oldTitleTarget(0)).click();
      await panel.waitFor({state:'visible'});
      assert.equal(await page.locator(STACK).count(),0);
      await measure(width,height);
      if(width===390){
        await page.setViewportSize({width:844,height:390});
        await measure(844,390,true);
      }
      if(touch) await close.tap();
      else { await cta.focus(); await page.keyboard.press('Escape'); }
      await layer.waitFor({state:'hidden'});
    } finally {await ctx.close();}
  }
}

(async()=>{
  const {base,close}=await serve();
  try {
    const engines=online && process.env.WINTER_ONLINE !== 'true' ? [['chromium',chromium]] : [['chromium',chromium],['webkit',webkit]];
    for(const [name,engine] of engines){
      const b=await engine.launch({headless:true});
      try {
        if (baseline) { await imports(b,base); continue; }
        console.log('HARK_RECOVERY_ROUTE '+JSON.stringify({engine:name,phase:'voucher-label'}));
        await verifyTrafficVoucherLabel(b,base,name);
        console.log('HARK_RECOVERY_ROUTE '+JSON.stringify({engine:name,phase:'notice-detail-responsive'}));
        await verifyResponsiveDetails(b,base,name);
        console.log('HARK_RECOVERY_ROUTE '+JSON.stringify({engine:name,phase:'notice-close-theme'}));
        await verifyThemedNoticeClose(b,base,name);
        console.log('HARK_RECOVERY_ROUTE '+JSON.stringify({engine:name,phase:'global-holiday-and-entry-points'}));
        await verifyGlobalHoliday(b,base,name);
        console.log('HARK_RECOVERY_ROUTE '+JSON.stringify({engine:name,phase:'global-holiday-pass'}));
        for(let round=1;round<=3;round++){
          // Press, drag and release: covered by the historic-real-announcements suite.
          await instant(b,base,'keyboard',round%2); await instant(b,base,'reduce',1-round%2); await deliberateBackdrop(b,base);
          await imports(b,base);
          await keyboardNav(b,base,round);
          if(!online || process.env.WINTER_ONLINE==='true') await winterScene(b,base,name,round);
          console.log(`[HARK KEYBOARD PASS] engine=${name} round=${round} copy=pass QR-Escape-return=pass QR-native-BODY-fallback=pass QR-no-focus-steal=pass QR-rapid-reopen=pass QR-open-early-transition-post-transition-body=pass native-Shadowrocket-trusted-click-no-launch=pass import-return=pass nav-hide-tab-reveal=pass`);
          console.log(`[HARK IMPORT ROUTE PASS] mode=${online?'online':'compiled'} engine=${name} round=${round} ios-default=Shadowrocket ios-more=Singbox,Loon disabled-ios-entries=absent keyboard-aria=pass captured-schemes=2 Android=pass reset=pass copy-QR=present`);
          console.log(`[HARK NOTICE ROUTE PASS] engine=${name} round=${round} keyboard=reduced-motion=backdrop PASS`);
        }
      } finally {await b.close();}
    }
  } finally {await close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
