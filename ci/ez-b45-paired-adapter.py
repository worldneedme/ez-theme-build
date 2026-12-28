"""Diagnostic-only adapter: exact anchors, no change to original native gate."""
from pathlib import Path
import sys
def transform(s):
 def one(a,b):
  nonlocal s
  assert s.count(a)==1;s=s.replace(a,b,1)
 # Prior clock instrumentation: only observe the existing frame wait and work boundaries.
 one('const nextFrame=deadline=>new Promise((resolve,reject)=>{\n     const remaining=deadline-performance.now();','''const clockLedger={work:[],wait:[],lost:0};
   const clockRecord=(kind,ms,expired=false)=>{try{const rows=clockLedger[kind];if(rows.length<512)rows.push(kind==='wait'?{ms,expired}:ms);else clockLedger.lost++;}catch{clockLedger.lost++;}};
   const nextFrame=deadline=>new Promise((resolve,reject)=>{
     const queued=performance.now(),remaining=deadline-queued;''')
 one("     let timer,id;id=requestAnimationFrame(()=>{clearTimeout(timer);resolve();});\n     timer=setTimeout(()=>{cancelAnimationFrame(id);reject(Error('static scene frame deadline'));},remaining);",'''     let timer,id;id=requestAnimationFrame(()=>{clockRecord('wait',performance.now()-queued);clearTimeout(timer);resolve();});
     timer=setTimeout(()=>{clockRecord('wait',performance.now()-queued,true);cancelAnimationFrame(id);reject(Error('static scene frame deadline'));},remaining);''')
 one('     const elapsed=performance.now()-readyStart;\n     bootStable=','     const elapsed=performance.now()-readyStart;\n     clockRecord(\'work\',readyStart+elapsed-now);\n     bootStable=')
 one('   ready.frameStates=frameStates;','   ready.frameStates=frameStates;\n   ready.clockLedger=clockLedger;\n   ready.eventLedger=eventSnapshot();')
 one('rafGaps,frameStates,resourceSummary:resourceSummary(),dom:independentDOM()','rafGaps,frameStates,clockLedger,eventLedger:eventSnapshot(),resourceSummary:resourceSummary(),dom:independentDOM()')
 # Register only passive event capture before navigation. No extra layout reads, RAF, timeout,
 # MutationObserver or response rewriting. Events use same page performance.now clock.
 one("  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', timezoneId:'Asia/Shanghai', ...browserOptions });",'''  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', timezoneId:'Asia/Shanghai', ...browserOptions });
  await ctx.addInitScript(()=>{
   if(window.top!==window)return;
   const d={rows:[],lost:0};Object.defineProperty(window,'__ezPairPassiveEvents',{value:d});
   const record=e=>{
    const t=e.target;if(!(t instanceof Element))return;
    const role=e.type.startsWith('transition')&&e.propertyName==='transform'&&t.classList.contains('view-wrapper')?'wrapper':e.type.startsWith('animation')&&e.animationName==='cardFadeUp'&&t.classList.contains('welcome-card')?'card':null;
    if(!role)return;if(d.rows.length>=128){d.lost++;return}
    d.rows.push({role,event:e.type,ms:performance.now(),elapsed:e.elapsedTime,trusted:e.isTrusted});
   };
   for(const kind of ['transitionrun','transitionstart','transitionend','transitioncancel','animationstart','animationend','animationcancel']) document.addEventListener(kind,record,{capture:true,passive:true});
  });''')
 one('   const readyStart=performance.now(),readyDeadline=readyStart+2500;','''   const readyStart=performance.now(),readyDeadline=readyStart+2500;
   const eventSnapshot=()=>{const d=window.__ezPairPassiveEvents;return {start:readyStart,rows:d?.rows.slice(0,128)||[],lost:d?.lost||0};};''')
 one('frameStates:v.frameStates,rafGaps:v.rafGaps,resourceSummary:v.resourceSummary','frameStates:v.frameStates,rafGaps:v.rafGaps,clockLedger:v.clockLedger,eventLedger:v.eventLedger,resourceSummary:v.resourceSummary')
 one('wrappers:r.wrappers});return true','wrappers:r.wrappers,clockLedger:r.ready.clockLedger,eventLedger:r.ready.eventLedger,frameStates:r.ready.frameStates,rafGaps:r.ready.rafGaps});return true')
 # Bracket the real original arm with independent blank browser contexts in the identical container
 # and process, never concurrently or in the real timing window. No third-party/network.
 one("  globalThis.__harkGeometryStage='launch';report('stage',{step:'launch',state:'begin'});",'''  const pairedBlank=async(position)=>{
   let b=null,c=null;
   try{
    b=await launch();assert.equal(b.version(),'26.0');
    c=await b.newContext({viewport:{width:1440,height:900},reducedMotion:motion,colorScheme:'light',serviceWorkers:'block'});
    const p=await c.newPage();await p.bringToFront();await p.goto('about:blank',{waitUntil:'domcontentloaded'});assert.equal(p.url(),'about:blank');
    const result=await p.evaluate(async()=>{
     const start=performance.now(),deadline=start+2500,stamps=[],wait=[];let qualified=0,expired=false;
     const frame=()=>new Promise(resolve=>{const queued=performance.now(),remaining=deadline-queued;if(remaining<=0){resolve(false);return}let timer,id;id=requestAnimationFrame(()=>{wait.push(performance.now()-queued);clearTimeout(timer);resolve(true)});timer=setTimeout(()=>{cancelAnimationFrame(id);resolve(false)},remaining)});
     do{const t=performance.now()-start;stamps.push(t);qualified=t>=1000?qualified+1:0;if(qualified>=6)break;if(performance.now()>=deadline||!await frame()){expired=true;break}}while(true);
     return {stamps,wait,qualified,ready_ms:performance.now()-start,expired,visible:document.visibilityState==='visible'&&!document.hidden,focused:document.hasFocus()};
    });
    console.log('HARK_PAIRED_BLANK '+JSON.stringify({position,...result}));
   }catch{console.log('HARK_PAIRED_BLANK_ERROR '+position);}
   finally{if(c)await c.close();if(b)await b.close();}
  };
  globalThis.__ezPairAfter=pairedBlank;
  await pairedBlank('before');
  globalThis.__harkGeometryStage='launch';report('stage',{step:'launch',state:'begin'});''')
 one(" }finally{if(browser)await browser.close();await site.close();}"," }finally{if(browser)await browser.close();try{if(globalThis.__ezPairAfter)await globalThis.__ezPairAfter('after');}finally{await site.close();}}")
 return s
if __name__=='__main__':
 p=Path(sys.argv[1]);p.write_text(transform(p.read_text()),encoding='utf-8')
