const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium, webkit } = require(path.join(process.env.RUNNER_TEMP, 'ez-faq-playwright/node_modules/playwright'));

const expected = 'hark-motion-nav-prototype';
const files = fs.readdirSync('dist/static/css').filter(f => f.endsWith('.css'));
const css = files.map(f => fs.readFileSync(path.join('dist/static/css', f), 'utf8'))
  .filter(s => s.includes('hark-motion-doc-card') && s.includes('notice-stack--tactile')).join('\n');
assert(css, 'compiled prototype CSS missing');
const navSrc = fs.readFileSync('src/components/common/SlideTabsNav.vue', 'utf8');
const indicatorRule = navSrc.match(/const prototypeSlide = '([^']+)'/)[1];
assert(navSrc.includes("isMotionPrototype.value && sliderState.transition !== 'none' ? prototypeSlide : sliderState.transition"));
assert(navSrc.includes(expected));
assert(!navSrc.match(/isMotionPrototype =[^\n]*\b(?:OrderConfirm|Payment)\b/));
const docsSrc = fs.readFileSync('src/views/docs/DocsPage.vue', 'utf8');
const detailSrc = fs.readFileSync('src/views/docs/DocDetail.vue', 'utf8');
const noticeSrc = fs.readFileSync('src/views/dashboard/Dashboard.vue', 'utf8');
const springSrc = fs.readFileSync('src/views/dashboard/useNoticeStackSpring.js', 'utf8');
const releaseSrc = fs.readFileSync('src/views/dashboard/noticeTactileRelease.js', 'utf8');
assert(docsSrc.includes('doc-item hark-motion-doc-card'));
assert(detailSrc.includes('back-button hark-motion-press'));
assert(noticeSrc.includes("'notice-stack--tactile': stackNotices.length === 2"));
assert(noticeSrc.includes('@click="openFromStack(notice, $event)"'));
assert(noticeSrc.includes('cancelNoticeRelease = afterNoticeTactileRelease(event, () => {'));
assert(noticeSrc.includes('if (cancelNoticeRelease) return;'));
assert(noticeSrc.includes('onBeforeUnmount(stopNoticeRelease)'));
assert(noticeSrc.includes('@pointerdown="setNoticeTouchPressed($event, true);'));
assert(noticeSrc.includes('@pointercancel="setNoticeTouchPressed($event, false)"'));
assert(springSrc.includes('springEnabled.value = count !== 2 && detectDesktopSpring()'));

