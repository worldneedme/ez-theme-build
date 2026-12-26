'use strict';
const assert=require('node:assert/strict');
const {webkit}=require('/hark-run/ez-faq-playwright/node_modules/playwright');
(async()=>{
 const mode=process.env.HARK_PREWARM_MODE;
 assert(['normal','cold-reduced'].includes(mode));
 const b=await webkit.launch();let ctx;
 try{
  assert.equal(b.version(),'26.0');
  ctx=await b.newContext({viewport:{width:1440,height:900},colorScheme:'light',reducedMotion:mode==='cold-reduced'?'reduce':'no-preference'});
  const p=await ctx.newPage();
  await p.goto('about:blank',{waitUntil:'domcontentloaded'});
  const sample=await p.evaluate(()=>new Promise(resolve=>{
    const start=performance.now(),stamps=[],gaps=[];let previous=null,id=null,done=false;
    const finish=timeout=>{if(done)return;done=true;if(id!==null)cancelAnimationFrame(id);clearTimeout(timer);resolve({elapsed:performance.now()-start,stamps,gaps,timeout})};
    const timer=setTimeout(()=>finish(true),2000);
    function tick(t){if(done)return;stamps.push(t);if(previous!==null)gaps.push(t-previous);previous=t;
      if(stamps.length>300){finish(true);return}
      if(performance.now()-start>=750){finish(false);return}
      id=requestAnimationFrame(tick);
    }
    id=requestAnimationFrame(tick);
  }));
  assert(sample.stamps.length<=301&&sample.gaps.length===Math.max(0,sample.stamps.length-1));
  assert(Number.isFinite(sample.elapsed)&&sample.stamps.every(Number.isFinite)&&sample.gaps.every(Number.isFinite));
  console.log('HARK_INFRA_PREWARM '+JSON.stringify({engine:'webkit',mode,viewport:[1440,900],durationTargetMs:750,elapsed:sample.elapsed,stamps:sample.stamps,gaps:sample.gaps,timeout:sample.timeout,productRead:0,selection:0}));
  // No sample-quality threshold or retry: completion only.
  assert.equal(sample.timeout,false);
 }finally{if(ctx)await ctx.close();await b.close()}
})().catch(()=>{console.log('HARK_INFRA_PREWARM_FAILURE stage=blank_only result=fail');process.exit(1)});
