'use strict';

// This function is serialized by Playwright, so it deliberately has no closure.
function armWinterFrameCapture({expected,ms}) {
  const state=window.__winterPointerProof;
  if (!Number.isInteger(expected)||expected!==state.total+1||![80,160,250,400].includes(ms))
    throw Error('invalid timed sample arm');
  const started=performance.now(), limit=ms===400?50:120;
  let previous=null, previousElapsed=null, raf=0, timer=0, finished=false, witnessed=null, resolve;
  const pending=new Promise(r=>{resolve=r;});
  state.capture={expected,pending};
  function finish(result) {
    if(finished)return;
    finished=true;
    cancelAnimationFrame(raf);
    clearTimeout(timer);
    resolve(result);
  }
  function miss(reason, elapsed) {
    finish({frame:null,missed:JSON.stringify({ms,reason,previous:previous?.time??null,previousElapsed,actual:elapsed??null,limit})});
  }
  function tick(){
    const now=performance.now();
    if(now-started>2500){finish({frame:null,missed:'frame deadline'});return;}
    if(state.total>expected){miss('extra burst',now-state.stamp);return;}
    if(state.total===expected){
      const elapsed=now-state.stamp;
      const el=state.lastBurst;
      if(!witnessed){
        const matches=document.querySelectorAll('.winter-holiday-burst');
        if(matches.length!==1||matches[0]!==el||!el.classList.contains('is-snowstrip')){
          miss('wrong burst',elapsed);return;
        }
        witnessed=el;
      }
      // Raw rAF wall-clock progress is recorded even outside the allowed window.
      // Never style/layout an off-window frame; never choose a frame by visibility.
      let current=null;
      if(Math.abs(elapsed-ms)<=limit&&el===witnessed&&el.isConnected){
        const clip=el.getBoundingClientRect();
        const visible=[...el.querySelectorAll('svg,.winter-holiday-touch-mark')].map(n=>{
          const s=getComputedStyle(n), r=n.getBoundingClientRect();
          return {name:n.getAttribute('class'),opacity:Number(s.opacity),
            pixels:Math.max(0,Math.min(clip.bottom,r.bottom)-Math.max(clip.top,r.top))*Math.max(0,Math.min(clip.right,r.right)-Math.max(clip.left,r.left))};
        });
        current={ms,time:elapsed,visible};
      }
      if(elapsed>=ms){
        const closest=[previous,current].filter(x=>x&&Math.abs(x.time-ms)<=limit)
          .sort((a,b)=>Math.abs(a.time-ms)-Math.abs(b.time-ms))[0];
        if(closest)finish({frame:closest,missed:null});
        else miss('no in-window frame',elapsed);
        return;
      }
      previous=current; previousElapsed=elapsed;
    }
    raf=requestAnimationFrame(tick);
  }
  timer=setTimeout(()=>finish({frame:null,missed:'frame deadline'}),2500);
  raf=requestAnimationFrame(tick);
}

module.exports={armWinterFrameCapture};
