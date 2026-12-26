from pathlib import Path
import sys
p=Path(sys.argv[1]);assert p.is_file() and not p.is_symlink();s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1,(a[:80],s.count(a))
 s=s.replace(a,b,1)
once('    window.__harkHeroPassive=[];',r'''    window.__harkHeroPassive=[];
    if(innerWidth===1440&&matchMedia('(prefers-reduced-motion: reduce)').matches){
      const ids=new WeakMap();let serial=0;const id=e=>{if(!e)return 0;if(!ids.has(e))ids.set(e,++serial);return ids.get(e)};
      const events=[];let overflow=false;
      const snap=(n,flags=null)=>{
        const cards=[...document.querySelectorAll('.dashboard-container .welcome-card')],c=cards[0],o=n?.closest('.winter-snow-origin'),a=o?.querySelector('.winter-snow-anchor'),w=c?.closest('.view-wrapper'),b=c?.closest('.main-board');
        if(cards.length!==1||!n||!c||!o||!a||!w||!b||o.parentElement!==b||![n,c,o,a,w,b].every(x=>x.isConnected))return null;
        const C=c.getBoundingClientRect(),A=a.getBoundingClientRect(),B=b.getBoundingClientRect();
        const m=a.style.translate.trim().match(/^(-?\d+(?:\.\d+)?)px\s+(-?\d+(?:\.\d+)?)px(?:\s+0(?:px)?)?$/);if(!m)return null;
        let wy;try{const t=getComputedStyle(w).transform;wy=t==='none'?0:new DOMMatrixReadOnly(t).m42}catch{return null}
        const g={t:performance.now(),w:id(w),c:id(c),a:id(a),o:id(o),i:id(n),cy:C.top,ay:A.top,cx:C.left,ax:A.left,cw:C.width,aw:A.width,by:B.top,iy:Number(m[2]),wy,ok:!!flags&&Object.entries(flags).every(([k,v])=>k==='opacity'?v>=.99:v===true),art:[n.complete,n.naturalWidth,n.naturalHeight,n.isConnected],k:null,flags:flags??Object.fromEntries(['loaded','fadeDone','identity','portal','opacity','eligible','visible','focused','routeExact','staticArt'].map(k=>[k,null]))};
        return Object.entries(g).every(([k,v])=>typeof v!=='number'||Number.isFinite(v))?g:null;
      };
      for(const kind of ['transitionrun','transitionstart','transitionend','transitioncancel'])document.addEventListener(kind,e=>{
        if(!e.isTrusted||e.propertyName!=='transform'||!(e.target instanceof Element)||!e.target.classList.contains('view-wrapper'))return;
        if(document.querySelector('.dashboard-container .welcome-card')?.closest('.view-wrapper')!==e.target)return;
        const n=document.querySelector('.winter-snow-origin.is-paper-holiday.is-active .winter-paper-scene > img.winter-scene-sleigh');
        const g=snap(n);if(!g)return;if(events.length>=32){overflow=true;return;}events.push({kind,trusted:true,g});
      },true);
      window.__harkOldGeometry={snap,events,overflow:()=>overflow};
    }
''')
once('   const readyFail=reason=>',r'''   const oldScope=profile.engine==='webkit'&&profile.width===1440&&profile.mode==='cold-reduced'&&!!window.__harkOldGeometry;
   const geometry=oldScope?window.__harkOldGeometry:null;
   const geoFrames=[];let negative=null;
   const same=(a,b)=>['w','c','a','o','i'].every(k=>a[k]>0&&a[k]===b[k]);
   const near=(a,b,d=.2)=>Math.abs(a-b)<=d;
   const rawOK=g=>g&&g.ok&&g.art[0]===true&&g.art[1]===220&&g.art[2]===114&&g.art[3]===true;
   const stale=(g,ref)=>rawOK(g)&&same(g,ref)&&near(g.wy,0,.05)&&near(g.ay-g.cy,3)&&near(g.ax,g.cx)&&near(g.aw,g.cw)&&near(g.ay-g.by,g.iy)&&near(g.iy,ref.iy,.05)&&near(g.ay,ref.ay,.05);
   const geoSnap=(n,card,eligible,staticArt)=>geometry?.snap(n,{loaded:card.loaded,fadeDone:card.fadeDone,identity:card.identity,portal:card.portal,opacity:card.opacity,eligible,visible:document.visibilityState==='visible'&&!document.hidden,focused:document.hasFocus(),routeExact:routeExact(),staticArt})??null;
   const knownNegative=reason=>{
     if(!oldScope||geometry.overflow()||performance.now()-readyStart<2500||ready.readyFrames>=6||ready.frames<7||ready.maxCount!==1||ready.nodeChanges!==0||ready.lastCard?.aligned!==false||!node||geoFrames.length!==ready.frames)return false;
     const dom=independentDOM();if(!dom.documentVisible||!dom.focused||!dom.routeExact||dom.cardCount!==1||dom.originCount!==1||dom.paperCount!==1||dom.activeCount!==1||dom.allArt!==1||dom.origins[0]?.parent!=='board'||!dom.origins[0]?.loaded)return false;
     const end=geometry.events.filter(x=>x.kind==='transitionend').at(-1);
     const tail=geoFrames.slice(-6);if(!end||!end.trusted||!end.g||!tail[0]||!same(end.g,tail[0])||!near(end.g.wy,0,.05)||!near(end.g.iy,tail[0].iy,.05))return false;
     if(geometry.events.some(x=>x.g.t>end.g.t))return false;
     const failureT=performance.now();if(failureT-readyStart>2600||failureT-tail.at(-1)?.t>100||tail[5]?.t-tail[0]?.t<50)return false;
     if(!tail.every((g,i)=>g&&g.k===ready.frames-5+i&&g.k>1&&g.t>end.g.t&&(i===0||(g.t>tail[i-1].t&&g.t-tail[i-1].t<=100))&&stale(g,tail[0])))return false;
     const pre=[...geometry.events.filter(x=>x.kind==='transitionrun'||x.kind==='transitionstart').map(x=>({...x.g,source:x.kind})),...geoFrames.filter(Boolean).map(x=>({...x,source:'frame'}))]
       .filter(g=>g.t<end.g.t&&same(g,tail[0])&&near(g.wy,3)&&near(g.cy,g.ay)&&near(g.iy,tail[0].iy,.05)&&near(g.ay,tail[0].ay,.05)&&near(g.ay-g.by,g.iy)&&near(g.ax,g.cx)&&near(g.aw,g.cw)).sort((a,b)=>a.t-b.t).at(-1);
     if(!pre)return false;
     negative={reason,readyStart,failureT,readyMs:failureT-readyStart,event:end,pre,tail};h=node;return true;
   };
   const readyFail=reason=>''')
