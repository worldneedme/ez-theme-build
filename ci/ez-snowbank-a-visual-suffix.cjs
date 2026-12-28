const expectedIndex=process.env.EXPECTED_COMBINED_INDEX_SHA;
assert(/^[a-f0-9]{64}$/.test(expectedIndex)&&online&&process.env.NOTICE_BASE_URL===demourl&&process.env.HARK_UI_ONLY==='1');
const lane=process.env.PREVIEW_LANE;
assert(/^(desktop|mobile390|mobile320)-(light|dark)$/.test(lane));
const mobile=!lane.startsWith('desktop'),theme=lane.split('-')[1];
const [w,h]=lane.startsWith('mobile320')?[320,740]:mobile?[390,844]:[1440,900];
const seamClip={x:0,y:mobile?65:80,width:w,height:mobile?45:48};
const OUT=path.join(runner,'ez-snowbank-a-visual-evidence');fs.mkdirSync(OUT,{mode:0o700});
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
  if(imgs.some(x=>!x)||area.querySelectorAll('img.winter-paper-art').length!==4)throw Error('missing actual selected snowbank WebP');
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
(async()=>{
 const browser=await (mobile?webkit:chromium).launch();let ctx,p,errors;
 let observed=false,measurements=null,category=null,cropHeight=null;
 try{
  [ctx,p,errors]=await open(browser,demourl,options,true);
  p.setDefaultTimeout(12000);
  await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible'});
  await p.evaluate(()=>{window.scrollTo(0,0);document.body.scrollTop=0;document.documentElement.scrollTop=0});
  await p.waitForFunction(t=>document.documentElement.dataset.theme===t&&!document.body.classList.contains('theme-switching'),theme);
  await p.waitForFunction(()=>document.querySelectorAll('.toast-container .toast').length===0);
  await p.evaluate(()=>document.fonts.ready);
  await p.locator('.winter-paper-scene img.winter-scene-sleigh').waitFor({state:'visible',timeout:12000});
  measurements=await measure(p);
  assert.deepEqual(errors,[]);
  await capture(p,'full');
  cropHeight=Math.max(1,Math.min(h,Math.ceil(measurements.card[1]+80)));
  await capture(p,'top-strip',{x:0,y:0,width:w,height:cropHeight});
  await capture(p,'bank-seam',seamClip);
  observed=true;
 }catch(e){
  category=e?.name==='TimeoutError'?'timeout':e?.code==='ERR_ASSERTION'?'assert':'other';
  if(!p||errors?.length||String(e?.message||'').includes('fixed host wrong document index'))throw e;
  try{if(!fs.existsSync(path.join(OUT,'full.png')))await capture(p,'blocked')}catch{}
 }finally{if(ctx)await ctx.close();await browser.close()}
 const images=fs.readdirSync(OUT).sort();
 assert(images.every(n=>['full.png','top-strip.png','bank-seam.png','blocked.png'].includes(n)));
 const receipt={lane,viewport:[w,h],syntheticAccount:true,syntheticClock:false,previewOnly:true,strictPass:false,physicalIphone:false,observed,category,cropHeight,seamClip,measurements,images};
 fs.writeFileSync(path.join(OUT,'receipt.json'),JSON.stringify(receipt,null,2)+'\n',{mode:0o600});
 console.log('EZ_SNOWBANK_A_VISUAL_RECEIPT '+lane+' observed='+Number(observed)+' png='+images.length+' strict_pass=0 production=0');
})().catch(e=>{console.error('EZ_SNOWBANK_A_VISUAL_REJECTED '+(e?.name==='TimeoutError'?'timeout':e?.code==='ERR_ASSERTION'?'assert':'other'));process.exitCode=1});
