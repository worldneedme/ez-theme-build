const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const crypto = require('node:crypto');
const os = require('node:os');
const { execFileSync } = require('node:child_process');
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
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', ...opts });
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
const metrics = [];
const metricsFile = process.env.NOTICE_REFERENCE_METRICS;
async function watchFrames(page,s) {
  await page.evaluate(({s, stack, details}) => {
    const el = document.querySelector(s);
    const dialog = el.closest('dialog');
    const trace = window.__noticeMotion = { frames:[], events:[], releasedAt:0, openedAt:0, paintedAt:0 };
    const onFrame = () => {
      const detail = document.querySelector(details);
      if (detail && trace.openedAt && !trace.paintedAt &&
          Number(getComputedStyle(detail.closest('dialog')).opacity) >= .20) trace.paintedAt = performance.now();
      const layer = getComputedStyle(dialog);
      if (trace.releasedAt && layer.display !== 'none') {
        const style = getComputedStyle(el);
        const m = new DOMMatrixReadOnly(style.transform === 'none' ? undefined : style.transform);
        const card = el.getBoundingClientRect();
        const sheet = detail?.closest('.notice-modal')?.getBoundingClientRect();
        const overlap = sheet ? Math.max(0,Math.min(card.right,sheet.right)-Math.max(card.left,sheet.left)) *
          Math.max(0,Math.min(card.bottom,sheet.bottom)-Math.max(card.top,sheet.top)) : 0;
        const sheetOpacity = detail ? Number(getComputedStyle(detail.closest('dialog')).opacity) : 0;
        const outgoingVisible = Number(layer.opacity) * Number(style.opacity) *
          (1 - sheetOpacity * Math.min(1,overlap / Math.max(1,card.width*card.height)));
        trace.frames.push({ y:m.m42, scale:Math.hypot(m.m11,m.m12,m.m13),
          at:performance.now()-trace.releasedAt, animation:style.animationName,
          releasePose:el.getAttribute('data-notice-releasing'), stackOpen:dialog.open, outgoingVisible });
      }
      if (!trace.paintedAt || (trace.releasedAt && performance.now()-trace.releasedAt < 325)) requestAnimationFrame(onFrame);
    };
    el.addEventListener('pointerup',() => { trace.releasedAt = performance.now(); },{once:true,capture:true});
    for (const name of ['animationstart','animationend','animationcancel','click','pointerdown','pointerup']) el.addEventListener(name,e=>{
      if (e.currentTarget!==el || (e.animationName && e.target!==el)) return;
      const style = getComputedStyle(el);
      const m = new DOMMatrixReadOnly(style.transform === 'none' ? undefined : style.transform);
      trace.events.push({ type:name, animation:e.animationName||'', detail:e.detail||0,
        computed:style.animationName, duration:style.animationDuration, at:performance.now()-trace.releasedAt,
        pressed:el.hasAttribute('data-notice-pressed'), trusted:e.isTrusted,
        pose:el.getAttribute('data-notice-releasing'), settleTime:style.getPropertyValue('--notice-recoil-settle').trim(),
        y:m.m42, scale:Math.hypot(m.m11,m.m12,m.m13) });
    });
    const observer = new MutationObserver(()=>{
      if (document.querySelector(details)) {
        trace.openedAt=performance.now();
        const oldStack=document.querySelector(stack)?.closest('dialog');
        trace.stackInactive=!oldStack || oldStack.inert;
        trace.stackDuringHandoff=Boolean(oldStack?.open && oldStack.inert);
        observer.disconnect();
      }
    });
    observer.observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['open']});
    requestAnimationFrame(onFrame);
  },{s,stack:STACK,details:DETAILS});
}
async function verifyOpened(page, chosen, kind, input) {
  await page.locator(DETAILS).waitFor({state:'visible'});
  assert.equal(await page.locator(DETAILS).count(),1);
  assert.equal(await page.locator(DETAILS).innerText(),chosen.title);
  assert.equal(await page.locator(STACK.replace('dialog[open]','dialog[open]:not([inert])')).count(),0,
    'no outgoing announcement may accept interaction after the detail opens');
  await page.waitForFunction(()=>window.__noticeMotion?.openedAt>0 && window.__noticeMotion?.paintedAt>0);
  const r=await page.evaluate(()=>({ ...window.__noticeMotion, writes:window.__noticeWrites }));
  assert.equal(r.stackInactive,true);
  assert.equal(r.stackDuringHandoff,['candidate','slow-css'].includes(kind),
    'the retiring layer overlaps only ordinary animated pointer activation');
  assert.deepEqual(r.writes,[[seenKey(A),'1'],[seenKey(B),'1']]);
  const delay = r.openedAt-r.releasedAt, painted = r.paintedAt-r.releasedAt;
  if (kind === 'instant') {
    assert(!r.events.some(e=>e.type==='animationstart' && e.animation.includes('notice-rebound')));
    if (r.releasedAt) assert(delay<140,'reduced motion should open without use of the normal 96ms handoff');
    return;
  }
  const release = r.events.find(e=>e.type==='pointerup');
  // A quick touch tap can release before the intended 55ms press ease reaches
  // its bottom. Verify its true down-state; the separate CDP touch hold test
  // still verifies the actual compressed pose before exercising the swipe.
  const pressed = r.events.some(e=>e.type==='pointerdown' && e.pressed && e.trusted);
  const peak = r.frames.filter(f=>f.y<=-2.2 && f.scale>=1.016 &&
    f.outgoingVisible>=.18 && (f.releasePose==='peak' || f.releasePose==='settle' || f.animation==='hark-notice-rebound-peak'))
    .sort((a,b)=>a.at-b.at)[0];
  const ms = n => Number(n.toFixed(1));
  const sample = { mode:online?'online':'compiled', engine:page.context().browser().browserType().name(),
    kind,input,card:chosen.id, pointerToDetailsMs:ms(delay), pointerToVisible20Ms:ms(painted),
    pointerToVisiblePeakMs:peak?ms(peak.at):null, outgoingPeakVisible:peak?Number(peak.outgoingVisible.toFixed(2)):null,
    overshootY:peak?ms(peak.y):null, overshootScale:peak?Number(peak.scale.toFixed(3)):null,
    maxFrameGapMs:ms(Math.max(0,...r.frames.slice(1).map((f,i)=>f.at-r.frames[i].at))) };
  console.log('[HARK NOTICE HANDOFF MEASURE]',JSON.stringify(sample));
  if (!release || !pressed || (['candidate','reference'].includes(kind) && !peak))
    console.error('[NOTICE HANDOFF TRACE]',JSON.stringify({sample,events:r.events,frames:r.frames}));
  assert(release?.trusted && pressed,'real press and physical pointer release must be observable');
  if (kind === 'reference') {
    assert(peak,'locked reference must exercise actual old recoil');
    assert(r.events.some(e=>e.type==='animationend'&&e.animation==='hark-notice-rebound-settle'));
    metrics.push(sample);
    return;
  }
  assert(delay>=62 && delay<=270,'pointer-up → open details must fit 270ms CI budget (96ms requested handoff)');
  assert(painted<=420,'pointer-up → first measured 20% detail opacity must fit 420ms CI budget');
  const click = r.events.find(e=>e.type==='click');
  assert(click?.detail>0,'use genuine pointer activation, never synthetic click');
  assert.equal(click.pose,'peak','a genuine click must follow visible pose setup');
  const ended = r.events.find(e=>e.type==='animationend' && e.animation==='hark-notice-rebound-settle');
  assert(!ended || delay<ended.at,'detail must not depend on animation completion');
  if (kind==='slow-css') {
    assert.equal(click.settleTime,'800ms','stall trial did not set the duration of the nonblocking tail');
    return;
  }
  // Rendered pixels are independently verified once per input per round below.
  // Do not admit a geometrically absent recoil merely because an event fired.
  assert(peak,'preserve a recoil peak in a still visible region of the fading outgoing stack');
  metrics.push(sample);
}
async function desktop(b,base,i,kind='candidate') {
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
    if (kind==='slow-css') await p.addStyleTag({content:'.notice-stack .notice-stack-card { --notice-recoil-settle: 800ms !important; }'});
    await watchFrames(p,s);
    await p.mouse.down(); await probe(p,s,'press'); await p.mouse.up();
    await verifyOpened(p,i?B:A,kind,'mouse');
  } finally {await ctx.close();}
}
async function touch(b,base,name,i,kind='candidate') {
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
    await verifyOpened(p,i?B:A,kind,'touch');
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
    await verifyOpened(p,i?B:A,'instant');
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
// Draw fixture-only markers that travel with the real card after transforms.
// The colors live in the browser's encoded frames; no repository screenshots,
// traces or video are saved beyond the ephemeral test process.
const paintedMarkerCSS = `
  .ci-notice-paint-marker {
    position:absolute; left:26px; top:18px; width:12px; height:12px;
    border:0; padding:0; pointer-events:none; z-index:8;
    background:rgb(255,245,0);
  }
  [data-notice-pressed] > .ci-notice-paint-marker { background:rgb(0,246,255); }
  [data-notice-releasing] > .ci-notice-paint-marker { background:rgb(255,0,255); }
  .ci-notice-detail-paint-marker {
    position:fixed; width:12px; height:12px; border:0; padding:0;
    pointer-events:none; z-index:999; background:rgb(0,255,0);
  }
`;
function decodePaintFrames(videoPath, roi) {
  const raw = execFileSync('ffmpeg',['-hide_banner','-loglevel','error','-threads','1','-i',videoPath,
    '-vf',`crop=${roi.w}:${roi.h}:${roi.x}:${roi.y}`,'-vsync','0','-an','-c:v','rawvideo',
    '-threads','1','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],{maxBuffer:12*1024*1024,timeout:18000});
  const stride=roi.w*roi.h*3;
  assert(raw.length>=stride*2 && raw.length%stride===0,'real video did not decode into complete paint frames');
  const hits=[];
  for (let frame=0;frame<raw.length/stride;frame++) {
    const markers={neutral:[0,0],pressed:[0,0],released:[0,0],details:[0,0]};
    for (let yy=0;yy<roi.h;yy++) for(let xx=0;xx<roi.w;xx++) {
      const n=frame*stride+(yy*roi.w+xx)*3, r=raw[n],g=raw[n+1],b=raw[n+2];
      const srcX=roi.x+xx, srcY=roi.y+yy;
      const onCard=Math.abs(srcX-roi.cx)<=16 && Math.abs(srcY-roi.cy)<=26;
      let kind;
      if (onCard && r-g>40 && b-g>42 && Math.abs(r-b)<105) kind='released';
      else if(onCard && b-r>50 && g-r>52) kind='pressed';
      else if(onCard && r-b>62 && g-b>62 && Math.abs(r-g)<86) kind='neutral';
      else if(Math.abs(srcX-(roi.cx+21))<=8 && Math.abs(srcY-roi.cy)<=9 &&
        g-r>42 && g-b>42) kind='details';
      if(kind){markers[kind][0]++;markers[kind][1]+=srcY;}
    }
    const record={frame};
    for(const [name,[count,ys]] of Object.entries(markers)) if(count>=12) record[name]={pixels:count,y:ys/count};
    if(Object.keys(record).length>1) hits.push(record);
  }
  return {frameCount:raw.length/stride,hits};
}
async function renderedRecoil(browser, base, engine, input, round) {
  const root=fs.mkdtempSync(path.join(process.env.RUNNER_TEMP||os.tmpdir(),'notice-paint-'));
  const touch=input==='touch', size=touch?{width:390,height:844}:{width:1440,height:900};
  let ctx,p,video,roi,realResult;
  try {
    [ctx,p]=await open(browser,base,{ viewport:size, deviceScaleFactor:1, ...(touch?{isMobile:true,hasTouch:true}:{}),
      recordVideo:{dir:root,size} });
    video=p.video();
    const i=round%2, s=q(i);
    const pt=await center(p,s);
    if(!touch){await p.mouse.move(pt.x,pt.y); await probe(p,s,'hover');}
    await p.addStyleTag({content:paintedMarkerCSS});
    const [cx,cy]=await p.evaluate(({s,touch})=>{
      const el=document.querySelector(s);
      const marker=document.createElement('i');marker.className='ci-notice-paint-marker';marker.setAttribute('aria-hidden','true');
      el.append(marker);
      const layer=document.querySelector('.notice-modal-layer');
      // Measure the forthcoming details sheet without opening another modal or
      // covering the real card. An inert hidden copy uses its identical styles.
      const measure=layer.cloneNode(true);
      measure.inert=true; measure.setAttribute('open','');
      measure.style.visibility='hidden'; measure.style.pointerEvents='none';
      measure.classList.add('notice-modal-layer--handoff');
      document.body.append(measure);
      const sheet=measure.querySelector('.notice-modal').getBoundingClientRect();
      measure.remove();
      if(!sheet.width || !sheet.height) throw Error('could not calibrate the actual details sheet position');
      // Check the currently exposed card and the strip that will remain outside
      // the opaque detail sheet. A center marker can be correctly erased by the
      // sheet even though the user sees the card's edge in the same video frame.
      let exposed=false;
      for(const row of [.16,.24,.34,.44,.58,.70,.82,.9]) {
        for(const col of [.16,.28,.44,.60,.74,.86]) {
          marker.style.left=(el.clientWidth*col-6)+'px';
          marker.style.top=(el.clientHeight*row-6)+'px';
          const m=marker.getBoundingClientRect();
          if(m.left<24 || m.top<32 || m.right+28>innerWidth || m.bottom+32>innerHeight) continue;
          // Include the upcoming upward recoil in the projected strip so the
          // marker remains outside the opaque part in both poses.
          if(!(m.bottom+5<=sheet.top || m.top-19>=sheet.bottom ||
               m.right+6<=sheet.left || m.left-6>=sheet.right)) continue;
          const pts=[[m.left+1,m.top+1],[m.right-1,m.top+1],[m.left+1,m.bottom-1],[m.right-1,m.bottom-1]];
          if(pts.every(([x,y])=>document.elementFromPoint(x,y)?.closest('.notice-stack-card')===el)) { exposed=true; break; }
        }
        if(exposed) break;
      }
      if(!exposed) throw Error('cannot calibrate a currently exposed card strip outside the forthcoming detail sheet');
      const rect=marker.getBoundingClientRect(), cx=Math.round(rect.left+rect.width/2), cy=Math.round(rect.top+rect.height/2);
      const other=document.createElement('i');other.className='ci-notice-detail-paint-marker';other.setAttribute('aria-hidden','true');
      other.style.left=(cx+15)+'px';other.style.top=(cy-6)+'px';layer.append(other);
      return [cx,cy];
    },{s,touch});
    const even = n => n & ~1;
    roi={x:even(Math.max(0,cx-22)),y:even(Math.max(0,cy-31)),w:56,h:64,cx,cy};
    assert(roi.x+roi.w<=size.width && roi.y+roi.h<=size.height,'pixel crop not in the viewport');
    await p.waitForTimeout(170);
    if (touch) await p.touchscreen.tap(pt.x,pt.y);
    else {
      await p.mouse.down(); await probe(p,s,'press');
      await p.waitForTimeout(130);
      await p.mouse.up();
    }
    await p.locator(DETAILS).waitFor({state:'visible'});
    assert.equal(await p.locator(DETAILS).innerText(),(i?B:A).title);
    assert.equal(await p.locator(STACK.replace('dialog[open]','dialog[open]:not([inert])')).count(),0);
    assert.deepEqual(await p.evaluate(()=>window.__noticeWrites),[[seenKey(A),'1'],[seenKey(B),'1']]);
    await p.locator(STACK).waitFor({state:'hidden',timeout:1100});
    await p.waitForTimeout(130);
    assert.equal(await p.locator(STACK).count(),0,'retiring native dialog must finish closing');
    assert.deepEqual(await p.evaluate(()=>window.__noticeWrites),[[seenKey(A),'1'],[seenKey(B),'1']]);
    await ctx.close();
    ctx=null;
    const {frameCount,hits}=decodePaintFrames(await video.path(),roi);
    const first=hits.find(f=>f.released);
    const colourBase=touch?'neutral':'pressed';
    const anchor=first&&hits.filter(f=>f.frame<first.frame && f[colourBase]).at(-1);
    const minimumShift=touch?3:6;
    const recoil=anchor&&hits.find(f=>f.frame>anchor.frame&&f.released&&anchor[colourBase].y-f.released.y>=minimumShift);
    const overlap=recoil&&hits.find(f=>f.frame>=recoil.frame&&f.released&&f.details);
    const neutral=first&&hits.filter(f=>f.frame<first.frame&&f.neutral).at(-1);
    realResult={engine,input,round,mode:online?'online':'compiled',frameCount,proof:'video-pixel-probes-of-live-card',
      referencePose:colourBase, recoilY:recoil?Number((recoil.released.y-anchor[colourBase].y).toFixed(2)):null,
      unpressedRecoilY:recoil&&neutral?Number((recoil.released.y-neutral.neutral.y).toFixed(2)):null,
      recoilPixelCount:recoil?.released?.pixels??0,overlapCardPixelCount:overlap?.released?.pixels??0,
      overlapDetailPixelCount:overlap?.details?.pixels??0, anchorFrame:anchor?.frame??null,
      recoilFrame:recoil?.frame??null, overlapFrame:overlap?.frame??null};
    console.log('[HARK NOTICE RENDERED FRAME]',JSON.stringify(realResult));
    if(!recoil||!overlap) console.error('[HARK NOTICE PAINT PROBE TRACE]',JSON.stringify(hits));
    assert(anchor && recoil,'actual encoded frame must paint a vertically displaced release marker');
    assert(overlap,'actual encoded frame must simultaneously paint outgoing card and detail layer');
  } finally {
    if(ctx) await ctx.close();
    fs.rmSync(root,{recursive:true,force:true});
  }
}
(async()=>{
  const {base,close}=await serve();
  try {
    const engines=[['chromium',chromium],['webkit',webkit]];
    for(const [name,engine] of engines){
      const b=await engine.launch({headless:true});
      try {
        if (baseline) {
          await imports(b,base);
          assert(metricsFile,'the locked prior online comparison must use this runner');
          for (let round=1; round<=3; round++) {
            await desktop(b,base,0,'reference'); await desktop(b,base,1,'reference');
            await touch(b,base,name,round%2,'reference');
          }
          continue;
        }
        await desktop(b,base,0,'slow-css');
        for(let round=1;round<=3;round++){
          await desktop(b,base,0); await desktop(b,base,1);
          await touch(b,base,name,round%2);
          await instant(b,base,'keyboard',round%2); await instant(b,base,'reduce',1-round%2); await deliberateBackdrop(b,base);
          await imports(b,base);
          await renderedRecoil(b,base,name,'mouse',round);
          await renderedRecoil(b,base,name,'touch',round);
          console.log(`[HARK IMPORT ROUTE PASS] mode=${online?'online':'compiled'} engine=${name} round=${round} ios-default=Shadowrocket ios-more=Singbox,Loon disabled-ios-entries=absent keyboard-aria=pass captured-schemes=2 Android=pass reset=pass copy-QR=present`);
          console.log(`[HARK NOTICE ROUTE PASS] mode=${online?'online':'compiled'} engine=${name} round=${round} both-cards follow=pass hold=pass rebound=sampled drag-no-open=pass slow-backdrop-drag=pass deliberate-backdrop-click=pass touch-tap=pass physical-touch-swipe=${name==='chromium'?'pass':'not-exposed'} keyboard=pass reduce=pass selected-and-seen-once=pass api=isolated-fixture`);
        }
      } finally {await b.close();}
    }
    if (baseline) fs.writeFileSync(metricsFile,JSON.stringify(metrics));
    if (online && !baseline) {
      assert(metricsFile,'online candidate comparison needs its same-runner reference');
      const before=JSON.parse(fs.readFileSync(metricsFile,'utf8'));
      const median = arr => arr.sort((a,b)=>a-b)[Math.floor(arr.length/2)];
      for (const [engine] of engines) for (const input of ['mouse','touch']) {
        const old=before.filter(m=>m.input===input && m.engine===engine), next=metrics.filter(m=>m.input===input && m.engine===engine);
        const n = input==='mouse' ? 6 : 3;
        assert.equal(old.length,n,'each prior sample must exist');
        assert.equal(next.length,n,'each candidate sample must exist');
        for (const key of ['pointerToDetailsMs','pointerToVisible20Ms']) {
          const oldTime=median(old.map(x=>x[key])), nextTime=median(next.map(x=>x[key]));
          assert(nextTime<=oldTime*.78,`${input} ${key}: must improve median by ≥22%, got ${oldTime} → ${nextTime}`);
          console.log('[HARK NOTICE SAME-RUNNER COMPARISON]',JSON.stringify({
            engine,input,measure:key,referenceValues:old.map(x=>x[key]),candidateValues:next.map(x=>x[key]),
            referenceMedianMs:oldTime,candidateMedianMs:nextTime
          }));
        }
      }
    }
  } finally {await close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
