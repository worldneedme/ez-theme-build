'use strict';
function makeEarly(){
function must(value,code){if(!value){const e=new Error(code);e.name='AssertionError';e.accumCode=code;throw e;}}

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
 F.readyEvidence=[];F.arm=[];F.firstCard=null;F.firstAnim=null;F.themeInputs=[];F.predicates=[];F.eventPredicates=[];F.finalGate=[];
 const armed=new WeakSet();
 const points=[[.5,.5],[.25,.5],[.75,.5],[.5,.25],[.5,.75],[.25,.25],[.75,.25],[.25,.75],[.75,.75]];
 const inspect=card=>{
  const btn=document.querySelector('.static-layout .theme-toggle'),active=card?.getAnimations().filter(a=>a.animationName==='cardFadeUp')??[],a=active[0];
  if(card&&id(cards,card)===F.firstCard&&!F.firstAnim&&active.length===1)F.firstAnim=a;
  const same=!!a&&a===F.firstAnim&&active.length===1,route=location.hash.startsWith('#/dashboard'),cardSame=!!card&&id(cards,card)===F.firstCard;
  const r=btn?.getBoundingClientRect(),css=btn?getComputedStyle(btn):null,rect=r?[r.x,r.y,r.width,r.height]:null;
  const connected=!!btn?.isConnected,enabled=!!btn&&!btn.matches(':disabled,[aria-disabled="true"]'),visible=!!css&&css.visibility==='visible'&&css.display!=='none'&&Number(css.opacity)>0,pe=!!css&&css.pointerEvents!=='none';
  const shape=!!r&&r.width>0&&r.height>0;
  const candidates=shape?points.map(([x,y])=>{const px=r.x+r.width*x,py=r.y+r.height*y,inside=px>=0&&py>=0&&px<innerWidth&&py<innerHeight,hit=inside?document.elementFromPoint(px,py):null;return {x:px,y:py,inside,hit:!!hit&&btn.contains(hit),toast:!!hit?.closest('.toast')};}):[];
  const toasts=[...document.querySelectorAll('.toast')].slice(0,20).filter(n=>{const t=n.getBoundingClientRect(),s=getComputedStyle(n);return t.width>0&&t.height>0&&s.visibility==='visible'&&s.display!=='none'&&Number(s.opacity)>0&&!!r&&t.left<r.right&&t.right>r.left&&t.top<r.bottom&&t.bottom>r.top}).length;
  const start=num(a?.startTime),current=num(a?.currentTime),running=a?.playState==='running',age=current!==null&&current>=0&&current<350,duration=num(a?.effect?.getTiming()?.duration),chosen=candidates.findIndex(v=>v.inside&&v.hit);
  const authenticToast=[...document.querySelectorAll('.toast')].filter(n=>{const t=n.getBoundingClientRect(),s=getComputedStyle(n);return t.width>0&&t.height>0&&s.visibility==='visible'&&s.display!=='none'&&Number(s.opacity)>0}).length;
  const result={authenticToast,t:performance.now(),timeline:num(document.timeline.currentTime),card:card?id(cards,card):null,id:a?id(ids,a):null,active:active.length,start,current,duration,state:a?.playState??null,pending:a?!!a.pending:null,route,cardSame,same,running,age,startFinite:start!==null,button:!!btn,connected,enabled,visible,pe,shape,rect,toastOverlap:toasts,candidates,chosen};
  return {result,a,eligible:route&&cardSame&&same&&running&&age&&start!==null&&duration===350&&connected&&enabled&&visible&&pe&&shape&&chosen>=0&&authenticToast>=1&&toasts===0};
 };
 const notifyFirst=(result,a,eligible,card,source)=>{
  if(!eligible||F.targetArmed||typeof window.__ezNativeEarlyBridge!=='function'||F.events.some(e=>e.card===F.firstCard&&['animationend','animationcancel'].includes(e.kind)))return;
  if(document.querySelector('.dashboard-container .welcome-card')!==card)return;
  refs.set(card,a);
  const sample=snap(),point=result.candidates[result.chosen],btn=document.querySelector('.static-layout .theme-toggle');
  const stillHit=!!point&&!!btn?.contains(document.elementFromPoint(point.x,point.y));
  const accepted=!!sample?.a&&sample.card===F.firstCard&&sample.a.id===id(ids,a)&&a===F.firstAnim&&sample.a.current!==null&&sample.a.current>=0&&sample.a.current<350&&sample.a.start!==null&&sample.a.state==='running'&&stillHit;
  if(F.finalGate.length<25)F.finalGate.push({source,t:performance.now(),card:sample?.card??null,id:sample?.a?.id??null,start:sample?.a?.start??null,current:sample?.a?.current??null,state:sample?.a?.state??null,stillHit,accepted});
  if(!accepted)return;
  F.targetArmed=true;F.chosen=result;F.bindingSource=source;
  F.bindingBefore={sample,events:[...F.events],switches:[...F.switches]};
  F.bindingInputCount=F.themeInputs.length;
  const payload={x:point.x,y:point.y,card:sample.card,id:sample.a.id,t:sample.t,age:sample.a.current,start:sample.a.start,notify:performance.now()};
  F.bindingPayload=payload;
  // No click in page JavaScript. The binding only sends one tiny read-only
  // observation to the preconfigured native mouse driver.
  void window.__ezNativeEarlyBridge(payload).catch(()=>{F.bindingRejected=true});
 };
 const watchedReady=new WeakSet();
 const observeReady=(card,a)=>{
  if(!a||a!==F.firstAnim||id(cards,card)!==F.firstCard||watchedReady.has(a))return;
  watchedReady.add(a);
  a.ready.then(()=>{
   const {result,a:actual,eligible}=inspect(card);
   F.readyEvidence.push({kind:'resolved',t:performance.now(),same:actual===a,start:result.start,current:result.current,state:result.state,pending:result.pending,eligible:!!eligible,armed:!!F.targetArmed});
   if(actual===a)notifyFirst(result,actual,eligible,card,'animationready');
  },()=>{F.readyEvidence.push({kind:'rejected',t:performance.now(),same:a===F.firstAnim,start:num(a.startTime),current:num(a.currentTime),state:a.playState,pending:!!a.pending,eligible:false,armed:!!F.targetArmed})});
 };
 const capture=(card,kind,frame)=>{
  if(!card?.isConnected||F.arm.length>=25)return;
  const {result,a,eligible}=inspect(card);if(a&&a===F.firstAnim)refs.set(card,a);
  F.arm.push({kind,frame,t:result.t,card:result.card,active:result.active,a:a?{id:result.id,start:result.start,current:result.current,state:result.state}:null});
  F.predicates.push({...result,kind,frame});observeReady(card,a);
  notifyFirst(result,a,eligible,card,kind);
 };
 const arm=card=>{
  if(!card||!card.classList.contains('card-animate')||armed.has(card))return;
  armed.add(card);
  if(!F.firstCard)F.firstCard=id(cards,card);
  if(id(cards,card)!==F.firstCard){
   let frame=0;const retain=()=>{if(!card.isConnected)return;const active=card.getAnimations().filter(a=>a.animationName==='cardFadeUp');if(active.length===1){refs.set(card,active[0]);return;}if(++frame<=12&&!F.events.some(e=>e.card===id(cards,card)&&['animationend','animationcancel'].includes(e.kind)))requestAnimationFrame(retain)};retain();return;
  }
  capture(card,'attach',0);
  let frame=0;const tick=()=>{
   if(!card.isConnected||++frame>24||F.events.some(e=>e.card===F.firstCard&&['animationend','animationcancel'].includes(e.kind)))return;
   capture(card,'raf',frame);
   const last=F.predicates.at(-1);
   if(last?.same&&last.current!==null&&last.current>=350)return;
   requestAnimationFrame(tick);
  };requestAnimationFrame(tick);
 };
 new MutationObserver(records=>{
  for(const r of records){
   if(r.type==='attributes'&&r.target.matches?.('.dashboard-container .welcome-card'))arm(r.target);
   if(r.type==='childList')for(const n of r.addedNodes)if(n.nodeType===1){if(n.matches?.('.dashboard-container .welcome-card'))arm(n);arm(n.querySelector?.('.dashboard-container .welcome-card'));if(n.matches?.('.welcome-card')&&n.closest('.dashboard-container'))arm(n);}
  }
 }).observe(document,{subtree:true,childList:true,attributes:true,attributeFilter:['class']});
 for(const kind of ['pointerdown','pointerup','click'])document.addEventListener(kind,e=>{
  if(F.themeInputs.length>=48)return;
  const btn=document.querySelector('.static-layout .theme-toggle'),card=document.querySelector('.dashboard-container .welcome-card'),a=card?.getAnimations().find(x=>x.animationName==='cardFadeUp')||refs.get(card);
  if(!F.targetArmed)return;
  F.themeInputs.push({kind,t:performance.now(),trusted:e.isTrusted,target:!!btn&&e.composedPath().includes(btn),card:card?id(cards,card):null,id:a?id(ids,a):null,current:num(a?.currentTime),state:a?.playState??null,button:e.button,ptype:e.pointerType??'',x:e.clientX,y:e.clientY,focus:document.hasFocus(),visible:!document.hidden&&document.visibilityState==='visible',dark:document.documentElement.classList.contains('dark-theme'),switching:document.body?.classList.contains('theme-switching')??false});
 },{capture:true,passive:true});

 for(const kind of ['animationstart','animationend','animationcancel'])document.addEventListener(kind,e=>{
  if(e.animationName!=='cardFadeUp'||!e.target?.matches?.('.dashboard-container .welcome-card')||e.pseudoElement||F.events.length>=48)return;
  const t=performance.now(),card=e.target,cardId=id(cards,card),sample=snap();
  F.events.push({kind,t,trusted:e.isTrusted,elapsed:e.elapsedTime,card:cardId,sample});
  // A real trusted animation event can be delivered between sparse rAFs.
  // Only the already witnessed first card/object is eligible; no new card,
  // no synthetic event and no change to the animation or clock.
  if(cardId!==F.firstCard||F.eventPredicates.length>=12)return;
  const {result,a,eligible}=inspect(card),was=!!F.targetArmed;observeReady(card,a);
  const eventEligible=e.isTrusted&&kind==='animationstart'&&eligible&&!was;
  if(eventEligible)notifyFirst(result,a,true,card,'animationstart');
  F.eventPredicates.push({kind,t,trusted:e.isTrusted,elapsed:e.elapsedTime,card:cardId,
   sampleId:sample?.a?.id??null,sampleStart:sample?.a?.start??null,sampleCurrent:sample?.a?.current??null,sampleState:sample?.a?.state??null,
   observed:result,eligible:eventEligible,alreadyArmed:was,notified:!was&&!!F.targetArmed});
 },{capture:true,passive:true});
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

function snapshotNow(diagnose=false){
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

function cssExact(s){return s&&JSON.stringify(s.css.slice(0,8))===JSON.stringify(['cardFadeUp','0.35s','0s','ease','backwards','normal','1','running'])&&(s.css[8]===null||s.css[8]==='auto');}
function identical(a,b,early=false){return a&&b&&a.card===b.card&&cssExact(a)&&cssExact(b)&&a.a&&b.a&&a.a.id===b.a.id&&a.a.start===b.a.start&&a.a.timeline&&b.a.timeline&&a.a.duration===350&&b.a.duration===350&&(a.a.current===null?b.a.current===null:b.a.current!==null&&b.a.current>=a.a.current)&&a.active.every(i=>i===a.a.id)&&b.active.every(i=>i===b.a.id)&&(!early||(a.a.state==='running'&&b.a.state==='running'&&a.a.current>=0&&a.a.current<350&&b.a.current>=a.a.current&&b.a.current<350));}
function eventsOnce(v,id){const e=v.events.filter(x=>x.card===id);return e.filter(x=>x.kind==='animationstart'&&x.trusted).length===1&&e.filter(x=>x.kind==='animationend'&&x.trusted&&Math.abs(x.elapsed-.35)<.001).length===1&&!e.some(x=>x.kind==='animationcancel');}
function checkSwitch(before,after,dark,early){
 const a=before.sample,b=after.sample,ss=after.switches.slice(before.switches.length),d=ss[0]?.sample;
 must(ss.length===2&&ss[0].kind==='on'&&ss[1].kind==='off'&&identical(a,d,early)&&identical(d,b)&&d.switching&&d.dark===dark&&!b.switching&&b.dark===dark&&d.otherCount>0&&d.otherNone&&d.pseudoNone&&d.transitionNone,'theme_animation_identity');
}

const entry=()=>{const e=window.__entryProof;return {sample:e?.snap()??null,events:e?.events??[],switches:e?.switches??[]}};
const send=(kind,value)=>fetch('/__early_report',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({kind,value}),keepalive:false}).then(r=>{if(!r.ok)throw Error('early_report')});
window.__ezNativeEarlyBridge=payload=>send('target',payload);
install();
let first=null;const F=window.__entryProof;
const safe=()=>({chosen:F.chosen??null,rows:F.predicates??[],eventPredicates:F.eventPredicates??[],finalGate:F.finalGate??[],ready:F.readyEvidence??[],terminal:(F.events??[]).filter(e=>e.card===F.firstCard&&['animationend','animationcancel'].includes(e.kind)).map(e=>({kind:e.kind,t:e.t,trusted:e.trusted,elapsed:e.elapsed,id:e.sample?.a?.id??null,start:e.sample?.a?.start??null,current:e.sample?.a?.current??null}))});
const commit=()=>{
 if(first||!F.targetArmed||!document.documentElement.classList.contains('dark-theme')||document.body.classList.contains('theme-switching'))return;
 // Actual first eligible theme-off DOM snapshot. Never retry a complete invalid q.
 const q=snapshotNow();let fault=null;try{checkPaint(q)}catch(e){fault=e}
 const before=F.bindingBefore,a=before?.sample,after=entry(),payload=F.bindingPayload,inputs=F.themeInputs.slice(F.bindingInputCount);
 let code=null;try{
  must(payload&&cssExact(a)&&a.a?.state==='running'&&a.a.id===payload.id&&a.card===payload.card&&a.a.current===payload.age&&a.a.current>=0&&a.a.current<350,'early_entry_running');
  if(fault)throw fault;checkSwitch(before,after,true,true);
  must(inputs.length===3&&inputs.map(v=>v.kind).join(',')==='pointerdown,pointerup,click'&&inputs.every(v=>v.trusted&&v.target&&v.card===a.card&&v.id===a.a.id&&v.button===0&&v.focus&&v.visible&&Math.abs(v.x-payload.x)<=1&&Math.abs(v.y-payload.y)<=1&&v.current!==null&&v.current>=a.a.current&&v.current<350&&v.state==='running')&&inputs[0].t>=a.t&&inputs[1].t<=after.switches[before.switches.length].sample.t,'early_trusted');
  const btn=document.querySelector('.static-layout .theme-toggle');
  must(document.documentElement.dataset.theme==='dark'&&btn?.getAttribute('aria-pressed')==='true','theme_commit_identity');
 }catch(e){code=e.accumCode??'guard'}
 first={pass:!code,code,before,after,inputs,payload,source:F.bindingSource,actualDark:true,actualSwitching:false,actualDataset:document.documentElement.dataset.theme==='dark',actualAria:document.querySelector('.static-layout .theme-toggle')?.getAttribute('aria-pressed')==='true',t:performance.now(),visible:document.visibilityState==='visible'&&!document.hidden,focus:document.hasFocus(),paint:!fault};
 void send('first',first).catch(()=>{F.bindingRejected=true});
};
new MutationObserver(commit).observe(document,{subtree:true,attributes:true,attributeFilter:['class']});
return {status:()=>{const state=entry();const firstCard=first?.before?.sample?.card??null;return {same:!!window.opener&&!window.opener.closed&&window.opener.location.origin===location.origin,visible:document.visibilityState==='visible'&&!document.hidden,focus:document.hasFocus(),viewport:[innerWidth,innerHeight,devicePixelRatio],route:location.hash.startsWith('#/docs')?'docs':location.hash.startsWith('#/dashboard')?'dashboard':'other',cardMissing:!document.querySelector('.dashboard-container .welcome-card'),cardVisible:(()=>{const c=document.querySelector('.dashboard-container .welcome-card');if(!c)return false;const r=c.getBoundingClientRect(),s=getComputedStyle(c);return r.width>0&&r.height>0&&s.visibility==='visible'&&s.display!=='none'})(),first,firstEnded:firstCard!==null&&eventsOnce(state,firstCard),reentry:!!first&&state.sample?.card!==firstCard&&!!state.sample?.a&&state.sample.a.id!==first.before.sample.a.id&&cssExact(state.sample)&&eventsOnce(state,state.sample.card),entry:state,diagnostic:safe(),rejected:!!F.bindingRejected}},
 docs:()=>{location.hash='#/docs';return true}, dashboard:()=>{location.hash='#/dashboard';return true}};
}

