'use strict';
let A=null,passive=null;
const send=(row)=>fetch('/__report',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(row),keepalive:true}).catch(()=>{});
const same=()=>!!A&&!A.closed&&A.location.origin===location.origin&&A.opener===window;
function makePassive(A,B){
let observed=null,mo=null,lastPhase=null,mount=null,phases=[],inputs=[],visibility=[],move=null,paperPose=null,settled=false,burstCount=0,attachmentCount=0;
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
 observed=d;attachmentCount++;lastPhase=null;paperPose=null;settled=false;
 const tick=()=>{if(observed!==A.document)return;if(actualGeometrySettled())settled=true;else A.requestAnimationFrame(tick);};A.requestAnimationFrame(tick);
 mo=new A.MutationObserver(rows=>{phase();for(const r of rows)for(const e of r.addedNodes)if(e.nodeType===1){if(e.matches('.winter-holiday-burst'))burstCount++;burstCount+=e.querySelectorAll('.winter-holiday-burst').length;}});mo.observe(d,{subtree:true,childList:true,attributes:true,attributeFilter:['data-snow-phase','data-snow-paused']});
 for(const k of ['pointerdown','pointerup','pointercancel','pointermove'])d.addEventListener(k,e=>{
   const row={kind:k,trusted:e.isTrusted,ptype:e.pointerType,time:A.performance.now(),x:e.clientX,y:e.clientY};
   if(k==='pointermove'){move=row;return;}if(inputs.length<100)inputs.push(row);
 },{capture:true,passive:true});
 d.addEventListener('visibilitychange',e=>{if(visibility.length<48)visibility.push({trusted:e.isTrusted,hidden:d.hidden,vis:d.visibilityState,time:A.performance.now(),phase:root()?.querySelector(S)?.getAttribute('data-snow-phase')??null});},{capture:true,passive:true});
 return true;
}
function ringProjection(){
 // Read the already-installed actual A document event ring; no new listener.
 const connected=same(),d=connected?A.document:null,identity=!!d&&observed===d&&attachmentCount===1;
 return {documentSame:identity,sameOrigin:connected,attachmentCount,ringCount:visibility.length,ringFull:visibility.length===48,sampleTime:connected?A.performance.now():null,currentHidden:d?d.hidden:null,currentVisibility:d?d.visibilityState:null,currentFocus:d?d.hasFocus():null,events:visibility.map((v,i)=>({seq:i+1,trusted:v.trusted,hidden:v.hidden,visibility:v.vis,time:v.time}))};
}
function calendarTarget(){
 const d=A.document,c=d.querySelector('.dashboard-container .welcome-card');if(!c)return null;const b=c.getBoundingClientRect();
 for(const fx of [.43,.57,.32,.67])for(const fy of [.4,.6,.25]){const x=b.left+b.width*fx,y=b.top+b.height*fy,h=d.elementFromPoint(x,y);if(h&&c.contains(h)&&!h.closest(exclude)&&x>=0&&y>=0&&x<A.innerWidth&&y<A.innerHeight)return [x,y];}return null;
}
function calendarState(){
 const d=A.document,n=new A.Date(),day=[n.getFullYear(),String(n.getMonth()+1).padStart(2,'0'),String(n.getDate()).padStart(2,'0')].join('-'),r=d.querySelector('.winter-snow-origin.is-active'),art=r?.querySelector('.winter-snow-scenery'),sl=art?.querySelector('img.winter-scene-sleigh');
 return {day,wall:A.Date.now(),mono:A.performance.now(),tz:n.getTimezoneOffset(),root:!!r,art:!!art,active:!!r?.classList.contains('is-christmas'),sleigh:!!sl,sleighReady:!!sl&&sl.complete&&sl.naturalWidth>0&&sl.getBoundingClientRect().width>0,stars:art?.querySelectorAll('.winter-paper-star-light').length||0,flakes:r?.querySelectorAll('.winter-fall-flake').length||0,cap:!!r?.querySelector(S),bursts:d.querySelectorAll('.winter-holiday-burst').length,burstCount,toast:[...d.querySelectorAll('.toast')].some(e=>Number(A.getComputedStyle(e).opacity)>.01&&e.getBoundingClientRect().height>0)};
}
function snapshot(){
 if(!same())return {same:false};
 const d=A.document;return {same:true,attached:observed===d,settled,originMatch:A.location.origin===location.origin,openerMatch:A.opener===B,controlled:!!A.navigator.serviceWorker.controller,webdriver:A.navigator.webdriver===true,route:A.location.hash.startsWith('#/dashboard')?'dashboard':A.location.hash.startsWith('#/login')?'login':'other',calendar:calendarState(),searchExact:A.location.pathname==='/__calendar_entry'&&A.location.search==='',viewport:[A.innerWidth,A.innerHeight,A.devicePixelRatio],outer:[A.screenX,A.screenY,A.outerWidth,A.outerHeight],theme:d.documentElement.classList.contains('dark-theme')?'dark':'light',preferredDark:A.matchMedia('(prefers-color-scheme: dark)').matches,reduced:A.matchMedia('(prefers-reduced-motion: reduce)').matches,focus:d.hasFocus(),actualHidden:d.hidden,actualVisibility:d.visibilityState,login:{email:box(d.querySelector('#email')),password:box(d.querySelector('#password')),submit:box(d.querySelector('button[type=submit]')),active:d.activeElement?.id||''},shape:shape(),mount,phases,inputs:inputs.slice(-16),visibility,move};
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

 return {attach,snapshot,target:calendarTarget,ringProjection};
}
function bindChannel(role,api,realm){
 const stream=new realm.EventSource('/__event_stream?role='+role);
 const report=row=>realm.fetch('/__report',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(row),keepalive:row.kind!=='command'}).catch(()=>{});
 const diagBatch=(id,events)=>realm.fetch('/__diag',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(events.map(v=>({id,role,...v})))}).catch(()=>{});
 const diag=(id,stage,data={})=>diagBatch(id,[{stage,t:realm.performance.now(),...data}]);
 const cls=e=>['TypeError','AbortError','NetworkError','QuotaExceededError','SyntaxError','RangeError','SecurityError'].includes(e?.name)?e.name:'OtherError';
 stream.onmessage=e=>{
  const q=JSON.parse(e.data),vis={hidden:realm.document.hidden,visibility:realm.document.visibilityState,focus:realm.document.hasFocus()};
  if(q.role===role&&role==='B'&&q.op==='calendar_ring'){
   // B-only independent title ACK (sterile native capability proven); no A listener/state changes.
   if(!Number.isSafeInteger(q.id)||q.id<=0||q.id>2048)return;
   const st=[{s:'n',p:'n',e:'n',i:'u',f:'u',n:0,h:0,v:0,t:0,ch:'u',cf:'u'},{s:'n',p:'n',e:'n',i:'u',f:'u',n:0,h:0,v:0,t:0,ch:'u',cf:'u'}];
   const us=x=>Number.isFinite(x)&&x>=0&&x<=3600000?Math.round(x*1000):0;
   const bit=x=>typeof x==='boolean'?x?'1':'0':'u';
   const title=()=>{const body=st.map((x,k)=>'_K'+(k+1)+x.s+x.p+x.e+x.i+x.f+'_'+x.n+'_'+x.h+'_'+x.v+'_'+x.t+'_'+x.ch+x.cf).join('');realm.document.title='EZ_RING_ACK_'+q.id+'_R1'+body;};
   title();
   const sample=n=>{const x=st[n-1];x.s='b';title();try{
    const v=api.ring();if(!v)throw Error('identity');
    const events=v.events;const hidden=[...events].reverse().find(e=>e.trusted&&e.hidden&&e.visibility==='hidden');const visible=hidden&&events.find(e=>e.trusted&&!e.hidden&&e.visibility==='visible'&&e.time>=hidden.time);
    const ordered=Array.isArray(events)&&events.length===v.ringCount&&events.every((e,i)=>e.seq===i+1&&Number.isFinite(e.time)&&e.time<=v.sampleTime&&(i===0||e.time>=events[i-1].time));
    x.i=bit(v.documentSame&&v.sameOrigin&&v.attachmentCount===1&&ordered);x.f=bit(v.ringFull);x.n=v.ringCount;x.h=us(hidden?.time);x.v=us(visible?.time);x.t=us(v.sampleTime);x.ch=bit(v.currentHidden);x.cf=bit(v.currentFocus);x.s='o';x.p='p';title();
    let pending;try{pending=realm.fetch('/__report',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({kind:'calendar_ring',role:'B',id:q.id,sample:n,...v}),keepalive:true});}
    catch(e){x.p='e';x.e='t';title();return;}
    pending.then(r=>{x.p=r.ok?'o':'r';title();}).catch(()=>{x.p='e';title();});
   }catch(e){x.s='e';x.e=e?.message==='identity'?'i':e?.name==='SecurityError'?'s':e?.name==='TypeError'?'t':'o';title();}};
   sample(1);realm.setTimeout(()=>sample(2),1800);return;
  }
  if(q.role!==role||!['attach','target','snapshot'].includes(q.op))return;
  report({kind:'ack',role,id:q.id,vis});
  if(!q.diag){try{const v=api[q.op]();report({kind:'command',role,id:q.id,value:v,vis});}catch(e){report({kind:'command',role,id:q.id,error:'observer_guard',vis});}return;}
  // Only the bounded settled/snapshot diagnostic. The actual old report, fields,
  // driver deadline remains unchanged; the current foreground command report
  // uses ordinary fetch; small acknowledgements/channels retain keepalive.
  let started=realm.performance.now();diag(q.id,'snapshot_enter');
  let v,raw,returned,serialized;
  try {
   v=api[q.op]();returned=realm.performance.now();
   raw=JSON.stringify({kind:'command',role,id:q.id,value:v,vis});serialized=realm.performance.now();
  }catch(e){diag(q.id,'snapshot_exception',{class:cls(e),returned:typeof returned==='number'});report({kind:'command',role,id:q.id,error:'observer_guard',vis});return;}
  const fetchStart=realm.performance.now();let pending,dispatchError;
  try{pending=realm.fetch('/__report',{method:'POST',headers:{'content-type':'application/json'},body:raw,keepalive:false});}
  catch(e){dispatchError=e;}
  // The original report is dispatched before byte counting or batched diagnostic
  // traffic; reporting remains independent and cannot satisfy the old command.
  try{
   const bytes=new realm.TextEncoder().encode(raw).byteLength;
   diagBatch(q.id,[{stage:'snapshot_return',t:returned,elapsed:returned-started},{stage:'serialize',t:serialized,elapsed:serialized-returned,bytes},{stage:'fetch_begin',t:fetchStart,t0:fetchStart}]);
   if(dispatchError)diag(q.id,'fetch_reject',{class:cls(dispatchError)});
   else pending.then(res=>diag(q.id,'fetch_resolve',{status:res.status})).catch(e=>diag(q.id,'fetch_reject',{class:cls(e)}));
  }catch(e){diag(q.id,'diagnostic_exception',{class:cls(e)});}

 };
 // A's own browser realm. Passive trusted transitions and bounded actual property
 // reads following a trusted visible event, never a synthesized focus or event.
 if(role==='A'){
  let n=0,m=0,seq=0,hiddenSince=null,timer=null,pollUntil=null,visibleEvent=null;
  const clear=()=>{if(timer!==null){realm.clearTimeout(timer);timer=null;}};
  const poll=()=>{
   timer=null;
   const time=realm.performance.now();
   if(!visibleEvent||pollUntil===null||time>pollUntil||m>=40)return;
   m++;
   const hidden=realm.document.hidden,visibility=realm.document.visibilityState,focus=realm.document.hasFocus();
   report({kind:'foreground_sample',role,seq:++seq,time,visibleSeq:visibleEvent.seq,visibleTime:visibleEvent.time,hidden,visibility,focus});
   if(!hidden&&visibility==='visible'&&time<pollUntil&&m<40)timer=realm.setTimeout(poll,100);
  };
  const foreground=e=>{
   if(!e.isTrusted||n>=48||(e.type!=='visibilitychange'&&e.target!==realm&&e.target!==realm.document))return;
   n++;
   const current={kind:'foreground',role,seq:++seq,event:e.type,trusted:e.isTrusted,time:realm.performance.now(),hidden:realm.document.hidden,visibility:realm.document.visibilityState,focus:realm.document.hasFocus()};
   report(current);
   if(e.type!=='visibilitychange')return;
   if(current.hidden){hiddenSince=current.time;visibleEvent=null;clear();return;}
   if(current.visibility==='visible'&&(pollUntil!==null||(hiddenSince!==null&&current.time-hiddenSince>=1700))){
    clear();visibleEvent={seq:current.seq,time:current.time};
    // Once established, the local diagnostic polling window is never restarted
    // by a visibility flicker. Driver's original 3 s deadline is authoritative.
    if(pollUntil===null)pollUntil=current.time+3000;
    if(current.time<=pollUntil)poll();
   }
  };
  realm.document.addEventListener('visibilitychange',foreground,{capture:true,passive:true});
  realm.addEventListener('focus',foreground,{capture:true,passive:true});
  realm.addEventListener('blur',foreground,{capture:true,passive:true});
 }
 stream.onopen=()=>report({kind:'channel',role});
 return stream;
}
function attach(){
 if(!same()||passive)return false;
 // Construct only the passive observer in the actual A realm before native login.
 // No product script, DOM, clock, visibility API, or event override.
 passive=A.Function('A','B','return ('+makePassive.toString()+')(A,B)')(A,window);
 if(!passive.attach())return false;
 A.Function('api','realm','return ('+bindChannel.toString()+')("A",api,realm)')(passive,A);
 return true;
}
function snapshot(){return passive?passive.snapshot():{same:same(),attached:false,originMatch:same(),openerMatch:same(),controlled:same()&&!!A.navigator.serviceWorker.controller,webdriver:same()&&A.navigator.webdriver===true,route:same()&&A.location.hash.startsWith('#/login')?'login':'other',searchExact:same()&&A.location.pathname==='/__calendar_entry'&&A.location.search==='',login:{email:same()&&!!A.document.querySelector('#email'),password:same()&&!!A.document.querySelector('#password'),submit:same()&&!!A.document.querySelector('button[type=submit]')}};}
(async()=>{
 try{
  const t=await (await fetch('/__driver/theme')).json();localStorage.setItem('theme',t.theme);
  await navigator.serviceWorker.register('/__fixture_worker.js',{scope:'/'});
  await navigator.serviceWorker.ready;
  const until=Date.now()+5000;while(!navigator.serviceWorker.controller&&Date.now()<until)await new Promise(r=>setTimeout(r,50));
  if(!navigator.serviceWorker.controller)throw Error('worker_control');
  const probe=await fetch('https://fixture.invalid/__ordinary_probe__',{headers:{'x-fixture-probe':'1'},cache:'no-store'});if(!probe.ok||await probe.text()!=='ordinary-fixture-ok')throw Error('cross_origin_fixture_probe');
  const stream=bindChannel('B',{attach,snapshot,target:()=>passive?.target(),ring:()=>passive?.ringProjection()},window);
  stream.addEventListener('open',()=>{document.getElementById('open').disabled=false;send({kind:'ready',worker:true,controlled:true,crossOriginProbe:true,webdriver:navigator.webdriver===true});});
  document.getElementById('open').addEventListener('click',e=>{
   if(!e.isTrusted||A||e.button!==0||!e.shiftKey||e.ctrlKey||e.altKey||e.metaKey)return;
   // A trusted native Shift-left gesture requests an ordinary independent
   // Chromium window. No popup feature or opener override is supplied.
   A=window.open('/__calendar_entry#/dashboard','ezordinaryproduct');
   send({kind:'open',trusted:e.isTrusted,opened:!!A,shift:e.shiftKey,normalOpener:true});
  });
 }catch(e){send({kind:'fail',code:['worker_control','cross_origin_fixture_probe'].includes(e.message)?e.message:'observer_start'});}
})();
