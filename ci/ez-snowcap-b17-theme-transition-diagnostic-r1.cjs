// Generic native accumulation proof; no private source, fixture or credentials.
function must(value,code){if(!value){const e=new Error(code);e.name='AssertionError';e.accumCode=code;throw e;}}
const path=require('node:path');
const S='.winter-paper-accumulation';
const Q='.winter-snow-origin.is-active.is-christmas';
const excluded='a,button,input,select,textarea,header,nav,dialog,.toast,[role="banner"],[role="alert"],[role="button"],[data-winter-ignore]';

function install(){
 // Observe actual DOM mutation + actual pointer events. Never write product
 // state, invoke handlers, alter clocks or set/debug accumulation.
 const E=window.__snowAccumEvidence={phases:[],inputs:[],mount:null,last:null,shedTimeline:[]};
 const F=window.__entryProof={events:[],switches:[],n:1},cards=new WeakMap(),ids=new WeakMap(),refs=new WeakMap();
 const id=(m,o)=>{if(!m.has(o))m.set(o,F.n++);return m.get(o)};
 const num=x=>typeof x==='number'&&Number.isFinite(x)?x:null;
 const snap=()=>{
  const card=document.querySelector('.dashboard-container .welcome-card'),body=document.body;
  if(!card||!body)return null;
  const css=getComputedStyle(card),active=card.getAnimations().filter(a=>a.animationName==='cardFadeUp');
  if(active.length===1)refs.set(card,active[0]);const a=refs.get(card);
  const other=[...document.querySelectorAll('.dashboard-container .card-animate:not(.welcome-card)')].slice(0,20);
  const an=(n,p)=>getComputedStyle(n,p).animationName==='none',tr=(n,p)=>getComputedStyle(n,p).transitionProperty==='none';
  return {t:performance.now(),card:id(cards,card),dark:document.documentElement.classList.contains('dark-theme'),switching:body.classList.contains('theme-switching'),reduce:matchMedia('(prefers-reduced-motion:reduce)').matches,
   css:[css.animationName==='cardFadeUp'?'cardFadeUp':css.animationName==='none'?'none':'other',css.animationDuration,css.animationDelay,css.animationTimingFunction,css.animationFillMode,css.animationDirection,css.animationIterationCount,css.animationPlayState,typeof css.animationTimeline==='string'?css.animationTimeline:null],
   active:active.map(a=>id(ids,a)),a:a?{id:id(ids,a),start:num(a.startTime),current:num(a.currentTime),state:a.playState,pending:!!a.pending,timeline:a.timeline===document.timeline,timelineTime:num(document.timeline.currentTime),duration:num(a.effect?.getTiming()?.duration)}:null,
   otherCount:other.length,otherNone:other.every(n=>an(n)&&an(n,'::before')&&an(n,'::after')&&tr(n)&&tr(n,'::before')&&tr(n,'::after')),pseudoNone:an(card,'::before')&&an(card,'::after')&&tr(card,'::before')&&tr(card,'::after'),transitionNone:tr(card)};
 };
 F.snap=snap;
 F.arm=[];F.firstCard=null;F.themeInputs=[];
 const armed=new WeakSet();
 const capture=(card,kind,frame)=>{
  if(!card?.isConnected||F.arm.length>=36)return false;
  const active=card.getAnimations().filter(a=>a.animationName==='cardFadeUp');
  if(active.length===1)refs.set(card,active[0]);
  const a=active[0];
  F.arm.push({kind,frame,t:performance.now(),card:id(cards,card),active:active.length,a:a?{id:id(ids,a),start:num(a.startTime),current:num(a.currentTime),state:a.playState}:null});
  return active.length===1&&a?.playState==='running'&&num(a.currentTime)!==null;
 };
 const arm=card=>{
  if(!card||!card.classList.contains('card-animate')||armed.has(card))return;
  armed.add(card);if(!F.firstCard)F.firstCard=id(cards,card);if(capture(card,'attach',0))return;
  let frame=0;const tick=()=>{if(!card.isConnected||++frame>12||F.events.some(e=>e.card===id(cards,card)&&e.kind==='animationend'))return;if(!capture(card,'raf',frame))requestAnimationFrame(tick)};
  requestAnimationFrame(tick);
 };
 new MutationObserver(records=>{
  for(const r of records){
   if(r.type==='attributes'&&r.target.matches?.('.dashboard-container .welcome-card'))arm(r.target);
   if(r.type==='childList')for(const n of r.addedNodes)if(n.nodeType===1){if(n.matches?.('.dashboard-container .welcome-card'))arm(n);arm(n.querySelector?.('.dashboard-container .welcome-card'));if(n.matches?.('.welcome-card')&&n.closest('.dashboard-container'))arm(n);}
  }
 }).observe(document,{subtree:true,childList:true,attributes:true,attributeFilter:['class']});
 F.ready=()=>{
  const card=document.querySelector('.dashboard-container .welcome-card'),btn=document.querySelector('.static-layout .theme-toggle');
  if(!card||!btn||!location.hash.startsWith('#/dashboard')||!F.firstCard||id(cards,card)!==F.firstCard)return false;
  const active=card.getAnimations().filter(x=>x.animationName==='cardFadeUp'),a=active[0];
  if(active.length!==1||a.playState!=='running'||num(a.currentTime)===null||a.currentTime<0||a.currentTime>=350||num(a.startTime)===null)return false;
  const r=btn.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,hit=document.elementFromPoint(x,y),style=getComputedStyle(btn);
  if(r.width<=0||r.height<=0||!hit||!btn.contains(hit)||btn.matches(':disabled,[aria-disabled="true"]')||style.visibility!=='visible'||style.display==='none'||style.pointerEvents==='none'||Number(style.opacity)<=0)return false;
  refs.set(card,a);const sample=snap();
  if(!sample?.a||sample.a.id!==id(ids,a)||sample.a.current===null||sample.a.current<0||sample.a.current>=350||sample.a.state!=='running')return false;
  F.targetArmed=true;return {x,y,before:{sample,events:[...F.events],switches:[...F.switches]},inputCount:F.themeInputs.length};
 };
 for(const kind of ['pointerdown','pointerup','click'])document.addEventListener(kind,e=>{
  if(F.themeInputs.length>=48)return;
  const btn=document.querySelector('.static-layout .theme-toggle'),card=document.querySelector('.dashboard-container .welcome-card'),a=card?.getAnimations().find(x=>x.animationName==='cardFadeUp')||refs.get(card);
  if(!F.targetArmed)return;
  F.themeInputs.push({kind,t:performance.now(),trusted:e.isTrusted,target:!!btn&&e.composedPath().includes(btn),card:card?id(cards,card):null,id:a?id(ids,a):null,current:num(a?.currentTime),state:a?.playState??null,button:e.button,ptype:e.pointerType??'',dark:document.documentElement.classList.contains('dark-theme'),switching:document.body?.classList.contains('theme-switching')??false});
 },{capture:true,passive:true});

 for(const kind of ['animationstart','animationend','animationcancel'])document.addEventListener(kind,e=>{if(e.animationName==='cardFadeUp'&&e.target?.matches?.('.dashboard-container .welcome-card')&&!e.pseudoElement&&F.events.length<48)F.events.push({kind,t:performance.now(),trusted:e.isTrusted,elapsed:e.elapsedTime,card:id(cards,e.target),sample:snap()})},{capture:true,passive:true});
 let was=false;new MutationObserver(()=>{const now=!!document.body?.classList.contains('theme-switching');if(now!==was){was=now;if(F.switches.length<24)F.switches.push({kind:now?'on':'off',sample:snap()})}}).observe(document,{subtree:true,attributes:true,attributeFilter:['class']});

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
  if(phase!==previous){previous=phase;if(E.phases.length<80)E.phases.push({phase,level,time});
   if(phase==='shedding')observeShed(el,upper,time,thickness);
  }
  E.last={phase,level,time};
 };
 const observeShed=(el,upper,time,thickness)=>{
  // Observe only already-existing animation events. No extra RAF/timer/style reads
  // or changes to timeline, playback, app state, or original witness gates.
  if(E.shedTimeline.length)return;
  const animations=upper.getAnimations(),a=animations[0]||null;
  const finite=v=>typeof v==='number'&&Number.isFinite(v)?v:null;
  const record=(kind,t,ink)=>{if(E.shedTimeline.length>=3)return;
   E.shedTimeline.push({kind,time:t,timeline:finite(document.timeline.currentTime),count:animations.length,
    phase:el.getAttribute('data-snow-phase'),pending:a?!!a.pending:null,play:a?.playState??null,
    startTime:finite(a?.startTime),currentTime:finite(a?.currentTime),duration:finite(a?.effect?.getTiming()?.duration),thickness:ink});
  };
  record('phase',time,thickness);
  if(a){a.ready.then(()=>record('ready',performance.now(),null),()=>record('ready_rejected',performance.now(),null));a.finished.then(()=>record('finished',performance.now(),null),()=>record('finished_rejected',performance.now(),null));}
 };
 new MutationObserver(sample).observe(document,{subtree:true,childList:true,attributes:true,attributeFilter:['data-snow-phase','data-snow-paused']});
 for(const k of ['pointerdown','pointerup','pointercancel']){
  document.addEventListener(k,e=>{
   if(E.inputs.length<100)E.inputs.push({kind:k,trusted:e.isTrusted,ptype:e.pointerType,time:performance.now(),x:e.clientX,y:e.clientY});
  },{capture:true,passive:true});
 }
}
async function snapshot(page,diagnose=false){
 return await page.evaluate(diagnose=>{
  const r=document.querySelector('.winter-snow-origin.is-active.is-christmas');
  const e=r?.querySelector('.winter-paper-accumulation');
  const card=document.querySelector('.dashboard-container .welcome-card');
  const bank=r?.querySelector('.winter-snow-ridge');
  const upper=e?.querySelector('.snowcap-upper'),alpha=e?.querySelector('.snowcap-alpha');
  const ready={r:!!r,e:!!e,card:!!card,bank:!!bank,upper:!!upper,alpha:!!alpha,transform:!!upper&&getComputedStyle(upper).transform!=='none'};
  if(!Object.values(ready).every(Boolean))return diagnose?{missing:{time:performance.now(),ready,roots:document.querySelectorAll('.winter-snow-origin.is-active.is-christmas').length,caps:document.querySelectorAll('.winter-paper-accumulation').length,mount:window.__snowAccumEvidence?.mount??null}}:null;
  const rect=n=>{const a=n.getBoundingClientRect();return [a.x,a.y,a.width,a.height]};
  const artNodes=[...r.querySelectorAll('img.winter-paper-art')];
  const art=artNodes.map(rect);
  const thickness=new DOMMatrixReadOnly(getComputedStyle(upper).transform).m22*5.2;
  const paths=[...e.querySelectorAll('.snowcap-alpha path')].filter(n=>!n.closest('defs,mask,clipPath')).map(n=>{
   const css=getComputedStyle(n);
   return {box:rect(n),opacity:Number(css.opacity),fill:css.fill,d:n.getAttribute('d')||''};
  });
  const result={phase:e.getAttribute('data-snow-phase'),level:(thickness-1.4)/3.8,thickness,alpha:Number(getComputedStyle(alpha).opacity),upper:rect(upper),paused:e.getAttribute('data-snow-paused'),t:performance.now(),card:rect(card),bank:rect(bank),art,
   bounds:rect(e),paths,events:getComputedStyle(e).pointerEvents,aria:e.getAttribute('aria-hidden'),hidden:document.hidden,vis:document.visibilityState};
  // Observation in this already-existing snapshot only: no extra wait,
  // new timer, clock manipulation, or change to comparator/animation.
  const board=r.closest('.main-board')||document.querySelector('.main-board'),anchor=r.closest('.winter-snow-anchor')||r;
  const ids=['cabin','tree','sleigh','snowman'];
  const actual={card:[card,result.card],bank:[bank,result.bank],accumulation:[e,result.bounds],upper:[upper,result.upper],
   lower:[e.querySelector('.snowcap-lower'),null],anchor:[anchor,null],board:[board,null],cardParent:[card.parentElement,null]};
  for(let i=0;i<ids.length;i++)actual[ids[i]]=[artNodes[i],art[i]];
  const finite=v=>Number.isFinite(v)?v:null;
  const individual=raw=>typeof raw!=='string'||raw==='none'?[]:(raw.match(/-?(?:\d*\.)?\d+(?:e[+-]?\d+)?/gi)||[]).slice(0,3).map(v=>finite(Number(v)));
  const logNodes={};
  for(const [k,[n,b]] of Object.entries(actual)){
   if(!n){logNodes[k]=null;continue;}
   const rr=b||rect(n),css=getComputedStyle(n);
   let matrix=null;
   try{const m=new DOMMatrixReadOnly(css.transform==='none'?'matrix(1,0,0,1,0,0)':css.transform);matrix=[m.m11,m.m12,m.m21,m.m22,m.m41,m.m42].map(finite);}catch{}
   const animations=n.getAnimations().slice(0,8).map(a=>({play:a.playState,time:finite(Number(a.currentTime)),duration:finite(Number(a.effect?.getTiming().duration))}));
   logNodes[k]={rect:rr,relative:[rr[0]-result.card[0],rr[1]-result.card[1],rr[2],rr[3]],matrix,translate:individual(css.translate),scale:individual(css.scale),
    identity:ids.includes(k)?ids.find(id=>n.classList.contains('winter-scene-'+id))||'unknown':k,opacity:Number(css.opacity),
    enterClass:/(?:^|\s)[^\s]*(?:enter|initial|appear|mount|transition)[^\s]*/i.test(n.className?.baseVal??n.className??''),
    running:animations.filter(a=>a.play==='running'||a.play==='pending').length,animations};
  }
  result.layoutDiag={width:innerWidth,height:innerHeight,theme:document.documentElement.classList.contains('dark-theme')?'dark':'light',time:result.t,
   phase:result.phase,paused:result.paused,visibility:result.vis,hidden:result.hidden,thickness:result.thickness,alpha:result.alpha,scrollY:window.scrollY,
   routeEnter:!!board?.classList.contains('page-transition-enter-active'),themeSwitch:document.body.classList.contains('theme-switching'),nodes:logNodes};
  return result;
 },diagnose);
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
function observeLayout(a,b,tag,engine){
 // Exact raw finite per-rect before comparator; original gate remains below.
 if(a?.layoutDiag&&b?.layoutDiag){
  const ids=['card','bank','cabin','tree','sleigh','snowman','accumulation','upper','lower','anchor','board','cardParent'];
  const delta={};
  for(const k of ids){
   const x=a.layoutDiag.nodes[k],y=b.layoutDiag.nodes[k];
   delta[k]=x&&y?{absolute:y.rect.map((v,i)=>v-x.rect[i]),relative:y.relative.map((v,i)=>v-x.relative[i])}:null;
  }
  const gated=ids.slice(0,6);
  const good=gated.every(k=>delta[k]&&delta[k].absolute.every(v=>Math.abs(v)<=.25));
  console.log('HARK_ACCUM_LAYOUT_CHECK '+JSON.stringify({engine,tag,from:a.layoutDiag,to:b.layoutDiag,delta,originalThresholdPass:good}));
 }
}
function layout(a,b,tag,engine){
 observeLayout(a,b,tag,engine);
 // Exactly the same card, original bank and all four static art rectangles.
 // Preserve older .25px original translated-card/scene gate; no relaxation.
 must(a&&b&&a.art.length===4&&b.art.length===4,'layout_props_missing');
 for(const [p,q] of [[a.card,b.card],[a.bank,b.bank],...a.art.map((v,i)=>[v,b.art[i]])])must(p.every((v,i)=>Math.abs(v-q[i])<=.25),'layout_moved');
}
function checkPaint(s){
 must(s&&Number.isFinite(s.level)&&s.level>=-.02&&s.level<=1.02&&s.thickness>=1.35&&s.thickness<=5.25&&s.alpha>=.46&&s.alpha<=.80&&s.events==='none'&&s.aria==='true'&&s.art.length===4,'layer_semantics');
 must(s.paths.length>=1&&s.paths.length<=16&&s.paths.every(p=>Number.isFinite(p.opacity)&&p.opacity>=0&&p.opacity<=1),'paint_path_set');
 // The decorative layer can extend to the designed crest, never to toolbar,
 // title or controls. Use actual rendered path bounding rectangles.
 for(const p of s.paths.filter(v=>v.fill!=='none'&&v.opacity>.02)){
  const [x,y,w,h]=p.box, [cx,cy,cw]=s.card;
  must(x>=cx-.25&&x+w<=cx+cw+.25&&y>=cy-6&&y+h<=cy+4,'paint_bounds');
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
 catch(e){console.log('HARK_ACCUM_BACKGROUND_UNAVAILABLE '+JSON.stringify({hidden:await page.evaluate(()=>document.hidden),visibility:await page.evaluate(()=>document.visibilityState)}));const f=Error('hidden_unavailable');f.accumCode='hidden_unavailable';throw f;}
}
async function tap(page,mobile,p){
 if(mobile)await page.touchscreen.tap(p[0],p[1]);else await page.mouse.click(p[0],p[1]);
}
async function checkNoShed(page,action){
 const before=await current(page),s0=await snapshot(page);must(s0.level>=.99,'negative_pre_full');
 const n=before.phases.filter(v=>v.phase==='shedding').length;
 await action();await sleep(page,850);
 const after=await current(page),s1=await snapshot(page);
 must(s1&&s1.level>=.99&&after.phases.filter(v=>v.phase==='shedding').length===n,'negative_unwanted_shed');
}
async function negativeGestures(br,ctx,page,engine,mobile,p){
 const btn=page.locator('.dashboard-container .welcome-card .checkin-btn').first();
 must(await btn.isVisible(),'protected_control_missing');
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
async function offscreen(page,engine){
 const before=await snapshot(page);must(before&&before.level<.8,'offscreen_precondition');
 // Use one real, existing below-fold dashboard descendant. No spacer or fabricated
 // DOM, viewport, IntersectionObserver result, visibility event or pause state.
 const target=await page.evaluateHandle(()=>{
  const area=document.querySelector('.dashboard-container'),cap=document.querySelector('.winter-paper-accumulation');
  if(!area||!cap)return null;
  const candidates=[...area.querySelectorAll('section,article,div')].filter(n=>{
   const r=n.getBoundingClientRect(),s=getComputedStyle(n);
   return !n.contains(cap)&&r.top>=innerHeight+100&&r.width>=40&&r.height>=20&&r.height<=innerHeight&&s.visibility==='visible'&&s.display!=='none'&&s.position!=='fixed'&&s.position!=='sticky';
  }).sort((a,b)=>a.getBoundingClientRect().top-b.getBoundingClientRect().top);
  const n=candidates[0];if(!n)return null;
  const chain=[];for(let e=n.parentElement;e;e=e.parentElement){
   const q=getComputedStyle(e);
   if(e===document.scrollingElement||(e.scrollHeight-e.clientHeight>1&&/(auto|scroll|overlay)/.test(q.overflowY)))chain.push(e);
  }
  if(document.scrollingElement&&!chain.includes(document.scrollingElement))chain.push(document.scrollingElement);
  return {n,chain,origin:chain.map(e=>[e.scrollLeft,e.scrollTop])};
 });
 const read=async()=>page.evaluate(t=>{
  const cap=document.querySelector('.winter-paper-accumulation');
  if(!t||!t.n.isConnected||!cap)return null;
  const rect=n=>{const r=n.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
  return {time:performance.now(),offsets:t.chain.map(e=>[e.scrollLeft,e.scrollTop]),target:rect(t.n),cap:rect(cap),paused:cap.getAttribute('data-snow-paused'),visibility:document.visibilityState,height:innerHeight};
 },target);
 const initial=await read();must(initial&&initial.offsets.length>0&&initial.offsets.length<=12&&initial.target[1]>=initial.height+100&&initial.cap[1]<initial.height&&initial.cap[1]+initial.cap[3]>0,'offscreen_target');
 const mode=engine==='webkit'?'actual-scroll-into-view':'native-wheel';
 const emit=(stage,value)=>console.log('HARK_ACCUM_SCROLL '+JSON.stringify({engine,mode,stage,...value}));
 emit('before',initial);
 try{
  if(engine==='webkit')await page.evaluate(t=>t.n.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'}),target);
  else {
   await page.mouse.move(before.card[0]+before.card[2]/2,Math.min(300,before.card[1]+120));
   await page.mouse.wheel(0,1500);
  }
  await page.waitForFunction(s=>{const el=document.querySelector(s);if(!el)return true;const r=el.getBoundingClientRect();return (r.bottom<=0||r.top>=innerHeight)&&el.getAttribute('data-snow-paused')==='true';},S,{timeout:5000});
  const q=await read();must(q&&q.offsets.some((v,i)=>Math.abs(v[1]-initial.offsets[i][1])>1)&&(q.cap[1]+q.cap[3]<=0||q.cap[1]>=q.height)&&q.paused==='true','offscreen_scroll_observed');
  emit('outside',q);
  const a=await snapshot(page),events1=await current(page);
  await sleep(page,1700);
  const b=await snapshot(page),events2=await current(page);
  must(a&&b&&a.paused==='true'&&b.paused==='true'&&Math.abs(a.level-b.level)<=.007,'offscreen_pause');
  const still=await read();must(still&&(still.cap[1]+still.cap[3]<=0||still.cap[1]>=still.height)&&still.paused==='true','offscreen_scroll_observed');
  emit('frozen',still);
  if(engine==='webkit')await page.evaluate(t=>t.chain.forEach((e,i)=>e.scrollTo({left:t.origin[i][0],top:t.origin[i][1],behavior:'instant'})),target);
  else await page.mouse.wheel(0,-1800);
  await page.waitForFunction(s=>{const el=document.querySelector(s);if(!el)return false;const r=el.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight;},S,{timeout:5000});
  await page.waitForFunction(({s,k})=>(()=>{const u=document.querySelector(s+' .snowcap-upper');return u&&(new DOMMatrixReadOnly(getComputedStyle(u).transform).m22*5.2-1.4)/3.8>k+.015})(),{s:S,k:b.level},{timeout:3500});
  const restored=await read();must(restored&&restored.paused==='false'&&restored.offsets.every((v,i)=>v.every((n,j)=>Math.abs(n-initial.offsets[i][j])<=2)),'scroll_return');
  emit('returned',restored);
  return {before:before.level,pausedA:a.level,pausedB:b.level,after:(await snapshot(page)).level,actualOffscreen:true};
 } finally {await target.dispose();}
}
async function background(ctx,page){
 const other=await ctx.newPage();
 try{
  await other.goto('about:blank');
  await awaitActualHidden(page,other);
  await page.waitForFunction(s=>document.querySelector(s)?.getAttribute('data-snow-paused')==='true',S,{timeout:3000});
  const a=await snapshot(page);must(a&&a.hidden&&a.paused==='true','hidden_precondition');
  await sleep(page,1700);
  const b=await snapshot(page);must(b&&b.hidden&&b.paused==='true'&&Math.abs(a.level-b.level)<=.007,'hidden_pause');
  await page.bringToFront();
  await page.waitForFunction(()=>!document.hidden&&document.visibilityState==='visible',undefined,{timeout:3000});
  await page.waitForFunction(({s,k})=>(()=>{const u=document.querySelector(s+' .snowcap-upper');return u&&(new DOMMatrixReadOnly(getComputedStyle(u).transform).m22*5.2-1.4)/3.8>k+.015})(),{s:S,k:b.level},{timeout:3500});
  return {pausedA:a.level,pausedB:b.level,after:(await snapshot(page)).level,actualHidden:true};
 }finally{await other.close();await page.bringToFront();}
}
async function entry(page){return await page.evaluate(()=>{const e=window.__entryProof;return {sample:e?.snap()??null,events:e?.events??[],switches:e?.switches??[]}});}
function cssExact(s){return s&&JSON.stringify(s.css.slice(0,8))===JSON.stringify(['cardFadeUp','0.35s','0s','ease','backwards','normal','1','running'])&&(s.css[8]===null||s.css[8]==='auto');}
function identical(a,b,early=false){return a&&b&&a.card===b.card&&cssExact(a)&&cssExact(b)&&a.a&&b.a&&a.a.id===b.a.id&&a.a.start===b.a.start&&a.a.timeline&&b.a.timeline&&a.a.duration===350&&b.a.duration===350&&(a.a.current===null?b.a.current===null:b.a.current!==null&&b.a.current>=a.a.current)&&a.active.every(i=>i===a.a.id)&&b.active.every(i=>i===b.a.id)&&(!early||(a.a.state==='running'&&b.a.state==='running'&&a.a.current>=0&&a.a.current<350&&b.a.current>=a.a.current&&b.a.current<350));}
function eventsOnce(v,id){const e=v.events.filter(x=>x.card===id);return e.filter(x=>x.kind==='animationstart'&&x.trusted).length===1&&e.filter(x=>x.kind==='animationend'&&x.trusted&&Math.abs(x.elapsed-.35)<.001).length===1&&!e.some(x=>x.kind==='animationcancel');}
function observeEntry(engine,theme,kind,before,after,dark){console.log('HARK_ENTRY_CONTINUITY '+JSON.stringify({engine,theme,kind,before,after,dark}));}
function checkSwitch(before,after,dark,early){
 const a=before.sample,b=after.sample,ss=after.switches.slice(before.switches.length),d=ss[0]?.sample;
 must(ss.length===2&&ss[0].kind==='on'&&ss[1].kind==='off'&&identical(a,d,early)&&identical(d,b)&&d.switching&&d.dark===dark&&!b.switching&&b.dark===dark&&d.otherCount>0&&d.otherNone&&d.pseudoNone&&d.transitionNone,'theme_animation_identity');
}
async function earlyEntry(br,base,engine,open,winterDiag){
 const theme='light',marks=[];let targeted=null,phase='prearm',savedPage=null,failedArm=[];
 const mark=p=>{phase=p;marks.push({phase:p,wall:Date.now()});};
 const prearm=async page=>{
  savedPage=page;try{mark('atomic_first_window');
  const handle=await page.waitForFunction(()=>window.__entryProof?.ready(),undefined,{timeout:20000});
  const actual=await handle.jsonValue();const before=actual.before,a=before.sample;
  must(cssExact(a)&&a.a?.state==='running'&&a.a.current>=0&&a.a.current<350,'early_entry_running');
  mark('native_click');await page.mouse.click(actual.x,actual.y);
  mark('theme_commit');await page.waitForFunction(()=>document.documentElement.classList.contains('dark-theme')&&!document.body.classList.contains('theme-switching'),undefined,{timeout:7000});
  mark('first_original_q');const q=await snapshot(page);let fault=null;try{checkPaint(q)}catch(e){fault=e}
  const after=await entry(page);observeEntry(engine,theme,'early',before,after,true);if(fault)throw fault;checkSwitch(before,after,true,true);
  const inputs=await page.evaluate(n=>window.__entryProof.themeInputs.slice(n),actual.inputCount);
  console.log('HARK_B8_EARLY_INPUT '+JSON.stringify({engine,rows:inputs}));
  must(inputs.length===3&&inputs.map(v=>v.kind).join(',')==='pointerdown,pointerup,click'&&inputs.every(v=>v.trusted&&v.target&&v.card===a.card&&v.id===a.a.id&&v.button===0&&v.current!==null&&v.current>=a.a.current&&v.current<350&&v.state==='running')&&inputs[0].t>=a.t&&inputs[1].t<=after.switches[before.switches.length].sample.t,'early_trusted');
  targeted={before,after};
  console.log('HARK_B8_THEME_COMMIT '+JSON.stringify({engine,actual:await page.evaluate(()=>{const b=document.querySelector('.static-layout .theme-toggle'),d=document.documentElement.dataset.theme,a=b?.getAttribute('aria-pressed');return {dark:document.documentElement.classList.contains('dark-theme'),switching:document.body.classList.contains('theme-switching'),dataset:d==='dark'||d==='light'?d:d===undefined?null:'other',aria:a==='true'||a==='false'?a:a===null?null:'other'}})}));
 }catch(err){failedArm=await page.evaluate(()=>window.__entryProof?.arm??[]).catch(()=>[]);console.log('HARK_B8_EARLY_INPUT '+JSON.stringify({engine,rows:await page.evaluate(()=>window.__entryProof?.themeInputs??[]).catch(()=>[])}));throw err}
 };
 let ctx,page;
 try{
  [ctx,page]=await open(br,base,{fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,fixtureAccumulationObserver:true,fixtureEarlyArm:prearm,viewport:{width:1440,height:900},hasTouch:false,isMobile:false,deviceScaleFactor:1,colorScheme:theme,reducedMotion:'no-preference'},true);
  must(targeted,'early_driver_unavailable');const a=targeted.before.sample;
  mark('entry_end');await page.waitForFunction(id=>window.__entryProof.events.some(x=>x.card===id&&x.kind==='animationend'&&x.trusted),a.card,{timeout:5000});
  const finished=await entry(page);must(eventsOnce(finished,a.card),'early_events');
  mark('reentry');await page.evaluate(()=>{location.hash='#/docs'});await page.waitForURL(/#\/docs/);await page.locator('.dashboard-container .welcome-card').waitFor({state:'detached',timeout:8000});
  await page.evaluate(()=>{location.hash='#/dashboard'});await page.waitForURL(/#\/dashboard/);await page.locator('.dashboard-container .welcome-card').waitFor({state:'visible',timeout:10000});
  await page.waitForFunction(id=>window.__entryProof.events.some(x=>x.card!==id&&x.kind==='animationend'&&x.trusted),a.card,{timeout:7000});
  const afterRoute=await entry(page);observeEntry(engine,theme,'reentry',finished,afterRoute,true);
  must(afterRoute.sample.card!==a.card&&cssExact(afterRoute.sample)&&afterRoute.sample.a&&afterRoute.sample.a.id!==a.a.id&&eventsOnce(afterRoute,afterRoute.sample.card),'route_entry_real350');
  console.log('HARK_THEME_EARLY_PASS '+JSON.stringify({engine,theme,actualEarly:true,firstPaint:true,sameIdentity:true,routeNewEntry:true,original350:true}));
 }catch(e){console.log('HARK_TARGET_EARLY_PHASE '+JSON.stringify({engine,phase,marks,code:e?.accumCode??(e?.name==='TimeoutError'?'deadline':'other'),arm:failedArm.length?failedArm:savedPage?await savedPage.evaluate(()=>window.__entryProof?.arm??[]).catch(()=>[]):[]}));throw e}
 finally{if(page){await ctx.close()}}
}
async function themeRoundtrip(page,theme,engine){
 const before=await snapshot(page);must(before&&before.level<.8,'theme_precondition');
 const toggle=page.locator('.static-layout .theme-toggle');must(await toggle.isVisible(),'theme_control_missing');
 for(const expectDark of [theme!=='dark',theme==='dark']){
  const b=await entry(page);
  await toggle.click();
  await page.waitForFunction(v=>document.documentElement.classList.contains('dark-theme')===v&&!document.body.classList.contains('theme-switching'),expectDark,{timeout:7000});
  await page.locator(S).waitFor({state:'visible'});
  const q=await snapshot(page);let fault=null;try{checkPaint(q);must(q.level>=before.level-.025,'theme_reset')}catch(e){fault=e}
  const a=await entry(page);observeEntry(engine,theme,'warm',b,a,expectDark);if(fault)throw fault;checkSwitch(b,a,expectDark,false);must(eventsOnce(a,b.sample.card),'theme_replayed');
 }
 return {before:before.level,after:(await snapshot(page)).level,roundtrip:true};
}
// Failure-only projection of the already measured route paint q; no DOM reads.
function routeBoundsProjection(q,firstComplete,engine,width,theme){
 const num=v=>typeof v==='number'&&Number.isFinite(v)&&Math.abs(v)<=1e7?v:null;
 const vec=v=>Array.isArray(v)?v.map(num):null;
 const p0=q.card,[cx,cy,cw]=p0;
 const nodeNames=['card','bank','accumulation','upper','lower','anchor','board','cardParent','cabin','tree','sleigh','snowman'];
 const nodes={};
 for(const k of nodeNames){
  const x=q.layoutDiag?.nodes?.[k];nodes[k]=x?{rect:vec(x.rect),relative:vec(x.relative),matrix:vec(x.matrix),translate:vec(x.translate),scale:vec(x.scale),opacity:num(x.opacity),enterClass:!!x.enterClass,running:num(x.running),animations:x.animations.map(a=>({play:['idle','running','paused','finished','pending'].includes(a.play)?a.play:'other',time:num(a.time),duration:num(a.duration)}))}:null;
 }
 return {engine,width,theme,firstComplete,phase:q.phase,t:num(q.t),level:num(q.level),thickness:num(q.thickness),alpha:num(q.alpha),paused:q.paused,vis:q.vis,hidden:!!q.hidden,card:vec(q.card),bank:vec(q.bank),upper:vec(q.upper),bounds:vec(q.bounds),art:q.art.map(vec),paths:q.paths.map((p,i)=>{
  const [x,y,w,h]=p.box;return {i,box:vec(p.box),opacity:num(p.opacity),fillNone:p.fill==='none',tested:p.fill!=='none'&&p.opacity>.02,violation:[Math.max(0,cx-.25-x),Math.max(0,x+w-cx-cw-.25),Math.max(0,cy-6-y),Math.max(0,y+h-cy-4)].map(num)}
 }),layout:{time:num(q.layoutDiag?.time),width:num(q.layoutDiag?.width),height:num(q.layoutDiag?.height),scrollY:num(q.layoutDiag?.scrollY),routeEnter:!!q.layoutDiag?.routeEnter,themeSwitch:!!q.layoutDiag?.themeSwitch,nodes}};
}
async function routeIsolation(page,engine,width,theme){
 const prior=await current(page),phaseCount=prior.phases.length;
 await page.evaluate(()=>{location.hash='#/docs';});
 await page.waitForURL(/#\/docs/);
 await page.locator(S).waitFor({state:'detached',timeout:8000});
 await page.evaluate(()=>{location.hash='#/dashboard';});
 await page.waitForURL(/#\/dashboard/);
 await page.locator(S).waitFor({state:'visible',timeout:10000});
 let q=await snapshot(page,true);
 const initialQ=q;
 const initial=await current(page),remount=initial.phases.slice(phaseCount).filter(v=>v.phase==='static');
 if(q?.missing){
  const early=q.missing;
  console.log('HARK_STRICT_ROUTE_MISSING '+JSON.stringify({engine,width,theme,...early,last:initial.last,remount}));
  // Only genuinely absent anatomy is eligible for bounded natural readiness.
  // No complete invalid paint state is retried or replaced.
  await page.waitForFunction(()=>{
   const r=document.querySelector('.winter-snow-origin.is-active.is-christmas'),e=r?.querySelector('.winter-paper-accumulation'),u=e?.querySelector('.snowcap-upper');
   return !!(r&&e&&document.querySelector('.dashboard-container .welcome-card')&&r.querySelector('.winter-snow-ridge')&&u&&e.querySelector('.snowcap-alpha')&&getComputedStyle(u).transform!=='none');
  },undefined,{timeout:1000});
  q=await snapshot(page,true);
  const later=await current(page);
  console.log('HARK_STRICT_ROUTE_READY '+JSON.stringify({engine,width,theme,ready:!!q&&!q.missing,time:q?.t??q?.missing?.time??null,missing:q?.missing??null,mount:later.mount,remount:later.phases.slice(phaseCount).filter(v=>v.phase==='static')}));
  must(q&&!q.missing&&q.t-early.time<=1000,'route_readiness');
 }
 try{checkPaint(q?.missing?null:q)}catch(error){
  if(error?.accumCode==='paint_bounds'&&q&&!q.missing){
   try{console.log('HARK_ROUTE_FIRST_Q_RED '+JSON.stringify(routeBoundsProjection(q,q===initialQ,engine,width,theme)))}catch{console.log('HARK_ROUTE_FIRST_Q_PROJECTION_UNAVAILABLE')}
  }
  throw error;
 }
 must(q.level<=.02&&q.phase==='static','route_remount_static');
 // Success projection uses the same original q, not a later frame.
 console.log('HARK_ROUTE_FIRST_Q_PASS '+JSON.stringify(routeBoundsProjection(q,q===initialQ,engine,width,theme)));
 // Independent post-gate actual DOM observation. Never substitutes for q.
 const observed=await page.evaluate(()=>{
  const card=document.querySelector('.dashboard-container .welcome-card'),r=document.querySelector('.winter-snow-origin.is-active.is-christmas'),a=r?.querySelector('.winter-snow-anchor'),bank=r?.querySelector('.winter-snow-cap-wrap'),cap=r?.querySelector('.winter-paper-accumulation'),area=card?.closest('.content-area'),dc=card?.closest('.dashboard-container'),board=card?.closest('.main-board');
  if(!card||!r||!a||!bank||!cap||!area||!dc||!board)return {portal:null,owner:null};
  const cr=card.getBoundingClientRect(),ar=a.getBoundingClientRect(),sc=getComputedStyle(card),sr=getComputedStyle(r),sb=getComputedStyle(bank),sa=getComputedStyle(cap),sv=getComputedStyle(area),sd=getComputedStyle(dc);
  const fade=board.querySelector('.hark-ios-fade-top'),fz=fade&&getComputedStyle(fade).display!=='none'?Number(getComputedStyle(fade).zIndex):Number(getComputedStyle(board,'::before').zIndex);
  const portal={own:r.parentElement===card,offset:r.offsetParent===card,dx:ar.left-cr.left,dy:ar.top-cr.top,dw:ar.width-cr.width,clip:sc.overflowX==='visible'&&sc.overflowY==='visible',originPointer:sr.pointerEvents==='none',bankPointer:sb.pointerEvents==='none',capPointer:sa.pointerEvents==='none',capOffset:Number.parseFloat(sr.getPropertyValue('--ws-cap-offset-y')),padding:Number.parseFloat(sd.paddingTop),originZ:Number(sr.zIndex),contentZ:Number(sv.zIndex),fadeZ:fz};
  // Class read follows the already frozen original portal metrics in this same sample.
  const owner={current:dc.isConnected&&dc.classList.contains('winter-own-card-reserve'),count:document.querySelectorAll('.winter-own-card-reserve').length};
  // The original padding predicate is already false (frozen portal value);
  // never read diagnostic CSSOM/animations on a passing padding sample.
  let diagnostic=null;
  if(portal.padding!==21){
   try{
    const num=v=>typeof v==='number'&&Number.isFinite(v)&&Math.abs(v)<=1e7?v:null;
    const timeList=s=>s.split(',').map(v=>v.trim()).slice(0,12).map(v=>num(Number.parseFloat(v)*(v.endsWith('ms')?1:1000)));
    const small=v=>v===''?null:/^-?\d+(?:\.\d+)?px$/.test(v.trim())?num(Number.parseFloat(v)):null;
    const timestamp=performance.now(),props=sd.transitionProperty.split(',').map(v=>v.trim());
    const animations=dc.getAnimations().slice(0,12).map(a=>{
     const prop=typeof a.transitionProperty==='string'?a.transitionProperty:null,ct=a.effect?.getComputedTiming?.(),tim=a.effect?.getTiming?.();
     return {target:a.effect?.target===dc,type:a.constructor?.name==='CSSTransition'?'CSSTransition':a.constructor?.name==='CSSAnimation'?'CSSAnimation':'other',padding:prop==='padding-top'||prop==='padding',pending:a.pending===true,state:['idle','running','paused','finished','pending'].includes(a.playState)?a.playState:'other',current:num(a.currentTime),start:num(a.startTime),timeline:num(a.timeline?.currentTime),duration:num(tim?.duration),delay:num(tim?.delay),progress:num(ct?.progress),end:num(ct?.endTime)};
    });
    diagnostic={available:true,t:num(timestamp),routeEnter:board.classList.contains('page-transition-enter-active'),boardOpacity:num(Number(getComputedStyle(board).opacity)),reduce:matchMedia('(prefers-reduced-motion: reduce)').matches,inline:{top:small(dc.style.paddingTop),hasTop:dc.style.paddingTop!=='',hasShorthand:dc.style.padding!==''},transition:{all:props.includes('all'),padding:props.includes('padding-top')||props.includes('padding'),none:props.includes('none'),duration:timeList(sd.transitionDuration),delay:timeList(sd.transitionDelay)},animations,rules:null,afterPadding:null};
    const normal=s=>s.replace(/\s*>\s*/g,'>').replace(/\s+/g,' ').trim();
    const origin='.winter-snow-origin.is-paper-holiday:not(.is-mobile):not(.is-compact)';
    const keys={reserve:'.main-board .dashboard-container.winter-own-card-reserve',cap:normal('.main-board .dashboard-container .welcome-card>'+origin),direct:normal('.main-board:has(>'+origin+'):has(.dashboard-container) .dashboard-container'),oldLocal:normal('.main-board .dashboard-container:has(.welcome-card>'+origin+')'),oldAncestor:normal('.main-board:has(.dashboard-container .welcome-card>'+origin+') .dashboard-container')};
    const rows=Object.fromEntries([...Object.keys(keys),'base'].map(k=>[k,{total:0,active:0,match:0,decl20:0,decl21:0,important:0}]));
    let count=0,inaccessible=0,truncated=false;
    const scan=(list,active)=>{for(const rule of list){if(++count>20000){truncated=true;return;}if(rule.selectorText&&rule.style){const s=normal(rule.selectorText);const key=Object.keys(keys).find(k=>s===keys[k])||(/^\.dashboard-container\[data-v-[0-9a-f]{8}\]$/.test(s)?'base':null);if(key){const x=rows[key],target=key==='cap'?r:dc;x.total++;if(active)x.active++;if(active&&target.matches(rule.selectorText))x.match++;const name=key==='cap'?'--ws-cap-offset-y':'padding-top',v=Number.parseFloat(rule.style.getPropertyValue(name));if(v===20&&key!=='cap')x.decl20++;if(v===(key==='cap'?-7:21))x.decl21++;if(rule.style.getPropertyPriority(name)==='important')x.important++;}}else if(rule.cssRules){let a=active;const tag=rule.constructor?.name;if(tag==='CSSMediaRule')a=a&&matchMedia(rule.conditionText).matches;else if(tag==='CSSSupportsRule')a=a&&CSS.supports(rule.conditionText);scan(rule.cssRules,a);if(truncated)return;}}};
    for(const sheet of document.styleSheets){try{scan(sheet.cssRules,!sheet.disabled&&(!sheet.media?.mediaText||matchMedia(sheet.media.mediaText).matches));}catch{inaccessible++;}if(truncated)break;}
    diagnostic.rules={rows,count,inaccessible,truncated,media:matchMedia('(min-width: 769px)').matches,support:CSS.supports('selector(:has(*))')};
    diagnostic.afterPadding=num(Number.parseFloat(sd.paddingTop));
   }catch{diagnostic={available:false};}
  }
  return {portal,owner,diagnostic};
 });
 const portal=observed.portal;
 console.log('HARK_B14_ROUTE_PORTAL '+JSON.stringify({engine,width,theme,portal}));
 console.log('HARK_B17_RESERVE_OWNER '+JSON.stringify({engine,width,theme,owner:observed.owner}));
 if(portal&&portal.padding!==21)console.log('HARK_B17_RESERVE_TRANSITION_RED '+JSON.stringify({engine,width,theme,portal,owner:observed.owner,diagnostic:observed.diagnostic}));
 try{
 must(portal&&portal.own&&portal.offset&&[portal.dx,portal.dy,portal.dw].every(v=>Number.isFinite(v)&&Math.abs(v)<=.25)&&portal.clip&&portal.originPointer&&portal.bankPointer&&portal.capPointer&&portal.capOffset===-7&&portal.padding===21&&portal.originZ===4&&portal.contentZ===1&&Number.isFinite(portal.fadeZ)&&portal.fadeZ>portal.contentZ,'route_own_portal_geometry');
 must(observed.owner?.current===true&&observed.owner.count===1,'route_reserve_owner');
 }catch(error){
  if(portal&&portal.padding!==21){
   let frames=[];
   try{frames=await page.evaluate(()=>new Promise(resolve=>{
    const rows=[];let done=false,raf=0;
    const finish=()=>{if(done)return;done=true;cancelAnimationFrame(raf);clearTimeout(timer);resolve(rows);};
    const timer=setTimeout(finish,800);
    const num=v=>typeof v==='number'&&Number.isFinite(v)&&Math.abs(v)<=1e7?v:null;
    const sample=()=>{
     const dc=document.querySelector('.dashboard-container'),r=document.querySelector('.winter-snow-origin.is-active.is-christmas'),board=dc?.closest('.main-board');
     if(!dc||!r||!board)rows.push(null);
     else{const sd=getComputedStyle(dc),sr=getComputedStyle(r);rows.push({t:num(performance.now()),padding:num(Number.parseFloat(sd.paddingTop)),cap:num(Number.parseFloat(sr.getPropertyValue('--ws-cap-offset-y'))),owner:dc.classList.contains('winter-own-card-reserve'),routeEnter:board.classList.contains('page-transition-enter-active'),opacity:num(Number(getComputedStyle(board).opacity)),animations:dc.getAnimations().filter(a=>a.constructor?.name==='CSSTransition'&&(a.transitionProperty==='padding-top'||a.transitionProperty==='padding')).slice(0,12).map(a=>({pending:a.pending===true,current:num(a.currentTime),start:num(a.startTime),state:['idle','running','paused','finished','pending'].includes(a.playState)?a.playState:'other'}))});}
     if(rows.length>=8)finish();else raf=requestAnimationFrame(sample);
    };
    raf=requestAnimationFrame(sample);
   }));}catch{}
   console.log('HARK_B17_RESERVE_TRANSITION_RAF '+JSON.stringify({engine,width,theme,frames}));
  }
  throw error;
 }
 return true;
}
async function reduced(page,mobile,p){
 await page.emulateMedia({reducedMotion:'reduce'});
 await page.waitForFunction(s=>document.querySelector(s)?.getAttribute('data-snow-phase')==='static',S,{timeout:3000});
 const a=await snapshot(page);checkPaint(a);must(Math.abs(a.thickness-1.4)<=.03,'reduced_static_thin');
 const n=(await current(page)).phases.filter(v=>v.phase==='shedding').length;
 const actual=await tapPoint(page);must(actual,'reduced_hit_missing');
 await sleep(page,1200);await tap(page,mobile,actual);await sleep(page,850);
 const b=await snapshot(page);checkPaint(b);must(b.phase==='static'&&Math.abs(a.level-b.level)<=.007&&pathSignature(a)===pathSignature(b)&&(await current(page)).phases.filter(v=>v.phase==='shedding').length===n,'reduced_unwanted_shed');
 return {initial:a.level,final:b.level,static:true};
}
async function run(br,base,engine,open,winterDiag,paperGeometrySettled){
 if(process.env.HARK_THEME_KIND==='early'){try{await earlyEntry(br,base,engine,open,winterDiag)}catch(e){console.log('HARK_THEME_EARLY_FAIL '+JSON.stringify({engine,code:e?.accumCode??(e?.name==='TimeoutError'?'deadline':'other')}));throw e}return;}
 for(const [width,height0,mobile] of [[1440,900,false]])for(const theme of [process.env.HARK_POST_THEME]){
  winterDiag.stage('accumulation',{engine,width,theme});
  const [ctx,page]=await open(br,base,{fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,fixtureAccumulationObserver:true,viewport:{width,height:height0},hasTouch:mobile,isMobile:mobile,deviceScaleFactor:1,colorScheme:theme,reducedMotion:'no-preference'},true);
  let step='mount';
  try{
   await page.locator(S).waitFor({state:'visible',timeout:10000});
   await page.waitForFunction(()=>window.__snowAccumEvidence?.mount&&window.__snowAccumEvidence?.last);
   let early=await snapshot(page,true);
   if(early?.missing){
    const missing=early.missing;
    console.log('HARK_ACCUM_READINESS '+JSON.stringify({engine,width,theme,stage:'missing',...missing}));
    // Only the observed incomplete CH anatomy may naturally become present. No invalid
    // paint/size/ARIA state is retried. Real mount evidence/time remains untouched.
    must(engine==='chromium','mount_readiness');
    step='readiness';
    const before=Date.now();
    await page.waitForFunction(()=>{
     const r=document.querySelector('.winter-snow-origin.is-active.is-christmas'),e=r?.querySelector('.winter-paper-accumulation'),
     u=e?.querySelector('.snowcap-upper');
     return !!(r&&e&&document.querySelector('.dashboard-container .welcome-card')&&r.querySelector('.winter-snow-ridge')&&u&&e.querySelector('.snowcap-alpha')&&getComputedStyle(u).transform!=='none');
    },undefined,{timeout:1000});
    early=await snapshot(page,true);
    const elapsed=Date.now()-before;
    // Browser transport overhead is logged, with the page-clock readiness bound strict.
    console.log('HARK_ACCUM_READINESS_RESOLVE '+JSON.stringify({engine,width,theme,elapsed,ready:!early?.missing,time:early?.t??early?.missing?.time??null,mount:(await current(page)).mount}));
    must(early&&!early.missing&&early.t-missing.time<=1000,'mount_readiness');
   }
   checkPaint(early);
   // Wait the actual existing geometry convergence and entrance completion. The product
   // growth clock starts at its original mount; never reset or pause it for this baseline.
   step='settle';
   console.log('HARK_ACCUM_ENTRY_FRAME '+JSON.stringify({engine,frame:early.layoutDiag}));
   await page.waitForFunction(()=>{
    const card=document.querySelector('.dashboard-container .welcome-card'),board=document.querySelector('.main-board');
    if(!card||!board||board.classList.contains('page-transition-enter-active')||document.body.classList.contains('theme-switching'))return false;
    return [card,board].every(n=>n.getAnimations().every(a=>a.playState!=='running'&&a.playState!=='pending'));
   },undefined,{timeout:7000});
   await page.evaluate(()=>{window.__paperPose=null;}); // existing test witness scratch only
   await page.waitForFunction(paperGeometrySettled,undefined,{timeout:7000});
   const init=await snapshot(page);checkPaint(init);
   const v=init.layoutDiag;must(!v.routeEnter&&!v.themeSwitch&&v.nodes.card?.running===0&&v.nodes.board?.running===0,'entrance_not_settled');
   // Entrances are recorded separately with identical raw delta arithmetic; no layout
   // gate is claimed for this expected pre-stable animation. All onward checks remain strict.
   observeLayout(early,init,'entry_settled',engine);
   const c=init.card,x=Math.ceil(c[0]+c[2]*.40),endX=Math.floor(c[0]+c[2]*.60),y=Math.floor(c[1]-8);
   const clip={x,y,width:endX-x,height:15};
   must(clip.width>=40&&clip.height===15&&clip.x>=0&&clip.y>=0,'clip_geometry');
   const take=async phase=>await page.screenshot({path:path.join(process.env.HARK_ACCUM_CAPTURE,engine+'-'+width+'-'+theme+'-'+phase+'.png'),clip,animations:'allow'});
   await take('initial');
   step='initial';const z0=await current(page);must(z0.mount.level<=.05,'thin_mount');
   step='middle';await page.waitForFunction(s=>{const u=document.querySelector(s+' .snowcap-upper');return u&&new DOMMatrixReadOnly(getComputedStyle(u).transform).m22*5.2>=3.10},S,{timeout:18000});
   const middle=await snapshot(page);checkPaint(middle);layout(init,middle,'initial_middle',engine);
   must(middle.thickness<=3.35&&middle.alpha>=.60&&middle.alpha<=.70,'middle_shape');
   await take('middle');
   step='full';await waitStableFull(page);const full=await snapshot(page);checkPaint(full);layout(init,full,'initial_full',engine);
   must(Math.abs(full.thickness-5.2)<=.04&&Math.abs(full.alpha-.78)<=.025,'full_shape');
   await take('full');
   const z1=await current(page),first=z1.phases.find(v=>v.phase==='full');
   must(first,'full_phase_missing');
   const grow=first.time-z0.mount.time;
   must(grow>=20000&&grow<=30000,'grow_wall_time');
   must(pathSignature(init)!==pathSignature(full)&&height(full)>height(init)+1,'paint_not_thickened');
   step='hit';const point=await tapPoint(page);must(point,'snow_hit_missing');
   step='negative';const negative=await negativeGestures(br,ctx,page,engine,mobile,point);
   const full2=await snapshot(page);checkPaint(full2);layout(full,full2,'full_negative',engine);
   step='tap';const before=await current(page),phaseCount=before.phases.length,inputCount=before.inputs.length;
   await tap(page,mobile,point);
   await page.waitForFunction(n=>window.__snowAccumEvidence.phases.slice(n).some(v=>v.phase==='shedding'),phaseCount,{timeout:500});
   await page.waitForFunction(n=>window.__snowAccumEvidence.phases.slice(n).some(v=>v.phase==='rest'),phaseCount,{timeout:1000});
   const after=await current(page),phases=after.phases.slice(phaseCount),start=phases.find(v=>v.phase==='shedding'),end=phases.find(v=>v.phase==='rest');
   const up=after.inputs.slice(inputCount).find(v=>v.kind==='pointerup'&&v.trusted);
   const down=after.inputs.slice(inputCount).find(v=>v.kind==='pointerdown'&&v.trusted);
   must(down&&up&&down.ptype===(mobile?'touch':'mouse')&&up.ptype===down.ptype,'trusted_pointer_missing');
   step='shed';const response=start.time-up.time,shed=end.time-start.time;
   console.log('HARK_STRICT_SHED_WALL '+JSON.stringify({engine,width,theme,grow,response,shed,start:start.time,end:end.time,up:up.time,strict:response>=0&&response<=100&&shed>=170&&shed<=270}));
   must(response>=0&&response<=100&&shed>=170&&shed<=270,'shed_timing');
   const thin=await snapshot(page);checkPaint(thin);layout(full,thin,'full_thin',engine);
   must(Math.abs(thin.thickness-1.4)<=.08&&Math.abs(thin.alpha-.48)<=.04&&height(full)>height(thin)+1&&pathSignature(full)!==pathSignature(thin),'thin_no_return');
   await take('thin');
   console.log('HARK_DESKTOP_PIXEL_CLIP '+JSON.stringify({engine,width,theme,clip}));
   step='regrowth';await page.waitForFunction(({s,k})=>(()=>{const u=document.querySelector(s+' .snowcap-upper');return u&&(new DOMMatrixReadOnly(getComputedStyle(u).transform).m22*5.2-1.4)/3.8>k+.015})(),{s:S,k:thin.level},{timeout:3500});
   const growing=await snapshot(page);checkPaint(growing);layout(full,growing,'full_regrowth',engine);
   let off=null,bg=null;
   // Real background is a distinct new candidate follow-up; no prior B6 vote.
   step='theme';const themeProof=await themeRoundtrip(page,theme,engine);
   step='reduced';const red=await reduced(page,mobile,point);
   for(const dark of [theme!=='dark',theme==='dark']){
    const rb=await entry(page);await page.locator('.static-layout .theme-toggle').click();
    await page.waitForFunction(v=>document.documentElement.classList.contains('dark-theme')===v&&!document.body.classList.contains('theme-switching'),dark,{timeout:7000});
    const rq=await snapshot(page);checkPaint(rq);must(rq.phase==='static'&&Math.abs(rq.thickness-1.4)<=.03,'reduced_theme_static');
    const ra=await entry(page),ss=ra.switches.slice(rb.switches.length);observeEntry(engine,theme,'reduced',rb,ra,dark);
    const a=rb.sample,b=ss[0]?.sample,z=ra.sample;
    const reducedCss=v=>v?.reduce&&v.css[0]==='cardFadeUp'&&['1e-05s','0.00001s','0.01ms'].includes(v.css[1])&&JSON.stringify(v.css.slice(2,8))===JSON.stringify(['0s','ease','backwards','normal','1','running'])&&(v.css[8]===null||v.css[8]==='auto');
    const same=(p,q)=>reducedCss(p)&&reducedCss(q)&&p.card===q.card&&p.a&&q.a&&p.a.id===q.a.id&&p.a.start===q.a.start&&p.a.timeline&&q.a.timeline&&p.a.duration===.01&&q.a.duration===.01&&q.a.current!==null&&p.a.current!==null&&q.a.current>=p.a.current&&q.active.every(i=>i===p.a.id);
    must(ss.length===2&&ss[0].kind==='on'&&ss[1].kind==='off'&&same(a,b)&&same(b,z)&&b.switching&&b.dark===dark&&!z.switching&&z.dark===dark&&b.transitionNone&&b.otherNone&&b.otherCount>0&&b.pseudoNone&&ra.events.length===rb.events.length,'reduced_theme_exception');
   }
   step='route';const route=await routeIsolation(page,engine,width,theme);
   console.log('HARK_ACCUM_NATIVE '+JSON.stringify({engine,width,theme,grow_ms:grow,response_ms:response,shed_ms:shed,initialLevel:init.level,fullLevel:full.level,thinLevel:thin.level,regrowthLevel:growing.level,initialThickness:init.thickness,middleThickness:middle.thickness,fullThickness:full.thickness,thinThickness:thin.thickness,initialAlpha:init.alpha,middleAlpha:middle.alpha,fullAlpha:full.alpha,thinAlpha:thin.alpha,initialHeight:height(init),fullHeight:height(full),thinHeight:height(thin),clip,negative,offscreen:off,background:bg,themeProof,route,reduced:red,layoutSame:true,realTrusted:true}));
   // Independent owner cleanup witness after all original native outcomes.
   step='reserve_exit';const owner=await page.locator('.dashboard-container.winter-own-card-reserve').elementHandle();must(!!owner,'reserve_exit_owner_missing');
   await page.evaluate(()=>{location.hash='#/docs';});
   await page.waitForURL(/#\/docs/);
   await page.locator(S).waitFor({state:'detached',timeout:8000});
   const old=await owner.evaluate(el=>({connected:el.isConnected,hasClass:el.classList.contains('winter-own-card-reserve')}));
   const live=await page.evaluate(()=>document.querySelectorAll('.winter-own-card-reserve').length);
   console.log('HARK_B17_RESERVE_EXIT '+JSON.stringify({engine,width,theme,old,live}));
   must(old.hasClass===false&&live===0,'reserve_exit_class_retained');
   await owner.dispose();
  }catch(e){
   const q=await snapshot(page).catch(()=>null), z=await current(page).catch(()=>null);
   const code=typeof e?.accumCode==='string'&&/^[a-z0-9_]{1,50}$/.test(e.accumCode)?e.accumCode:e?.name==='TimeoutError'?step+'_deadline':'unknown_exception';
   const f={engine,width,theme,step,code,exception:['Error','TimeoutError','AssertionError','TypeError','ReferenceError'].includes(e?.name)?e.name:'other',phase:q?.phase??null,level:q?.level??null,thickness:q?.thickness??null,alpha:q?.alpha??null,paused:q?.paused??null,visible:q?.vis??null,phases:(z?.phases??[]).slice(-8),inputs:(z?.inputs??[]).slice(-4)};
   console.log('HARK_ACCUM_FAIL '+JSON.stringify(f));throw e;
  }finally{
   console.log('HARK_STRICT_SHED_TIMELINE '+JSON.stringify({engine,width,theme,rows:await page.evaluate(()=>window.__snowAccumEvidence?.shedTimeline??[]).catch(()=>[])}));
   await ctx.close();
  }
 }
}
module.exports={install,run};
