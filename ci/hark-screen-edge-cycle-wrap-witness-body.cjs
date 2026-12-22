// Appended to the immutable Hark fixture prefix. Never logs user/business data or writes.
// Use the geometry actually observed on each native frame. On WebKit the
// animation timeline can choose a different iteration at the boundary than
// the forced-layout geometry sampled just afterward. Clock progress and a
// trusted CSS iteration event prove a native wrap; neither labels its side.
function checkSleighNativeWrap(arms,viewportWidth){
 const outsideRight=q=>q.l>=viewportWidth+.75&&q.visible<.02;
 const outsideLeft=q=>q.r<=0&&q.visible<.02;
 const results=arms.map(({frames,iterations,expectedBoundary,otherIterations,cadence,lead})=>{
  const n=frames.findIndex(q=>!outsideRight(q));
  const post=n>0?frames.slice(n):[];
  const hold=frames[n-1],left=post[0];
  const diagnostic={
   n:frames.length, iterations, expectedBoundary, otherIterations, cadence, lead, frameGap:hold&&left?+(left.stamp-hold.stamp).toFixed(2):null, hold:hold&&[hold.before,hold.after,+hold.l.toFixed(2),+hold.r.toFixed(2)],
   left:left&&[left.before,left.after,+left.l.toFixed(2),+left.r.toFixed(2)],
  };
  const clock=frames.length>=3&&frames.at(-1).after-frames[0].before>=360;
  // After off-right hold, only the true left entry zone is legal. Reject
  // visible mid-screen jumps, return to the right edge, opacity tricks or a
  // backward new pass from ANY trial, rather than selecting a flattering one.
  const invalid=(n===0||!frames.every(q=>q.shown&&q.opacity>=.99&&q.heroOpacity>=.99)||
    post.some((q,i)=>q.r>viewportWidth*.20||i>0&&q.l<post[i-1].l-.3));
  const sawEntirelyOffLeft=post.some(outsideLeft);
  const sawReentry=post.some(q=>q.visible>1);
  return {ok:!invalid&&clock&&iterations===1&&n>0&&sawEntirelyOffLeft&&sawReentry,
    invalid,diagnostic};
 });
 assert(!results.some(o=>o.invalid),'native wrap showed unsafe visible geometry '+JSON.stringify(results.map(o=>o.diagnostic)));
 assert(results.some(o=>o.ok),'native wrap needs off-right hold, trusted iteration, off-left and re-entry '+JSON.stringify(results.map(o=>o.diagnostic)));
 return results.findIndex(o=>o.ok)+1;
}
async function measureReducedSleigh(e){
   const hero=e.querySelector('img.winter-scene-sleigh'),scene=e.closest('.winter-snow-scenery');
   if(!hero||!scene)throw Error('static pose lacks the loaded sleigh or original scenery');
   await hero.decode();
   const frame=()=>new Promise(r=>requestAnimationFrame(r));
   const rect=()=>{
    const s=scene.getBoundingClientRect(),r=hero.getBoundingClientRect(),css=getComputedStyle(e),img=getComputedStyle(hero);
    return {t:performance.now(),sx:s.left,sy:s.top,sw:s.width,x:r.left,y:r.top,w:r.width,h:r.height,
     center:(r.left+r.width/2-s.left)/s.width,rx:r.left-s.left,ry:r.top-s.top,
     transform:css.transform,animation:css.animationName,count:e.getAnimations().length,
     opacity:Number(css.opacity),heroOpacity:Number(img.opacity),shown:img.visibility==='visible'&&img.display!=='none',
     inert:css.pointerEvents==='none'&&img.pointerEvents==='none',
     reduced:matchMedia('(prefers-reduced-motion: reduce)').matches};
   };
   // Await only the independent scenery anchor settling, not a favorable
   // sleigh position. No writes, scroll manipulation, WAAPI seek or pixel fudge.
   const deadline=performance.now()+1800;
   let last=rect(),stable=0;
   do{
    await frame();
    const current=rect();
    stable=last.sw>0&&Math.abs(last.sx-current.sx)<.2&&Math.abs(last.sy-current.sy)<.2&&
      Math.abs(last.sw-current.sw)<.2?stable+1:0;
    last=current;
   }while(stable<3&&performance.now()<deadline);
   const samples=[last];
   do{
    await frame();samples.push(rect());
   }while(samples.at(-1).t-samples[0].t<60);
   const origin=samples[0];
   return {anchorStable:stable>=3,frames:samples.length,ms:samples.at(-1).t-origin.t,
     minCenter:Math.min(...samples.map(r=>r.center)),maxCenter:Math.max(...samples.map(r=>r.center)),
     maxAbsolute:Math.max(...samples.map(r=>Math.max(Math.abs(r.x-origin.x),Math.abs(r.y-origin.y)))),
     maxRelative:Math.max(...samples.map(r=>Math.max(Math.abs(r.rx-origin.rx),Math.abs(r.ry-origin.ry)))),
     maxAnimations:Math.max(...samples.map(r=>r.count)),transformed:samples.some(r=>r.transform!=='none'),
     staticCss:samples.every(r=>r.animation==='none'&&r.opacity===1&&r.heroOpacity===1&&r.shown&&r.inert&&r.reduced&&r.w>0&&r.h>0)};
}
// One bounded live observation, with a continuous zero-object window rather
// than a zero count in one task and an unrelated one-frame check in another.
// Before that window, animation records are retained, not interpreted from
// count alone. Visible motion or drift fail immediately.
async function proveLiveReducedSleigh(e){
 const hero=e.querySelector('img.winter-scene-sleigh'),scene=e.closest('.winter-snow-scenery');
 if(!hero||!scene||!hero.complete||hero.naturalWidth!==220)throw Error('live sleigh pose lacks scenery or loaded artwork');
 const media=matchMedia('(prefers-reduced-motion: reduce)');
 const start=performance.now(),deadline=start+4500;
 let reference,prev,anchorFrames=0,window=[],observed=0,peak=0;
 const objects=new Map();
 const fail=(reason,extra)=>{throw Error(reason+' '+JSON.stringify({observed,anchorFrames,peak,objects:[...objects.values()],windowFrames:window.length,...extra}));};
 do{
  await new Promise(r=>requestAnimationFrame(r));
  const sc=scene.getBoundingClientRect(),h=hero.getBoundingClientRect(),css=getComputedStyle(e),img=getComputedStyle(hero);
  const now=performance.now();
  const sample={t:now,sx:sc.left,sy:sc.top,sw:sc.width,x:h.left,y:h.top,rx:h.left-sc.left,ry:h.top-sc.top,
    center:(h.left+h.width/2-sc.left)/sc.width};
  const anim=e.getAnimations().map(a=>{
   const timing=a.effect?.getComputedTiming();
   return {kind:a.constructor.name,name:a.animationName||null,property:a.transitionProperty||null,
     state:a.playState,pending:a.pending,progress:timing?.progress??null,duration:timing?.activeDuration===Infinity?'infinite':timing?.activeDuration??null};
  });
  observed++;peak=Math.max(peak,anim.length);
  for(const a of anim){
   const key=JSON.stringify([a.kind,a.name,a.property,a.state,a.pending]);
   if(!objects.has(key)&&objects.size<12)objects.set(key,a);
  }
  if(!media.matches||css.animationName!=='none'||css.transform!=='none'||Number(css.opacity)!==1||
     Number(img.opacity)!==1||img.visibility!=='visible'||img.display==='none'||css.pointerEvents!=='none'||
     img.pointerEvents!=='none'||!e.isConnected||!hero.isConnected||h.width<=0||h.height<=0||
     !(sample.center>.49&&sample.center<.55)){
   fail('live reduced motion rendered a non-static pose',{sample,animationName:css.animationName,transform:css.transform});
  }
  const delta=(a,b,keys)=>Math.max(...keys.map(k=>Math.abs(a[k]-b[k])));
  const stableAnchor=prev&&delta(prev,sample,['sx','sy','sw'])<.2;
  anchorFrames=stableAnchor?anchorFrames+1:0;
  // A layout resize can move the authored percentage pose. After the
  // independent anchor stabilizes, any change relative to it is a failure.
  if(!stableAnchor){reference=undefined;window=[];}
  if(anchorFrames>=3)reference??=sample;
  if(reference&&delta(reference,sample,['rx','ry'])>=.2)
   fail('live reduced motion sleigh drifted relative to scenery',{sample,reference});
  prev=sample;
  if(anim.length!==0||anchorFrames<3){
   if(window.length&&delta(window[0],sample,['x','y'])>=.2)
    fail('live reduced motion sleigh drifted during the static observation',{sample,reference:window[0]});
   window=[];
  }else{
   const first=window[0];
   if(first&&delta(first,sample,['x','y'])>=.2)fail('live reduced motion absolute pose drifted',{sample,reference:first});
   window.push(sample);
   if(window.length>=2&&now-window[0].t>=60&&now<=deadline){
    return {frames:window.length,ms:now-window[0].t,peak,objects:[...objects.values()]};
   }
  }
 }while(performance.now()<deadline);
 fail('live reduced motion never held zero animation objects for 60ms',{last:prev});
}
// A cold reduced-motion context tests what a reduced-motion user actually
// sees on entry; it has no prior animated history and no media-change reflow.
async function proveColdReducedSleigh(browser,base,options,moving,width){
 const [ctx,p]=await open(browser,base,{...options,reducedMotion:'reduce'},true);
 try{
  const track=p.locator(moving);
  await track.locator('img.winter-scene-sleigh').waitFor({state:'visible'});
  await p.waitForFunction(selector=>{
   const e=document.querySelector(selector),h=e?.querySelector('img.winter-scene-sleigh');
   return !!h?.complete&&h.naturalWidth===220;
  },moving,{timeout:8000});
  const idle=await track.evaluate(measureReducedSleigh);
  assert(idle.anchorStable&&idle.frames>=2&&idle.ms>=60&&idle.minCenter>.49&&idle.maxCenter<.55&&
    idle.maxAbsolute<.2&&idle.maxRelative<.2&&idle.maxAnimations===0&&!idle.transformed&&idle.staticCss,
    'cold reduced motion must retain the original static pose '+JSON.stringify({width,...idle}));
  return idle;
 }finally{await ctx.close();}
}
(async()=>{
 const which=process.env.HARK_PARITY_ENGINE||process.env.ENGINE;
 assert(['chromium','webkit'].includes(which),'unsupported engine');
 const site=await serve();
 const browser=await ({chromium,webkit})[which].launch();
 const moving='.winter-snow-origin.is-paper-holiday.is-active .winter-paper-sleigh-track';
 const name='wxPaperSleighWestToEast';
 const viewportSelector='.winter-paper-sleigh-viewport';
 try {
  const profiles=[[320,700,'light'],[390,844,'dark'],[1440,900,'light']];
  for (const [width,height,theme] of profiles) {
   const touch=width<=640;
   const options={fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,
     viewport:{width,height},colorScheme:theme,hasTouch:touch,isMobile:touch};
   const idle=await proveColdReducedSleigh(browser,site.base,options,moving,width);
   const [ctx,p]=await open(browser,site.base,{...options,reducedMotion:'no-preference'},true);
   try{
    const track=p.locator(moving);
    await track.locator('img.winter-scene-sleigh').waitFor({state:'visible'});
    await p.waitForFunction(({moving,name})=>{
     const e=document.querySelector(moving), h=e?.querySelector('img.winter-scene-sleigh');
     return h?.complete&&h.naturalWidth===220&&e.getAnimations().some(a=>a.animationName===name&&a.playState==='running');
    },{moving,name},{timeout:8000});
    // The media switch is independent of the cold-entry proof. Verify an
    // uninterrupted native frame window on this same still-connected track.
    await p.emulateMedia({reducedMotion:'reduce'});
    const liveIdle=await track.evaluate(proveLiveReducedSleigh);
    if(liveIdle.peak>0) console.log('HARK_SLEIGH_LIVE_OBJECTS engine='+which+' width='+width+' '+JSON.stringify(liveIdle.objects));
    await p.emulateMedia({reducedMotion:'no-preference'});
    await p.waitForFunction(({moving,name})=>{
     const e=document.querySelector(moving);
     return !!e&&e.getAnimations().some(a=>a.animationName===name&&a.playState==='running');
    },{moving,name},{timeout:4500});
    const proof=await track.evaluate(async (e,{name,viewportSelector,adaptive})=>{
     const a=e.getAnimations().find(a=>a.animationName===name), clip=e.closest(viewportSelector);
     const hero=e.querySelector('img.winter-scene-sleigh'), shadow=e.querySelector('.winter-paper-shadow');
     const origin=e.closest('.winter-snow-origin'), scenery=e.closest('.winter-snow-scenery');
     if(!a||!clip||!hero?.complete||!shadow||!origin||!scenery)throw Error('missing actual scene, artwork or dedicated clip');
     await hero.decode();
     const timing=a.effect.getTiming(), d=Number(timing.duration);
     if(!Number.isFinite(d)||d<=0)throw Error('invalid animation duration');
     const next=()=>new Promise(r=>requestAnimationFrame(r));
     const point=()=>{
      const h=hero.getBoundingClientRect(), s=shadow.getBoundingClientRect(), c=clip.getBoundingClientRect();
      const l=Math.min(h.left,s.left), r=Math.max(h.right,s.right);
      const top=Math.min(h.top,s.top), bottom=Math.max(h.bottom,s.bottom);
      const cs=getComputedStyle(e), hs=getComputedStyle(hero), ss=getComputedStyle(shadow);
      return {l:l-c.left,r:r-c.left,top,bottom,hL:h.left-c.left,hR:h.right-c.left,
       visible:Math.max(0,Math.min(r,c.right)-Math.max(l,c.left)),sprite:Math.max(0,Math.min(h.right,c.right)-Math.max(h.left,c.left)),
       opacity:Number(cs.opacity),heroOpacity:Number(hs.opacity),shown:[cs,hs,ss].every(x=>x.visibility==='visible'&&x.display!=='none')};
     };
     const c=clip.getBoundingClientRect(), sc=scenery.getBoundingClientRect();
     const css=getComputedStyle(clip), trackCss=getComputedStyle(e), shadowCss=getComputedStyle(shadow);
     // Independently derive the visible web content bounds. Omit the new
     // sleigh clip itself: a narrow on-card clip must not self-validate.
     const pageW=document.documentElement.clientWidth;
     let expectedL=0, expectedR=pageW;
     let narrowInsideScene=false;
     for(let n=clip.parentElement;n;n=n.parentElement){
      if(!/^(hidden|clip|auto|scroll|overlay)$/.test(getComputedStyle(n).overflowX))continue;
      const r=n.getBoundingClientRect(), l=r.left+n.clientLeft, right=l+n.clientWidth;
      const newL=Math.max(expectedL,l), newR=Math.min(expectedR,right);
      if((newL>expectedL+1||newR<expectedR-1)&&
         (n.matches('.winter-paper-scene,.winter-snow-cap-wrap,.winter-snow-anchor,.winter-snow-origin')||
          n===origin.parentElement&&n.matches('.welcome-card')))narrowInsideScene=true;
      expectedL=newL;expectedR=newR;
     }
     const boundary={w:c.width,h:c.height,top:c.top,bottom:c.bottom,left:c.left,right:c.right,
       scL:sc.left,scR:sc.right,overflowX:css.overflowX,
       pointer:[css.pointerEvents,trackCss.pointerEvents,getComputedStyle(hero).pointerEvents,shadowCss.pointerEvents],
       pageW,expectedL,expectedR,narrowInsideScene,scrollW:document.documentElement.scrollWidth};
     a.pause(); await a.ready;
     // 0.5% geometric sweep plus exact landing/hold/reset samples. Read the
     // actual animated DOM, not the JS helper or authored CSS endpoints.
     // WebKit may expose the prior end value exactly at the mathematical
     // iteration boundary. Probe 1 ms after it (well within the offscreen guard).
     const fractions=[...new Set([...Array.from({length:200},(_,i)=>i/200),.92,.94,.975,.997,1+1/d,1.1,1.5,1.75])].sort((a,b)=>a-b);
     const samples=fractions.map(f=>{a.currentTime=d*f;return {f,...point()}});
     const left=samples.find(x=>x.hL<-2&&x.hR>5&&x.hR<c.width-5&&x.sprite>5);
     const right=[...samples].reverse().find(x=>x.f<1&&x.hL>5&&x.hL<c.width-5&&x.hR>c.width+2&&x.sprite>5);
     // Browser hit-test the exact clip at each straddle, with the decorative
     // pointer-events override applied only to the tested image for this read.
     // No events dispatched; original styling is restored before returning.
     const original=hero.style.getPropertyValue('pointer-events'), priority=hero.style.getPropertyPriority('pointer-events');
     const hits=(sample,side)=>{
      if(!sample)return null;
      a.currentTime=d*sample.f;
      const h=hero.getBoundingClientRect(), y=(h.top+h.bottom)/2;
      const inL=Math.max(h.left,c.left,1), inR=Math.min(h.right,c.right,boundary.pageW-1);
      const outL=side==='left'?Math.max(h.left,1):Math.max(h.left,c.right);
      const outR=side==='left'?Math.min(h.right,c.left):Math.min(h.right,boundary.pageW-1);
      const hit=(x)=>document.elementsFromPoint(x,y).includes(hero);
      return {inside:inR-inL>1&&hit((inL+inR)/2),
       outsideObservable:outR-outL>1,outside:outR-outL>1&&hit((outL+outR)/2)};
     };
     let hitL,hitR;
     try {
      hero.style.setProperty('pointer-events','auto','important');
      hitL=hits(left,'left'); hitR=hits(right,'right');
     }finally{
      if(original)hero.style.setProperty('pointer-events',original,priority);
      else hero.style.removeProperty('pointer-events');
     }
     // The main geometry test uses paused WAAPI seeks. For this independent
     // witness, seek ONCE per trial to the guaranteed fully-off-right hold,
     // then let the native CSS animation run on real rAF with no seeking.
     // Each arm advances within the current iteration; rewinding across a
     // completed boundary itself queues a trusted WebKit iteration event.
     // Only adapt the affected WebKit/1440 sampling arm. Cadence estimates
     // are never proof; native frames and trusted CSS iteration are required.
     const live=[];
     const rafSample=fn=>new Promise((resolve,reject)=>requestAnimationFrame(stamp=>{
      try{resolve(fn(stamp));}catch(err){reject(err);}
     }));
     const frame=stamp=>{
      if(a.playState!=='running'||a.pending)throw Error('native wrap frame was not running');
      const before=Number(a.currentTime), q=point(), after=Number(a.currentTime);
      return {stamp,before,after,...q};
     };
     let leads=[220,237,263], cadence=null;
     if(adaptive){
      const ticks=[], end=performance.now()+850;
      do{ticks.push(await rafSample(stamp=>stamp));}
      while(ticks.length<9&&performance.now()<end);
      const gaps=ticks.slice(1).map((v,i)=>v-ticks[i]).filter(v=>Number.isFinite(v)&&v>0).sort((a,b)=>a-b);
      if(gaps.length<3)throw Error('native wrap cadence unavailable');
      const step=gaps[Math.floor(gaps.length/2)], count=Math.max(2,Math.round(300/step));
      leads=[6,14,22].map(offset=>count*step-offset);
      if(!leads.every(v=>v>0&&v<d*.06))throw Error('native wrap cadence outside proven right hold '+JSON.stringify({step,count,d}));
      cadence={step:+step.toFixed(2),min:+gaps[0].toFixed(2),max:+gaps.at(-1).toFixed(2),visibility:document.visibilityState};
     }
     for(const lead of leads){
      if(a.playState!=='paused'){a.pause();await a.ready;}
      const at=Number(a.currentTime), expectedBoundary=(Math.floor(at/d)+1)*d;
      const target=expectedBoundary-lead;
      if(!Number.isFinite(at)||at<0||target<=at||Math.floor(target/d)!==Math.floor(at/d))
       throw Error('native arm must advance within a single CSS iteration '+JSON.stringify({at,target,d}));
      a.currentTime=target;
      // Flush any delivery from the earlier deterministic geometry sweep before
      // arming the independent clock/geometry witness. The seek itself cannot
      // cross a CSS boundary, even when a previous trial already wrapped.
      await next();await next();
      let iterations=0;
      const otherIterations=[];
      const iteration=ev=>{
       if(!ev.isTrusted||ev.target!==e||ev.animationName!==name)return;
       const elapsed=ev.elapsedTime*1000;
       if(Math.abs(elapsed-expectedBoundary)<1)iterations++;
       else if(otherIterations.length<6)otherIterations.push(+elapsed.toFixed(3));
      };
      e.addEventListener('animationiteration',iteration);
      const frames=[];
      try {
       a.play();await a.ready;
       const deadline=performance.now()+1800;
       do{
        frames.push(await rafSample(frame));
       }while(frames.at(-1).after<expectedBoundary+250&&performance.now()<deadline);
      }finally{e.removeEventListener('animationiteration',iteration);}
      live.push({frames,iterations,expectedBoundary,otherIterations,cadence,lead:+lead.toFixed(2)});
     }
     const tm=a.effect.getTiming();
     return {d,boundary,samples,live,hitL,hitR,
       infinite:tm.iterations===Infinity,normal:tm.direction==='normal',
       pointerRest:getComputedStyle(hero).pointerEvents,emptyAlt:hero.alt==='',aria:origin.getAttribute('aria-hidden'),
       shadow:{w:shadow.getBoundingClientRect().width,h:shadow.getBoundingClientRect().height,bg:shadowCss.backgroundImage}};
    },{name,viewportSelector,adaptive:which==='webkit'&&width===1440});
    const {d,boundary:b,samples:s,live,hitL,hitR}=proof;
    if(touch)assert(Math.abs(b.pageW-width)<=1,'mobile rendering must use the requested viewport width');
    assert(proof.infinite&&proof.normal&&d>=7600,'infinite calm forward loop timing');
    assert(b.w>150&&b.h>40&&!b.narrowInsideScene&&Math.abs(b.left-b.expectedL)<=1&&Math.abs(b.right-b.expectedR)<=1,
      'clip must span the real visible viewport or board edges, not the snow or card insets');
    assert(b.scL>=b.left-.5&&b.scR<=b.right+.5,'do not shorten the existing visual scene');
    assert(['hidden','clip'].includes(b.overflowX)&&b.scrollW<=b.pageW+1,'clip actual viewport and do not increase page width');
    assert(proof.aria==='true'&&proof.emptyAlt&&proof.pointerRest==='none'&&b.pointer.every(v=>v==='none'),'sleigh and clip stay decorative and inert');
    assert(proof.shadow.w>5&&proof.shadow.h>0&&proof.shadow.bg.includes('gradient'),'verify the shipped shadow, not a missing or degenerate element');
    const at=f=>s.find(x=>x.f===f);
    const outsideLeft=x=>x.r<=-.75&&x.visible<.02;
    const outsideRight=x=>x.l>=b.w+.75&&x.visible<.02;
    assert(outsideLeft(at(0))&&outsideLeft(at(1+1/d)),'entire loaded sleigh and shadow must start off the actual left edge each cycle');
    assert([.92,.94,.975,.997].every(f=>outsideRight(at(f))),'entire loaded sleigh and shadow must leave and remain off the actual right edge before reset');
    assert(s.every(x=>x.shown&&x.opacity>=.99&&x.heroOpacity>=.99&&x.top>=Math.max(0,b.top)-1&&x.bottom<=b.bottom+1),
      'must not fade, disappear, or use vertical clipping to fake edge exit');
    assert(hitL?.inside&&hitR?.inside&&!hitL.outside&&!hitR.outside,'actual browser hit geometry must show entry and exit through the exact clip');
    const motion=s.filter(x=>x.f<=.92);
    assert(motion.every((x,i)=>i===0||x.l>motion[i-1].l+.1),'monotonic forward motion before the offscreen reset');
    assert(motion.some(x=>x.l>2&&x.r<b.w-2&&x.visible>x.r-x.l-.05),'must fully appear in the scene between entry and exit');
    const slope1=(at(.32).l-at(.16).l)/.16, slope2=(at(.72).l-at(.56).l)/.16;
    const pxPerSec=1000*(slope1+slope2)/2/d;
    assert(slope1>0&&slope2>0&&pxPerSec<=75&&Math.abs(slope1-slope2)/Math.max(slope1,slope2)<.12,'calm, near-even forward speed');
    assert(Math.abs(at(.1).l-at(1.1).l)<.3&&Math.abs(at(.5).l-at(1.5).l)<.3&&Math.abs(at(.75).l-at(1.75).l)<.3,'real infinite animation repeats same path');
    const nativeTrial=checkSleighNativeWrap(live,b.w);
    if(which==='webkit'&&width===1440){
     const tr=live[nativeTrial-1];
     const out=tr.frames.find(q=>q.before>=tr.expectedBoundary&&q.r<=0&&q.visible<.02);
     if(out) console.log('HARK_SLEIGH_NATIVE_WITNESS '+JSON.stringify({engine:which,width,trial:nativeTrial,
       iterations:tr.iterations,stepMs:tr.cadence.step,postMs:+(out.before-tr.expectedBoundary).toFixed(2),leftRight:+out.r.toFixed(3)}));
    }
    console.log('HARK_SLEIGH_LOOP engine='+which+' width='+width+' duration='+d+' clipWidth='+b.w.toFixed(2)+
      ' speed='+pxPerSec.toFixed(2)+' bounds='+b.expectedL.toFixed(2)+':'+b.expectedR.toFixed(2)+' leftClearance='+(-at(0).r).toFixed(2)+' rightClearance='+(at(.94).l-b.w).toFixed(2)+
      ' outsideHitsObserved='+(Number(hitL.outsideObservable)+Number(hitR.outsideObservable))+
      ' nativeTrial='+nativeTrial+' staticColdFrames='+idle.frames+' staticColdMs='+idle.ms.toFixed(2)+' staticLiveFrames='+liveIdle.frames+' staticLiveMs='+liveIdle.ms.toFixed(2)+' staticLiveObjectPeak='+liveIdle.peak+
      ' edgeEnter=clip edgeExit=clip wrap=offscreen-natural reduced=static result=pass');
   }finally{await ctx.close();}
  }
  const [ctx,p]=await open(browser,site.base,{fixtureEntrySearch:'christmas=0',fixtureInitialTheme:'light',
    viewport:{width:390,height:844},hasTouch:true,isMobile:true,reducedMotion:'no-preference'},true);
  try{
   await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible',timeout:10000});
   assert.equal(new URL(p.url()).searchParams.get('christmas'),'0');
   await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
   assert.equal(await p.locator(viewportSelector+', .winter-paper-sleigh-track').count(),0);
   console.log('HARK_SLEIGH_LOOP engine='+which+' mode=ordinary no_christmas_loop=1 result=pass');
  }finally{await ctx.close();}
 }finally{await browser.close();await site.close();}
})().catch(e=>{console.error('HARK_SLEIGH_LOOP result=fail reason='+String(e?.message||'').split('\n')[0]);process.exitCode=1;});
