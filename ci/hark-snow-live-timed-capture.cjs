'use strict';
function armWinterFrameCapture({expected,ms}){
  const state=window.__winterPointerProof, started=performance.now();
  if(!Number.isInteger(expected)||expected!==state.total+1||![80,160,250,400].includes(ms))throw Error('invalid timed sample arm');
  const limit=ms===400?50:120, contactBefore=state.contacts.at(-1);
  let previous=null,previousElapsed=null,lastCallback=null,finished=false,scopeFailure=null,frame=null,missed=null,frameReadMs=null;
  const gaps=[];let seq=null,layerCount=null,trustedInput=false,rafId=null,timer=null,resolve;
  const promise=new Promise(r=>resolve=r);
  state.capture={expected,pending:promise};
  const result=()=>({frame,missed,scopeFailure,seq,layerCount,trustedInput,gaps,frameReadMs,visible:document.visibilityState==='visible'});
  function finish(){
    if(finished)return;finished=true;if(timer!==null)clearTimeout(timer);if(rafId!==null)cancelAnimationFrame(rafId);
    resolve(result());
  }
  function tick(){
    const now=performance.now(),elapsed=now-state.stamp;
    if(now-started>2500){missed='frame deadline';finish();return;}
    if(document.visibilityState!=='visible'||state.total>expected){scopeFailure='visibility-or-extra-sequence';finish();return;}
    if(state.total===expected){
      seq=state.total;
      const layers=[...document.querySelectorAll('.winter-holiday-burst')];layerCount=layers.length;
      const prior=contactBefore?state.contacts.indexOf(contactBefore):-1;
      const contacts=state.contacts.slice(prior+1);
      trustedInput=(!contactBefore||prior>=0)&&contacts.some(x=>x[0]==='pointerdown'&&x[3]===true)&&contacts.some(x=>x[0]==='pointerup'&&x[3]===true);
      if(layerCount!==1||layers[0]!==state.lastBurst||!layers[0].classList.contains('is-snowstrip')||!trustedInput){scopeFailure='single-layer-or-trusted-input';finish();return;}
      if(lastCallback!==null)gaps.push(now-lastCallback);lastCallback=now;
      // Actual callback time, not scheduled compositor timestamp. Sample only
      // the existing window; no style/layout of invisible off-window frames.
      let current=null;
      const el=Math.abs(elapsed-ms)<=limit?layers[0]:null;
      if(el){
        const readStart=performance.now(),clip=el.getBoundingClientRect();
        const visible=[...el.querySelectorAll('svg,.winter-holiday-touch-mark')].map(n=>{
          const s=getComputedStyle(n),r=n.getBoundingClientRect();
          return {name:n.getAttribute('class'),opacity:Number(s.opacity),
            pixels:Math.max(0,Math.min(clip.bottom,r.bottom)-Math.max(clip.top,r.top))*Math.max(0,Math.min(clip.right,r.right)-Math.max(clip.left,r.left))};
        });
        current={ms,time:elapsed,visible,readMs:performance.now()-readStart};
      }
      if(elapsed>=ms){
        const closest=[previous,current].filter(x=>x&&Math.abs(x.time-ms)<=limit).sort((a,b)=>Math.abs(a.time-ms)-Math.abs(b.time-ms))[0];
        if(closest){frameReadMs=closest.readMs;frame={ms:closest.ms,time:closest.time,visible:closest.visible};}
        else missed=JSON.stringify({ms,previous:previous?.time,previousElapsed,actual:elapsed,limit});
        finish();return;
      }
      previous=current;previousElapsed=elapsed;
    }
    rafId=requestAnimationFrame(tick);
  }
  timer=setTimeout(()=>{missed='frame deadline';finish()},2500);
  rafId=requestAnimationFrame(tick);
}
module.exports={armWinterFrameCapture};
