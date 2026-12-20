const assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
const { chromium, webkit }=require(process.env.SEAM_PLAYWRIGHT || path.join(process.env.RUNNER_TEMP,'ez-faq-playwright/node_modules/playwright'));
const css=fs.readFileSync(process.env.SEAM_CSS||path.resolve('dist/css/hark-ios-fade.css'),'utf8');
const engine=process.env.HARK_PARITY_ENGINE;
assert(['chromium','webkit'].includes(engine));
const capture=async (p,hide)=>{
 await p.evaluate(on=>document.documentElement.classList.toggle('no-blur',on),hide);
 const shot=await p.screenshot();
 return shot.toString('base64');
};
async function signal(p,reference,actual,ys,dpr) {
 return p.evaluate(async ([strA,strB,yset,dpr])=>{
  const get=async str=>{
   const bitmap=await createImageBitmap(await (await fetch('data:image/png;base64,'+str)).blob());
   const c=document.createElement('canvas'); c.width=bitmap.width;c.height=bitmap.height;
   const g=c.getContext('2d');g.drawImage(bitmap,0,0);return g.getImageData(0,0,c.width,c.height);
  };
  const a=await get(strA),b=await get(strB),t=[];
  for(const y of yset){
   let sum=0,total=0,max=0;
   for(let x=40*dpr;x<(a.width-40*dpr);x++)for(let ch=0;ch<3;ch++){
    const j=(y*dpr*a.width+x)*4+ch;
    const impact=Math.abs(a.data[j]-b.data[j]);sum+=impact;total++;max=Math.max(max,impact);
   }
   t.push({y,avg:sum/total,max});
  }
  return t;
 },[reference,actual,ys,dpr]);
}
(async()=>{
 const b=await ({chromium,webkit})[engine].launch(process.env.SEAM_BROWSER ? {executablePath:process.env.SEAM_BROWSER} : {});
 try{
  for(const [kind,theme,width,top,dpr] of [['compact','light',320,0,2],['notch','dark',390,47,3],['notch','light',430,59,3],['tablet','dark',768,24,2]]){
   const ctx=await b.newContext({viewport:{width,height:340},deviceScaleFactor:dpr,hasTouch:true,isMobile:true,colorScheme:theme});
   try {
    const p=await ctx.newPage();
    await p.setContent(`<meta name="viewport" content="width=device-width,initial-scale=1"><style>
      html,body{margin:0;background:${theme==='light'?'#a1b1cb':'#253b52'}}
      .main-board.hark-sky{position:relative;isolation:isolate}
      .content{height:400px;background:repeating-linear-gradient(90deg,#111 0 5px,#eee 5px 10px)}
      .hark-ios-fade{position:fixed;left:0;right:0;z-index:40;pointer-events:none}
      .hark-ios-fade-top{top:-2px;height:${76+top}px;--hark-fd:to bottom}
      .hark-ios-fade-bottom{bottom:0;height:96px;--hark-fd:to top}
      .hark-ios-fade>i,.hark-ios-fade>b{position:absolute;inset:0;display:block}
      .hark-ios-fade-top>b{background:linear-gradient(to bottom,${theme==='light'?'rgba(63,111,166,.92)':'rgba(15,28,46,.92)'},transparent)}
      .no-blur .hark-ios-fade-top>i{display:none!important}
    </style><div class="main-board hark-sky"><div class="content"></div>
    <div class="hark-ios-fade hark-ios-fade-top"><i></i><i></i><i></i><i></i><i></i><b></b></div>
    <div class="hark-ios-fade hark-ios-fade-bottom"><i></i><i></i><i></i><i></i><i></i><b></b></div></div>`);
    const native=await p.evaluate(()=>CSS.supports('-webkit-touch-callout','none'));
    const applied=native ? css : css.replace('@supports (-webkit-touch-callout: none) {','@media all {');
    assert(native||applied!==css);
    await p.addStyleTag({content:applied});
    const style=await p.evaluate(()=>{
     const top=document.querySelector('.hark-ios-fade-top'),bot=document.querySelector('.hark-ios-fade-bottom');
     const children=e=>[...e.querySelectorAll('i')].map(x=>{const s=getComputedStyle(x);return [s.display,s.getPropertyValue('backdrop-filter'),s.getPropertyValue('mask-image')||s.getPropertyValue('-webkit-mask-image')]});
     return {top:children(top),bottom:children(bot),edge:top.getBoundingClientRect().bottom,pointer:getComputedStyle(top).pointerEvents};
    });
    assert.deepEqual(style.top.map(s=>s[0]),['block','none','none','none','none']);
    assert.match(style.top[0][1],/blur\(12px\).*saturate\(/);assert.match(style.top[0][2],/88%/);
    for(const [i,row] of style.bottom.entries()){assert.equal(row[0],'block');assert(row[1].includes('blur('+[1,2,4,8,16][i]+'px)'));}
    assert.equal(style.pointer,'none');
    const a=await capture(p,true),z=await capture(p,false);
    const yClear=Math.round(-2+.94*(76+top));
    const ys=[Math.round(-2+.40*(76+top)),yClear,style.edge-1,style.edge,style.edge+1];
    let [active,...tail]=await signal(p,a,z,ys,dpr);
    let render='backdrop';
    if(engine==='webkit'&&!native&&active.max===0){
      // Linux WPE can compute backdrop-filter without compositing it in this isolated page.
      // Independently verify the real parsed mask with a solid calibration layer.
      const ink=await p.addStyleTag({content:'.main-board.hark-sky .hark-ios-fade-top > i:first-child {background:#fa025c!important}'});
      [active,...tail]=await signal(p,a,await capture(p,false),ys,dpr);
      await ink.evaluate(el=>el.remove());
      render='mask-calibration';
    }
    assert(active.avg>=5,'missing rendered blur/mask calibration: '+JSON.stringify(active));
    assert(tail.every(t=>t.max<=2),'last rows must already be transparent with no clipping seam: '+JSON.stringify(tail));
    console.log('HARK_SEAM engine='+engine+' case='+kind+'-'+theme+' width='+width+' inset='+top+' dpr='+dpr+' support='+(native?'native':'forced-for-visual-fixture')+' render='+render+' active='+active.avg.toFixed(2)+' edgeMax='+Math.max(...tail.map(t=>t.max))+' result=pass');
   } finally {await ctx.close();}
  }
 } finally {await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