once('     let eligible=false;','     let eligible=false,staticArt=false;')
once("       if(!valid)readyFail('art-violated-static-contract-during-entry');","       if(!valid)readyFail('art-violated-static-contract-during-entry');\n       staticArt=valid;")
once('     if(!initial&&(!eligible||!cardOK(card)))','     if(oldScope){const g=geoSnap(n,card,eligible,staticArt);geoFrames.push(g?{...g,k:ready.frames}:null);}\n     if(!initial&&(!eligible||!cardOK(card)))')
once("     if(performance.now()>=readyDeadline)readyFail('deadline');\n     await nextFrame(readyDeadline).catch(()=>readyFail('frame-deadline'));",'''     if(performance.now()>=readyDeadline){if(knownNegative('deadline'))break;readyFail('deadline');}
     const frameOK=await nextFrame(readyDeadline).then(()=>true,()=>false);
     if(!frameOK){if(knownNegative('frame-deadline'))break;readyFail('frame-deadline');}''')
once('   ready.readyMs=performance.now()-readyStart;','   ready.readyMs=negative?negative.readyMs:performance.now()-readyStart;')
once('   if(initial)window.__harkStaticWitnessElement=h;','   if(initial&&!negative)window.__harkStaticWitnessElement=h;')
once("     return {documentVisible:document.visibilityState==='visible'&&!document.hidden,activeCount:document.querySelectorAll(selector).length,sameActive:document.querySelector(selector)===h,","     const row={documentVisible:document.visibilityState==='visible'&&!document.hidden,activeCount:document.querySelectorAll(selector).length,sameActive:document.querySelector(selector)===h,")
once("wrappers:document.querySelectorAll('.winter-paper-sleigh-track,.winter-paper-sleigh-viewport').length};\n   };", "wrappers:document.querySelectorAll('.winter-paper-sleigh-track,.winter-paper-sleigh-viewport').length};\n     if(negative)row.oldGeometry=geoSnap(h,row.card,h.complete&&h.naturalWidth===220&&h.naturalHeight===114&&h.isConnected&&row.visible,true);\n     return row;\n   };")
once('   const staticOK=r=>Object.values(flags(r)).every(Boolean);', '''   const staticOK=r=>{
     const f=flags(r);if(!negative)return Object.values(f).every(Boolean);
     if(f.card||r.card.aligned!==false||!Object.entries(f).filter(([k])=>k!=='card').every(([,v])=>v===true))return false;
     return stale(r.oldGeometry,negative.tail[0]);
   };''')
once('   return {ready,frames:rows.length,','   return {ready,negative,frames:rows.length,')
once("   console.log('HARK_STATIC_ATOMIC_READY '+JSON.stringify({...profile,...result.ready}));", "   if(!result.negative)console.log('HARK_STATIC_ATOMIC_READY '+JSON.stringify({...profile,...result.ready}));")
once("const [cold,pc]=await openProfile('cold-reduced','reduce');try{verify(await probe(pc,{engine:which,width,theme,mode:'cold-reduced'}),width,theme,'cold-reduced')}finally",'''const [cold,pc]=await openProfile('cold-reduced','reduce');try{
     const q=await probe(pc,{engine:which,width,theme,mode:'cold-reduced'});verify(q,width,theme,'cold-reduced');
     if(q.negative){
       const pose=Object.fromEntries(['frames','ms','settleFrames','settleMs','settleAbsolute','settleRelative','settleShadow','maxAbsolute','maxRelative','maxShadow','minCenter','maxCenter','static','wrappers'].map(k=>[k,q[k]]));
       console.log('HARK_STATIC_KNOWN_OLD_NEGATIVE '+JSON.stringify({engine:which,width,theme,mode:'cold-reduced',reason:q.negative.reason,readyStart:q.negative.readyStart,failureT:q.negative.failureT,readyMs:q.ready.readyMs,frames:q.ready.frames,readyFrames:q.ready.readyFrames,maxCount:q.ready.maxCount,nodeChanges:q.ready.nodeChanges,lastCard:q.ready.lastCard,independentDOM:q.ready.independentDOM,event:q.negative.event,pre:q.negative.pre,tail:q.negative.tail,pose:{...pose,geometryOnly:1}}));
     }
   }finally''')
p.write_text(s)
print('HARK_OLD_NEGATIVE_ADAPTER result=pass scope=webkit_desktop_cold_reduced_only original_deadline=2500 original_frames=6 exact_cached_delta=3 static_non_alignment_required=1 candidate_untouched=1')
