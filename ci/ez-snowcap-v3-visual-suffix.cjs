const expectedIndex=process.env.EXPECTED_COMBINED_INDEX_SHA;
assert(/^[a-f0-9]{64}$/.test(expectedIndex)&&online&&process.env.NOTICE_BASE_URL===demourl&&process.env.HARK_UI_ONLY==='1');
const lane=process.env.PREVIEW_LANE;
assert(/^(desktop|mobile390|mobile320)-(light|dark)$/.test(lane));
const mobile=!lane.startsWith('desktop'),theme=lane.split('-')[1];
const [w,h]=lane.startsWith('mobile320')?[320,740]:mobile?[390,844]:[1440,900];
const seamClip={x:0,y:mobile?65:80,width:w,height:mobile?45:48};
const OUT=path.join(runner,'ez-snowcap-v3-visual-evidence');fs.mkdirSync(OUT,{mode:0o700});
const options={viewport:{width:w,height:h},deviceScaleFactor:1,hasTouch:mobile,isMobile:mobile,colorScheme:theme,fixtureInitialTheme:theme,locale:'zh-CN',serviceWorkers:'block'};
const names=['cabin','tree','sleigh','snowman'];
async function capture(p,name,clip){
 const dest=path.join(OUT,name+'.png');assert(!fs.existsSync(dest));
 const b=await p.screenshot({path:dest,scale:'css',caret:'hide',timeout:12000,...(clip?{clip}:{})});
 assert(b.length>24&&b.length<=8388608&&b.subarray(0,8).toString('hex')==='89504e470d0a1a0a');
}
async function measure(p){
 return p.evaluate(async names=>{
  const card=document.querySelector('.dashboard-container .welcome-card');
  const area=document.querySelector('.winter-snow-origin.is-paper-holiday.is-active .winter-paper-scene');
  const anchor=area?.closest('.winter-snow-anchor');
  if(!card||!area||!anchor)throw Error('missing visible winter dashboard anchor');
  const imgs=names.map(k=>area.querySelector('img.winter-scene-'+k));
  if(imgs.some(x=>!x)||area.querySelectorAll('img.winter-paper-art').length!==4)throw Error('missing actual selected snowcap WebP');
  await Promise.all(imgs.map(n=>n.decode()));
  const round=n=>Math.round(n*100)/100;
  const rect=n=>{const b=n.getBoundingClientRect();return [b.left,b.top,b.right,b.bottom].map(round)};
  const cr=rect(card), ar=rect(anchor), sr=rect(area);
  const headers=[...document.querySelectorAll('.top-toolbar,.site-logo,header,[role="banner"]')].filter(n=>{
   if(n===card||card.contains(n))return false;
   const r=rect(n),s=getComputedStyle(n);
   return r[2]>r[0]&&r[3]>r[1]&&r[3]>0&&r[1]<cr[1]&&s.display!=='none'&&s.visibility==='visible'&&Number(s.opacity)>.01;
  }).map(rect).slice(0,12);
  const art=imgs.map((n,i)=>{
   const canvas=document.createElement('canvas'),nw=n.naturalWidth,nh=n.naturalHeight;
   canvas.width=nw;canvas.height=nh;
   const ctx=canvas.getContext('2d',{willReadFrequently:true});ctx.drawImage(n,0,0);
   const pixels=ctx.getImageData(0,0,nw,nh).data;
   let x0=nw,y0=nh,x1=-1,y1=-1,lowX0=nw,lowY0=nh,lowX1=-1,lowY1=-1;
   for(let y=0;y<nh;y++)for(let x=0;x<nw;x++){
    const a=pixels[(y*nw+x)*4+3];if(a>=8){lowX0=Math.min(lowX0,x);lowY0=Math.min(lowY0,y);lowX1=Math.max(lowX1,x);lowY1=Math.max(lowY1,y)}
    if(a>=22){x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y)}
   }
   if(x1<x0||y1<y0||lowX1<lowX0||lowY1<lowY0)throw Error('empty artwork pixels');
   const b=n.getBoundingClientRect(),project=(l,t,r,z)=>[b.left+l/nw*b.width,b.top+t/nh*b.height,b.left+(r+1)/nw*b.width,b.top+(z+1)/nh*b.height].map(round);
   const paint=project(x0,y0,x1,y1),fringe=project(lowX0,lowY0,lowX1,lowY1),css=getComputedStyle(n);
   const intersect=header=>Math.min(fringe[2],header[2])-Math.max(fringe[0],header[0])>0;
   const bottoms=headers.filter(intersect).map(header=>header[3]);
   return {id:names[i],natural:[nw,nh],rect:rect(n),paint,fringe,ink:[round(paint[2]-paint[0]),round(paint[3]-paint[1])],headerClearance:bottoms.length?round(fringe[1]-Math.max(...bottoms)):null,cardEdge:round(fringe[3]-cr[1]),animationNone:css.animationName==='none',pointerNone:css.pointerEvents==='none',altEmpty:n.alt==='',sameOrigin:new URL(n.currentSrc).origin===location.origin};
  });
  const origin=area.closest('.winter-snow-origin'),rear=area.parentElement.querySelector('.winter-paper-rear'),front=area.parentElement.querySelector('.winter-paper-front'),stop=origin.querySelector('.winter-snow-stop-bot'),cap=area.closest('.winter-snow-cap-wrap');
  if(!rear||!front||!stop||!cap)throw Error('bank observation missing');
  const col=getComputedStyle(stop).stopColor.match(/[0-9.]+/g)?.map(Number)||[];
  const bank={rear:rect(rear),front:rect(front),cap:rect(cap),rearOpacity:Number(getComputedStyle(rear).opacity),frontOpacity:Number(getComputedStyle(front).opacity),bottomRgb:col.slice(0,3),bottomAlpha:col.length===4?col[3]:1,maskLinear:getComputedStyle(front.ownerSVGElement).maskImage.includes('linear-gradient')};
  return {card:cr,anchor:ar,strip:sr,headers,art,bank,paintGaps:art.slice(1).map((v,i)=>round(v.paint[0]-art[i].paint[2])),documentWidth:document.documentElement.scrollWidth,theme:document.documentElement.dataset.theme||'',holidayActive:area.closest('.winter-snow-origin').classList.contains('is-christmas')};
 },names)
}

