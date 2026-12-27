// The exact original sterile function is prepended by the reviewed wrapper.
const assert=require('node:assert/strict');
const {webkit}=require('/hark-run/ez-faq-playwright/node_modules/playwright');
(async()=>{
 const browser=await webkit.launch();
 try{
  assert.equal(browser.version(),'26.0');
  await harkSterileFrameReady(browser,'webkit','same-engine-sterile-before-cold-contexts');
  await harkSterileFrameReady(browser,'webkit','same-profile-sterile-before-fresh-context',{engine:'webkit',width:1440,height:900,theme:'light',mode:'normal',motion:'no-preference'});
  const ctx=await browser.newContext({viewport:{width:1440,height:900},reducedMotion:'no-preference',colorScheme:'light',serviceWorkers:'block'});
  try{
   const p=await ctx.newPage();await p.bringToFront();await p.goto('about:blank',{waitUntil:'domcontentloaded'});
   assert.equal(p.url(),'about:blank');
   const result=await p.evaluate(async()=>{
    const start=performance.now(),deadline=start+2500,stamps=[];let qualified=0,expired=false;
    const frame=()=>new Promise(resolve=>{const remaining=deadline-performance.now();if(remaining<=0){resolve(false);return}let timer,id;id=requestAnimationFrame(()=>{clearTimeout(timer);resolve(true)});timer=setTimeout(()=>{cancelAnimationFrame(id);resolve(false)},remaining)});
    while(qualified<6){if(!await frame()){expired=true;break}const t=performance.now()-start;stamps.push(t);if(t>=1000)qualified++;if(performance.now()>=deadline&&qualified<6){expired=true;break}}
    const readyMs=performance.now()-start,gaps=stamps.slice(1).map((t,i)=>t-stamps[i]);
    return {frames:stamps.length,qualified,readyMs,expired,visible:document.visibilityState==='visible'&&!document.hidden,focused:document.hasFocus(),gaps};
   });
   const gaps=[...result.gaps].sort((a,b)=>a-b),pct=f=>gaps.length?gaps[Math.max(0,Math.ceil(f*gaps.length)-1)]:null;
   const pass=result.qualified===6&&result.readyMs<=2500&&result.visible&&result.focused&&!result.expired;
   console.log('HARK_LONG_BLANK '+JSON.stringify({frames:result.frames,qualified:result.qualified,ready_ms:result.readyMs,visible:result.visible,focused:result.focused,expired:result.expired,gaps_count:gaps.length,max_gap_ms:pct(1),p50_gap_ms:pct(.5),p90_gap_ms:pct(.9),pass,diagnostic_only:true,release_eligible:false}));
   assert(pass,'long blank original timing diagnostic failed');
  }finally{await ctx.close()}
 }finally{await browser.close()}
})().catch(()=>{console.error('HARK_LONG_BLANK_REJECTED diagnostic_only=1 release_eligible=0');process.exitCode=1});
