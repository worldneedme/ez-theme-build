// Generic isolated visual witness. Inherits exact original offline fixture helper.
const AA=require('node:assert/strict');
// Closed projection only after the original assertion throws.
function emitClosed(stage,values){
 try{const v=values.map(x=>Number.isFinite(x)&&Math.abs(x)<=10000?String(Math.round(x*1000)/1000):'na');console.log('EZ_B20_MASK_ASSERT_DATA stage='+stage+' values='+v.join(','))}catch{}
}
function emitSite(e){
 try{
  const lines=fs.readFileSync(__filename,'utf8').split('\n'),start=lines.indexOf('// Generic isolated visual witness. Inherits exact original offline fixture helper.')+1;
  const hits=String(e?.stack??'').split('\n').map(s=>s.match(/(?:\(|\s)\/hark\/period\.cjs:(\d+):(\d+)\)?$/)).filter(Boolean).slice(0,3);
  const closed=hits.map(hit=>{
   const n=Number(hit[1]),col=Number(hit[2]),kind=start>0&&n>0&&n<start?'helper':start>0&&n>=start&&n<=lines.length?'driver':'unknown';
   const id=kind==='helper'&&n<=2000?n:kind==='driver'&&n-start+1<=400?n-start+1:0;
   return id&&col>=1&&col<=2000?kind+':'+id+':'+col:'unknown:0:0'
  });console.log('EZ_B20_MASK_ASSERT_SITE frames='+(closed.length?closed.join(','):'unknown:0:0'))
 }catch{console.log('EZ_B20_MASK_ASSERT_SITE frames=unknown:0:0')}
}