const frameDir=path.join(OUT,'frames');fs.mkdirSync(frameDir,{mode:0o700});
const phases=new Set(['thin','growing','shedding','rest','full','static']);
async function capState(p){
 const v=await p.evaluate(()=>{
  const svg=document.querySelector('svg.winter-paper-accumulation[data-snow-phase]');
  if(!svg)throw Error('missing actual cap');
  const up=svg.querySelector('.snowcap-upper'),low=svg.querySelector('.snowcap-lower'),alpha=svg.querySelector('.snowcap-alpha');
  if(!up||!low||!alpha)throw Error('missing actual cap layers');
  const yy=el=>{const t=getComputedStyle(el).transform;return t==='none'?1:new DOMMatrix(t).m22};
  const b=svg.getBoundingClientRect();
  return {phase:svg.dataset.snowPhase,paused:svg.dataset.snowPaused==='true',thickness:yy(up)*5.2,lower:yy(low),opacity:Number(getComputedStyle(alpha).opacity),rect:[b.left,b.top,b.right,b.bottom],pointerNone:getComputedStyle(svg).pointerEvents==='none'};
 });
 assert(phases.has(v.phase)&&typeof v.paused==='boolean'&&v.pointerNone&&v.rect.every(Number.isFinite));
 assert(Number.isFinite(v.thickness)&&v.thickness>=0&&v.thickness<=8&&Number.isFinite(v.lower)&&Math.abs(v.lower)<=2&&Number.isFinite(v.opacity)&&v.opacity>=0&&v.opacity<=1);
 assert(!v.paused&&v.phase!=='static');return v;
}
async function recFrame(p,clip,rows,start,state){
 const name=String(rows.length).padStart(4,'0')+'.png';const dest=path.join(frameDir,name);
 const before=performance.now()-start;
 const buf=await p.screenshot({path:dest,clip,scale:'css',caret:'hide',timeout:12000});
 const after=performance.now()-start;
 assert(buf.length>24&&buf.length<=8388608&&buf.subarray(0,8).toString('hex')==='89504e470d0a1a0a');
 const next=await capState(p);
 rows.push({name,ms:Math.round((before+after)/2),phase:state.phase,afterPhase:next.phase,thickness:Number(state.thickness.toFixed(4)),opacity:Number(state.opacity.toFixed(4)),captureMs:Math.round(after-before)});
 return next;
}
function full(v){return v.phase==='full'&&v.thickness>=5&&v.thickness<=5.4}
(async()=>{
 const browser=await (mobile?webkit:chromium).launch();let ctx,p,errors;
 const rows=[];let measurements,firstFull=null,clickMs=null,shedIndex=null,restIndex=null,reaccumIndex=null,secondFull=null,cropHeight,first,clip;
 try{
  [ctx,p,errors]=await open(browser,demourl,options,true);
  p.setDefaultTimeout(12000);
  await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible'});
  await p.evaluate(()=>{window.scrollTo(0,0);document.body.scrollTop=0;document.documentElement.scrollTop=0});
  await p.waitForFunction(t=>document.documentElement.dataset.theme===t&&!document.body.classList.contains('theme-switching'),theme);
  await p.waitForFunction(()=>document.querySelectorAll('.toast-container .toast').length===0);
  await p.evaluate(()=>document.fonts.ready);
  await p.locator('svg.winter-paper-accumulation[data-snow-phase]').waitFor({state:'attached'});
  await p.locator('.winter-paper-scene img.winter-scene-sleigh').waitFor({state:'visible',timeout:12000});
  measurements=await measure(p);
  cropHeight=Math.max(1,Math.min(h,Math.ceil(measurements.card[1]+80)));clip={x:0,y:0,width:w,height:cropHeight};
  first=await capState(p);assert(['thin','growing'].includes(first.phase)&&first.thickness<=2.4);
  const start=performance.now();
  let state=first;
  for(;;){
   const loop=performance.now();
   assert(rows.length<620&&loop-start<85000);
   const idx=rows.length;
   state=await recFrame(p,clip,rows,start,state);
   if(clickMs===null&&full(state)){
    firstFull=Math.round(performance.now()-start);
    assert(firstFull<32000);
    await capture(p,'full');
    await capture(p,'top-strip',clip);
    await capture(p,'bank-seam',seamClip);
    const v=await capState(p);assert(full(v));
    const [left,top,right,bottom]=v.rect;
    const x=(left+right)/2,y=(top+bottom)/2;
    assert(x>=0&&x<w&&y>=0&&y<h);
    const passive=await p.evaluate(({x,y})=>!document.elementFromPoint(x,y)?.closest('a,button,input,select,textarea,label,[role="button"],[role="dialog"]'),{x,y});
    assert(passive);
    await p.evaluate(()=>{window.__ezSnowcapVisualTrusted=false;window.addEventListener('pointerdown',e=>{window.__ezSnowcapVisualTrusted=e.isTrusted},{once:true,capture:true,passive:true})});
    clickMs=Math.round(performance.now()-start);
    // Capture the short real transition while native input is pending. A
    // WebKit touch may resolve after click/fallback; never delay recording
    // until its Promise finishes or synthesise a transition frame.
    let inputDone=false,inputError=null;
    const input=(mobile?p.touchscreen.tap(x,y):p.mouse.click(x,y))
      .then(()=>{inputDone=true},e=>{inputError=e;inputDone=true});
    const burstStart=performance.now();
    while(!inputDone||performance.now()-burstStart<650){
     assert(performance.now()-burstStart<5000&&rows.length<620);
     const frameStart=performance.now(),j=rows.length;
     state=await capState(p);state=await recFrame(p,clip,rows,start,state);
     if(shedIndex===null&&(rows[j].phase==='shedding'||rows[j].afterPhase==='shedding'))shedIndex=j;
     if(restIndex===null&&['rest','thin','growing'].includes(rows[j].phase)&&rows[j].thickness<=1.75)restIndex=j;
     const delay=Math.max(0,65-(performance.now()-frameStart));if(delay)await new Promise(r=>setTimeout(r,delay));
    }
    await input;if(inputError)throw inputError;
    assert(await p.evaluate(()=>window.__ezSnowcapVisualTrusted===true));
    state=await capState(p);
    continue;
   }
   if(clickMs!==null){
    if(shedIndex===null&&(rows[idx].phase==='shedding'||rows[idx].afterPhase==='shedding'||state.phase==='shedding'))shedIndex=idx;
    if(restIndex===null&&['rest','thin','growing'].includes(rows[idx].phase)&&rows[idx].thickness<=1.75)restIndex=idx;
    if(restIndex!==null&&reaccumIndex===null&&rows[idx].phase==='growing'&&rows[idx].thickness>=2.9)reaccumIndex=idx;
    if(restIndex!==null&&reaccumIndex!==null&&full(state)){
     state=await capState(p);assert(full(state));await recFrame(p,clip,rows,start,state);
     secondFull=Math.round(performance.now()-start);break;
    }
   }
   const desired=clickMs!==null&&performance.now()-start-clickMs<1700?90:250;
   const delay=Math.max(0,desired-(performance.now()-loop));if(delay>0)await new Promise(r=>setTimeout(r,delay));
   state=await capState(p);
  }
  assert(shedIndex!==null&&restIndex!==null&&reaccumIndex!==null&&firstFull!==null&&secondFull!==null);
  assert(shedIndex<restIndex&&restIndex<reaccumIndex);
  assert(secondFull-rows[restIndex].ms>=20000&&secondFull-rows[restIndex].ms<=32000);
  assert.deepEqual(errors,[]);
  const copy=(idx,name)=>fs.copyFileSync(path.join(frameDir,rows[idx].name),path.join(OUT,name+'.png'),fs.constants.COPYFILE_EXCL);
  copy(0,'thin');copy(shedIndex,'shedding');copy(restIndex,'rest');copy(reaccumIndex,'reaccum');copy(rows.length-1,'second-full');
  const images=['bank-seam.png','full.png','reaccum.png','rest.png','second-full.png','shedding.png','thin.png','top-strip.png'];
  const times=rows.map(v=>v.ms);
  assert(times.every((v,i)=>i===0||v>times[i-1])&&rows.length>=70);
  const motion={realBrowserFrames:true,syntheticClock:false,interaction:'playwright_trusted_pointer_or_touch',frameCount:rows.length,frameTimesMs:times,firstThickness:Number(first.thickness.toFixed(4)),firstFullMs:firstFull,clickMs,shedIndex,restIndex,reaccumIndex,secondFullMs:secondFull,firstPhase:first.phase};
  const receipt={lane,viewport:[w,h],syntheticAccount:true,syntheticClock:false,previewOnly:true,strictPass:false,physicalIphone:false,observed:true,category:null,cropHeight,seamClip,measurements,images,motion};
  fs.writeFileSync(path.join(OUT,'receipt.json'),JSON.stringify(receipt,null,2)+'\n',{mode:0o600});
  fs.writeFileSync(path.join(OUT,'frames.json'),JSON.stringify(rows)+'\n',{mode:0o600});
  console.log('EZ_SNOWCAP_V3_VISUAL observed=1 real_frames='+rows.length+' actual_click=1 full_reset_reaccum=1 strict_pass=0 production=0');
 }finally{if(ctx)await ctx.close();await browser.close()}
})().catch(e=>{console.error('EZ_SNOWCAP_V3_VISUAL_REJECTED '+(e?.name==='TimeoutError'?'timeout':e?.code==='ERR_ASSERTION'?'assert':'other'));process.exitCode=1});