const markup = '<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>'
  + css.replace(/<\/style/gi, '<\\/style') + `</style><style>
body { margin: 0; padding: 10px; } .motion-fixture-nav { position: relative; height: 46px; display: flex; gap: 10px; }
.motion-fixture-nav .nav-item { position: relative; z-index: 2; width: 70px; height: 30px; }
.motion-fixture-nav .slider-indicator { position: absolute; left: 0; top: 0; height: 30px; width: 70px; }
.motion-fixture-place { position: static !important; min-height: 0 !important; height: auto !important; overflow: visible !important; }
.motion-fixture-box { position: static !important; width: 180px; min-height: 45px; margin: 14px; display: block; }
#doc-card, #doc-press { width: 190px; height: 36px; display: block; margin: 8px; }
</style></head><body><div id="app">
<div class="slide-tabs-container hark-motion-nav-prototype motion-fixture-place"><div class="motion-fixture-nav">
<a class="nav-item active" id="nav-one"><span class="nav-text">One</span><span class="nav-icon"><svg width="10" height="10"></svg></span></a>
<a class="nav-item" id="nav-two"><span class="nav-text">Two</span></a>
<div class="slider-indicator" style="transform: translateX(0); transition:`+ indicatorRule + `"></div></div></div>
<div class="main-board hark-sky motion-fixture-place"><div class="content-area motion-fixture-place">
<div class="docs-container motion-fixture-place"><div class="doc-item hark-motion-doc-card" id="doc-card">Tutorial card</div></div>
<div class="doc-detail-container motion-fixture-place"><button class="back-button hark-motion-press" id="doc-press">Back</button>
<div class="legacy-knowledge-base"><div class="faq"><div id="faq-card" class="faq-item">Unmodified FAQ</div></div></div></div>
<div class="order-confirm"><button class="btn" id="checkout">Unmodified checkout</button></div>
</div></div>
<div class="notice-stack notice-stack--tactile motion-fixture-place">
<button class="notice-stack-card notice-stack-card-0 motion-fixture-box" id="notice-one">Notice 1</button>
<button class="notice-stack-card notice-stack-card-1 motion-fixture-box" id="notice-two">Notice 2</button></div>
</div></body></html>`;
function within(a, b, msg, tol=0.02) { assert(Math.abs(a-b)<=tol, `${msg}: ${a} != ${b}`); }
const id = s => '#'+s;
async function style(p, s) {
  return p.locator(s).evaluate(el => {
    const c=getComputedStyle(el), m=new DOMMatrixReadOnly(c.transform==='none' ? undefined : c.transform);
    return { x:m.m41, y:m.m42, scale:Math.hypot(m.m11,m.m12),
      duration:c.transitionDuration, transition:c.transitionProperty,
      shadow:Number(getComputedStyle(el,'::after').opacity), count:el.getClientRects().length,
      width:el.offsetWidth,height:el.offsetHeight,top:el.offsetTop };
  });
}
async function until(p,s,want) {
  await p.waitForFunction(({s,want})=>{
    const e=document.querySelector(s), c=getComputedStyle(e);
    const m=new DOMMatrixReadOnly(c.transform==='none' ? undefined : c.transform);
    const v=want.k==='scale'?Math.hypot(m.m11,m.m12):want.k==='y'?m.m42:m.m41;
    return Math.abs(v-want.v)<(want.k==='scale' ? .0008 : .004);
  }, {s,want}, {timeout:2000});
}
async function setup(b, opts={}) {
  const ctx=await b.newContext({viewport:{width:1000,height:730}, ...opts});
  await ctx.route('**/*',r=>r.abort());
  const p=await ctx.newPage();
  await p.setContent(markup, {waitUntil:'domcontentloaded'});
  return [ctx,p];
}
async function press(p, selector, expected, resting=1) {
  const el=p.locator(selector);
  await el.hover();
  const bb=await el.boundingBox();
  const before=await style(p,selector);
  await p.mouse.move(bb.x+bb.width/2,bb.y+bb.height/2);
  await p.mouse.down();
  await until(p,selector,{k:'scale',v:expected});
  if (selector.startsWith('#notice')) {
    const want=expected===1?1:.46;
    await p.waitForFunction(({selector,want}) =>
      Math.abs(Number(getComputedStyle(document.querySelector(selector),'::after').opacity)-want)<.015,
      {selector,want}, {timeout:2000});
  }
  const active=await style(p,selector);
  assert.equal(active.width,before.width);
  assert.equal(active.height,before.height);
  assert.equal(active.top,before.top);
  if (selector.startsWith('#notice')) within(active.shadow,expected===1?1:.46,'active notice shadow');
  await p.mouse.up();
  await until(p,selector,{k:'scale',v:resting});
  return style(p,selector);
}
async function desktop(b) {
  const [ctx,p]=await setup(b);
  try {
    assert(await p.evaluate(()=>matchMedia('(hover:hover) and (pointer:fine)').matches));
    const navTextBefore=await p.locator('.nav-text').evaluateAll(els=>els.map(e=>[e.getBoundingClientRect().left,getComputedStyle(e).transform]));
    const slider=await style(p,'.slider-indicator');
    assert.equal(slider.transition,'transform, width');
    assert.equal(slider.duration,'0.28s, 0.28s');
    assert.equal((await style(p,'#nav-one')).transition,'none');
    assert.equal((await style(p,'#nav-one svg')).transition,'none');
    await p.locator('.slider-indicator').evaluate(e=>{e.style.transform='translateX(80px)';e.style.width='74px';});
    await until(p,'.slider-indicator',{k:'x',v:80});
    assert.deepEqual(await p.locator('.nav-text').evaluateAll(els=>els.map(e=>[e.getBoundingClientRect().left,getComputedStyle(e).transform])),navTextBefore);
    await p.locator('#doc-card').hover();
    await until(p,'#doc-card',{k:'y',v:-2});
    const c=await style(p,'#doc-card');
    assert.equal(c.transition,'transform');
    assert.equal(c.duration,'0.24s');
    assert.equal((await style(p,'#faq-card')).y,0);
    assert.notEqual((await style(p,'#checkout')).duration,'0.21s');
    assert.equal((await press(p,'#doc-press',.985)).duration,'0.21s');
    for(const s of ['#notice-one','#notice-two']){
      await p.locator(s).hover();
      await until(p,s,{k:'scale',v:.995});
      await until(p,s,{k:'y',v:1});
      const hover=await style(p,s);
      within(hover.y,1,'notice hover down',.04);
      await p.waitForFunction(selector=>Math.abs(Number(getComputedStyle(document.querySelector(selector),'::after').opacity)-.68)<.02,s);
      const end=await press(p,s,.98,.995);
      assert.equal(end.duration,'0.22s');
      assert.equal(end.transition,'transform');
    }
    await p.mouse.move(920,50);
    await until(p,'#notice-two',{k:'scale',v:1});
  } finally { await ctx.close(); }
}
async function touch(b, realTouch) {
  const [ctx,p]=await setup(b,{viewport:{width:390,height:780},hasTouch:true,isMobile:true});
  try {
    assert(await p.evaluate(()=>matchMedia('(hover:none) and (pointer:coarse)').matches));
    await p.addScriptTag({type:'module',content:releaseSrc+`
      window.harkTouchTrace=[];
      for (const card of document.querySelectorAll('.notice-stack-card')){
        for (const type of ['pointerdown','pointerup','pointercancel','pointerleave','lostpointercapture']) {
          card.addEventListener(type,event=>{
            setNoticeTouchPressed(event,type==='pointerdown');
            window.harkTouchTrace.push({type,id:card.id,pointer:event.pointerType,primary:event.isPrimary});
          });
        }
      }
    `});
    await p.waitForFunction(()=>Array.isArray(window.harkTouchTrace));
    await p.locator('#doc-card').tap();
    await until(p,'#doc-card',{k:'y',v:0});
    within((await style(p,'#doc-card')).y,0,'touch has no synthetic card hover');
    for (const s of ['#notice-one','#notice-two']){
      if(realTouch){
        await p.locator(s).scrollIntoViewIfNeeded();
        const bb=await p.locator(s).boundingBox();
        const point={x:bb.x+bb.width/2,y:bb.y+bb.height/2};
        const hit=await p.evaluate(q=>document.elementFromPoint(q.x,q.y)?.closest('.notice-stack-card')?.id,point);
        assert.equal('#'+hit,s,'touch must hit intended notice card, not an overlay');
        const cdp=await ctx.newCDPSession(p);
        try {
          await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[point]});
          await p.waitForFunction(s=>window.harkTouchTrace.some(e=>e.type==='pointerdown'&&'#'+e.id===s&&e.pointer==='touch'&&e.primary),s);
          await until(p,s,{k:'scale',v:.98});
          assert.equal(await p.locator(s).getAttribute('data-notice-touch-pressed'),'');
          await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
          await until(p,s,{k:'scale',v:1});
          assert.equal(await p.locator(s).getAttribute('data-notice-touch-pressed'),null);
          if(s==='#notice-two'){
            await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[point]});
            await until(p,s,{k:'scale',v:.98});
            await cdp.send('Input.dispatchTouchEvent',{type:'touchCancel',touchPoints:[]});
            await p.waitForFunction(()=>window.harkTouchTrace.some(e=>e.type==='pointercancel'&&e.id==='notice-two'&&e.pointer==='touch'));
            await until(p,s,{k:'scale',v:1});
            assert.equal(await p.locator(s).getAttribute('data-notice-touch-pressed'),null);
          }
        } finally {await cdp.detach();}
      } else await p.locator(s).tap();
      await until(p,s,{k:'scale',v:1});
      within((await style(p,s)).scale,1,'notice does not stick on touch');
      await p.waitForFunction(selector=>Math.abs(Number(getComputedStyle(document.querySelector(selector),'::after').opacity)-1)<.02,s);
    }
  } finally { await ctx.close(); }
}
async function reduced(b) {
  const [ctx,p]=await setup(b,{reducedMotion:'reduce'});
  try {
    assert.equal((await style(p,'.slider-indicator')).transition,'none');
    await p.locator('#doc-card').hover();
    const c=await style(p,'#doc-card');within(c.y,0,'no reduced lift');assert.equal(c.transition,'none');
    assert.equal((await press(p,'#doc-press',1)).transition,'none');
    for (const s of ['#notice-one','#notice-two']) {
      const c=await press(p,s,1);
      assert.equal(c.transition,'none');
      within(c.shadow,1,'no reduced-motion notice shadow change');
    }
  } finally {await ctx.close();}
}
async function releaseFlow(b, mode) {
  const isTouch=mode==='touch', isReduced=mode==='reduced';
  const [ctx,p]=await setup(b,{
    viewport:{width:isTouch?390:1000,height:780}, hasTouch:isTouch,isMobile:isTouch,
    reducedMotion:isReduced?'reduce':'no-preference',
  });
  try {
    await p.addScriptTag({type:'module',content:releaseSrc+`
      const dialog=document.querySelector('.notice-stack');
      const card=document.querySelector('#notice-one');
      let pending=null;
      window.releaseSmoke={first:0, opens:0, delay:null, selected:null, visibleAt110:null};
      const apply=(event)=>{
        if (pending) return;
        window.releaseSmoke.first=performance.now();
        setTimeout(()=>window.releaseSmoke.visibleAt110=!dialog.hidden,110);
        pending=afterNoticeTactileRelease(event,()=>{
          pending=null;
          window.releaseSmoke.opens++;
          window.releaseSmoke.delay=performance.now()-window.releaseSmoke.first;
          window.releaseSmoke.selected=card.textContent;
          dialog.hidden=true;
        });
      };
      for (const type of ['pointerdown','pointerup','pointercancel','pointerleave','lostpointercapture']) {
        card.addEventListener(type,e=>setNoticeTouchPressed(e,type==='pointerdown'));
      }
      card.addEventListener('click',apply);
      window.duplicatePointerClick=()=>apply({currentTarget:card,detail:1});
      window.releaseSmoke.ready=true;
    `});
    await p.waitForFunction(()=>window.releaseSmoke?.ready);
    if (mode==='keyboard') {await p.locator('#notice-one').focus(); await p.keyboard.press('Enter');}
    else if (mode==='touch') await p.locator('#notice-one').tap();
    else await p.locator('#notice-one').click();
    if (!isReduced && mode!=='keyboard') {
      // A same-frame second pointer event must not start another open.
      await p.evaluate(()=>window.duplicatePointerClick());
    }
    await p.waitForFunction(()=>window.releaseSmoke.opens===1 && window.releaseSmoke.visibleAt110!==null);
    const result=await p.evaluate(()=>window.releaseSmoke);
    assert.equal(result.opens,1);
    assert.equal(result.selected,'Notice 1');
    if (isReduced || mode==='keyboard') {
      assert(result.delay<40,mode+' should open immediately: '+result.delay);
      assert.equal(result.visibleAt110,false);
    } else {
      assert(result.delay>=180&&result.delay<=360,mode+' must wait for release, bounded by fallback: '+result.delay);
      assert.equal(result.visibleAt110,true,mode+' must stay visible during release');
    }
  } finally { await ctx.close(); }
}
(async()=>{
  for(const [name,engine] of [['chromium',chromium],['webkit',webkit]]){
    const b=await engine.launch();
    try {
      for(let round=1;round<=3;round++){
        await desktop(b); await touch(b,name==='chromium'); await reduced(b);
        for (const mode of ['mouse','touch','keyboard','reduced']) await releaseFlow(b,mode);
        console.log('[HARK MOTION PASS] '+name+' round='+round+' nav=280ms tutorial=2px/240ms press=.985/210ms notices=2/.98/220ms touch=pass reduced=pass click-release=pass fixture=compiled-css+release-handler');
      }
    } finally {await b.close();}
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
