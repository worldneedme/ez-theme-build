// Generic native accumulation proof; no private source, fixture or credentials.
const assert=require('node:assert/strict');
const path=require('node:path');
const S='.winter-paper-accumulation';
const Q='.winter-snow-origin.is-active.is-christmas';
const excluded='a,button,input,select,textarea,header,nav,dialog,.toast,[role="banner"],[role="alert"],[role="button"],[data-winter-ignore]';

function install(){
 // Observe actual DOM mutation + actual pointer events. Never write product
 // state, invoke handlers, alter clocks or set/debug accumulation.
 const E=window.__snowAccumEvidence={phases:[],inputs:[],mount:null,last:null};
 let previous=null;
 const sample=()=>{
  const el=document.querySelector('.winter-paper-accumulation');
  if(!el){previous=null;return;}
  const phase=el.getAttribute('data-snow-phase'),upper=el.querySelector('.snowcap-upper');
  if(!phase||!upper)return;
  const tr=getComputedStyle(upper).transform;
  if(tr==='none')return;
  const thickness=new DOMMatrixReadOnly(tr).m22*5.2,level=(thickness-1.4)/3.8,time=performance.now();
  if(!Number.isFinite(level))return;
  if(!E.mount)E.mount={phase,level,time};
  if(phase!==previous){previous=phase;if(E.phases.length<80)E.phases.push({phase,level,time});}
  E.last={phase,level,time};
 };
 new MutationObserver(sample).observe(document,{subtree:true,childList:true,attributes:true,attributeFilter:['data-snow-phase','data-snow-paused']});
 for(const k of ['pointerdown','pointerup','pointercancel']){
  document.addEventListener(k,e=>{
   if(E.inputs.length<100)E.inputs.push({kind:k,trusted:e.isTrusted,ptype:e.pointerType,time:performance.now(),x:e.clientX,y:e.clientY});
  },{capture:true,passive:true});
 }
}
async function snapshot(page){
 return await page.evaluate(()=>{
  const r=document.querySelector('.winter-snow-origin.is-active.is-christmas');
  const e=r?.querySelector('.winter-paper-accumulation');
  const card=document.querySelector('.dashboard-container .welcome-card');
  const bank=r?.querySelector('.winter-snow-ridge');
  if(!e||!card||!bank)return null;
  const rect=n=>{const a=n.getBoundingClientRect();return [a.x,a.y,a.width,a.height]};
  const art=[...r.querySelectorAll('img.winter-paper-art')].map(rect);
  const upper=e.querySelector('.snowcap-upper'),alpha=e.querySelector('.snowcap-alpha');
  if(!upper||!alpha||getComputedStyle(upper).transform==='none')return null;
  const thickness=new DOMMatrixReadOnly(getComputedStyle(upper).transform).m22*5.2;
  const paths=[...e.querySelectorAll('.snowcap-alpha path')].filter(n=>!n.closest('defs,mask,clipPath')).map(n=>{
   const css=getComputedStyle(n);
   return {box:rect(n),opacity:Number(css.opacity),fill:css.fill,d:n.getAttribute('d')||''};
  });
  return {phase:e.getAttribute('data-snow-phase'),level:(thickness-1.4)/3.8,thickness,alpha:Number(getComputedStyle(alpha).opacity),upper:rect(upper),paused:e.getAttribute('data-snow-paused'),t:performance.now(),card:rect(card),bank:rect(bank),art,
   bounds:rect(e),paths,events:getComputedStyle(e).pointerEvents,aria:e.getAttribute('aria-hidden'),hidden:document.hidden,vis:document.visibilityState};
 });
}
async function tapPoint(page){
 return await page.evaluate(({layer,excl})=>{
  const el=document.querySelector(layer),card=document.querySelector('.dashboard-container .welcome-card');
  if(!el||!card)return null;
  const b=card.getBoundingClientRect();
  for(const f of [.48,.53,.42,.57,.62,.36,.68]){
   const x=b.left+b.width*f;
   for(const dy of [-.7,-1.4,.3,-2.2,-3,1.2,2.2]){
    const y=b.top+dy;if(x<0||y<0||x>=innerWidth||y>=innerHeight)continue;
    const hit=document.elementFromPoint(x,y);
    if(!hit||hit.closest(excl))continue;
    const painted=[...el.querySelectorAll('.snowcap-alpha path')].filter(p=>!p.closest('defs,mask,clipPath')).some(p=>{
     const css=getComputedStyle(p);if(css.fill==='none'||Number(css.opacity)<.02||!p.getScreenCTM())return false;
     return p.isPointInFill(new DOMPoint(x,y).matrixTransform(p.getScreenCTM().inverse()));
    });
    if(painted)return [x,y];
   }
  }
  return null;
 },{layer:S,excl:excluded});
}
function layout(a,b){
 // Exactly the same card, original bank and all four static art rectangles.
 // Preserve older .25px original translated-card/scene gate; no relaxation.
 assert(a&&b&&a.art.length===4&&b.art.length===4,'accumulation layout/props missing');
 for(const [p,q] of [[a.card,b.card],[a.bank,b.bank],...a.art.map((v,i)=>[v,b.art[i]])])assert(p.every((v,i)=>Math.abs(v-q[i])<=.25),'accumulation moved card/bank/art');
}
function checkPaint(s){
 assert(s&&Number.isFinite(s.level)&&s.level>=-.02&&s.level<=1.02&&s.thickness>=1.35&&s.thickness<=5.25&&s.alpha>=.46&&s.alpha<=.80&&s.events==='none'&&s.aria==='true'&&s.art.length===4,'accumulation layer semantics');
 assert(s.paths.length>=1&&s.paths.length<=16&&s.paths.every(p=>Number.isFinite(p.opacity)&&p.opacity>=0&&p.opacity<=1),'accumulation path set');
 // The decorative layer can extend to the designed crest, never to toolbar,
 // title or controls. Use actual rendered path bounding rectangles.
 for(const p of s.paths.filter(v=>v.fill!=='none'&&v.opacity>.02)){
  const [x,y,w,h]=p.box, [cx,cy,cw]=s.card;
  assert(x>=cx-.25&&x+w<=cx+cw+.25&&y>=cy-6&&y+h<=cy+4,'painted accumulation exceeds designed card-edge strip');
 }
}
const height=s=>s.upper[3];
const pathSignature=s=>s.paths.map(p=>[p.d,p.box[3]]).join('|');
async function current(page){return await page.evaluate(()=>({phases:window.__snowAccumEvidence?.phases,last:window.__snowAccumEvidence?.last,mount:window.__snowAccumEvidence?.mount,inputs:window.__snowAccumEvidence?.inputs}));}
const sleep=(page,ms)=>page.waitForTimeout(ms);
async function phase(page,n,timeout=30000){
 await page.waitForFunction(({s,n})=>document.querySelector(s)?.getAttribute('data-snow-phase')===n,{s:S,n},{timeout});
}
async function waitStableFull(page){
 await page.waitForFunction(s=>{const e=document.querySelector(s),u=e?.querySelector('.snowcap-upper');return e?.getAttribute('data-snow-phase')==='full'&&u&&new DOMMatrixReadOnly(getComputedStyle(u).transform).m22*5.2>=5.15},S,{timeout:30000});
}
async function awaitActualHidden(page,other){
 await other.bringToFront();
 try{await page.waitForFunction(()=>document.hidden&&document.visibilityState==='hidden',undefined,{timeout:3000});}
 catch(e){console.log('HARK_ACCUM_BACKGROUND_UNAVAILABLE '+JSON.stringify({hidden:await page.evaluate(()=>document.hidden),visibility:await page.evaluate(()=>document.visibilityState)}));throw Error('actual browser document-hidden state unavailable');}
}
async function tap(page,mobile,p){
 if(mobile)await page.touchscreen.tap(p[0],p[1]);else await page.mouse.click(p[0],p[1]);
}
async function checkNoShed(page,action){
 const before=await current(page),s0=await snapshot(page);assert(s0.level>=.99,'precondition full before negative gesture');
 const n=before.phases.filter(v=>v.phase==='shedding').length;
 await action();await sleep(page,850);
 const after=await current(page),s1=await snapshot(page);
 assert(s1&&s1.level>=.99&&after.phases.filter(v=>v.phase==='shedding').length===n,'control/drag/long press shed restricted snow');
}
async function negativeGestures(br,ctx,page,engine,mobile,p){
 const btn=page.locator('.dashboard-container .welcome-card .checkin-btn').first();
 assert(await btn.isVisible(),'real protected control required');
 await checkNoShed(page,async()=>{if(mobile)await btn.tap();else await btn.click();});
 // Let any legitimate toast/old festive burst complete naturally.
 await page.waitForFunction(()=>![...document.querySelectorAll('.toast')].some(e=>Number(getComputedStyle(e).opacity)>.01&&e.getBoundingClientRect().height>0),undefined,{timeout:10000});
 if(mobile&&engine==='chromium'){
  const cdp=await ctx.newCDPSession(page);
  try{
   await checkNoShed(page,async()=>{await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:p[0],y:p[1],id:1}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:p[0]+20,y:p[1],id:1}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:p[0],y:p[1],id:1}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});});
   await checkNoShed(page,async()=>{await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:p[0],y:p[1],id:1}]});await sleep(page,800);await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});});
  }finally{await cdp.detach();}
  return 'trusted-touch-cdp';
 }
 // WebKit's mobile context exposes trusted tap but not held touch through
 // Playwright touchscreen. Use actual native mouse held/drag for both
 // engines, identify it honestly rather than fabricate mobile touch hold.
 await checkNoShed(page,async()=>{await page.mouse.move(...p);await page.mouse.down();await page.mouse.move(p[0]+20,p[1],{steps:3});await page.mouse.move(...p);await page.mouse.up();});
 await checkNoShed(page,async()=>{await page.mouse.move(...p);await page.mouse.down();await sleep(page,800);await page.mouse.up();});
 return 'trusted-mouse';
}
async function offscreen(page){
 const before=await snapshot(page);assert(before&&before.level<.8,'offscreen before accumulated fully');
 const spacer=await page.evaluateHandle(()=>{const x=document.createElement('div');x.style.cssText='height:2000px;pointer-events:none';x.setAttribute('aria-hidden','true');document.body.append(x);return x;});
 try{
  const old=await page.evaluate(()=>Math.max(window.scrollY,document.body.scrollTop,document.documentElement.scrollTop));
  await page.mouse.move(before.card[0]+before.card[2]/2,Math.min(300,before.card[1]+120));await page.mouse.wheel(0,1500);
  await page.waitForFunction(s=>{const el=document.querySelector(s);if(!el)return true;const r=el.getBoundingClientRect();return (r.bottom<=0||r.top>=innerHeight)&&el.getAttribute('data-snow-paused')==='true';},S,{timeout:5000});
  const a=await snapshot(page),events1=await current(page);
  await sleep(page,1700);
  const b=await snapshot(page),events2=await current(page);
  assert(a&&b&&a.paused==='true'&&b.paused==='true'&&Math.abs(a.level-b.level)<=.007,'offscreen actual paused level');
  await page.mouse.wheel(0,-1800);
  await page.waitForFunction(s=>{const el=document.querySelector(s);if(!el)return false;const r=el.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight;},S,{timeout:5000});
  await page.waitForFunction(({s,k})=>(()=>{const u=document.querySelector(s+' .snowcap-upper');return u&&(new DOMMatrixReadOnly(getComputedStyle(u).transform).m22*5.2-1.4)/3.8>k+.015})(),{s:S,k:b.level},{timeout:3500});
  assert(await page.evaluate(old=>Math.abs(Math.max(window.scrollY,document.body.scrollTop,document.documentElement.scrollTop)-old)<=2,old),'native scroll returned');
  return {before:before.level,pausedA:a.level,pausedB:b.level,after:(await snapshot(page)).level,actualOffscreen:true};
 } finally {await spacer.evaluate(e=>e.remove());}
}
async function background(ctx,page){
 const other=await ctx.newPage();
 try{
  await other.goto('about:blank');
  await awaitActualHidden(page,other);
  await page.waitForFunction(s=>document.querySelector(s)?.getAttribute('data-snow-paused')==='true',S,{timeout:3000});
  const a=await snapshot(page);assert(a&&a.hidden&&a.paused==='true');
  await sleep(page,1700);
  const b=await snapshot(page);assert(b&&b.hidden&&b.paused==='true'&&Math.abs(a.level-b.level)<=.007,'actual hidden accumulation pause');
  await page.bringToFront();
  await page.waitForFunction(()=>!document.hidden&&document.visibilityState==='visible',undefined,{timeout:3000});
  await page.waitForFunction(({s,k})=>(()=>{const u=document.querySelector(s+' .snowcap-upper');return u&&(new DOMMatrixReadOnly(getComputedStyle(u).transform).m22*5.2-1.4)/3.8>k+.015})(),{s:S,k:b.level},{timeout:3500});
  return {pausedA:a.level,pausedB:b.level,after:(await snapshot(page)).level,actualHidden:true};
 }finally{await other.close();await page.bringToFront();}
}
async function themeRoundtrip(page,theme){
 const before=await snapshot(page);assert(before&&before.level<.8,'theme transition before full');
 const toggle=page.locator('.static-layout .theme-toggle');assert(await toggle.isVisible(),'theme control required');
 for(const expectDark of [theme!=='dark',theme==='dark']){
  await toggle.click();
  await page.waitForFunction(v=>document.documentElement.classList.contains('dark-theme')===v&&!document.body.classList.contains('theme-switching'),expectDark,{timeout:7000});
  await page.locator(S).waitFor({state:'visible'});
  const q=await snapshot(page);checkPaint(q);
  assert(q.level>=before.level-.025,'theme transition reset snow accumulation');
 }
 return {before:before.level,after:(await snapshot(page)).level,roundtrip:true};
}
async function routeIsolation(page){
 await page.evaluate(()=>{location.hash='#/shop';});
 await page.waitForURL(/#\/shop/);
 await page.locator(S).waitFor({state:'detached',timeout:8000});
 await page.evaluate(()=>{location.hash='#/dashboard';});
 await page.waitForURL(/#\/dashboard/);
 await page.locator(S).waitFor({state:'visible',timeout:10000});
 const q=await snapshot(page);checkPaint(q);assert(q.level<=.02&&q.phase==='static','route remount reduced thin');
 return true;
}
async function reduced(page,mobile,p){
 await page.emulateMedia({reducedMotion:'reduce'});
 await page.waitForFunction(s=>document.querySelector(s)?.getAttribute('data-snow-phase')==='static',S,{timeout:3000});
 const a=await snapshot(page);checkPaint(a);assert(Math.abs(a.thickness-1.4)<=.03,'reduced static thin');
 const n=(await current(page)).phases.filter(v=>v.phase==='shedding').length;
 const actual=await tapPoint(page);assert(actual,'reduced thin painted hit required');
 await sleep(page,1200);await tap(page,mobile,actual);await sleep(page,850);
 const b=await snapshot(page);checkPaint(b);assert(b.phase==='static'&&Math.abs(a.level-b.level)<=.007&&pathSignature(a)===pathSignature(b)&&(await current(page)).phases.filter(v=>v.phase==='shedding').length===n,'reduced static no shedding');
 return {initial:a.level,final:b.level,static:true};
}
async function run(br,base,engine,open,winterDiag){
 for(const [width,height0,mobile] of [[390,844,true],[1440,900,false]])for(const theme of ['light','dark']){
  winterDiag.stage('accumulation',{engine,width,theme});
  const [ctx,page]=await open(br,base,{fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,fixtureAccumulationObserver:true,viewport:{width,height:height0},hasTouch:mobile,isMobile:mobile,deviceScaleFactor:1,colorScheme:theme,reducedMotion:'no-preference'},true);
  let step='mount';
  try{
   await page.locator(S).waitFor({state:'visible',timeout:10000});
   await page.waitForFunction(()=>window.__snowAccumEvidence?.mount&&window.__snowAccumEvidence?.last);
   const init=await snapshot(page);checkPaint(init);
   const c=init.card,x=Math.ceil(c[0]+c[2]*.40),endX=Math.floor(c[0]+c[2]*.60),y=Math.floor(c[1]-8);
   const clip={x,y,width:endX-x,height:15};
   assert(clip.width>=40&&clip.height===15&&clip.x>=0&&clip.y>=0);
   const take=async phase=>await page.screenshot({path:path.join(process.env.HARK_ACCUM_CAPTURE,engine+'-'+width+'-'+theme+'-'+phase+'.png'),clip,animations:'allow'});
   await take('initial');
   step='initial';const z0=await current(page);assert(z0.mount.level<=.05,'must see actual thin initial mount');
   step='middle';await page.waitForFunction(s=>{const u=document.querySelector(s+' .snowcap-upper');return u&&new DOMMatrixReadOnly(getComputedStyle(u).transform).m22*5.2>=3.10},S,{timeout:18000});
   const middle=await snapshot(page);checkPaint(middle);layout(init,middle);
   assert(middle.thickness<=3.35&&middle.alpha>=.60&&middle.alpha<=.70,'actual middle thickness/alpha');
   await take('middle');
   step='full';await waitStableFull(page);const full=await snapshot(page);checkPaint(full);layout(init,full);
   assert(Math.abs(full.thickness-5.2)<=.04&&Math.abs(full.alpha-.78)<=.025,'actual full thickness/alpha');
   await take('full');
   const z1=await current(page),first=z1.phases.find(v=>v.phase==='full');
   assert(first,'real DOM full phase missing');
   const grow=first.time-z0.mount.time;
   assert(grow>=20000&&grow<=30000,'real accumulation wall clock outside 20–30s');
   assert(pathSignature(init)!==pathSignature(full)&&height(full)>height(init)+1,'real painted path did not thicken');
   step='hit';const point=await tapPoint(page);assert(point,'no real painted snow hit point');
   step='negative';const negative=await negativeGestures(br,ctx,page,engine,mobile,point);
   const full2=await snapshot(page);checkPaint(full2);layout(full,full2);
   step='tap';const before=await current(page),phaseCount=before.phases.length,inputCount=before.inputs.length;
   await tap(page,mobile,point);
   await page.waitForFunction(n=>window.__snowAccumEvidence.phases.slice(n).some(v=>v.phase==='shedding'),phaseCount,{timeout:500});
   await page.waitForFunction(n=>window.__snowAccumEvidence.phases.slice(n).some(v=>v.phase==='rest'),phaseCount,{timeout:1000});
   const after=await current(page),phases=after.phases.slice(phaseCount),start=phases.find(v=>v.phase==='shedding'),end=phases.find(v=>v.phase==='rest');
   const up=after.inputs.slice(inputCount).find(v=>v.kind==='pointerup'&&v.trusted);
   const down=after.inputs.slice(inputCount).find(v=>v.kind==='pointerdown'&&v.trusted);
   assert(down&&up&&down.ptype===(mobile?'touch':'mouse')&&up.ptype===down.ptype,'actual trusted input');
   step='shed';const response=start.time-up.time,shed=end.time-start.time;
   assert(response>=0&&response<=100&&shed>=170&&shed<=270,'native tap response/220ms shed window');
   const thin=await snapshot(page);checkPaint(thin);layout(full,thin);
   assert(Math.abs(thin.thickness-1.4)<=.08&&Math.abs(thin.alpha-.48)<=.04&&height(full)>height(thin)+1&&pathSignature(full)!==pathSignature(thin),'painted layer did not return to thin');
   await take('thin');
   step='regrowth';await page.waitForFunction(({s,k})=>(()=>{const u=document.querySelector(s+' .snowcap-upper');return u&&(new DOMMatrixReadOnly(getComputedStyle(u).transform).m22*5.2-1.4)/3.8>k+.015})(),{s:S,k:thin.level},{timeout:3500});
   const growing=await snapshot(page);checkPaint(growing);layout(full,growing);
   let off=null,bg=null;
   if(width===390&&theme==='light'){step='offscreen';off=await offscreen(page);}
   if(width===1440&&theme==='light'){step='background';bg=await background(ctx,page);}
   step='theme';const themeProof=await themeRoundtrip(page,theme);
   step='reduced';const red=await reduced(page,mobile,point);step='route';const route=await routeIsolation(page);
   console.log('HARK_ACCUM_NATIVE '+JSON.stringify({engine,width,theme,grow_ms:grow,response_ms:response,shed_ms:shed,initialLevel:init.level,fullLevel:full.level,thinLevel:thin.level,regrowthLevel:growing.level,initialThickness:init.thickness,middleThickness:middle.thickness,fullThickness:full.thickness,thinThickness:thin.thickness,initialAlpha:init.alpha,middleAlpha:middle.alpha,fullAlpha:full.alpha,thinAlpha:thin.alpha,initialHeight:height(init),fullHeight:height(full),thinHeight:height(thin),clip,negative,offscreen:off,background:bg,themeProof,route,reduced:red,layoutSame:true,realTrusted:true}));
  }catch(e){
   const q=await snapshot(page).catch(()=>null), z=await current(page).catch(()=>null);
   const f={engine,width,theme,step,exception:['Error','TimeoutError','AssertionError','TypeError','ReferenceError'].includes(e?.name)?e.name:'other',phase:q?.phase??null,level:q?.level??null,thickness:q?.thickness??null,alpha:q?.alpha??null,paused:q?.paused??null,visible:q?.vis??null,phases:(z?.phases??[]).slice(-8),inputs:(z?.inputs??[]).slice(-4)};
   console.log('HARK_ACCUM_FAIL '+JSON.stringify(f));throw e;
  }finally{await ctx.close();}
 }
}
module.exports={install,run};
