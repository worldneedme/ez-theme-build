from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def one(a,b):
 global s
 if s.count(a)!=1:raise RuntimeError('profile adapter anchor')
 s=s.replace(a,b,1)
one("    await page.locator('button[type=submit]').click();","    if(globalThis.__ezProfileStart)await globalThis.__ezProfileStart(page);\n    await page.locator('button[type=submit]').click();")
one("const nextFrame=deadline=>new Promise((resolve,reject)=>{\n     const remaining=deadline-performance.now();","""const clockLedger={work:[],wait:[],lost:0};
   const clockRecord=(kind,ms,expired=false)=>{try{const rows=clockLedger[kind];if(rows.length<512)rows.push(kind==='wait'?{ms,expired}:ms);else clockLedger.lost++;}catch{clockLedger.lost++;}};
   const nextFrame=deadline=>new Promise((resolve,reject)=>{
     const queued=performance.now(),remaining=deadline-queued;""")
one("     let timer,id;id=requestAnimationFrame(()=>{clearTimeout(timer);resolve();});\n     timer=setTimeout(()=>{cancelAnimationFrame(id);reject(Error('static scene frame deadline'));},remaining);","""     let timer,id;id=requestAnimationFrame(()=>{clockRecord('wait',performance.now()-queued);clearTimeout(timer);resolve();});
     timer=setTimeout(()=>{clockRecord('wait',performance.now()-queued,true);cancelAnimationFrame(id);reject(Error('static scene frame deadline'));},remaining);""")
one("   const readyStart=performance.now(),readyDeadline=readyStart+2500;","""   const readyStart=performance.now(),readyDeadline=readyStart+2500;
   const stamp=label=>{try{if(typeof console.timeStamp==='function')console.timeStamp(label)}catch{}};
   stamp('ez-profile-cold-start');""")
one("const readyFail=reason=>{throw Error('static-atomic-ready '+JSON.stringify({profile,reason,...ready,readyMs:performance.now()-readyStart,rafGaps,frameStates,resourceSummary:resourceSummary(),dom:independentDOM()}));};","const readyFail=reason=>{stamp('ez-profile-cold-end');throw Error('static-atomic-ready '+JSON.stringify({profile,reason,...ready,readyMs:performance.now()-readyStart,rafGaps,frameStates,clockLedger,resourceSummary:resourceSummary(),dom:independentDOM()}));};")
one("     const elapsed=performance.now()-readyStart;\n     bootStable=","     const elapsed=performance.now()-readyStart;\n     clockRecord('work',readyStart+elapsed-now);\n     bootStable=")
one("   ready.readyMs=performance.now()-readyStart;","   ready.readyMs=performance.now()-readyStart;\n   stamp('ez-profile-cold-end');ready.clockLedger=clockLedger;")
p.write_text(s)
