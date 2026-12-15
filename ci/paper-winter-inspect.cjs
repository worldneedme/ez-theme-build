const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const SIZE = [
  ['cabin', 11484, 'e3c6a93e7e724ce929ff0fb2eb9f0f23f0b5a7f7c943a06a619572325c0094de'],
  ['tree', 11852, 'e99de0a1b4c190a1fb0404e2fb949082add0f91fd6255a8c67be77730ea5f80a'],
  ['hero', 35386, 'e47f158ac1232c003f979fc40c01fab62bf36f463e9d970a4d9c3ff49e0e7216'],
  ['snowman', 16600, '2efeebd1c6cbfbb6bfec1cfb67ff97f8aa3f747f96d1d80e3976ceec286fee9b']
];

// Run inside the real page. Measure the actual non-transparent pixels of
// each decoded WebP rather than using declared dimensions or mock geometry.
async function inspectPaperArt(area) {
  const imgs=[...area.querySelectorAll('img.winter-paper-art')];
  if(imgs.length!==4)throw Error('four paper assets required');
  await Promise.all(imgs.map(img=>img.decode()));
  // Read both ridges and sprite geometry in one layout snapshot after decode.
  // A theme transition moves the whole card; comparing two frames would misread that as floating.
  const origin=area.closest('.winter-snow-origin');
  const a=area.getBoundingClientRect(), wrap=area.closest('.winter-snow-cap-wrap');
  const round=n=>+n.toFixed(2);
  function sample(path){
    const len=path.getTotalLength(),ctm=path.getScreenCTM(),curve=[];
    for(let i=0;i<=1000;i++){
      const point=path.getPointAtLength(len*i/1000);
      curve.push(point.matrixTransform(ctm));
      if(point.x>=598)break;
    }
    return x=>curve.reduce((prev,pt)=>Math.abs(pt.x-x)<Math.abs(prev.x-x)?pt:prev).y;
  }
  const rear=area.parentElement.querySelector('.winter-paper-rear');
  const front=area.parentElement.querySelector('.winter-paper-front');
  if(!rear||!front) throw Error('two continuous banks required');
  const banks=[sample(rear),sample(front)];
  const inspect = (k,index)=>{
    const item=area.querySelector('img.winter-scene-'+k);
    if(!item)throw Error('missing decoded WebP '+k);
    const {naturalWidth:w,naturalHeight:h}=item, c=document.createElement('canvas');
    c.width=w;c.height=h;
    const ctx=c.getContext('2d',{willReadFrequently:true});
    ctx.drawImage(item,0,0);
    const {data}=ctx.getImageData(0,0,w,h);
    let x0=w,y0=h,x1=-1,y1=-1,softBottom=-1;
    for(let y=0;y<h;y++) for(let x=0;x<w;x++){
      const alpha=data[(y*w+x)*4+3];
      if(alpha>=8)softBottom=Math.max(softBottom,y);
      // Compare design extents using the same fixed alpha threshold as the
      // accepted artwork. The clearance separately counts low-alpha fringe.
      if(alpha<22) continue;
      x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y);
    }
    if(x1<x0||y1<y0) throw Error('invisible WebP '+k);
    const r=item.getBoundingClientRect(),css=getComputedStyle(item);
    const paintLeft=r.left+x0/w*r.width,paintRight=r.left+(x1+1)/w*r.width;
    const paintTop=r.top+y0/h*r.height,paintBottom=r.top+(y1+1)/h*r.height;
    const delta=paintBottom-banks[index<2?0:1]((paintLeft+paintRight)/2);
    return {k,width:round(r.width),height:round(r.height),paintLeft,paintRight,paintTop,paintBottom,
      visualBottom:r.top+(softBottom+1)/h*r.height,inkWidth:round(paintRight-paintLeft),inkHeight:round(paintBottom-paintTop),animation:css.animationName,
      delta:round(delta),relativeCenter:round((r.left+r.width/2-a.left)*100/a.width),pointer:css.pointerEvents,
      asset: new URL(item.currentSrc).pathname, imageOrigin:new URL(item.currentSrc).origin, alt:item.alt,
      opacity:Number(css.opacity)};
  };
  const points=['cabin','tree','sleigh','snowman'].map(inspect);
  const leading=[...document.querySelectorAll('.dashboard-container .welcome-card,.dashboard-container .header-card,.dashboard-container .alert-card')]
    .map(e=>({className:e.className,y:e.getBoundingClientRect().top})).sort((a,b)=>a.y-b.y)[0];
  const shadows=[...area.querySelectorAll('.winter-paper-shadow')].map(n=>{
    const css=getComputedStyle(n);return {height:parseFloat(css.height),fill:css.backgroundImage,pointer:css.pointerEvents,animation:css.animationName};
  });
  return {points,shadows,scene:{x:round(a.x),y:round(a.y),w:round(a.width)},width:innerWidth,
    darkClass:document.documentElement.classList.contains('dark-theme'),osDark:matchMedia('(prefers-color-scheme: dark)').matches,
    darkOrigin:origin.classList.contains('is-dark'),contact:getComputedStyle(origin).getPropertyValue('--ws-paper-contact').trim(),
    palette:getComputedStyle(origin).getPropertyValue('--ws-xmas-red').trim(),
    bankOpacity:[rear,front].map(p=>Number(getComputedStyle(p).opacity)),
    fits:document.documentElement.scrollWidth<=innerWidth+1, closestHeader:leading,
    decorative: origin.getAttribute('aria-hidden')==='true'&&getComputedStyle(wrap).pointerEvents==='none',
    noLegacy:area.querySelectorAll('.winter-scene-slot').length===0,
    noRaisedPlatform:getComputedStyle(area,'::before').display==='none',mask:getComputedStyle(front.ownerSVGElement).maskImage};
}

