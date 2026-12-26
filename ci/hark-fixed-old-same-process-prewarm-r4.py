from pathlib import Path
import sys
p=Path(sys.argv[1]);assert p.is_file() and not p.is_symlink();s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1,(a[:80],s.count(a));s=s.replace(a,b,1)
once('async function harkSterileFrameReady(browser,engine,where,profile=null){',r'''async function harkOldSameProcessPrewarm(browser,engine,profile){
 assert(engine==='webkit'&&['light','dark'].includes(profile.theme)&&['reduce','no-preference'].includes(profile.motion));
 const context=await browser.newContext({viewport:{width:profile.width,height:profile.height},colorScheme:profile.theme,reducedMotion:profile.motion,serviceWorkers:'block',offline:true});
 try{
  await context.route('**/*',route=>route.abort());
  const p=await context.newPage();await p.bringToFront();await p.goto('about:blank',{waitUntil:'domcontentloaded'});assert.equal(p.url(),'about:blank');
  const sample=await p.evaluate(()=>new Promise(resolve=>{
   const start=performance.now(),stamps=[],wall=[];let id=null,done=false;
   const finish=timeout=>{if(done)return;done=true;if(id!==null)cancelAnimationFrame(id);clearTimeout(timer);resolve({elapsed:performance.now()-start,stamps,wall,timeout,visible:document.visibilityState==='visible'&&!document.hidden,focused:document.hasFocus()});};
   const timer=setTimeout(()=>finish(true),2000);
   const tick=t=>{if(done)return;stamps.push(t);wall.push(performance.now()-start);if(stamps.length>300){finish(true);return;}if(performance.now()-start>=750){finish(false);return;}id=requestAnimationFrame(tick);};
   id=requestAnimationFrame(tick);
  }));
  const gaps=sample.stamps.slice(1).map((v,i)=>v-sample.stamps[i]),wallGaps=sample.wall.slice(1).map((v,i)=>v-sample.wall[i]);
  assert(sample.stamps.length<=301&&sample.wall.length===sample.stamps.length&&[sample.elapsed,...sample.stamps,...sample.wall,...gaps,...wallGaps].every(Number.isFinite));
  console.log('HARK_OLD_PROFILE_PREWARM '+JSON.stringify({engine,...profile,...sample,gaps,wallGaps,first:sample.wall[0]??null,productRead:0,selection:0,durationTargetMs:750}));
  assert.equal(sample.timeout,false);
 }finally{await context.close()}
}
async function harkSterileFrameReady(browser,engine,where,profile=null){''')
once('   browser=await launch();try{\n   const touch=width<=640,opts=',"   browser=await launch();try{\n   if(which==='webkit')await harkOldSameProcessPrewarm(browser,which,{width,height,theme,motion:'reduce',arm});\n   const touch=width<=640,opts=")
once("  browser=await launch();\n  await harkSterileFrameReady(browser,which,'same-profile-sterile-before-fresh-context',{engine:which,width:390,height:844,theme:'light',mode:'ordinary',motion:'no-preference'});","  browser=await launch();\n  if(which==='webkit')await harkOldSameProcessPrewarm(browser,which,{width:390,height:844,theme:'light',motion:'no-preference',arm});\n  await harkSterileFrameReady(browser,which,'same-profile-sterile-before-fresh-context',{engine:which,width:390,height:844,theme:'light',mode:'ordinary',motion:'no-preference'});")
p.write_text(s)
print('HARK_OLD_PROFILE_PREWARM_ADAPTER result=pass blank_only=1 fixed_ms=750 singleton_per_browser=1 selection=0 original_formal_gate=1')
