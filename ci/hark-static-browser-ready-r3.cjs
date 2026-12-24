const assert=require('node:assert/strict');
const {chromium,webkit}=require('/tmp/pw-hark-e2e/node_modules/playwright');
assert.equal(require('/tmp/pw-hark-e2e/node_modules/playwright/package.json').version,'1.56.1');
async function harkSterileFrameReady(browser,engine,where){
 const context=await browser.newContext({viewport:{width:320,height:700},reducedMotion:'reduce',colorScheme:'light',serviceWorkers:'block'});
 try{
  const p=await context.newPage();
  await p.bringToFront();
  await p.goto('about:blank',{waitUntil:'domcontentloaded'});
  const result=await p.evaluate(async ()=>{
   const start=performance.now(),times=[];
   await new Promise(resolve=>{
    let id=0,finished=false;
    const end=()=>{if(finished)return;finished=true;clearTimeout(timer);cancelAnimationFrame(id);resolve()};
    const tick=()=>{times.push(performance.now()-start);if(times.length>=6)end();else id=requestAnimationFrame(tick)};
    const timer=setTimeout(end,1000);
    id=requestAnimationFrame(tick);
   });
   const delta=times.slice(1).map((t,i)=>+(t-times[i]).toFixed(1));
   return {count:times.length,elapsed:+(performance.now()-start).toFixed(1),gaps:delta,visible:document.visibilityState==='visible'&&!document.hidden,focused:document.hasFocus()};
  });
  console.log('HARK_STATIC_FRAME_ENV '+JSON.stringify({engine,where,...result}));
  assert(result.visible&&result.count===6&&result.elapsed<=1000,'sterile foreground native rAF readiness failed');
 }finally{await context.close()}
}

(async()=>{for(const engine of ['chromium','webkit']){const browser=await ({chromium,webkit}[engine]).launch({headless:true});try{await harkSterileFrameReady(browser,engine,'prealias')}finally{await browser.close()}}})().catch(e=>{console.error('HARK_STATIC_FRAME_ENV result=fail');process.exitCode=1});
