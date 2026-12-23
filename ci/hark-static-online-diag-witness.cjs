(async()=>{
 const which=process.env.HARK_PARITY_ENGINE||process.env.ENGINE;
 assert(['chromium','webkit'].includes(which));
 const site=await serve(),browser=await ({chromium,webkit})[which].launch();
 const selector='.winter-snow-origin.is-paper-holiday.is-active .winter-paper-scene > img.winter-scene-sleigh';
 const probe=async(p,profile)=>{
  const image=p.locator(selector);
  const before=await image.count();
  console.log('HARK_STATIC_OPEN '+JSON.stringify({...profile,stage:'pre-image',count:before}));
  await p.waitForFunction(sel=>{
    const a=[...document.querySelectorAll(sel)];if(a.length!==1)return false;
    const r=a[0].getBoundingClientRect(),s=getComputedStyle(a[0]);
    return a[0].isConnected&&r.width>0&&r.height>0&&s.visibility==='visible'&&Number(s.opacity)>=.99;
  },selector,{timeout:10000}).catch(async()=>{const count=await image.count();throw Error('static-image-ready '+JSON.stringify({...profile,count}));});
  await image.waitFor({state:'visible',timeout:10000});
  const count=await image.count();assert.equal(count,1,'static-image-count '+JSON.stringify({...profile,count}));
  console.log('HARK_STATIC_OPEN '+JSON.stringify({...profile,stage:'image-ready',count}));
  await p.waitForFunction(sel=>{const h=document.querySelector(sel);return h?.complete&&h.naturalWidth===220&&h.naturalHeight===114},selector,{timeout:8000});
  return image.evaluate(async h=>{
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
     return {details,mediaReduced:matchMedia('(prefers-reduced-motion: reduce)').matches,paused:origin?.classList.contains('is-paused')??false,ariaHidden:origin?.getAttribute('aria-hidden')==='true',altEmpty:h.alt==='',absolute:a,scene:b,relative:[a[0]-b[0],a[1]-b[1],a[2],a[3]],shadow:[s[0]-b[0],s[1]-b[1],s[2],s[3]],phase:(a[0]+a[2]/2-b[0])/b[2],animation:h.getAnimations().length+scene.getAnimations().length+shadow.getAnimations().length,css:[c,d,e].every(x=>x.animationName==='none'&&x.transform==='none'&&(!x.translate||x.translate==='none')),width:b[2],visible:a[0]>=b[0]-.5&&a[0]+a[2]<=b[0]+b[2]+.5&&a[2]>0&&a[3]>0&&Number(c.opacity)>=.99&&c.visibility==='visible',shadowOk:s[2]>5&&s[3]>0&&e.backgroundImage.includes('gradient'),inert:c.pointerEvents==='none'&&e.pointerEvents==='none'&&h.alt===''&&origin?.getAttribute('aria-hidden')==='true',wrappers:document.querySelectorAll('.winter-paper-sleigh-track,.winter-paper-sleigh-viewport').length};
   };
   const delta=(a,b)=>Math.max(...a.map((v,i)=>Math.abs(v-b[i])));
   const flags=r=>({animation:r.animation===0,css:r.css,transition:r.details.every(x=>x.transitionProperty==='none'),visible:r.visible,shadow:r.shadowOk,inert:r.inert,wrappers:r.wrappers===0,center:r.phase>.49&&r.phase<.55,connected:r.details.every(x=>x.connected)});
   const staticOK=r=>Object.values(flags(r)).every(Boolean);
   const explain=r=>({flags:flags(r),mediaReduced:r.mediaReduced,paused:r.paused,ariaHidden:r.ariaHidden,altEmpty:r.altEmpty,details:r.details});
   const nextFrame=deadline=>new Promise((resolve,reject)=>{
     const remaining=deadline-performance.now();
     if(remaining<=0){reject(Error('static scene frame deadline'));return;}
     let timer,id;id=requestAnimationFrame(()=>{clearTimeout(timer);resolve();});
     timer=setTimeout(()=>{cancelAnimationFrame(id);reject(Error('static scene frame deadline'));},remaining);
   });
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
   return {frames:rows.length,ms:performance.now()-start,settleFrames:settledRows.length,settleMs,settleAbsolute:span(settledRows,'absolute'),settleRelative:span(settledRows,'relative'),settleShadow:span(settledRows,'shadow'),maxAbsolute:span(rows,'absolute'),maxRelative:span(all,'relative'),maxShadow:span(all,'shadow'),minCenter:Math.min(...all.map(r=>r.phase)),maxCenter:Math.max(...all.map(r=>r.phase)),static:all.every(staticOK),failedFrameCount:all.filter(r=>!staticOK(r)).length,firstFailure:all.find(r=>!staticOK(r))?explain(all.find(r=>!staticOK(r))):null,lastFailure:all.some(r=>!staticOK(r))?explain(all.filter(r=>!staticOK(r)).at(-1)):null,wrappers:Math.max(...all.map(r=>r.wrappers))};
  });
 };
 const verify=(q,width,theme,mode)=>assert(q.frames>=3&&q.ms>=180&&q.settleFrames>=7&&q.settleMs<=2500&&q.settleRelative<.2&&q.settleShadow<.2&&q.maxAbsolute<.2&&q.maxRelative<.2&&q.maxShadow<.2&&q.minCenter>.49&&q.maxCenter<.55&&q.static&&q.wrappers===0,'static sleigh pose failed '+JSON.stringify({width,theme,mode,...q}));
 try{
  for(const [width,height,theme] of [[320,700,'light'],[390,844,'dark'],[390,844,'light'],[1440,900,'light'],[1440,900,'dark']]){
   const touch=width<=640,opts={fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,viewport:{width,height},colorScheme:theme,hasTouch:touch,isMobile:touch};
   const openProfile=async(mode,motion)=>{
      const profile={engine:which,width,theme,mode};
      console.log('HARK_STATIC_OPEN '+JSON.stringify({...profile,stage:'before-open'}));
      try{const pair=await open(browser,site.base,{...opts,reducedMotion:motion},true);console.log('HARK_STATIC_OPEN '+JSON.stringify({...profile,stage:'after-open',query:new URL(pair[1].url()).search==='?christmas=1'}));return pair;}
      catch(e){throw Error('static-open '+JSON.stringify({...profile,reason:String(e?.message||'').split('\n')[0]}));}
   };
   const [cold,pc]=await openProfile('cold-reduced','reduce');try{verify(await probe(pc,{engine:which,width,theme,mode:'cold-reduced'}),width,theme,'cold-reduced')}finally{await cold.close()}
   const [ctx,p]=await openProfile('normal','no-preference');try{const normal=await probe(p,{engine:which,width,theme,mode:'normal'});verify(normal,width,theme,'normal');await p.emulateMedia({reducedMotion:'reduce'});verify(await probe(p,{engine:which,width,theme,mode:'live-reduced'}),width,theme,'live-reduced');await p.emulateMedia({reducedMotion:'no-preference'});verify(await probe(p,{engine:which,width,theme,mode:'live-normal'}),width,theme,'live-normal');console.log('HARK_SLEIGH_STATIC engine='+which+' width='+width+' theme='+theme+' settleMs='+normal.settleMs.toFixed(1)+' settleFrames='+normal.settleFrames+' entranceAbsolute='+normal.settleAbsolute.toFixed(3)+' entranceRelative='+normal.settleRelative.toFixed(3)+' frames='+normal.frames+' sampleMs='+normal.ms.toFixed(1)+' drift='+normal.maxAbsolute.toFixed(3)+' relative='+normal.maxRelative.toFixed(3)+' normal=static reduced=static shadow=static result=pass');}finally{await ctx.close()}
  }
  const [ctx,p]=await open(browser,site.base,{fixtureEntrySearch:'christmas=0',fixtureInitialTheme:'light',viewport:{width:390,height:844},hasTouch:true,isMobile:true,reducedMotion:'no-preference'},true);
  try{await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible',timeout:10000});assert.equal(new URL(p.url()).searchParams.get('christmas'),'0');await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));assert.equal(await p.locator('.winter-paper-art.winter-scene-sleigh,.winter-paper-sleigh-viewport,.winter-paper-sleigh-track').count(),0);console.log('HARK_SLEIGH_STATIC engine='+which+' mode=ordinary no_christmas_art=1 result=pass')}finally{await ctx.close()}
 }finally{await browser.close();await site.close()}
})().catch(e=>{console.error('HARK_SLEIGH_STATIC result=fail reason='+String(e?.message||'').split('\n')[0]);process.exitCode=1});
