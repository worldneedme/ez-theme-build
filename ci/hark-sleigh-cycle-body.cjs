// Runs after the immutable Hark DEMO routing fixture. No live credentials/business writes.
(async()=>{
 const which=process.env.HARK_PARITY_ENGINE;
 assert(['chromium','webkit'].includes(which));
 const site=await serve();
 const browser=await ({chromium,webkit})[which].launch();
 try {
   for (const [width,height,theme] of [[320,700,'light'],[390,844,'dark'],[1440,900,'light']]) {
     const touch=width<=640;
     const [ctx,p]=await open(browser,site.base,{fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,
        viewport:{width,height},colorScheme:theme,hasTouch:touch,isMobile:touch,reducedMotion:'no-preference'},true);
     try {
       const track=p.locator('.winter-snow-origin.is-paper-holiday.is-active .winter-paper-sleigh-track');
       await track.locator('img.winter-scene-sleigh').waitFor({state:'visible'});
       await p.waitForFunction(()=>{const img=document.querySelector('.winter-paper-sleigh-track img.winter-scene-sleigh');return img?.complete&&img.naturalWidth===220},null,{timeout:8000});
       await p.waitForFunction(()=>document.querySelector('.winter-paper-sleigh-track')?.getAnimations().some(a=>a.animationName==='wxPaperSleighWestToEast'&&a.playState==='running'),null,{timeout:8000});
       const proof=await track.evaluate(async e=>{
         const a=e.getAnimations().find(a=>a.animationName==='wxPaperSleighWestToEast');
         const hero=e.querySelector('img.winter-scene-sleigh'),scenery=e.closest('.winter-snow-scenery'),origin=e.closest('.winter-snow-origin');
         if(!a||!hero.complete||!hero.naturalWidth)throw Error('no active loaded paper sleigh');
         const timing=a.effect.getTiming(), d=timing.duration;
         // Wait for real time to advance before reproducible samples of both loop sides.
         const initial=a.currentTime;
         const until=performance.now()+650;
         while (!(a.currentTime>initial+20)&&performance.now()<until) await new Promise(r=>requestAnimationFrame(r));
         const advances=a.currentTime>initial+20;
         const samples=[];
         for(const frac of [.002,.10,.28,.50,.74,.84,.94,.995,1.005,1.10,1.28]){
           a.currentTime=d*frac;
           const r=hero.getBoundingClientRect(),s=scenery.getBoundingClientRect(),opacity=Number(getComputedStyle(e).opacity);
           samples.push({frac,x:r.x-s.x,edge:s.right-r.right,y:r.top,opacity});
         }
         return {advances, duration:d,infinite:timing.iterations===Infinity,emptyAlt:hero.alt==='',natural:hero.naturalWidth,
           pointer:getComputedStyle(e).pointerEvents,aria:origin.getAttribute('aria-hidden'),samples};
       });
       const s=proof.samples, v=s.slice(0,8);
       assert(proof.advances&&proof.infinite&&proof.duration>=7600&&proof.duration<=20000);
       assert.equal(proof.natural,220);assert(proof.emptyAlt&&proof.pointer==='none'&&proof.aria==='true');
       assert(v.every((k,i)=>!i||k.x>=v[i-1].x-.2),'must never visibly go left');
       assert(v[5].x-v[1].x>60 && v[7].edge<=15 && v[0].x<=24, 'both edges of the measured strip must be reached');
       assert(v[7].opacity===0&&s[8].opacity<.1&&s[8].x<v[7].x-60&&s[9].opacity===1,'wrap hidden, reappear at the left');
       assert(s.every(q=>q.x>=5&&q.edge>=5&&q.y>=0),'paint stays inside viewport and guarded track');
       assert(Math.abs(s[2].x-s[10].x)<.25,'successive loops land on the same path');
       await p.emulateMedia({reducedMotion:'reduce'});
       await p.waitForFunction(()=>document.querySelector('.winter-paper-sleigh-track')?.getAnimations().length===0,null,{timeout:4500});
       const idle=await track.evaluate(e=>{
         const a=e.closest('.winter-snow-scenery').getBoundingClientRect(),b=e.querySelector('img').getBoundingClientRect();
         return {phase:(b.x+b.width/2-a.x)/a.width,opacity:Number(getComputedStyle(e).opacity)};
       });
       assert(idle.phase>.49&&idle.phase<.55&&idle.opacity===1,'reduced motion keeps the approved central pose');
       console.log('HARK_SLEIGH_LOOP engine='+which+' width='+width+' duration='+proof.duration+' left='+v[0].x.toFixed(2)+' rightMargin='+v[7].edge.toFixed(2)+' wrap=hidden reduced=static result=pass');
     }finally{await ctx.close()}
   }
   const [ctx,p]=await open(browser,site.base,{fixtureEntrySearch:'christmas=0',fixtureInitialTheme:'light',
      viewport:{width:390,height:844},hasTouch:true,isMobile:true,reducedMotion:'no-preference'},true);
   try{
     await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible',timeout:10000});
     assert.equal(new URL(p.url()).searchParams.get('christmas'),'0');
     await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
     assert.equal(await p.locator('.winter-paper-sleigh-track').count(),0);
     console.log('HARK_SLEIGH_LOOP engine='+which+' mode=ordinary no_christmas_loop=1 result=pass');
   }finally{await ctx.close()}
 }finally{await browser.close();await site.close()}
})().catch(e=>{console.error('HARK_SLEIGH_LOOP result=fail reason='+String(e?.message||'').split('\n')[0]);process.exitCode=1});
