(async()=>{
 const which=process.env.HARK_PARITY_ENGINE||process.env.ENGINE;
 assert(['chromium','webkit'].includes(which));
 const site=await serve(),browser=await ({chromium,webkit})[which].launch();
 const selector='.winter-snow-origin.is-paper-holiday.is-active .winter-paper-scene > img.winter-scene-sleigh';
 const probe=async p=>{
  const image=p.locator(selector);await image.waitFor({state:'visible',timeout:10000});assert.equal(await image.count(),1);
  await p.waitForFunction(sel=>{const h=document.querySelector(sel);return h?.complete&&h.naturalWidth===220&&h.naturalHeight===114},selector,{timeout:8000});
  return image.evaluate(async h=>{
   const scene=h.parentElement,origin=h.closest('.winter-snow-origin'),shadow=h.previousElementSibling;
   if(!shadow?.classList.contains('winter-paper-shadow'))throw Error('missing original sleigh shadow');
   const box=e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
   const rows=[];const start=performance.now();
   do{await new Promise(requestAnimationFrame);const a=box(h),b=box(scene),s=box(shadow),c=getComputedStyle(h),d=getComputedStyle(scene),e=getComputedStyle(shadow);
     rows.push({absolute:a,relative:[a[0]-b[0],a[1]-b[1],a[2],a[3]],shadow:[s[0]-b[0],s[1]-b[1],s[2],s[3]],phase:(a[0]+a[2]/2-b[0])/b[2],animation:h.getAnimations().length+scene.getAnimations().length+shadow.getAnimations().length,css:[c,d,e].every(x=>x.animationName==='none'&&x.transform==='none'&&(!x.translate||x.translate==='none')),width:b[2],visible:a[0]>=b[0]-.5&&a[0]+a[2]<=b[0]+b[2]+.5&&a[2]>0&&a[3]>0&&Number(c.opacity)>=.99&&c.visibility==='visible',shadowOk:s[2]>5&&s[3]>0&&e.backgroundImage.includes('gradient'),inert:c.pointerEvents==='none'&&e.pointerEvents==='none'&&h.alt===''&&origin?.getAttribute('aria-hidden')==='true'});
   }while(performance.now()-start<180||rows.length<3);
   const span=keys=>Math.max(...rows.flatMap(r=>r[keys].map((v,i)=>Math.abs(v-rows[0][keys][i]))));
   return {frames:rows.length,ms:performance.now()-start,maxAbsolute:span('absolute'),maxRelative:span('relative'),maxShadow:span('shadow'),minCenter:Math.min(...rows.map(r=>r.phase)),maxCenter:Math.max(...rows.map(r=>r.phase)),static:rows.every(r=>r.animation===0&&r.css&&r.visible&&r.shadowOk&&r.inert),wrappers:document.querySelectorAll('.winter-paper-sleigh-track,.winter-paper-sleigh-viewport').length};
  });
 };
 const verify=(q,width,theme,mode)=>assert(q.frames>=3&&q.ms>=180&&q.maxAbsolute<.2&&q.maxRelative<.2&&q.maxShadow<.2&&q.minCenter>.49&&q.maxCenter<.55&&q.static&&q.wrappers===0,'static sleigh pose failed '+JSON.stringify({width,theme,mode,...q}));
 try{
  for(const [width,height,theme] of [[320,700,'light'],[390,844,'dark'],[390,844,'light'],[1440,900,'light'],[1440,900,'dark']]){
   const touch=width<=640,opts={fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,viewport:{width,height},colorScheme:theme,hasTouch:touch,isMobile:touch};
   const [cold,pc]=await open(browser,site.base,{...opts,reducedMotion:'reduce'},true);try{verify(await probe(pc),width,theme,'cold-reduced')}finally{await cold.close()}
   const [ctx,p]=await open(browser,site.base,{...opts,reducedMotion:'no-preference'},true);try{const normal=await probe(p);verify(normal,width,theme,'normal');await p.emulateMedia({reducedMotion:'reduce'});verify(await probe(p),width,theme,'live-reduced');await p.emulateMedia({reducedMotion:'no-preference'});verify(await probe(p),width,theme,'live-normal');console.log('HARK_SLEIGH_STATIC engine='+which+' width='+width+' theme='+theme+' frames='+normal.frames+' drift='+normal.maxAbsolute.toFixed(3)+' normal=static reduced=static shadow=static result=pass');}finally{await ctx.close()}
  }
  const [ctx,p]=await open(browser,site.base,{fixtureEntrySearch:'christmas=0',fixtureInitialTheme:'light',viewport:{width:390,height:844},hasTouch:true,isMobile:true,reducedMotion:'no-preference'},true);
  try{await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible',timeout:10000});assert.equal(new URL(p.url()).searchParams.get('christmas'),'0');await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));assert.equal(await p.locator('.winter-paper-art.winter-scene-sleigh,.winter-paper-sleigh-viewport,.winter-paper-sleigh-track').count(),0);console.log('HARK_SLEIGH_STATIC engine='+which+' mode=ordinary no_christmas_art=1 result=pass')}finally{await ctx.close()}
 }finally{await browser.close();await site.close()}
})().catch(e=>{console.error('HARK_SLEIGH_STATIC result=fail reason='+String(e?.message||'').split('\n')[0]);process.exitCode=1});