function assertPaperMetrics(x, theme, width, anchorY=x.closestHeader?.y) {
  const phone=width<=480;
  const [c,t,s,m]=x.points;
  const expected=phone?[[29,16.3],[15.2,24],[47.3,24.3],[16.5,17.4]]:[[46.2,26],[20.1,31.9],[74.9,38.5],[22.1,23.3]];
  assert.equal(x.darkClass,theme==='dark');
  assert.equal(x.darkOrigin,x.darkClass);
  assert.deepEqual(x.bankOpacity,theme==='dark'?[.48,.8]:[.66,.91]);
  assert.deepEqual(x.points.map(p=>p.opacity),[theme==='dark'?.91:.87,1,1,1]);
  assert(x.decorative&&x.fits&&x.noLegacy&&x.noRaisedPlatform&&x.mask.includes('linear-gradient')&&Number.isFinite(anchorY));
  assert(x.points.every((p,i)=>Math.abs(p.inkWidth-expected[i][0])<.35&&Math.abs(p.inkHeight-expected[i][1])<.35&&
    p.paintLeft>=16&&p.paintRight<=width-16&&p.paintTop>=0&&p.visualBottom<=anchorY+3&&
    p.delta>=-.4&&p.delta<=1.3&&p.pointer==='none'&&p.animation==='none'&&p.alt===''), JSON.stringify({anchorY,width,points:x.points}));
  assert(c.inkWidth<s.inkWidth*.65&&m.inkWidth<c.inkWidth*.83&&m.inkHeight<s.inkHeight*.8);
  assert(t.paintLeft-c.paintRight<-2 && t.paintLeft-c.paintRight>-4.2);
  const gaps=[s.paintLeft-t.paintRight,m.paintLeft-s.paintRight];
  assert(gaps.every(g=>g>9),JSON.stringify({width,gaps}));
  const depth=Math.min(s.paintBottom,m.paintBottom)-Math.max(c.paintBottom,t.paintBottom);
  assert(depth>=3.6&&m.paintBottom-s.paintBottom>=1,JSON.stringify({depth,points:x.points}));
  assert(x.shadows.length===4&&x.shadows.every(o=>o.height>=1.3&&o.height<=2.7&&o.fill.includes('radial-gradient')&&o.pointer==='none'&&o.animation==='none'));
  return {gaps:gaps.map(v=>+v.toFixed(2)),depth:+depth.toFixed(2),span:+(m.paintRight-c.paintLeft).toFixed(2)};
}

async function verifyPaperPayload(page, base, measured) {
  const files=[];
  for(let i=0;i<SIZE.length;i++){
    const [name,bytes,sha]=SIZE[i],p=measured.points[i];
    const url=new URL(p.asset,base).href;
    assert.equal(p.imageOrigin,base);
    assert.match(p.asset,new RegExp('/static/img/B-'+name+'\\.[A-Za-z0-9_-]+\\.webp$'));
    const r=await page.request.get(url,{maxRedirects:0,timeout:15000});
    const headers=r.headers(), data=await r.body();
    assert.equal(r.status(),200);
    assert.match(headers['content-type']||'',/^image\/webp(?:;|$)/i);
    assert.equal(data.length,bytes);
    assert.equal(crypto.createHash('sha256').update(data).digest('hex'),sha);
    const timing=await page.evaluate(n=>performance.getEntriesByName(new URL(n,location.origin).href).map(x=>({bytes:x.decodedBodySize,transfer:x.transferSize})),p.asset);
    let repeated=null;
    if (new URL(base).hostname==='ez1105-hark-demo.vercel.app'){
      const warm=await page.request.get(url,{maxRedirects:0,timeout:15000});
      assert.equal(warm.status(),200);
      assert.equal(crypto.createHash('sha256').update(await warm.body()).digest('hex'),sha);
      const h=warm.headers();
      repeated={servedCache:h['x-vercel-cache']||null,age:h.age||null,cacheControl:h['cache-control']||null};
    }
    files.push({name,bytes,status:r.status(),type:headers['content-type'],declaredBytes:headers['content-length']||null,
      servedCache:headers['x-vercel-cache']||null,age:headers.age||null,cacheControl:headers['cache-control']||null,timing,repeated});
  }
  return files;
}
module.exports={inspectPaperArt,assertPaperMetrics,verifyPaperPayload};