let A=null,passive=null,early=null;
const send=(row)=>fetch('/__report',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(row),keepalive:true}).catch(()=>{});
const same=()=>!!A&&!A.closed&&A.location.origin===location.origin&&A.opener===window;
function makePassive(A,B){
let observed=null,mo=null,lastPhase=null,mount=null,phases=[],inputs=[],visibility=[],move=null,paperPose=null,settled=false;
const same=()=>!!A&&!A.closed&&A.location.origin===B.location.origin&&A.opener===B;
const box=n=>{if(!n)return null;const r=n.getBoundingClientRect();return [r.x,r.y,r.width,r.height];};
const Q='.winter-snow-origin.is-active.is-christmas',S='.winter-paper-accumulation',exclude='a,button,input,select,textarea,header,nav,dialog,.toast,[role="banner"],[role="alert"],[role="button"],[data-winter-ignore]';
function root(){return A.document.querySelector(Q);}
function shape(){
 const r=root(),e=r?.querySelector(S),card=A.document.querySelector('.dashboard-container .welcome-card'),bank=r?.querySelector('.winter-snow-ridge'),upper=e?.querySelector('.snowcap-upper'),alpha=e?.querySelector('.snowcap-alpha');
 const ready={r:!!r,e:!!e,card:!!card,bank:!!bank,upper:!!upper,alpha:!!alpha,transform:!!upper&&A.getComputedStyle(upper).transform!=='none'};
 if(!Object.values(ready).every(Boolean))return {missing:ready,time:A.performance.now()};
 const thickness=new A.DOMMatrixReadOnly(A.getComputedStyle(upper).transform).m22*5.2;
 const paths=[...e.querySelectorAll('.snowcap-alpha path')].filter(n=>!n.closest('defs,mask,clipPath')).map(n=>{const css=A.getComputedStyle(n);return {box:box(n),opacity:Number(css.opacity),fill:css.fill,d:n.getAttribute('d')||''};});
 const board=A.document.querySelector('.main-board');
 return {phase:e.getAttribute('data-snow-phase'),level:(thickness-1.4)/3.8,thickness,alpha:Number(A.getComputedStyle(alpha).opacity),upper:box(upper),paused:e.getAttribute('data-snow-paused'),t:A.performance.now(),card:box(card),bank:box(bank),art:[...r.querySelectorAll('img.winter-paper-art')].map(box),paths,bounds:box(e),events:A.getComputedStyle(e).pointerEvents,aria:e.getAttribute('aria-hidden'),hidden:A.document.hidden,vis:A.document.visibilityState,capVisible:box(e)[1]+box(e)[3]>0&&box(e)[1]<A.innerHeight,entrance:!!board?.classList.contains('page-transition-enter-active')||A.document.body.classList.contains('theme-switching')||[card,board].some(n=>!n||n.getAnimations().some(a=>a.playState==='running'||a.playState==='pending'))};
}
function phase(){
 const e=root()?.querySelector(S),upper=e?.querySelector('.snowcap-upper');if(!e||!upper||A.getComputedStyle(upper).transform==='none')return;
 const name=e.getAttribute('data-snow-phase'),time=A.performance.now(),level=(new A.DOMMatrixReadOnly(A.getComputedStyle(upper).transform).m22*5.2-1.4)/3.8;
 if(!Number.isFinite(level)||!name)return;
 if(!mount)mount={phase:name,time,level};
 if(lastPhase!==name){lastPhase=name;if(phases.length<80)phases.push({phase:name,time,level});}
}
function actualGeometrySettled(){
 const d=A.document,area=d.querySelector('.winter-snow-origin.is-active .winter-snow-scenery'),anchor=area?.closest('.winter-snow-anchor'),board=area?.closest('.main-board');
 const card=[...d.querySelectorAll('.dashboard-container .welcome-card,.dashboard-container .header-card,.dashboard-container .alert-card')].sort((a,b)=>a.getBoundingClientRect().top-b.getBoundingClientRect().top)[0];
 const reset=()=>{paperPose=null;return false;};
 if(!anchor||!card||area.getBoundingClientRect().width<=220||board?.classList.contains('page-transition-enter-active')||d.body.classList.contains('theme-switching')||[card,board].some(n=>!n||n.getAnimations().some(a=>a.playState==='running'||a.playState==='pending')))return reset();
 const cb=card.getBoundingClientRect(),ab=anchor.getBoundingClientRect();
 if(A.innerWidth>768&&(Math.abs(cb.top-ab.top)>.25||Math.abs(cb.left-ab.left)>.25))return reset();
 const coords=[cb.left,cb.top,ab.left,ab.top,ab.width],old=paperPose,same=old?.area===area&&old.card===card&&old.coords.every((n,i)=>Math.abs(n-coords[i])<.05);
 paperPose={area,card,coords,frames:same?old.frames+1:1,start:same?old.start:A.performance.now()};
 return paperPose.frames>=3&&A.performance.now()-paperPose.start>=32;
}
function attach(){
 if(!same())return false;
 const d=A.document;
 if(observed===d)return !!mo;
 // Must attach before the real login submit and before accumulation mount; never
 // claim a mount time observed after it has happened.
 if(d.querySelector(S)||!d.querySelector('#email')||!d.querySelector('#password'))return false;
 observed=d;lastPhase=null;paperPose=null;settled=false;
 mo=new A.MutationObserver(phase);mo.observe(d,{subtree:true,childList:true,attributes:true,attributeFilter:['data-snow-phase','data-snow-paused']});
 for(const k of ['pointerdown','pointerup','pointercancel','pointermove'])d.addEventListener(k,e=>{
   const row={kind:k,trusted:e.isTrusted,ptype:e.pointerType,time:A.performance.now(),x:e.clientX,y:e.clientY};
   if(k==='pointermove'){move=row;return;}if(inputs.length<100)inputs.push(row);
 },{capture:true,passive:true});
 d.addEventListener('visibilitychange',e=>{if(visibility.length<48)visibility.push({trusted:e.isTrusted,hidden:d.hidden,vis:d.visibilityState,time:A.performance.now(),phase:root()?.querySelector(S)?.getAttribute('data-snow-phase')??null});},{capture:true,passive:true});
 return true;
}
function snapshot(){
 if(!same())return {same:false};
 const d=A.document;return {same:true,attached:observed===d,settled,originMatch:A.location.origin===location.origin,openerMatch:A.opener===B,controlled:!!A.navigator.serviceWorker.controller,webdriver:A.navigator.webdriver===true,route:A.location.hash.startsWith('#/dashboard')?'dashboard':A.location.hash.startsWith('#/login')?'login':'other',searchExact:A.location.search==='?christmas=1',viewport:[A.innerWidth,A.innerHeight,A.devicePixelRatio],outer:[A.screenX,A.screenY,A.outerWidth,A.outerHeight],theme:d.documentElement.classList.contains('dark-theme')?'dark':'light',preferredDark:A.matchMedia('(prefers-color-scheme: dark)').matches,reduced:A.matchMedia('(prefers-reduced-motion: reduce)').matches,focus:d.hasFocus(),actualHidden:d.hidden,actualVisibility:d.visibilityState,login:{email:box(d.querySelector('#email')),password:box(d.querySelector('#password')),submit:box(d.querySelector('button[type=submit]')),active:d.activeElement?.id||''},shape:shape(),mount,phases,inputs:inputs.slice(-16),visibility,move};
}
function target(){
 const el=A.document.querySelector(S),card=A.document.querySelector('.dashboard-container .welcome-card');if(!el||!card)return null;
 const b=card.getBoundingClientRect();
 for(const f of [.48,.53,.42,.57,.62,.36,.68]){
  const x=b.left+b.width*f;for(const dy of [-.7,-1.4,.3,-2.2,-3,1.2,2.2]){
   const y=b.top+dy;if(x<0||y<0||x>=A.innerWidth||y>=A.innerHeight)continue;
   const hit=A.document.elementFromPoint(x,y);if(!hit||hit.closest(exclude))continue;
   const painted=[...el.querySelectorAll('.snowcap-alpha path')].filter(p=>!p.closest('defs,mask,clipPath')).some(p=>{const css=A.getComputedStyle(p);if(css.fill==='none'||Number(css.opacity)<.02||!p.getScreenCTM())return false;return p.isPointInFill(new A.DOMPoint(x,y).matrixTransform(p.getScreenCTM().inverse()));});
   if(painted)return [x,y];
  }
 }return null;
}

 return {attach,snapshot,target};
}
function bindChannel(role,api,realm){
 const stream=new realm.EventSource('/__event_stream?role='+role);
 const report=row=>realm.fetch('/__report',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(row),keepalive:false}).catch(()=>{});
 stream.onmessage=e=>{
  const q=JSON.parse(e.data),vis={hidden:realm.document.hidden,visibility:realm.document.visibilityState,focus:realm.document.hasFocus()};
  if(q.role!==role||!['attach','target','snapshot','early_status','early_docs','early_dashboard'].includes(q.op))return;
  report({kind:'ack',role,id:q.id,vis});
  try{const v=api[q.op]();report({kind:'command',role,id:q.id,value:v,vis});}
  catch(e){report({kind:'command',role,id:q.id,error:'observer_guard',vis});}
 };
 stream.onopen=()=>report({kind:'channel',role});
 return stream;
}
function attach(){
 if(!same()||passive)return false;
 // Construct only the passive observer in the actual A realm before native login.
 // No product script, DOM, clock, visibility API, or event override.
 passive=A.Function('A','B','return ('+makePassive.toString()+')(A,B)')(A,window);
 if(!passive.attach())return false;
 early=A.Function('return ('+makeEarly.toString()+')()')();
 passive.early_status=early.status;passive.early_docs=early.docs;passive.early_dashboard=early.dashboard;
 A.Function('api','realm','return ('+bindChannel.toString()+')("A",api,realm)')(passive,A);
 return true;
}
function snapshot(){return passive?passive.snapshot():{same:same(),attached:false,originMatch:same(),openerMatch:same(),controlled:same()&&!!A.navigator.serviceWorker.controller,webdriver:same()&&A.navigator.webdriver===true,route:same()&&A.location.hash.startsWith('#/login')?'login':'other',searchExact:same()&&A.location.search==='?christmas=1',login:{email:same()&&!!A.document.querySelector('#email'),password:same()&&!!A.document.querySelector('#password'),submit:same()&&!!A.document.querySelector('button[type=submit]')}};}
(async()=>{
 try{
  const t=await (await fetch('/__driver/theme')).json();localStorage.setItem('theme',t.theme);
  await navigator.serviceWorker.register('/__fixture_worker.js',{scope:'/'});
  await navigator.serviceWorker.ready;
  const until=Date.now()+5000;while(!navigator.serviceWorker.controller&&Date.now()<until)await new Promise(r=>setTimeout(r,50));
  if(!navigator.serviceWorker.controller)throw Error('worker_control');
  const probe=await fetch('https://fixture.invalid/__ordinary_probe__',{headers:{'x-fixture-probe':'1'},cache:'no-store'});if(!probe.ok||await probe.text()!=='ordinary-fixture-ok')throw Error('cross_origin_fixture_probe');
  const stream=bindChannel('B',{attach,snapshot,target:()=>passive?.target()},window);
  stream.addEventListener('open',()=>{document.getElementById('open').disabled=false;send({kind:'ready',worker:true,controlled:true,crossOriginProbe:true,webdriver:navigator.webdriver===true});});
  document.getElementById('open').addEventListener('click',e=>{
   if(!e.isTrusted||A)return;
   A=window.open('/?christmas=1#/dashboard','ezordinaryproduct','popup,width=1440,height=900,left=50,top=40');
   send({kind:'open',trusted:e.isTrusted,opened:!!A});
  });
 }catch(e){send({kind:'fail',code:['worker_control','cross_origin_fixture_probe'].includes(e.message)?e.message:'observer_start'});}
})();
