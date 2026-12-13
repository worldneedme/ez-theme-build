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
  const { fixtureTheme, ...browserOptions } = opts;
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', ...browserOptions });
  if (fixtureTheme) await ctx.addInitScript(theme => {
    try { localStorage.setItem('theme', theme); } catch {}
  }, fixtureTheme);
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
    await page.goto(base + '/#/login', {waitUntil:'domcontentloaded'});
    await page.locator('#email').fill('notice-fixture@example.test');
    await page.locator('#password').fill('FixtureOnlyNoServicePassword!1');
    await page.locator('button[type=submit]').click();
    await page.waitForURL('**/#/dashboard',{timeout:20000});
    if (!imports) {
      await page.locator(STACK+' .notice-stack-card-1').waitFor({state:'visible'});
      assert(servedNotices > 0, 'actual app must get both notices from its normal endpoint');
    }
    assert.deepEqual(errors,[]);
    return [ctx,page];
  } catch (e) { await ctx.close(); throw e; }
}
const q = i => STACK+' .notice-stack-card-'+i;
async function center(page,s) {
  const bb=await page.locator(s).boundingBox();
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
async function desktop(b,base,i) {
  const [ctx,p]=await open(b,base,{});
  try {
    const s=q(i), hoverPoint=await center(p,s);
    const before=await p.locator(s).evaluate(el=>[el.offsetWidth,el.offsetHeight,el.offsetTop]);
    await p.mouse.move(hoverPoint.x,hoverPoint.y);
    await probe(p,s,'hover'); await probe(p,q(1-i),'peer');
    await p.mouse.move(hoverPoint.x+42,hoverPoint.y);
    await probe(p,s,'follow');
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
    const s=q(i), point=await center(p,s);
    if (name==='chromium') {
      const c=await ctx.newCDPSession(p);
      const t=(type,coords)=>c.send('Input.dispatchTouchEvent',{type,touchPoints:coords?[{...coords,id:1}]:[]});
      await t('touchStart',point); await probe(p,s,'press');
      assert.equal(await p.locator(s).getAttribute('data-notice-hover'),null);
      await t('touchMove',{x:point.x,y:point.y+35}); await t('touchEnd'); await probe(p,s,'rest');
      assert.equal(await p.locator(DETAILS).count(),0,'real touch swipe opened detail');
      assert.equal(await p.locator(STACK+' [data-notice-releasing]').count(),0,'touch swipe must not arm a delayed open');
      assert.deepEqual(await p.evaluate(()=>window.__noticeWrites),[]);
    }
    await watchFrames(p,s);
    await p.touchscreen.tap(point.x,point.y);
    await verifyOpened(p,i?B:A,true,'touch');
  } finally {await ctx.close();}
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
      await p.mouse.move(point.x,point.y); await probe(p,s,'rest');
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
    const more=section.locator('[role=button][aria-expanded]');
    const iosCollapsed=await names();
    assert.equal(iosCollapsed.length,2);
    assert.equal(iosCollapsed[0],'Shadowrocket');
    assert.equal(await more.getAttribute('aria-expanded'),'false');
    await more.click();
    assert.equal(await more.getAttribute('aria-expanded'),'true');
    const expanded=await names();
    assert.deepEqual(expanded.slice(0,-1),['Shadowrocket','Singbox','Loon']); // exact active Hark config; four false flags stay hidden
    assert.equal(await section.getByText(/^(Surge|Stash|Quantumult X|Hiddify)$/).count(),0);
    if (baseline) console.log('[HARK IMPORT BASELINE] old DEMO: Shadowrocket by default; More expands to Singbox and Loon');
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
    await card.locator('.close-btn').click();
    await card.waitFor({state:'hidden'});
    await p.locator('.subscription-actions button').filter({hasText:/导入订阅|Import\s+Subscription/i}).click();
    assert.deepEqual(await names(),iosCollapsed,'reopening resets iOS expansion');
  } finally {await ctx.close();}
}
const NAV='.slide-tabs-container.hark-motion-nav-prototype';
async function navState(page) {
  return page.locator(NAV).evaluate(nav=>{
    const rail=nav.querySelector('.slide-tabs-wrapper'), pill=nav.querySelector('.slider-indicator');
    const box=el=>{const r=el.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
    const n=getComputedStyle(nav), p=getComputedStyle(pill), after=getComputedStyle(pill,'::after'), track=getComputedStyle(rail);
    const active=nav.querySelector('.nav-item.active'), m=new DOMMatrixReadOnly(p.transform==='none'?undefined:p.transform);
    const face=new DOMMatrixReadOnly(after.transform==='none'?undefined:after.transform);
    const viewport=window.visualViewport?.height ?? window.innerHeight;
    const declaredBottom=Array.from(document.styleSheets).some(sheet=>{
      const find=rules=>Array.from(rules).some(rule=>rule.selectorText?.includes('.slide-tabs-container')&&
        rule.style?.bottom?.includes('safe-area-inset-bottom') || (rule.cssRules&&find(rule.cssRules)));
      try{return find(sheet.cssRules)}catch{return false}
    });
    return {width:innerWidth,bottom:n.bottom,top:n.top,air:viewport-nav.getBoundingClientRect().bottom,declaredBottom,
      active:active?.getAttribute('href'), activeCount:nav.querySelectorAll('.nav-item.active').length,
      pillCount:nav.querySelectorAll('.slider-indicator').length, x:m.m41,w:pill.offsetWidth,opacity:Number(p.opacity),
      expected:active?{x:active.offsetLeft+(innerWidth<=480?2:innerWidth<=768?3:0),w:active.offsetWidth-(innerWidth<=480?4:innerWidth<=768?6:0)}:null,
      duration:p.transitionDuration, transform:p.transitionProperty, slideBlur:p.backdropFilter||p.webkitBackdropFilter,
      surface:after.content, surfaceGradients:after.backgroundImage, surfaceTint:after.backgroundColor,
      shrink:face.m11, surfaceDuration:after.transitionDuration, railBlur:track.backdropFilter||track.webkitBackdropFilter,
      railColor:track.backgroundColor, railBorder:track.borderTopColor, surfaceEdge:after.borderTopColor,
      lightTint:n.getPropertyValue('--hark-nav-light').trim(), goldTint:n.getPropertyValue('--hark-nav-gold').trim(),
      labelInk:active?getComputedStyle(active.querySelector('.nav-text')).color:null,
      iconInk:active?getComputedStyle(active.querySelector('.nav-icon svg')).color:null,
      otherInk:getComputedStyle(nav.querySelector('.nav-item:not(.active) .nav-text')).color,
      themeDark:document.documentElement.matches('.dark,.dark-theme,.hark-boot-dark')||document.body.matches('.dark,.dark-theme'),
      fixed:nav.querySelectorAll('.nav-item').length===4?Array.from(nav.querySelectorAll('.nav-item')).flatMap(a=>[...box(a.querySelector('.nav-icon svg')),...box(a.querySelector('.nav-text'))]):[],
    };
  });
}
async function readyNav(page) {
  await page.locator(NAV+' .nav-item.active').waitFor({state:'visible'});
  await page.waitForFunction(q=>{
    const root=document.querySelector(q), a=root?.querySelector('.nav-item.active'),p=root?.querySelector('.slider-indicator');
    if(!a||!p)return false;
    const c=getComputedStyle(p);
    if(Number(c.opacity)<.98)return false;
    const m=new DOMMatrixReadOnly(c.transform==='none'?undefined:c.transform);
    const inset=innerWidth<=480?2:innerWidth<=768?3:0;
    return Math.abs(m.m41-a.offsetLeft-inset)<.55 && Math.abs(p.offsetWidth-a.offsetWidth+inset*2)<.55;
  },NAV,{timeout:6000});
}
async function removeBlurFeatureRule(page) {
  return page.evaluate(()=>{
    let removed=0;
    const scan=owner=>{
      for(const [i,rule] of Array.from(owner.cssRules).entries()){
        if(rule.conditionText?.includes('backdrop-filter') && rule.cssText.includes('hark-motion-nav-prototype') &&
           rule.cssText.includes('hark-nav-rail-clear') && rule.cssText.includes('blur(4px)')){
          owner.deleteRule(i); removed++; return true;
        }
        if(rule.cssRules&&scan(rule))return true;
      }
      return false;
    };
    for(const sheet of document.styleSheets){try{if(scan(sheet))break}catch{}}
    return removed;
  });
}
function closeToGeometry(before,after){
  assert.equal(before.fixed.length,32);
  assert.equal(after.fixed.length,32);
  const shift=Math.max(...before.fixed.map((a,i)=>Math.abs(a-after.fixed[i])));
  assert(shift<=1.2,'nav label/icon typography or position moved '+shift+'px');
  return Number(shift.toFixed(2));
}
function color(value) {const parts=(value??'').match(/[\d.]+/g);assert(parts?.length>=3,'bad computed color '+value);return parts.map(Number);}
const blend=(front,base)=>base.map((v,i)=>front[i]*(front[3]??1)+v*(1-(front[3]??1)));
const lum=(rgb)=>rgb.map(x=>x/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((x,v,i)=>x+v*[.2126,.7152,.0722][i],0);
const contrast=(a,b)=>(Math.max(lum(a),lum(b))+.05)/(Math.min(lum(a),lum(b))+.05);
function minContrast(s,dark) {
  const bases=dark?[[15,28,46],[36,64,95]]:[[63,111,166],[221,233,244]];
  let picked=Infinity, idle=Infinity;
  for (const base of bases) {
    const rail=blend(color(s.railColor),base);
    const fill=blend(color(s.surfaceTint),rail);
    const candidates=[fill,blend(color(s.lightTint),fill),blend(color(s.goldTint),fill)];
    for(const b of candidates) picked=Math.min(picked,contrast(color(s.labelInk),b));
    idle=Math.min(idle,contrast(color(s.otherInk),rail));
  }
  return {picked:Number(picked.toFixed(2)),idle:Number(idle.toFixed(2))};
}
async function actualBadges(page,strictOverlay=true) {
  const b=await page.locator(NAV).evaluate(nav=>{
    const pick=s=>{
      const e=nav.querySelector(s);if(!e)return null;
      const c=getComputedStyle(e),r=e.getBoundingClientRect();
      const hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
      return {bg:c.backgroundColor,img:c.backgroundImage,z:c.zIndex,label:c.color,hit:hit===e||e.contains(hit),size:[r.width,r.height]};
    };
    return {red:pick('.badge-invite'),blue:pick('.badge-more'),layer:getComputedStyle(nav.querySelector('.indicator-container')).zIndex};
  });
  assert(b.red&&b.blue,'Both promotion badges must exist in the actual shop nav');
  // This is the shipping global _r35-ux.scss palette (!important), not the
  // earlier, overridden declaration in SlideTabsNav's base stylesheet.
  assert.deepEqual(color(b.red.bg).slice(0,3),[215,0,21]);
  const gradient=b.blue.img.replace(/\s+/g,'');
  for (const expected of ['rgb(0,98,204)','rgb(0,64,221)']) assert(gradient.includes(expected),gradient);
  for(const q of [b.red,b.blue]) {
    assert(q.size[0]>8&&q.size[1]>7,'missing badge geometry '+JSON.stringify(b));
    if (strictOverlay) assert(q.hit&&Number(q.z)>Number(b.layer),'badge visually occluded: '+JSON.stringify(b));
    assert.deepEqual(color(q.label).slice(0,3),[255,255,255]);
  }
  b.contrast={red:Number(contrast([255,255,255],[215,0,21]).toFixed(2)),
    blue:Number(Math.min(contrast([255,255,255],[0,98,204]),contrast([255,255,255],[0,64,221])).toFixed(2))};
  assert(b.contrast.red>=4.5&&b.contrast.blue>=4.5,'badge AA contrast not met');
  return b;
}
async function unifiedGlass(browser,base,engine,round,size,theme,prior=false) {
  const wide=size==='desktop', dark=theme==='dark';
  const opts=wide?{viewport:{width:1200,height:850},fixtureTheme:theme,colorScheme:theme}:
    {viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1,fixtureTheme:theme,colorScheme:theme};
  const [ctx,p]=await open(browser,base,opts,true);
  try {
    await readyNav(p);
    const before=await navState(p);
    assert(before.active.endsWith('/dashboard')&&before.pillCount===1&&before.activeCount===1);
    assert.equal(before.themeDark,dark);
    if(wide) assert(before.width===1200&&parseFloat(before.top)>=0&&parseFloat(before.top)<=32&&before.air>500,'desktop position must stay top');
    else assert(before.width===390&&before.declaredBottom&&before.air>=15&&Math.abs(before.air-parseFloat(before.bottom))<2,'mobile position and safe-area must stay bottom');

    const target=p.locator(NAV+' .nav-item[href$="/shop"]');
    if(prior){
      if(wide)assert.equal(before.surface,'none');
      else if(dark)assert.deepEqual(color(before.surfaceTint).slice(0,3),[64,87,117]);
      if(wide)await target.click();else await target.tap();
      await p.waitForURL('**/#/shop',{timeout:9000});
      await readyNav(p);
      const previous=await navState(p);
      assert(previous.active.endsWith('/shop')&&previous.pillCount===1&&previous.activeCount===1);
      const originalBadges=await actualBadges(p,false);
      console.log('[HARK GLASS THEME BASELINE]',JSON.stringify({engine,size,theme,oldTint:before.surfaceTint,oldHasPseudo:before.surface!=='none',shop:previous.active,red:originalBadges.red.bg,blue:originalBadges.blue.img}));
      return;
    }
    assert(before.surfaceGradients.includes('linear-gradient')&&before.surface!=='none');
    assert.equal(before.slideBlur,'none');
    assert.deepEqual(color(before.surfaceTint).slice(0,3),dark?[20,31,50]:[255,247,230]);
    assert.deepEqual(color(before.surfaceEdge).slice(0,3),dark?[232,189,116]:[142,96,32]);
    const supports=await p.evaluate(()=>CSS.supports('backdrop-filter','blur(4px)')||CSS.supports('-webkit-backdrop-filter','blur(4px)'));
    assert.equal(before.railBlur,supports?'blur(4px)':'none');
    assert.deepEqual(color(before.railColor).slice(0,3),dark?(supports?[15,26,43]:[14,24,39]):[255,250,241]);
    let press='tap';
    if(wide || engine==='chromium'){
      const bb=await target.boundingBox();assert(bb);
      const point={x:bb.x+bb.width/2,y:bb.y+bb.height/2};
      if(wide)await p.mouse.move(point.x,point.y);
      const native=wide?null:await ctx.newCDPSession(p);
      if(wide) await p.mouse.down();
      else await native.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{...point,id:1}]});
      try{
        await p.waitForFunction(q=>{
          const el=document.querySelector(q+' .slider-indicator');
          const c=getComputedStyle(el,'::after');
          return Math.abs(new DOMMatrixReadOnly(c.transform).m11-.975)<.005;
        },NAV,{timeout:4000});
        closeToGeometry(before,await navState(p));
        press=wide?'mouse-hold':'physical-touch-hold';
      } finally {
        if(wide)await p.mouse.up();
        else await native.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
      }
    } else await target.tap();
    await p.waitForURL('**/#/shop',{timeout:9000});
    await readyNav(p);
    const shop=await navState(p);
    assert(shop.active.endsWith('/shop')&&shop.activeCount===1&&shop.pillCount===1&&Math.abs(shop.x-before.x)>42);
    assert.equal(shop.duration,'0.28s, 0.28s');
    assert.equal(shop.transform,'transform, width');
    assert.deepEqual(color(shop.labelInk).slice(0,3),dark?[255,229,173]:[89,62,34]);
    assert.deepEqual(color(shop.iconInk),color(shop.labelInk),'icon still uses old global accent');
    const shift=closeToGeometry(before,shop);
    const ratio=minContrast(shop,dark);
    assert(ratio.picked>=4.5&&ratio.idle>=4.5,'contrast simulation '+JSON.stringify(ratio));
    const badges=await actualBadges(p);
    if(supports){
      assert.equal(await removeBlurFeatureRule(p),1);
      const fallback=await navState(p);
      assert.equal(fallback.railBlur,'none');
      assert.deepEqual(color(fallback.railColor).slice(0,3),dark?[14,24,39]:[255,250,241]);
      assert(fallback.surfaceGradients.includes('linear-gradient'),'fallback material disappeared');
    }
    await p.emulateMedia({reducedMotion:'reduce',colorScheme:theme});
    const home=p.locator(NAV+' .nav-item[href$="/dashboard"]');
    if(wide)await home.click();else await home.tap();
    await p.waitForURL('**/#/dashboard',{timeout:9000}); await readyNav(p);
    const reduced=await navState(p);
    assert.equal(reduced.duration,'0s');assert.equal(reduced.transform,'none');assert.equal(reduced.surfaceDuration,'0s');assert.equal(reduced.shrink,1);
    if(!wide){
      await p.goto(base+'/#/docs/44',{waitUntil:'domcontentloaded'});
      await p.locator(NAV+'.doc-detail-mode').waitFor({state:'visible'});
      const article=await navState(p);
      assert(article.surfaceGradients.includes('linear-gradient')&&article.railBlur==='none'&&article.slideBlur==='none');
    }
    console.log('[HARK GLASS THEME PASS]',JSON.stringify({mode:online?'online':'compiled',engine,round,size,theme,slideMs:280,reducedMs:0,shiftPx:shift,railBottomPx:wide?null:before.air,
      rail:shop.railColor,fill:shop.surfaceTint,edge:shop.surfaceEdge,ink:shop.labelInk,ratio,press,red:badges.red.bg,blue:badges.blue.img,badgeContrast:badges.contrast,badgesAbove:true}));
  } finally {await ctx.close();}
}
(async()=>{
  const {base,close}=await serve();
  try {
    const engines=online?[['chromium',chromium]]:[['chromium',chromium],['webkit',webkit]];
    for(const [name,engine] of engines){
      const b=await engine.launch({headless:true});
      try {
        if (baseline) {
          await imports(b,base);
          await unifiedGlass(b,base,name,0,'mobile','dark',true);
          await unifiedGlass(b,base,name,0,'desktop','dark',true);
          continue;
        }
        for(let round=1;round<=3;round++){
          await desktop(b,base,0); await desktop(b,base,1);
          await touch(b,base,name,round%2);
          await instant(b,base,'keyboard',round%2); await instant(b,base,'reduce',1-round%2); await deliberateBackdrop(b,base);
          await imports(b,base);
          for (const size of ['mobile','desktop']) for (const theme of ['light','dark']) {
            await unifiedGlass(b,base,name,round,size,theme);
          }
          console.log(`[HARK IMPORT ROUTE PASS] mode=${online?'online':'compiled'} engine=${name} round=${round} ios-default=Shadowrocket ios-more=Singbox,Loon disabled-ios-entries=absent keyboard-aria=pass captured-schemes=2 Android=pass reset=pass copy-QR=present`);
          console.log(`[HARK NOTICE ROUTE PASS] mode=${online?'online':'compiled'} engine=${name} round=${round} both-cards follow=pass hold=pass rebound=sampled drag-no-open=pass slow-backdrop-drag=pass deliberate-backdrop-click=pass touch-tap=pass physical-touch-swipe=${name==='chromium'?'pass':'not-exposed'} keyboard=pass reduce=pass selected-and-seen-once=pass api=isolated-fixture`);
        }
      } finally {await b.close();}
    }
  } finally {await close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
