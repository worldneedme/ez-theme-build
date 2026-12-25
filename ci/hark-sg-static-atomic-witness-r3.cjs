async function harkSterileFrameReady(browser,engine,where,profile=null){
 const context=await browser.newContext({viewport:{width:profile?.width||320,height:profile?.height||700},reducedMotion:profile?.motion||'reduce',colorScheme:profile?.theme||'light',serviceWorkers:'block'});
 try{
  const p=await context.newPage();
  await p.bringToFront();
  await p.goto('about:blank',{waitUntil:'domcontentloaded'});
  const result=await p.evaluate(async (sustained)=>{
   const start=performance.now(),times=[];
   await new Promise(resolve=>{
    let id=0,finished=false;
    const end=()=>{if(finished)return;finished=true;clearTimeout(timer);cancelAnimationFrame(id);resolve()};
    const tick=()=>{times.push(performance.now()-start);if(times.length>=6&&(!sustained||times.at(-1)-times[0]>=320))end();else id=requestAnimationFrame(tick)};
    const timer=setTimeout(end,1000);
    id=requestAnimationFrame(tick);
   });
   const delta=times.slice(1).map((t,i)=>+(t-times[i]).toFixed(1));
   return {count:times.length,elapsed:+(performance.now()-start).toFixed(1),gaps:delta,visible:document.visibilityState==='visible'&&!document.hidden,focused:document.hasFocus()};
  },Boolean(profile));
  const firstSix=result.gaps.slice(0,5).reduce((a,b)=>a+b,0);
  const tag=profile?'HARK_STATIC_COLD_FRAME_ENV ':'HARK_STATIC_FRAME_ENV ';
  console.log(tag+JSON.stringify({engine,where,...(profile||{}),...result,firstSix}));
  assert(result.visible&&result.focused&&result.elapsed<=1000&&(profile?result.count>=6&&firstSix<=1000&&result.gaps.reduce((a,b)=>a+b,0)>=319&&Math.max(...result.gaps)<=100:result.count===6),'sterile foreground native rAF readiness failed');
 }finally{await context.close()}
}
(async()=>{
 const which=process.env.HARK_PARITY_ENGINE||process.env.ENGINE;
 assert(['chromium','webkit'].includes(which));
 const site=await serve(),launch=()=>({chromium,webkit})[which].launch();
 let browser=null;
 const selector='.winter-snow-origin.is-paper-holiday.is-active .winter-paper-scene > img.winter-scene-sleigh';
 const probe=async(p,profile)=>{
   console.log('HARK_STATIC_OPEN '+JSON.stringify({...profile,stage:'atomic-ready-start'}));
   const result=await p.evaluate(async ({selector,profile,base})=>{
   const routeExact=()=>location.origin===base&&/^#\/dashboard(?:\?|$)/.test(location.hash)&&location.search==='?christmas=1';
   const nextFrame=deadline=>new Promise((resolve,reject)=>{
     const remaining=deadline-performance.now();
     if(remaining<=0){reject(Error('static scene frame deadline'));return;}
     let timer,id;id=requestAnimationFrame(()=>{clearTimeout(timer);resolve();});
     timer=setTimeout(()=>{cancelAnimationFrame(id);reject(Error('static scene frame deadline'));},remaining);
   });
   const cardState=n=>{
     const cards=[...document.querySelectorAll('.dashboard-container .welcome-card')],card=cards[0],origin=n?.closest('.winter-snow-origin'),anchor=origin?.querySelector('.winter-snow-anchor');
     if(cards.length!==1||!card||!card.isConnected)return {loaded:false,fadeDone:false,identity:false,opacity:0,portal:false,aligned:false};
     const q=getComputedStyle(card),rect=card.getBoundingClientRect();
     const fadeDone=card.getAnimations().filter(a=>a.animationName==='cardFadeUp').every(a=>a.playState==='finished'&&!a.pending);
     let identity=q.transform==='none';if(!identity){try{identity=new DOMMatrixReadOnly(q.transform).isIdentity;}catch{}}
     const mobile=innerWidth<=768&&q.position!=='static',expectedPortal=mobile?card:(card.closest('.main-board')||document.body);
     const box=anchor?.getBoundingClientRect(),y=rect.top-(mobile&&innerWidth<=360?4:0);
     const aligned=Boolean(box&&Math.abs(box.width-rect.width)<=.2&&Math.abs(box.left-rect.left)<=.2&&Math.abs(box.top-y)<=.2);
     return {loaded:card.classList.contains('card-animate'),fadeDone,identity,opacity:Number(q.opacity),portal:origin?.parentElement===expectedPortal,aligned};
   };
   const cardOK=x=>x.loaded&&x.fadeDone&&x.identity&&x.opacity>=.99&&x.portal&&x.aligned;
   const independentDOM=()=>{
     const all=[...document.querySelectorAll('.winter-snow-origin')],cards=[...document.querySelectorAll('.dashboard-container .welcome-card')];
     const board=document.querySelector('.main-board'),card=cards[0];
     const rect=e=>{if(!e)return null;const q=e.getBoundingClientRect();return [q.x,q.y,q.width,q.height].map(x=>+x.toFixed(2))};
     const parent=o=>o.parentElement===card?'card':o.parentElement===board?'board':o.parentElement===document.body?'body':'other';
     const cardCSS=card?getComputedStyle(card):null;
     return {documentVisible:document.visibilityState==='visible'&&!document.hidden,focused:document.hasFocus(),viewport:[innerWidth,innerHeight],
       routeExact:routeExact(),cardCount:cards.length,cardRect:rect(card),cardPosition:cardCSS?.position||'absent',cardOpacity:cardCSS?Number(cardCSS.opacity):null,
       originCount:all.length,paperCount:all.filter(o=>o.classList.contains('is-paper-holiday')).length,
       activeCount:all.filter(o=>o.classList.contains('is-active')).length,allArt:document.querySelectorAll('.winter-scene-sleigh').length,
       origins:all.slice(0,4).map(o=>{const css=getComputedStyle(o),a=o.querySelector('.winter-snow-anchor'),img=o.querySelector('.winter-scene-sleigh');
        return {parent:parent(o),paper:o.classList.contains('is-paper-holiday'),active:o.classList.contains('is-active'),paused:o.classList.contains('is-paused'),
         display:css.display,visibility:css.visibility,opacity:Number(css.opacity),originRect:rect(o),anchorRect:rect(a),art:!!img,
         loaded:!!img?.complete&&img.naturalWidth===220&&img.naturalHeight===114,imageRect:rect(img)};})};
   };
   const initial=profile.mode==='cold-reduced'||profile.mode==='normal';
   const readyStart=performance.now(),readyDeadline=readyStart+2500;
   const ready={initialCount:null,frames:0,zeroFrames:0,nodeChanges:0,readyFrames:0,maxCount:0,readyMs:0,cardUnreadyFrames:0,lastCard:null};
   let node=null,h=null,bootStable=0,readyPose=null,lastFrame=readyStart;
   const rafGaps=[],frameStates=[];
   const resourceSummary=()=>{const groups={};for(const r of performance.getEntriesByType('resource')){const k=['script','css','img','fetch','xmlhttprequest','link'].includes(r.initiatorType)?r.initiatorType:'other';const g=groups[k]??={count:0,lastEnd:0,maxDuration:0};g.count++;g.lastEnd=Math.max(g.lastEnd,r.responseEnd);g.maxDuration=Math.max(g.maxDuration,r.duration)}return {now:performance.now(),groups}};
   const readyFail=reason=>{throw Error('static-atomic-ready '+JSON.stringify({profile,reason,...ready,readyMs:performance.now()-readyStart,rafGaps,frameStates,resourceSummary:resourceSummary(),dom:independentDOM()}));};
   do{
     const now=performance.now();rafGaps.push(+(now-lastFrame).toFixed(1));lastFrame=now;
     const nodes=[...document.querySelectorAll(selector)];const count=nodes.length;
     if(ready.initialCount===null)ready.initialCount=count;
     ready.frames++;ready.maxCount=Math.max(ready.maxCount,count);if(!count)ready.zeroFrames++;
     if(!routeExact())readyFail('route-or-search');
     if(document.hidden||document.visibilityState!=='visible')readyFail('foreground-lost');
     if(count>1)readyFail('duplicate-active-sleigh');
     const n=nodes[0]||null;
     if(!initial&&(!n||n!==window.__harkStaticWitnessElement))readyFail('live-toggle-node-changed');
     if(n!==node){if(node)ready.nodeChanges++;node=n;bootStable=0;readyPose=null;}
     let eligible=false;
     if(n){
       const r=n.getBoundingClientRect(),style=getComputedStyle(n);
       eligible=n.isConnected&&r.width>0&&r.height>0&&style.visibility==='visible'&&Number(style.opacity)>=.99&&n.complete&&n.naturalWidth===220&&n.naturalHeight===114;
     }
     const card=cardState(n);ready.lastCard=card;if(!cardOK(card))ready.cardUnreadyFrames++;
     frameStates.push({ms:Math.round(performance.now()-readyStart),count,eligible,cardOK:cardOK(card)});
     if(eligible){
       const scene=n.parentElement,shadow=n.previousElementSibling;
       if(!shadow?.classList.contains('winter-paper-shadow'))readyFail('missing-original-shadow');
       const rect=e=>{const q=e.getBoundingClientRect();return [q.x,q.y,q.width,q.height]};
       const a=rect(n),b=rect(scene),z=rect(shadow),cs=[n,scene,shadow].map(x=>getComputedStyle(x));
       const pose={image:[a[0]-b[0],a[1]-b[1],a[2],a[3]],shadow:[z[0]-b[0],z[1]-b[1],z[2],z[3]]};
       const drift=(x,y)=>Math.max(...x.map((v,i)=>Math.abs(v-y[i])));
       const ph=(a[0]+a[2]/2-b[0])/b[2];
       const valid=[n,scene,shadow].every(x=>x.isConnected&&x.getAnimations().length===0)&&cs.every(q=>q.animationName==='none'&&q.transitionProperty==='none'&&q.transform==='none'&&(!q.translate||q.translate==='none'))&&n.alt===''&&n.closest('.winter-snow-origin')?.getAttribute('aria-hidden')==='true'&&cs[0].pointerEvents==='none'&&cs[2].pointerEvents==='none'&&cs[2].backgroundImage.includes('gradient')&&z[2]>5&&z[3]>0&&a[0]>=b[0]-.5&&a[0]+a[2]<=b[0]+b[2]+.5&&ph>.49&&ph<.55&&document.querySelectorAll('.winter-paper-sleigh-track,.winter-paper-sleigh-viewport').length===0;
       if(!valid)readyFail('art-violated-static-contract-during-entry');
       if(cardOK(card)){
         if(readyPose&&(drift(pose.image,readyPose.image)>=.2||drift(pose.shadow,readyPose.shadow)>=.2))readyFail('art-drift-during-entry');
         readyPose??=pose;
       }else readyPose=null;
     }
     if(!initial&&(!eligible||!cardOK(card)))readyFail('live-toggle-inactive-or-card-unready');
     // Rescan is explicitly scheduled at 120/420/900ms. Count all frames
     // from entry but start the six-frame stable streak after 1000ms
     // of actual DOM monitoring, not before the last scheduled rescan.
     const elapsed=performance.now()-readyStart;
     bootStable=eligible&&cardOK(card)&&(!initial||elapsed>=1000)?bootStable+1:0;ready.readyFrames=bootStable;
     if(eligible&&cardOK(card)&&(!initial||bootStable>=6)){h=n;break;}
     if(performance.now()>=readyDeadline)readyFail('deadline');
     await nextFrame(readyDeadline).catch(()=>readyFail('frame-deadline'));
   }while(true);
   ready.readyMs=performance.now()-readyStart;
   ready.rafGaps=rafGaps;
   ready.frameStates=frameStates;
   ready.independentDOM=independentDOM();
   if(initial)window.__harkStaticWitnessElement=h;
   const scene=h.parentElement,origin=h.closest('.winter-snow-origin'),shadow=h.previousElementSibling;
   if(!shadow?.classList.contains('winter-paper-shadow'))throw Error('missing original sleigh shadow');
   const box=e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
   const read=()=>{
     const a=box(h),b=box(scene),s=box(shadow),c=getComputedStyle(h),d=getComputedStyle(scene),e=getComputedStyle(shadow);
     const details=[h,scene,shadow].map((node,i)=>{
       const q=[c,d,e][i],an=node.getAnimations();
       return {target:['image','scene','shadow'][i],connected:node.isConnected,
         animationName:q.animationName,transitionProperty:q.transitionProperty,transform:q.transform,translate:q.translate||'none',
         rotate:q.rotate||'none',scale:q.scale||'none',opacity:Number(q.opacity),
         visibility:q.visibility,pointerEvents:q.pointerEvents,
         backgroundGradient:q.backgroundImage.includes('gradient'),
         animations:an.map(x=>({type:x.constructor.name,name:typeof x.animationName==='string'?x.animationName:null,property:typeof x.transitionProperty==='string'?x.transitionProperty:null,playState:x.playState,pending:x.pending}))};
     });
     return {documentVisible:document.visibilityState==='visible'&&!document.hidden,activeCount:document.querySelectorAll(selector).length,sameActive:document.querySelector(selector)===h,routeExact:routeExact(),card:cardState(h),details,mediaReduced:matchMedia('(prefers-reduced-motion: reduce)').matches,paused:origin?.classList.contains('is-paused')??false,ariaHidden:origin?.getAttribute('aria-hidden')==='true',altEmpty:h.alt==='',absolute:a,scene:b,relative:[a[0]-b[0],a[1]-b[1],a[2],a[3]],shadow:[s[0]-b[0],s[1]-b[1],s[2],s[3]],phase:(a[0]+a[2]/2-b[0])/b[2],animation:h.getAnimations().length+scene.getAnimations().length+shadow.getAnimations().length,css:[c,d,e].every(x=>x.animationName==='none'&&x.transform==='none'&&(!x.translate||x.translate==='none')),width:b[2],visible:a[0]>=b[0]-.5&&a[0]+a[2]<=b[0]+b[2]+.5&&a[2]>0&&a[3]>0&&Number(c.opacity)>=.99&&c.visibility==='visible',shadowOk:s[2]>5&&s[3]>0&&e.backgroundImage.includes('gradient'),inert:c.pointerEvents==='none'&&e.pointerEvents==='none'&&h.alt===''&&origin?.getAttribute('aria-hidden')==='true',wrappers:document.querySelectorAll('.winter-paper-sleigh-track,.winter-paper-sleigh-viewport').length};
   };
   const delta=(a,b)=>Math.max(...a.map((v,i)=>Math.abs(v-b[i])));
   const flags=r=>({animation:r.animation===0,css:r.css,transition:r.details.every(x=>x.transitionProperty==='none'),visible:r.visible,shadow:r.shadowOk,inert:r.inert,wrappers:r.wrappers===0,center:r.phase>.49&&r.phase<.55,connected:r.details.every(x=>x.connected),active:r.documentVisible&&r.activeCount===1&&r.sameActive&&r.routeExact,card:cardOK(r.card)});
   const staticOK=r=>Object.values(flags(r)).every(Boolean);
   const explain=r=>({flags:flags(r),card:r.card,mediaReduced:r.mediaReduced,paused:r.paused,ariaHidden:r.ariaHidden,altEmpty:r.altEmpty,details:r.details});
   const first=read(),settleStart=performance.now();
   const settledRows=[first];let prev=first,stable=0;
   // A card can enter as a whole. During entrance enforce stationary sleigh
   // relative to its scene, static CSS, no wrappers, and unchanged shadow.
   // Absolute pose is measured only after six stable scene frames.
   do{
     if(performance.now()-settleStart>2500)throw Error('static scene settle deadline');
     await nextFrame(settleStart+2500);const row=read();settledRows.push(row);
     if(!staticOK(row)||delta(row.relative,first.relative)>=.2||delta(row.shadow,first.shadow)>=.2)
       throw Error('static sleigh entrance '+JSON.stringify({diagnostic:explain(row),relative:delta(row.relative,first.relative),shadow:delta(row.shadow,first.shadow)}));
     stable=delta(row.scene,prev.scene)<.05?stable+1:0;
     prev=row;
   }while(stable<6);
   const settleMs=performance.now()-settleStart;
   const rows=[prev],start=performance.now();
   do{
     await nextFrame(start+1500);rows.push(read());
   }while(performance.now()-start<180||rows.length<3);
   const span=(series,key)=>Math.max(...series.map(r=>delta(r[key],series[0][key])));
   const all=[...settledRows,...rows];
   return {ready,frames:rows.length,ms:performance.now()-start,settleFrames:settledRows.length,settleMs,settleAbsolute:span(settledRows,'absolute'),settleRelative:span(settledRows,'relative'),settleShadow:span(settledRows,'shadow'),maxAbsolute:span(rows,'absolute'),maxRelative:span(all,'relative'),maxShadow:span(all,'shadow'),minCenter:Math.min(...all.map(r=>r.phase)),maxCenter:Math.max(...all.map(r=>r.phase)),static:all.every(staticOK),failedFrameCount:all.filter(r=>!staticOK(r)).length,firstFailure:all.find(r=>!staticOK(r))?explain(all.find(r=>!staticOK(r))):null,lastFailure:all.some(r=>!staticOK(r))?explain(all.filter(r=>!staticOK(r)).at(-1)):null,wrappers:Math.max(...all.map(r=>r.wrappers))};
  },{selector,profile,base:site.base});
   console.log('HARK_STATIC_ATOMIC_READY '+JSON.stringify({...profile,...result.ready}));
   return result;
 };
 const verify=(q,width,theme,mode)=>assert(q.frames>=3&&q.ms>=180&&q.settleFrames>=7&&q.settleMs<=2500&&q.settleRelative<.2&&q.settleShadow<.2&&q.maxAbsolute<.2&&q.maxRelative<.2&&q.maxShadow<.2&&q.minCenter>.49&&q.maxCenter<.55&&q.static&&q.wrappers===0,'static sleigh pose failed '+JSON.stringify({width,theme,mode,...q}));
 const runnerLoad=(where,profile={})=>{const read=p=>{try{return fs.readFileSync(p,'utf8')}catch{return ''}};const cpu=Object.fromEntries(read('/sys/fs/cgroup/cpu.stat').trim().split('\n').map(s=>s.split(/\s+/)).filter(([k,v])=>['nr_periods','nr_throttled','throttled_usec','usage_usec'].includes(k)&&/^\d+$/.test(v||'')).map(([k,v])=>[k,Number(v)]));const pressure=read('/proc/pressure/cpu').split('\n').find(x=>x.startsWith('some '))?.match(/avg10=([\d.]+).*total=(\d+)/);console.log('HARK_STATIC_RUNNER_LOAD '+JSON.stringify({engine:which,where,...profile,cpu,pressure:pressure?{avg10:Number(pressure[1]),total:Number(pressure[2])}:null}));};
 try{
  browser=await launch();runnerLoad('before-engine-sterile');try{await harkSterileFrameReady(browser,which,'same-engine-sterile-before-cold-contexts');}finally{runnerLoad('after-engine-sterile');await browser.close();browser=null;}
  for(const [width,height,theme] of [[320,700,'light'],[390,844,'dark'],[390,844,'light'],[1440,900,'light'],[1440,900,'dark']]){
   browser=await launch();try{
   const touch=width<=640,opts={fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,viewport:{width,height},colorScheme:theme,hasTouch:touch,isMobile:touch};
   const openProfile=async(mode,motion)=>{
      const profile={engine:which,width,theme,mode};
      console.log('HARK_STATIC_OPEN '+JSON.stringify({...profile,stage:'before-open'}));
      const sterile={...profile,height,motion};
      runnerLoad('before-profile-sterile',profile);
      try{await harkSterileFrameReady(browser,which,'same-profile-sterile-before-fresh-context',sterile);}finally{runnerLoad('after-profile-sterile',profile);}
      runnerLoad('before-product-open',profile);
      try{const pair=await open(browser,site.base,{...opts,reducedMotion:motion},true);console.log('HARK_STATIC_OPEN '+JSON.stringify({...profile,stage:'after-open',query:new URL(pair[1].url()).search==='?christmas=1'}));return pair;}
      catch(e){throw Error('static-open '+JSON.stringify({...profile,reason:String(e?.message||'').split('\n')[0]}));}
   };
   const [cold,pc]=await openProfile('cold-reduced','reduce');try{verify(await probe(pc,{engine:which,width,theme,mode:'cold-reduced'}),width,theme,'cold-reduced')}finally{await cold.close();runnerLoad('after-cold-reduced',{width,theme})}
   const [ctx,p]=await openProfile('normal','no-preference');try{const normal=await probe(p,{engine:which,width,theme,mode:'normal'});verify(normal,width,theme,'normal');await p.emulateMedia({reducedMotion:'reduce'});verify(await probe(p,{engine:which,width,theme,mode:'live-reduced'}),width,theme,'live-reduced');await p.emulateMedia({reducedMotion:'no-preference'});verify(await probe(p,{engine:which,width,theme,mode:'live-normal'}),width,theme,'live-normal');console.log('HARK_SLEIGH_STATIC engine='+which+' width='+width+' theme='+theme+' settleMs='+normal.settleMs.toFixed(1)+' settleFrames='+normal.settleFrames+' entranceAbsolute='+normal.settleAbsolute.toFixed(3)+' entranceRelative='+normal.settleRelative.toFixed(3)+' frames='+normal.frames+' sampleMs='+normal.ms.toFixed(1)+' drift='+normal.maxAbsolute.toFixed(3)+' relative='+normal.maxRelative.toFixed(3)+' normal=static reduced=static shadow=static result=pass');}finally{await ctx.close();runnerLoad('after-profile',{width,theme})}
   }finally{runnerLoad('profile-finally',{width,theme});await browser.close();browser=null;}
  }
  browser=await launch();
  const ordinaryProfile={engine:which,width:390,height:844,theme:'light',mode:'ordinary',motion:'no-preference'};
  runnerLoad('before-profile-sterile',ordinaryProfile);
  try{await harkSterileFrameReady(browser,which,'same-profile-sterile-before-fresh-context',ordinaryProfile);}finally{runnerLoad('after-profile-sterile',ordinaryProfile);}
  const [ctx,p]=await open(browser,site.base,{fixtureEntrySearch:'christmas=0',fixtureInitialTheme:'light',viewport:{width:390,height:844},hasTouch:true,isMobile:true,reducedMotion:'no-preference'},true);
  try{await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible',timeout:10000});assert.equal(new URL(p.url()).searchParams.get('christmas'),'0');await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));assert.equal(await p.locator('.winter-paper-art.winter-scene-sleigh,.winter-paper-sleigh-viewport,.winter-paper-sleigh-track').count(),0);console.log('HARK_SLEIGH_STATIC engine='+which+' mode=ordinary no_christmas_art=1 result=pass')}finally{await ctx.close()}
 }finally{if(browser)await browser.close();await site.close()}
})().catch(e=>{console.error('HARK_SLEIGH_STATIC result=fail reason='+String(e?.message||'').split('\n')[0]);process.exitCode=1});