AA(process.env.GITHUB_ACTIONS==='true'&&process.env.HARK_UI_ONLY==='1'&&!online&&!process.env.NOTICE_BASE_URL&&!process.env.IMAGE_OUTPUT);
const ROOTS=['b18-mask-before-wire','b20-mask-after-wire'].map(x=>path.join(runner,x));
const OUT=path.join(runner,'b20-mask-layer-diagnostic-evidence');
AA(!fs.existsSync(OUT));fs.mkdirSync(OUT,{mode:0o700});
const ENGINES={chromium,webkit},en=process.env.B20_MASK_ENGINE;AA(Object.hasOwn(ENGINES,en));
const cfgs=[{w:320,h:844,S:0,theme:'light'}];
const EPS=.25,exact=(a,b)=>AA(Math.abs(a-b)<=EPS);
const label='forced-shipped-css-synthetic-safe-area-NOT-iPhone';
async function forceShipped(p,S,after){
 const a=await p.evaluate(S=>{
  const rules=[];let reserve=0,iosN=0,layout=0,envN=0;
  const rw=t=>t.replace(/env\(\s*safe-area-inset-top\s*(?:,\s*0(?:px)?\s*)?\)/gi,()=>{envN++;return S+'px'});
  function walk(list,ios=false){for(const r of list){
   if(r.type===4){if(matchMedia(r.conditionText).matches)walk(r.cssRules,ios);continue}
   if(r.type===12){const x=r.conditionText.includes('-webkit-touch-callout');if(x||CSS.supports(r.conditionText))walk(r.cssRules,ios||x);continue}
   if(!r.selectorText){if(r.cssRules)walk(r.cssRules,ios);continue}
   if(ios&&r.selectorText.trim()==='.main-board .dashboard-container.winter-own-card-mobile-reserve'){rules.push(rw(r.cssText));reserve++;continue}
   if(ios&&/hark-ios-fade|hark-sky:{1,2}(?:before|after)/.test(r.selectorText)){rules.push(rw(r.cssText));iosN++;continue}
   if(/safe-area-inset-top/i.test(r.cssText)&&/site-logo|top-toolbar|content-area/.test(r.selectorText)){rules.push(rw(r.cssText));layout++}
  }}
  for(const st of document.styleSheets){try{walk(st.cssRules)}catch{}}
  return {rules,reserve,iosN,layout,envN,native:CSS.supports('-webkit-touch-callout','none')};
 },S);
 try{AA(a.iosN>=8&&a.layout>=3&&a.envN>=4);AA.equal(a.reserve,after?2:0);}catch(e){emitClosed('force',[a.iosN,a.layout,a.envN,a.reserve,Number(after)]);throw e}
 AA(!a.rules.join('').match(/env\(\s*safe-area-inset-top/i));await p.addStyleTag({content:a.rules.join('\n')});
 return {mode:label,reserve:a.reserve,nativeSupport:a.native,iosN:a.iosN,layout:a.layout};
}
function stops(g,H){
 AA(g.startsWith('linear-gradient(')&&g.endsWith(')'));
 const v=g.slice(16,-1),a=[];let d=0,start=0;for(let i=0;i<v.length;i++){if(v[i]==='(')d++;else if(v[i]===')')d--;else if(v[i]===','&&d===0){a.push(v.slice(start,i).trim());start=i+1}}a.push(v.slice(start).trim());AA.equal(d,0);
 const first=a[0];if(/^(?:to bottom|180deg)$/.test(first))a.shift();
 return a.flatMap(x=>{
  let m=x.match(/^rgba?\(([^()]*)\)\s*(.*)$/);let rgb,alpha,pos;
  if(m){let n=m[1].trim().split(/[\s,\/]+/).map(Number);AA([3,4].includes(n.length)&&n.every(Number.isFinite));rgb=n.slice(0,3);alpha=n.length===4?n[3]:1;pos=m[2].trim()}
  else {m=x.match(/^(black|transparent)\s*(.*)$/);AA(m);rgb=[0,0,0];alpha=m[1]==='black'?1:0;pos=m[2].trim()}
  const posPx=p=>{if(p==='0'||p==='')return 0;if(/^\d+(?:\.\d+)?px$/.test(p))return parseFloat(p);if(/^\d+(?:\.\d+)?%$/.test(p))return parseFloat(p)*H/100;if(/^calc\((?:\s*[+]?\s*\d+(?:\.\d+)?px\s*)+\)$/.test(p))return [...p.matchAll(/\d+(?:\.\d+)?px/g)].reduce((s,m)=>s+parseFloat(m[0]),0);return null};
  const px=posPx(pos);if(px!==null)return [{rgb,alpha,px}];
  const pair=pos.match(/^(0(?:px)?|\d+(?:\.\d+)?(?:px|%))\s+(\d+(?:\.\d+)?(?:px|%))$/);AA(pair);const ps=[posPx(pair[1]),posPx(pair[2])];AA(ps.every(Number.isFinite)&&(alpha===1&&ps[0]===0||alpha===0&&ps[1]===H));return ps.map(px=>({rgb,alpha,px}));
 });
}
function maskProof(g,c,after){
 const H=c.S+(after?46:76),edge=H-2;exact(g.top[1],-2);exact(g.top[3],H);exact(g.edge,edge);
 AA.equal(g.topDisplay,'block');AA.equal(g.topPointer,'none');AA.equal(g.bottomPointer,'none');AA.deepEqual(g.layers.map(x=>x.display),['block','none','none','none','none']);
 AA.match(g.layers[0].blur,/blur\(12px\).*saturate/);
 const masks=[...new Set([g.layers[0].mask,g.layers[0].prefixed].filter(x=>x&&x!=='none'))];AA(masks.length>=1);
 for(const m of masks){const z=stops(m,H);AA.equal(z.length,7);z.forEach((s,i)=>{AA.deepEqual(s.rgb,[0,0,0]);exact(s.px,H*[0,.20,.35,.50,.64,.76,.88][i]);AA(Math.abs(s.alpha-[1,1,.88,.52,.19,.035,0][i])<=.005)});AA(edge-(z[6].px-2)>=5.5)}
 const tint=stops(g.tint,H);AA.equal(tint.length,9);
 const color=c.theme==='dark'?[15,28,46]:[63,111,166];
 const pos=[0,c.S+4,c.S+(after?9:12),c.S+(after?15:22),c.S+(after?24:40),c.S+(after?32:57),c.S+(after?36:66),c.S+(after?39:70),H];
 const al=[1,1,.965,.82,.52,c.theme==='dark'?.225:.20,c.theme==='dark'?.069:.062,0,0];
 tint.forEach((s,i)=>{if(s.alpha>0)AA.deepEqual(s.rgb,color);exact(s.px,pos[i]);AA(Math.abs(s.alpha-al[i])<=.005)});
 AA.equal(g.themeColor,c.theme==='dark'?'#0f1c2e':'#3f6fa6');
 return {H,edge,blurZero:H*.88-2,tintZero:pos[7]-2,tintTail:H-pos[7]};
}
async function settle(p){await p.locator('.main-board.hark-sky .content-area').waitFor({state:'visible'});await p.waitForFunction(()=>!document.body.classList.contains('theme-switching')&&!document.querySelector('.toast-container .toast'));await p.evaluate(()=>document.fonts.ready)}
async function scrollAt(p,y){
 await p.evaluate(y=>{window.scrollTo(0,y);document.body.scrollTop=y;document.documentElement.scrollTop=y},y);
 await p.waitForFunction(y=>Math.abs(Math.max(window.scrollY,document.body.scrollTop,document.documentElement.scrollTop)-y)<=.25,y);
}
async function state(p,route){
 return await p.evaluate(route=>{
  const R=e=>{if(!e)return null;const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
  const board=document.querySelector('.main-board.hark-sky'),t=board?.querySelector('.hark-ios-fade-top'),b=board?.querySelector('.hark-ios-fade-bottom');
  if(!board||!t||!b)throw Error('missing mask');
  const cs=e=>getComputedStyle(e);const card=route==='dash'?board.querySelector('.dashboard-container .welcome-card'):board.querySelector('.plan-card[data-shop-plan-tier="4"]');
  if(!card)throw Error('missing real target');
  const o=card.querySelector(':scope > .winter-snow-origin'),dash=board.querySelector('.dashboard-container'),isVisible=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&cs(e).visibility!=='hidden'&&cs(e).display!=='none'};
  const artElements=o?[...o.querySelectorAll('.winter-paper-art')].filter(isVisible):[];
  const arts=artElements.map(R),artDecoded=artElements.every(e=>!(e instanceof HTMLImageElement)||(e.complete&&e.naturalWidth>0&&e.naturalHeight>0));
  const sc=Math.max(window.scrollY,document.body.scrollTop,document.documentElement.scrollTop);
  const edge=t.getBoundingClientRect().bottom;
  const lanes=[3,5,9,13,17,21,innerWidth-3,innerWidth-5,innerWidth-9,innerWidth-13,innerWidth-17,innerWidth-21];
  const structural=(x,y)=>{const e=document.elementFromPoint(x,y);return !!e&&e.closest('.main-board')&&!e.closest('button,a,input,img,svg,dialog,nav,header,.dashboard-card,.stats-card,.notice-card,.plan-card,.profile-card,.winter-snow-origin,.eco-footer')&&e.matches('.main-board,.hark-frost-bg,.content-area,.view-wrapper,.dashboard-container,.dashboard-content,.dashboard-wrapper,.shop-container')};
  const c=R(card),cardL=[c[0]+14,c[0]+20,c[0]+26,c[0]+c[2]-14,c[0]+c[2]-20,c[0]+c[2]-26].map(Math.round);
  const inside=(x,y)=>{const e=document.elementFromPoint(x,y);return !!e&&card.contains(e)&&!e.closest('button,a,input,img,svg,.card-title,.card-badge,.plan-features,.plan-price,.period-labels')&&x>=c[0]+10&&x<c[0]+c[2]-10&&y>=c[1]+10&&y<c[1]+c[3]-10};
  const samples=[];for(let y=0;y<=Math.ceil(edge)+3;y++)samples.push(lanes.filter(x=>structural(x,y)&&structural(x,Math.max(0,y-1))));
  const cardSamples=[];for(let y=Math.round(edge)-3;y<=Math.round(edge)+3;y++)cardSamples.push({y,x:cardL.filter(x=>inside(x,y)&&inside(x,y-1))});
  return {top:R(t),edge,topDisplay:cs(t).display,topPointer:cs(t).pointerEvents,bottomPointer:cs(b).pointerEvents,bottom:R(b),bottomInk:cs(b.querySelector('b')).backgroundImage,tint:cs(t.querySelector('b')).backgroundImage,layers:[...t.querySelectorAll('i')].map(e=>({display:cs(e).display,blur:cs(e).backdropFilter,mask:cs(e).maskImage,prefixed:cs(e).webkitMaskImage})),themeColor:document.querySelector('meta[name="theme-color"]')?.content,card:c,dash:R(dash),padding:dash?parseFloat(cs(dash).paddingTop):null,owner:!!o&&o.parentElement===card&&o.offsetParent===card,origin:R(o),ridge:R(o?.querySelector('.winter-snow-ridge')),arts,artDecoded,
   mobileReserve:!!dash?.classList.contains('winter-own-card-mobile-reserve'),desktopReserve:!!dash?.classList.contains('winter-own-card-reserve'),cap:o?cs(o).getPropertyValue('--ws-cap-offset-y').trim():null,originPointer:o?cs(o).pointerEvents:null,scroll:sc,overflow:document.documentElement.scrollWidth-innerWidth,samples,cardSamples};
 },route);
}
async function pixels(p,shot,g,S,edge,theme,cardRequired){
 return await p.evaluate(async({buf,samples,cardSamples,S,edge,theme,cardRequired})=>{
  const i=new Image();i.src='data:image/png;base64,'+buf;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const ctx=c.getContext('2d');ctx.drawImage(i,0,0);const d=ctx.getImageData(0,0,c.width,c.height).data;
  const at=(x,y)=>Array.from(d.slice((y*c.width+x)*4,(y*c.width+x)*4+3));
  const med=a=>a.slice().sort((a,b)=>a-b)[Math.floor((a.length-1)/2)];
  const jump=(x,y)=>Math.max(...at(x,y).map((v,k)=>Math.abs(v-at(x,y-1)[k])));
  const target=theme==='dark'?[15,28,46]:[63,111,166];
  const row=(xs,y)=>({y,n:xs.length,jump:y&&xs.length>=2?med(xs.map(x=>jump(x,y))):null,rgb:xs.length>=2?[0,1,2].map(k=>med(xs.map(x=>at(x,y)[k]))):null,pairs:y&&xs.length>=2?xs.map(x=>({x,before:at(x,y-1),after:at(x,y),delta:jump(x,y)})):[]});
  const rows=samples.map(row);const safe=rows.slice(0,S+2),bound=rows.filter(x=>x.y>=Math.max(1,S-4)&&x.y<=S+4),band=rows.filter(x=>x.jump!==null),tail=band.filter(x=>Math.abs(x.y-edge)<=3);
  const max=a=>a.length?Math.max(...a):null;
  return {bandRows:band,safeN:safe.filter(x=>x.rgb).length,safeMax:max(safe.filter(x=>x.rgb).map(x=>Math.max(...x.rgb.map((v,k)=>Math.abs(v-target[k]))))),boundaryN:bound.filter(x=>x.jump!==null).length,boundaryMax:max(bound.filter(x=>x.jump!==null).map(x=>x.jump)),bandN:band.length,bandMax:max(band.map(x=>x.jump)),tailN:tail.length,tailMax:max(tail.map(x=>x.jump)),cardN:cardRequired?cardSamples.filter(x=>x.x.length>=2).length:0,cardEdgeMax:cardRequired?max(cardSamples.filter(x=>x.x.length>=2).map(x=>med(x.x.map(v=>jump(v,x.y))))):null};
 },{buf:shot.toString('base64'),samples:g.samples,cardSamples:g.cardSamples,S,edge,theme,cardRequired});
}
function checkPixels(q,c,edge,wantCard){AA.equal(q.safeN,c.S+2);AA(q.boundaryN>=3&&q.bandN>=edge-5&&q.tailN>=3);for(const k of ['safeMax','boundaryMax','bandMax','tailMax'])AA(Number.isFinite(q[k])&&q[k]<=2);if(wantCard)AA(q.cardN>=3&&Number.isFinite(q.cardEdgeMax)&&q.cardEdgeMax<=2)}
function rel(a,b){return [a[0]-b[0],a[1]-b[1],a[2],a[3]]}
function pairDash(a,b,c,offset){
 exact(a.scroll,offset);exact(b.scroll,offset);AA(a.owner&&b.owner&&b.mobileReserve&&!b.desktopReserve&&!a.mobileReserve&&!a.desktopReserve);exact(a.padding,15);exact(b.padding,45);AA.equal(a.cap,b.cap);AA.equal(a.originPointer,b.originPointer);AA.equal(b.originPointer,'none');
 exact(b.card[1]-a.card[1],30);exact(b.card[0],a.card[0]);exact(b.card[2],a.card[2]);exact(b.card[3],a.card[3]);
 for(const k of ['origin','ridge']){AA(a[k]&&b[k]);rel(a[k],a.card).forEach((v,i)=>exact(v,rel(b[k],b.card)[i]))}
 AA(a.artDecoded&&b.artDecoded&&a.arts.length>0&&a.arts.length===b.arts.length);a.arts.forEach((r,i)=>rel(r,a.card).forEach((v,j)=>exact(v,rel(b.arts[i],b.card)[j])));
 if(offset===0)AA(Math.min(...b.arts.map(r=>r[1]))>=b.edge+6);
 AA(a.overflow<=1&&b.overflow<=1);AA.deepEqual(a.bottom,b.bottom);AA.equal(a.bottomInk,b.bottomInk);
}
function save(name,bytes){AA(/^[a-z0-9-]+$/.test(name)&&bytes.length>24&&bytes.length<=8*1024*1024&&bytes.subarray(0,8).toString('hex')==='89504e470d0a1a0a');fs.writeFileSync(path.join(OUT,name+'.png'),bytes,{flag:'wx',mode:0o600})}
function cropFields(g){const {samples,cardSamples,...q}=g;return q}
async function capture(p,route,c,after,phase,cardRequired){
 const g=await state(p,route);let mp;try{mp=maskProof(g,c,after)}catch(e){emitClosed('mask',[Number(after),g.top?.[1],g.top?.[3],g.edge,g.layers?.length,Number(g.topDisplay==='block'),Number(g.topPointer==='none'),Number(g.bottomPointer==='none')]);throw e}const shot=await p.screenshot({scale:'css',caret:'hide',timeout:12000});
 const q=await pixels(p,shot,g,c.S,g.edge,c.theme,cardRequired);if(after)try{checkPixels(q,c,Math.round(g.edge),cardRequired)}catch(e){emitClosed('pixels',[q.safeN,q.safeMax,q.boundaryN,q.boundaryMax,q.bandN,q.bandMax,q.tailN,q.tailMax,q.cardN,q.cardEdgeMax]);throw e}
 save([after?'b20':'b18',route,c.w,c.S,c.theme,phase].join('-'),shot);
 return {...cropFields(g),mask:mp,pixels:q};
}
async function opened(browser,base,c,after,calendar='1',force=true){
 const opts={viewport:{width:c.w,height:c.h},deviceScaleFactor:1,isMobile:c.w<=768,hasTouch:c.w<=768,colorScheme:c.theme,fixtureInitialTheme:c.theme,reducedMotion:'reduce',serviceWorkers:'block',fixtureEntrySearch:'christmas='+calendar};
 const [ctx,p,errs]=await open(browser,base,opts,true);
 try{
  await settle(p);
  if(calendar==='1'){
   await p.locator('.dashboard-container .welcome-card > .winter-snow-origin.is-paper-holiday').waitFor({state:'attached'});
   await p.waitForFunction(()=>{const root=document.querySelector('.dashboard-container .welcome-card > .winter-snow-origin.is-paper-holiday');if(!root)return false;const arts=[...root.querySelectorAll('.winter-paper-art')].filter(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.display!=='none'&&s.visibility!=='hidden'&&Number(s.opacity)>0});return arts.length>0&&arts.every(e=>!(e instanceof HTMLImageElement)||(e.complete&&e.naturalWidth>0&&e.naturalHeight>0));});
  }
  if(force)await forceShipped(p,c.S,after);
  await settle(p);return {ctx,p,errs};
 }catch(e){await ctx.close();throw e}
}
async function maxRoute(p,base){
 await p.goto(base+'/?christmas=1#/shop',{waitUntil:'domcontentloaded'});await p.waitForURL(/#\/shop(?:\?|$)/);await settle(p);
 const card=p.locator('.plan-card[data-shop-plan-tier="4"]');AA.equal(await card.count(),1);await card.waitFor({state:'visible'});
 const monthly=card.getByRole('button',{name:'月付',exact:true});AA.equal(await monthly.count(),1);await monthly.click();await monthly.waitFor({state:'visible'});AA.equal(await monthly.getAttribute('aria-pressed'),'true');
 const amount=await card.locator('.plan-price .amount').textContent();AA.equal(Number(amount.trim().replace(/,/g,'')),94);
 await settle(p);return card;
}
async function matchedMax(p,c){
 const y=await p.locator('.plan-card[data-shop-plan-tier="4"]').evaluate((e,S)=>Math.round(Math.max(window.scrollY,document.documentElement.scrollTop,document.body.scrollTop)+e.getBoundingClientRect().top-(S+20)),c.S);
 AA(y>=0);await scrollAt(p,y);const g=await state(p,'max');exact(g.card[1],c.S+20);return y;
}
async function cta(p,card){
 const btn=card.locator('.btn-purchase');AA.equal(await btn.count(),1);await btn.scrollIntoViewIfNeeded();
 const point=await btn.evaluate(e=>{const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2;return {x,y,hit:e.contains(document.elementFromPoint(x,y)),visible:r.width>0&&r.height>0&&x>=0&&x<innerWidth&&y>=0&&y<innerHeight}});
 AA(point.hit&&point.visible);await btn.evaluate(e=>e.addEventListener('click',ev=>{window.__b19FixtureCtaTrusted=ev.isTrusted},{once:true}));await btn.click();await p.waitForURL(u=>{const [r,q]=u.hash.split('?');const p=new URLSearchParams(q);return r==='#/order-confirm'&&p.get('id')==='5'&&p.get('period')==='month_price'});AA.equal(await p.evaluate(()=>window.__b19FixtureCtaTrusted),true);
}
// First actual shown scenery on same-document SPA reentry, under already applied
// shipped CSS simulation. RAF-observed DOM visibility is not compositor pixel proof.
async function firstShownReentry(p,c,after){
 const pre=await p.evaluate(()=>({dashboard:!!document.querySelector('.dashboard-container'),reserve:document.querySelectorAll('.winter-own-card-mobile-reserve').length,doc:performance.timeOrigin}));
 AA(!pre.dashboard&&pre.reserve===0);
 const observed=await Promise.race([
  p.evaluate(({S,after})=>new Promise(resolve=>{
   const t0=performance.now(),doc=performance.timeOrigin;let frames=0;
   const rect=e=>{if(!e)return null;const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
   const visible=e=>{
    if(!e||!e.isConnected)return false;const r=e.getBoundingClientRect();if(r.width<=0||r.height<=0)return false;
    for(let q=e;q&&q.nodeType===1;q=q.parentElement){const s=getComputedStyle(q);if(s.display==='none'||s.visibility==='hidden'||Number(s.opacity)===0)return false}
    if(e instanceof HTMLImageElement&&(!e.complete||e.naturalWidth<=0))return false;
    return true;
   };
   const sample=()=>{
    frames++;const elapsed=performance.now()-t0;
    // Latch the first shown actual piece, irrespective of owner, padding or edge.
    const dashboardActive=location.hash.split('?')[0]==='#/dashboard'&&!!document.querySelector('.dashboard-container');
    const scene=dashboardActive?document.querySelector('.main-board .winter-paper-scene'):null;
    const shown=scene?[...scene.querySelectorAll('.winter-paper-art')].filter(visible):[];
    if(visible(scene)&&shown.length){
     const board=document.querySelector('.main-board.hark-sky'),card=board?.querySelector('.dashboard-container .welcome-card'),dash=board?.querySelector('.dashboard-container'),o=scene.closest('.winter-snow-origin'),top=board?.querySelector('.hark-ios-fade-top'),ridge=o?.querySelector('.winter-snow-ridge');
     const t=rect(top),q=rect(card);
     resolve({kind:'first-raf-observed-shown',elapsed,frames,doc,shown:shown.length,total:scene.querySelectorAll('.winter-paper-art').length,artMinY:Math.min(...shown.map(e=>e.getBoundingClientRect().top)),top:t,edge:t?t[1]+t[3]:null,card:q,origin:rect(o),ridge:rect(ridge),owner:!!card&&!!o&&o.parentElement===card&&o.offsetParent===card,mobileReserve:!!dash?.classList.contains('winter-own-card-mobile-reserve'),desktopReserve:!!dash?.classList.contains('winter-own-card-reserve'),padding:dash?parseFloat(getComputedStyle(dash).paddingTop):null,cap:o?getComputedStyle(o).getPropertyValue('--ws-cap-offset-y').trim():null,scroll:Math.max(window.scrollY,document.body.scrollTop,document.documentElement.scrollTop)});
     return;
    }
    if(elapsed>=2500){resolve({kind:'no-shown-frame-within-budget',elapsed,frames,doc});return}
    requestAnimationFrame(sample);
   };
   // Actual app hash route reentry, no DOM class or production state changed.
   requestAnimationFrame(sample);location.hash='#/dashboard';
  }),{S:c.S,after}),
  new Promise((_,reject)=>setTimeout(()=>reject(Error('first shown host timeout')),4000))
 ]);
 AA.equal(observed.kind,'first-raf-observed-shown');AA.equal(observed.doc,pre.doc);AA(observed.frames>0&&observed.elapsed<=2500);
 AA(observed.owner&&observed.card&&observed.origin&&observed.ridge&&observed.shown>0&&observed.shown<=observed.total);AA.equal(observed.desktopReserve,false);
 exact(observed.top[1],-2);exact(observed.top[3],c.S+(after?46:76));exact(observed.edge,c.S+(after?44:74));exact(observed.padding,after?45:15);
 AA.equal(observed.mobileReserve,after);
 if(after&&Math.abs(observed.scroll)<=EPS)AA(observed.artMinY>=observed.edge+6);
 return {...observed,mode:'same-document-forced-shipped-CSS-first-shown-RAF-NOT-iPhone-NOT-compositor-paint',nativeColdVote:false};
}
async function one(browser,bases,c){
 const l=await opened(browser,bases[0],c,false),r=await opened(browser,bases[1],c,true);
 let rows=[];
 try{
  for(const at of [0,20,40]){await scrollAt(l.p,at);await scrollAt(r.p,at);const a=await capture(l.p,'dash',c,false,'s'+at,false),b=await capture(r.p,'dash',c,true,'s'+at,false);try{pairDash(a,b,c,at)}catch(e){emitClosed('pair',[a.scroll,b.scroll,a.padding,b.padding,Number(a.owner),Number(b.owner),Number(b.mobileReserve),a.card?.[1],b.card?.[1],b.edge,a.arts?.length,b.arts?.length,Number(a.artDecoded),Number(b.artDecoded)]);throw e}rows.push({route:'dashboard',scroll:at,before:a,after:b})}
  const ca=await maxRoute(l.p,bases[0]),cb=await maxRoute(r.p,bases[1]);await forceShipped(l.p,c.S,false);await forceShipped(r.p,c.S,true);await scrollAt(l.p,0);await scrollAt(r.p,0);
  const a0=await capture(l.p,'max',c,false,'s0',false),b0=await capture(r.p,'max',c,true,'s0',false);
  const as=await matchedMax(l.p,c),bs=await matchedMax(r.p,c);exact(as,bs);
  const a1=await capture(l.p,'max',c,false,'matched',true),b1=await capture(r.p,'max',c,true,'matched',true);
  AA.deepEqual(a1.card,b1.card);AA.deepEqual(a1.bottom,b1.bottom);AA.equal(a1.bottomInk,b1.bottomInk);AA(a1.overflow<=1&&b1.overflow<=1);
  await cta(l.p,ca);await cta(r.p,cb);
  const shownA=await firstShownReentry(l.p,c,false),shownB=await firstShownReentry(r.p,c,true);
  AA.equal(shownA.cap,shownB.cap);AA.deepEqual(l.errs,[]);AA.deepEqual(r.errs,[]);
  rows.push({route:'max-shop-initial',before:a0,after:b0},{route:'max-shop-matched',before:a1,after:b1,ctaTrustedBoth:true,firstShownReentry:{before:shownA,after:shownB}});
  return rows;
 }finally{await l.ctx.close();await r.ctx.close()}
}
async function negative(browser,bases,c,calendar,force,expectNonIOS){
 const rows=[];for(let side=0;side<2;side++){
  const x=await opened(browser,bases[side],c,Boolean(side),calendar,force);
  try{await scrollAt(x.p,0);const z=await state(x.p,'dash');const actual=await x.p.evaluate(()=>CSS.supports('-webkit-touch-callout','none'));
   if(expectNonIOS)AA.equal(actual,false);rows.push({card:z.card,dash:z.dash,padding:z.padding,bottom:z.bottom,bottomInk:z.bottomInk,mobileReserve:z.mobileReserve,desktopReserve:z.desktopReserve,top:z.top})
   AA.deepEqual(x.errs,[]);
  }finally{await x.ctx.close()}
 }
 const [a,b]=rows;AA.deepEqual(a.card,b.card);AA.deepEqual(a.dash,b.dash);AA.equal(a.padding,b.padding);AA.deepEqual(a.bottom,b.bottom);AA.equal(a.bottomInk,b.bottomInk);
 if(calendar==='0')AA(!a.mobileReserve&&!b.mobileReserve&&!a.desktopReserve&&!b.desktopReserve);
 if(c.w>768)AA(a.desktopReserve&&b.desktopReserve&&!a.mobileReserve&&!b.mobileReserve);
 if(expectNonIOS)AA.deepEqual(a.top,b.top);
 return {calendar,force,nonIOS:expectNonIOS,width:c.w,unchangedLayout:true};
}

/* Counterfactuals are diagnostic-only, after the first unchanged composed capture and vote.
   No suppression screenshot is written or exported. */
const tintDiagnosticCSS='.main-board.hark-sky .hark-ios-fade-top > b { background-image:none !important; }';
function emitLayerFailure(mode,a,b){
 try{
  const blur=x=>x==null||x===''?'empty':x==='none'?'none':/^blur\(12px\)\s+saturate\((?:1\.25|125%)\)$/.test(x)?'active12':'other';
  const display=x=>x==='none'?'none':x==='block'?'block':'other';
  const layers=g=>g?.layers?.length===5?g.layers.map(x=>display(x.display)+':'+blur(x.blur)).join(','):'unknown';
  console.log('EZ_B20_LAYER_CONTROL_RED mode='+mode+' before='+layers(a)+' after='+layers(b)+' no_values=1')
 }catch{}
}
function sameGeometry(a,b){
 for(const k of ['top','edge','topDisplay','topPointer','bottomPointer','bottom','bottomInk','themeColor','card','dash','padding','owner','origin','ridge','arts','artDecoded','mobileReserve','desktopReserve','cap','originPointer','scroll','overflow','samples','cardSamples'])AA.deepEqual(a[k],b[k],k);
 AA.deepEqual(a.layers.map(x=>[x.display,x.mask,x.prefixed]),b.layers.map(x=>[x.display,x.mask,x.prefixed]));
}
function layerChanged(a,b,mode){
 sameGeometry(a,b);
 AA.equal(b.tint,mode==='tintOff'||mode==='bothOff'?'none':a.tint);
 const expected=a.layers.map(x=>x.blur);
 AA.deepEqual(a.layers.map(x=>x.display),['block','none','none','none','none']);
 if(mode==='blurOff'||mode==='bothOff')expected[0]='none'; // Only the visible layer is ever changed.
 AA.deepEqual(b.layers.map(x=>x.blur),expected);
}
function condensed(q){
 const max=q.bandMax,rows=q.bandRows.filter(r=>r.jump===max);
 return {safeN:q.safeN,safeMax:q.safeMax,boundaryN:q.boundaryN,boundaryMax:q.boundaryMax,bandN:q.bandN,bandMax:q.bandMax,tailN:q.tailN,tailMax:q.tailMax,maxRows:rows};
}
// Closed same-element CSSOM observation, exclusively after original composed capture.
const browserLayerProbe=(e,arg)=>{
 const val=v=>v==null||v===''?'empty':v==='none'?'none':/^blur\(12px\)\s+saturate\((?:1\.25|125%)\)$/.test(v)?'active12':'other';
 const priority=v=>v===''?'empty':v==='important'?'important':'other';
 const transition=v=>v==null||v===''?'empty':v==='none'?'none':v.split(',').map(x=>x.trim()).includes('all')?'all':v.includes('backdrop-filter')?'backdrop':'other';
 const snap=()=>{const s=getComputedStyle(e),animations=e.getAnimations();return {
  same:e===document.querySelector('.main-board.hark-sky .hark-ios-fade-top > i:first-child')&&e.isConnected,
  value:val(e.style.getPropertyValue('backdrop-filter')),priority:priority(e.style.getPropertyPriority('backdrop-filter')),
  standard:val(s.getPropertyValue('backdrop-filter')),prefixed:val(s.getPropertyValue('-webkit-backdrop-filter')),
  transition:transition(s.transitionProperty),animations:Math.min(33,animations.length),
  running:Math.min(33,animations.filter(a=>a.playState==='running'||a.pending===true).length)
 }};
 if(arg.action==='mutate'){
  const r=e.getBoundingClientRect(),s=getComputedStyle(e);if(s.display!=='block'||r.width<=0||r.height<=0)throw Error('inactive blur');
  const old=e.getAttribute('style'),before=snap();e.style.setProperty('backdrop-filter','none','important');
  return {old,before,immediate:snap()};
 }
 if(arg.action==='restore'){if(arg.old===null)e.removeAttribute('style');else e.setAttribute('style',arg.old);return {exact:e.getAttribute('style')===arg.old,restored:snap()}}
 if(arg.action==='read')return snap();throw Error('invalid diagnostic action');
};
function tintAligned(q,q2,qr,originalPixelPass){
 AA(JSON.stringify(qr)===JSON.stringify(q));
 const rows=q.bandRows.filter(r=>r.jump===q.bandMax).map(r=>{
  const t=q2.bandRows.find(v=>v.y===r.y);AA(t&&t.n===r.n);AA.deepEqual(t.pairs.map(p=>p.x),r.pairs.map(p=>p.x));
  return {y:r.y,original:r,tintOff:t};
 });
 return {originalPixelPass,original:condensed(q),restorationExact:true,rows};
}
async function oneDiagnostic(browser,base,c){
 const x=await opened(browser,base,c,true);
 try{
  await scrollAt(x.p,0);
  const g=await state(x.p,'dash'),mp=maskProof(g,c,true);
  const shot=await x.p.screenshot({scale:'css',caret:'hide',timeout:12000});
  const q=await pixels(x.p,shot,g,c.S,g.edge,c.theme,false);
  let originalPixelPass=true;
  try{checkPixels(q,c,Math.round(g.edge),false)}catch(e){if(e?.code!=='ERR_ASSERTION')throw e;originalPixelPass=false}
  const file=['b20-composed',c.w,c.S,c.theme].join('-');
  save(file,shot); // Only actual composed original, untouched, before all diagnostic overlays.
  const modes=[];let restorationExact=true;
  for(const mode of ['tintOff','blurOff','bothOff']){
   const tintOff=mode==='tintOff'||mode==='bothOff',blurOff=mode==='blurOff'||mode==='bothOff';
   let handle=null,active=null,oldStyle=null,changed=false,q2,g2,probe=null,normal=null;
   try{
    if(tintOff)handle=await x.p.addStyleTag({content:tintDiagnosticCSS});
    if(blurOff){
     const locator=x.p.locator('.main-board.hark-sky .hark-ios-fade-top > i:first-child');
     AA.equal(await locator.count(),1);active=await locator.elementHandle();AA(active);
     const result=await active.evaluate(browserLayerProbe,{action:'mutate'});
     oldStyle=result.old;probe={before:result.before,immediate:result.immediate};changed=true;
    }
    g2=await state(x.p,'dash');if(blurOff){normal=await active.evaluate(browserLayerProbe,{action:'read'});console.log('EZ_B20_LAYER_CSSOM '+JSON.stringify({mode,before:probe.before,immediate:probe.immediate,normal}));AA(probe.before.same&&probe.immediate.same&&normal.same);}layerChanged(g,g2,mode);
    const s2=await x.p.screenshot({scale:'css',caret:'hide',timeout:12000});
    q2=await pixels(x.p,s2,g,c.S,g.edge,c.theme,false);
   }catch(e){emitLayerFailure(mode,g,g2);throw e}
   finally{
    if(changed){const rr=await active.evaluate(browserLayerProbe,{action:'restore',old:oldStyle});console.log('EZ_B20_LAYER_CSSOM_RESTORE '+JSON.stringify({mode,...rr}));AA(rr.exact===true&&rr.restored.same===true);}
    if(handle)await handle.evaluate(e=>e.remove());
   }
   const gr=await state(x.p,'dash');sameGeometry(g,gr);AA.equal(gr.tint,g.tint);AA.deepEqual(gr.layers,g.layers);
   const sr=await x.p.screenshot({scale:'css',caret:'hide',timeout:12000});
   const qr=await pixels(x.p,sr,g,c.S,g.edge,c.theme,false);
   const restore=JSON.stringify(qr)===JSON.stringify(q);restorationExact=restorationExact&&restore;
   modes.push({mode,pixels:condensed(q2),restored:restore,restoredPixels:condensed(qr)});
   if(mode==='tintOff'&&restore)console.log('EZ_B20_LAYER_TINT_ALIGNED '+JSON.stringify(tintAligned(q,q2,qr,originalPixelPass)));
   if(!restore)break; // no attribution if background/sample values drift.
  }
  AA.deepEqual(x.errs,[]);
  // Original pixel verdict is irrevocable. All other measurements are attribution only.
  return {config:c,mode:label,originalPixelPass,original:condensed(q),mask:mp,restorationExact,modes,strictOriginalVisualVote:false,physicalIphone:false,production:false};
 }finally{await x.ctx.close()}
}
(async()=>{
 const [s0,s1]=await Promise.all(ROOTS.map(serve));const bases=[s0.base,s1.base];AA(bases.every(x=>/^http:\/\/127\.0\.0\.1:\d+$/.test(x)));
 const browser=await ENGINES[en].launch();let last='init';
 try{
  const cases=[];for(const c of cfgs){last=[c.w,c.S,c.theme].join('/');cases.push(await oneDiagnostic(browser,bases[1],c))}
  AA.equal(cases.length,1);
  fs.writeFileSync(path.join(OUT,'receipt.json'),JSON.stringify({engine:en,mode:label,configurations:1,cases,diagnosticOnly:true,strictOriginalVisualVote:false,physicalIphone:false,production:false})+'\n',{mode:0o600,flag:'wx'});
  console.log('EZ_B20_LAYER_DIAGNOSTIC_COMPLETE engine='+en+' configs=1 original_red='+cases.filter(x=>!x.originalPixelPass).length+' restoration_exact='+cases.filter(x=>x.restorationExact).length+' diagnostic_vote=0');
 }catch(e){emitSite(e);console.log('EZ_B20_MASK_RED engine='+en+' configuration='+last+' class='+(e?.code==='ERR_ASSERTION'?'assert':e?.name==='TimeoutError'?'timeout':'other')+' no_values=1');process.exitCode=1}
 finally{await browser.close();await s0.close();await s1.close()}
})().catch(e=>{emitSite(e);console.log('EZ_B20_MASK_RED engine='+en+' class=other no_values=1');process.exitCode=1});
