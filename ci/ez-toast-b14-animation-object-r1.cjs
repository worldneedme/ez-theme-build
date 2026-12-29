// Generic test-only native notification observer. No app state/handlers/clock writes.
function must(x,code){if(!x){const e=new Error(code);e.name='AssertionError';throw e}}
function install(){
 const E=window.__toastNativeEvidence={mount:null,show:null,hide:null,removed:null,samples:[],inputs:[],count:0};
 let first=null,scheduled=false,lastT=-1,lastAuth=null,lastShow=null;
 const A=new WeakMap(),P=new WeakMap(),D={total:0,skipped:0,groups:[],events:[],overflow:false};let ai=0,pi=0;
 const Q={attach:null,seenPre:null,seenAuth:null,firstComplete:null,lastComplete:null,firstVisiblePre:null,firstVisibleAuth:null,preComplete:0,authComplete:0,preHidden:0,authHidden:0,preSkip:0,authSkip:0,preMissingMask:0,authMissingMask:0,preShownReasonMask:0,authShownReasonMask:0,preShownReasonCounts:[],authShownReasonCounts:[],opacityTiming:[],overflow:false};
 const note=(k,t)=>{if(Q[k]===null)Q[k]=t};
 const inc=k=>{if(Q[k]<4096)Q[k]++;else Q.overflow=true};
 const MOT={cacheState:'no_run',accessors:0,events:[],samples:[],overflow:false};let opacityTrack=null;
 const motionNumber=x=>typeof x==='number'&&Number.isFinite(x)&&x>=-10000&&x<=120000?Math.round(x*1000)/1000:null;
 const X={stages:[],events:[],classBefore:[],removedIdentity:false,overflow:false};let lastExit=null;
 const prop=x=>['opacity','transform','width','left','right','top','bottom','position','margin','height','all'].includes(x)?x:'other';
 const safePos=x=>['static','relative','absolute','fixed','sticky'].includes(x)?x:'other';
 const matrix=x=>{if(x==='none')return [];if(typeof x!=='string'||!/^matrix(?:3d)?\([-0-9.eE+, ]+\)$/.test(x))return null;const v=x.slice(x.indexOf('(')+1,-1).split(',').map(Number);return (v.length===6||v.length===16)&&v.every(Number.isFinite)?v:null};
 const bounded=x=>typeof x==='number'&&Number.isFinite(x)?x:null;
 const animationRows=first=>first.getAnimations().map(a=>({id:id(A,a,()=>++ai),state:safePlay(a.playState),kind:typeof a.transitionProperty==='string'?'transition':'animation',property:prop(a.transitionProperty),current:bounded(a.currentTime),duration:bounded(a.effect?.getComputedTiming()?.duration)}));
 const exitSnapshot=(kind,t,e=null)=>{
  if(E.hide===null||!first)return;
  const connected=first.isConnected,flags={show:first.classList.contains('toast-show'),from:first.classList.contains('toast-list-leave-from'),active:first.classList.contains('toast-list-leave-active'),to:first.classList.contains('toast-list-leave-to')};
  const key=JSON.stringify({connected,...flags});if(kind==='stage'&&key===lastExit)return;if(kind==='stage')lastExit=key;
  const list=kind==='stage'?X.stages:X.events;if(list.length>=64){X.overflow=true;return}
  const style=connected?getComputedStyle(first):null,rect=connected?first.getBoundingClientRect():null,animations=connected?animationRows(first):[];
  if(animations.length>16){X.overflow=true;return}
  const event=e?{kind:e.type,property:prop(e.propertyName),trusted:e.isTrusted,elapsed:bounded(e.elapsedTime),stamp:bounded(e.timeStamp)}:null;
  list.push({t:ts(t),connected,...flags,opacity:style?bounded(Number(style.opacity)):null,position:style?safePos(style.position):null,transform:style?matrix(style.transform):null,width:rect?bounded(rect.width):null,animations,event,transitionDuration:style?safeDuration(style.transitionDuration):null,transitionProperty:style?prop(style.transitionProperty):null});
 };
 for(const k of ['transitionrun','transitionstart','transitionend','transitioncancel'])document.addEventListener(k,e=>{
  if(first&&e.target===first&&E.hide!==null)exitSnapshot('event',performance.now(),e);
  if(!first||e.target!==first||E.hide!==null||e.propertyName!=='opacity')return;
  if(MOT.events.length<64)MOT.events.push({kind:k,property:'opacity',trusted:e.isTrusted,stamp:motionNumber(e.timeStamp),elapsed:motionNumber(e.elapsedTime),lastSampleAuth:lastAuth});else MOT.overflow=true;
  if(k==='transitionrun'&&e.isTrusted&&MOT.accessors===0){MOT.accessors=1;
   try{const a=first.getAnimations().filter(v=>typeof v.transitionProperty==='string'&&v.transitionProperty==='opacity');
    if(a.length===1){opacityTrack=a[0];MOT.cacheState='exact'}else MOT.cacheState=a.length===0?'missing':'multiple'
   }catch{MOT.cacheState='accessor_error'}
  }
 },{capture:true,passive:true});
 const id=(map,x,next)=>{if(!map.has(x))map.set(x,next());return map.get(x)};
 const ts=x=>Number.isFinite(x)&&x>=0?Math.round(x*1000)/1000:null;
 const safeDuration=x=>typeof x==='string'&&/^(?:\d+(?:\.\d+)?m?s)(?:, \d+(?:\.\d+)?m?s){0,3}$/.test(x)?x:'other';
 const safeName=x=>x==='progress-bar-shrink'||x==='none'?x:typeof x==='string'&&/^progress-bar-shrink-[a-f0-9]{8}$/.test(x)?'progress-bar-shrink-scoped':'other';
 const safePlay=x=>x==='running'||x==='paused'||x==='idle'||x==='finished'?x:'other';
 const diag=(row,progress,ps)=>{
  D.total++;const animations=progress.getAnimations().map(a=>({id:id(A,a,()=>++ai),state:safePlay(a.playState),name:safeName(a.animationName)}));
  if(animations.length>4||D.total>4096){D.overflow=true;return}
  const state={auth:row.auth,show:row.show,visible:row.visible,width:row.width,role:row.role,atomic:row.atomic,closeLabel:row.closeLabel,inlineDuration:safeDuration(progress.style.animationDuration),duration:safeDuration(ps.animationDuration),name:safeName(ps.animationName),play:safePlay(ps.animationPlayState),switching:document.body?.classList.contains('theme-switching')===true,progressId:id(P,progress,()=>++pi),toastCount:row.count,animations};
  const bad=[];if(row.role!=='status')bad.push('role');if(!row.atomic)bad.push('atomic');if(!row.closeLabel)bad.push('closeLabel');if(!['3s','3000ms'].includes(row.progressDuration))bad.push('duration');
  state.bad=bad;const sides={top:row.top,containerWidth:row.container[2],paddingTop:row.paddingTop,toolbarTop:row.toolbarTop,progressWidth:row.progressWidth,closeHit:Number(row.closeHit),blocked:Object.values(row.metrics).reduce((n,x)=>n+x.blocked,0),hits:Object.values(row.metrics).reduce((n,x)=>n+x.hit,0),tested:Object.values(row.metrics).reduce((n,x)=>n+x.tested,0)};
  for(const [name,m] of Object.entries(row.metrics))if(['theme','language','avatar','nav','cta'].includes(name)){sides[name+'Hit']=m.hit;sides[name+'Blocked']=m.blocked;sides[name+'Visible']=m.visible;}
  const numeric=x=>typeof x==='number'&&Number.isFinite(x)?x:null;
  const key=JSON.stringify(state),last=D.groups.at(-1),time=ts(row.t);
  const add=(g)=>{for(const [k,raw] of Object.entries(sides)){const x=numeric(raw);if(x===null)continue;let q=g.side[k];if(!q)g.side[k]={min:x,max:x,first:x,last:x};else{q.min=Math.min(q.min,x);q.max=Math.max(q.max,x);q.last=x}}};
  if(last&&last.key===key){last.count++;last.last=time;add(last);return}
  if(D.groups.length>=256){D.overflow=true;return}const g={key,state,count:1,first:time,last:time,side:{}};add(g);D.groups.push(g);
 };
 for(const kind of ['animationstart','animationend','animationcancel'])document.addEventListener(kind,e=>{if(!first||e.target!==first.querySelector('.toast-progress-bar'))return;if(D.events.length>=64){D.overflow=true;return}D.events.push({kind,name:safeName(e.animationName),trusted:e.isTrusted,t:ts(performance.now()),elapsed:ts(e.elapsedTime),switching:document.body?.classList.contains('theme-switching')===true})},{capture:true,passive:true});
 const bounds=n=>{const r=n.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
 const num=v=>Number.isFinite(Number.parseFloat(v))?Number.parseFloat(v):null;
 let lastShownMask=0,lastOpacity=null,lastDuration=null,lastDelay=null;
 const styleTimes=v=>{if(typeof v!=='string')return null;const a=v.split(',').map(q=>q.trim());if(a.length<1||a.length>4)return null;const out=[];for(const q of a){const m=q.match(/^(-?\d+(?:\.\d+)?)(ms|s)$/);if(!m)return null;const n=Number(m[1])*(m[2]==='s'?1000:1);if(!Number.isFinite(n)||Math.abs(n)>10000)return null;out.push(n)}return out};
 const shown=n=>{if(!n||!n.isConnected)return false;const s=getComputedStyle(n),r=n.getBoundingClientRect();
  const visible=s.display!=='none'&&s.visibility==='visible'&&Number(s.opacity)>.02&&r.width>0&&r.height>0&&r.right>0&&r.bottom>0&&r.left<innerWidth&&r.top<innerHeight;
  if(n===first){const opacity=Number(s.opacity);lastOpacity=Number.isFinite(opacity)&&opacity>=0&&opacity<=1?opacity:null;lastDuration=styleTimes(s.transitionDuration);lastDelay=styleTimes(s.transitionDelay);lastShownMask=Number(s.display==='none')|Number(s.visibility!=='visible')*2|Number(!(Number(s.opacity)>.02))*4|Number(!(r.width>0&&r.height>0))*8;if(!visible&&lastShownMask===0)lastShownMask=16;}
  return visible};
 const points=[[.5,.5],[.25,.25],[.75,.25],[.25,.75],[.75,.75]];
 const groups=[
  ['theme','.static-layout .theme-toggle'],
  ['language','.static-layout .language-btn'],
  ['avatar','.static-layout .avatar-wrapper'],
  ['nav','.static-layout .slide-tabs-nav .nav-item'],
  ['cta','.dashboard-container button,.dashboard-container a[href],[data-testid="loyalty-banner-toggle"]']
 ];
 const stats=(root,sel)=>{
  const all=[...document.querySelectorAll(sel)].filter(n=>shown(n)&&!n.matches(':disabled,[aria-disabled="true"]')&&!n.closest('[inert],.toast'));
  let visible=0,hit=0,blocked=0,tested=0,usable=0;
  for(const n of all){
   const r=n.getBoundingClientRect(),cs=getComputedStyle(n);if(cs.pointerEvents==='none')continue;
   let any=false,ct=0;
   for(const [fx,fy] of points){
    const x=r.left+r.width*fx,y=r.top+r.height*fy;if(x<0||x>=innerWidth||y<0||y>=innerHeight)continue;ct++;tested++;
    const h=document.elementFromPoint(x,y);
    if(h&&n.contains(h)){any=true;hit++}
    if(h?.closest('.toast'))blocked++;
   }
   if(ct){visible++;if(any)usable++}
  }return {visible,tested,hit,blocked,usable}
 };
 const capture=()=>{
  const t=performance.now(),list=[...document.querySelectorAll('.toast')];
  if(!first&&list.length){first=list[0];E.mount=t;note('attach',t)}
  if(!first)return;
  if(!first.isConnected){if(E.removed===null)E.removed=t;exitSnapshot('stage',t);return}
  const show=first.classList.contains('toast-show');
  if(show&&E.show===null)E.show=t;
  if(!show&&E.show!==null&&E.hide===null)E.hide=t;
  if(E.hide!==null)exitSnapshot('stage',t);
  const authNow=!!document.querySelector('.static-layout')&&location.hash.startsWith('#/dashboard');
  note(authNow?'seenAuth':'seenPre',t);
   if(lastAuth===authNow&&lastShow===show&&t-lastT<8){D.skipped++;inc(authNow?'authSkip':'preSkip');return;}
  lastAuth=authNow;lastShow=show;lastT=t;
  const container=first.closest('.toast-container'),toolbar=document.querySelector('.static-layout .top-toolbar'),content=first.querySelector('.toast-content'),close=first.querySelector('.toast-close button'),progress=first.querySelector('.toast-progress-bar');
  if(!container||!content||!close||!progress){Q[authNow?'authMissingMask':'preMissingMask']|=Number(!container)|Number(!content)*2|Number(!close)*4|Number(!progress)*8;return;}
  const cs=getComputedStyle(container),ps=getComputedStyle(progress),auth=!!document.querySelector('.static-layout')&&location.hash.startsWith('#/dashboard'),tc=toolbar?getComputedStyle(toolbar):null;
  const toastVisible=show&&shown(first),metrics={};
  if(auth&&toastVisible)for(const [key,sel] of groups)metrics[key]=stats(toolbar,sel);
  const pRect=bounds(progress),cr=bounds(close),tr=bounds(first),closePoint={x:cr[0]+cr[2]/2,y:cr[1]+cr[3]/2};
  const ch=document.elementFromPoint(closePoint.x,closePoint.y),role=content.getAttribute('role');
  const value={t,auth,visible:toastVisible,show,top:num(cs.top),right:num(cs.right),paddingTop:num(cs.paddingTop),container:bounds(container),toast:tr,toolbar:toolbar?bounds(toolbar):null,toolbarTop:tc?num(tc.top):null,width:innerWidth,height:innerHeight,role:role==='status'||role==='alert'?role:'other',atomic:content.getAttribute('aria-atomic')==='true',closeLabel:!!close.getAttribute('aria-label'),closeHit:!!ch&&close.contains(ch),progressDuration:ps.animationDuration,progressPlay:ps.animationPlayState,progressWidth:pRect[2],count:list.length,metrics};
  diag(value,progress,ps);
   note('firstComplete',t);Q.lastComplete=t;inc(auth?'authComplete':'preComplete');
   if(toastVisible)note(auth?'firstVisibleAuth':'firstVisiblePre',t);else inc(auth?'authHidden':'preHidden');
   if(show){const key=auth?(toastVisible?'authVisible':'authHidden'):(toastVisible?'preVisible':'preHidden');const at=ts(t);let row=Q.opacityTiming.find(r=>r.key===key);if(!row){row={key,count:0,first:at,last:at,opacityMin:null,opacityMax:null,durations:[],delays:[],missingOpacity:0};Q.opacityTiming.push(row)}
    if(row.count<4096)row.count++;else Q.overflow=true;row.last=at;
    if(lastOpacity===null)row.missingOpacity++;else{row.opacityMin=row.opacityMin===null?lastOpacity:Math.min(row.opacityMin,lastOpacity);row.opacityMax=row.opacityMax===null?lastOpacity:Math.max(row.opacityMax,lastOpacity)}
    for(const [v,k] of [[lastDuration,'durations'],[lastDelay,'delays']]){const s=JSON.stringify(v);if(!row[k].some(q=>JSON.stringify(q)===s)){if(row[k].length<8)row[k].push(v);else Q.overflow=true}}
   }
   if(show&&!toastVisible){const mask=lastShownMask;const key=auth?'authShownReason':'preShownReason';Q[key+'Mask']|=mask;const counts=Q[key+'Counts'];let row=counts.find(r=>r.mask===mask);if(!row){if(counts.length>=32)Q.overflow=true;else counts.push({mask,count:1})}else if(row.count<4096)row.count++;else Q.overflow=true;}
  if(E.samples.length<260)E.samples.push(value);
   if(E.samples.at(-1)===value){if(MOT.samples.length<260){let current=null,start=null,state='none';if(opacityTrack){try{current=motionNumber(opacityTrack.currentTime);start=motionNumber(opacityTrack.startTime);state=safePlay(opacityTrack.playState)}catch{state='other'}}MOT.samples.push({t:motionNumber(t),auth,show,visible:toastVisible,id:opacityTrack?1:0,current,start,state})}else MOT.overflow=true;}
  if(!scheduled&&E.hide===null){scheduled=true;requestAnimationFrame(tick)}
 };
 const tick=()=>{scheduled=false;capture()};
 const observer=new MutationObserver(records=>{capture();if(first&&E.hide!==null){
  for(const r of records){if(r.type==='attributes'&&r.attributeName==='class'&&r.target===first&&typeof r.oldValue==='string'){
    const names=r.oldValue.split(/\s+/),flags={show:names.includes('toast-show'),active:names.includes('toast-list-leave-active'),from:names.includes('toast-list-leave-from'),to:names.includes('toast-list-leave-to')};
    if(X.classBefore.length>=64)X.overflow=true;else X.classBefore.push({batch:ts(performance.now()),...flags});
  }}
  if(E.removed!==null&&records.some(r=>r.type==='childList'&&[...r.removedNodes].some(n=>n===first||(n.nodeType===1&&n.contains(first)))))X.removedIdentity=true;
 }});observer.observe(document,{subtree:true,childList:true,attributes:true,attributeOldValue:true,attributeFilter:['class','style','aria-atomic']});
 for(const kind of ['pointerdown','pointerup','click','pointerenter','pointerleave'])document.addEventListener(kind,e=>{
  if(E.inputs.length>=40)return;
  const hit=e.target?.closest?.('.toast-close button,.toast,.theme-toggle,.language-btn,.avatar-wrapper');
  if(!hit)return;
  const what=hit.matches('.toast-close button')?'close':hit.matches('.toast')?'card':hit.matches('.theme-toggle')?'theme':hit.matches('.language-btn')?'language':'avatar';
  E.inputs.push({kind,what,trusted:e.isTrusted,t:performance.now(),ptype:e.pointerType??''});
 },{capture:true,passive:true});
 E.routeWitness=()=>({...Q,motion:MOT,attach:ts(Q.attach),seenPre:ts(Q.seenPre),seenAuth:ts(Q.seenAuth),firstComplete:ts(Q.firstComplete),lastComplete:ts(Q.lastComplete),firstVisiblePre:ts(Q.firstVisiblePre),firstVisibleAuth:ts(Q.firstVisibleAuth),show:ts(E.show),retained:E.samples.length,total:D.total,skipped:D.skipped,groupOverflow:D.overflow});
 E.read=()=>({mount:E.mount,show:E.show,hide:E.hide,removed:E.removed,samples:E.samples,inputs:E.inputs});
 E.current=()=>{capture();return E.samples.at(-1)??null};
 E.exitDiagnostic=()=>({mount:ts(E.mount),show:ts(E.show),hide:ts(E.hide),removed:ts(E.removed),...X});
 E.diagnostic=()=>({mount:ts(E.mount),show:ts(E.show),hide:ts(E.hide),removed:ts(E.removed),total:D.total,skipped:D.skipped,cap:260,originalRetained:E.samples.length,overflow:D.overflow,groups:D.groups.map(({key,...r})=>r),events:D.events});
}
const naturalWidths=[320,390,577,768,820,1440];
function viewport(width){return {width,height:width<=768?900:1000}}
async function evidence(page){return page.evaluate(()=>window.__toastNativeEvidence.read())}
function baseCheck(v,width,theme,lane){
 const rows=v.samples;must(rows.length&&rows.length<=260,'toast_samples');
 const login=rows.filter(t=>!t.auth&&t.show&&t.visible),auth=rows.filter(t=>t.auth&&t.show&&t.visible);
 must(login.length>0&&auth.length>0,'toast_route_samples');
 must(login.every(x=>x.width===width&&x.top===(width<=576?0:20)&&x.role==='status'&&x.atomic&&x.closeLabel&&['3s','3000ms'].includes(x.progressDuration)), 'toast_login_behavior');
 let blocked=0,toolbarHit=0,nav=0,cta=0,closeHit=0,safe=[];const blockedGroups={theme:0,language:0,avatar:0,nav:0,cta:0};
 for(const row of auth){
  must(row.width===width&&row.role==='status'&&row.atomic&&row.closeLabel&&['3s','3000ms'].includes(row.progressDuration),'toast_status');
  const inset=width<=768&&row.toolbarTop!==null?row.toolbarTop-12:null; if(inset!==null)safe.push(inset);
  if(lane==='candidate'){
   must(row.top===(width<=768?64+(inset??0):72),'toast_candidate_top');
   must(width>768||inset!==null,'toolbar_safe_missing');
   if(width<=576)must(row.paddingTop===0,'safe_double_padding');
   else must(row.right===20&&Math.abs(row.container[2]-400)<=.25,'toast_breakpoint_width');
  }else must(row.top===(width<=576?0:20),'toast_baseline_top');
  const g=row.metrics;if(Object.keys(g).length===0)continue;
  const tb=['theme','language','avatar'];
  if(tb.every(k=>g[k].visible>=1&&g[k].usable>=1))toolbarHit++;
  nav+=g.nav.visible;cta+=g.cta.visible;closeHit+=Number(row.closeHit);
  for(const [key,val] of Object.entries(g))blockedGroups[key]+=val.blocked;
  blocked+=Object.values(g).reduce((n,x)=>n+x.blocked,0);
 }
 must(nav>0&&cta>0,'toast_targets_not_observed');
 return {width,theme,lane,loginSamples:login.length,authSamples:auth.length,toolbarHit,nav,cta,closeHit,blocked,blockedGroups,safe:[...new Set(safe)].sort((a,b)=>a-b)}
}
function progressIdentity(d,width){
 must(d.overflow===false&&d.total===d.groups.reduce((n,g)=>n+g.count,0),'progress_observer_complete');
 const shown=d.groups.filter(g=>g.state.show&&g.state.visible),auth=shown.filter(g=>g.state.auth),pre=shown.filter(g=>!g.state.auth);
 must(pre.length&&auth.length&&auth.some(g=>g.state.switching),'progress_commit_observed');
 const eligible=d.groups.filter(g=>g.state.show),identities=new Set(),nodes=new Set();let count=0,freeze=0,progressMin=Infinity,progressMax=-Infinity;
 for(const g of eligible){const q=g.state;must(q.width===width&&q.inlineDuration==='3000ms'&&['3s','3000ms'].includes(q.duration)&&['progress-bar-shrink','progress-bar-shrink-scoped'].includes(q.name),'progress_duration_identity');must(q.animations.length===1&&['running','finished'].includes(q.animations[0].state),'progress_animation_attached');identities.add(q.animations[0].id);nodes.add(q.progressId);count+=g.count;freeze+=q.switching?g.count:0;const p=g.side.progressWidth;if(p){progressMin=Math.min(progressMin,p.min);progressMax=Math.max(progressMax,p.max)}}
 const events=d.events.filter(e=>e.name==='progress-bar-shrink'||e.name==='progress-bar-shrink-scoped');
 const starts=events.filter(e=>e.kind==='animationstart'),cancels=events.filter(e=>e.kind==='animationcancel');
 must(identities.size===1&&nodes.size===1&&starts.length===1&&starts[0].trusted&&cancels.length===0&&freeze>0,'progress_same_animation');
 must(Number.isFinite(progressMin)&&Number.isFinite(progressMax)&&progressMax-progressMin>0,'progress_actual_shrink');
 return {observed:count,freeze,animationId:[...identities][0],progressId:[...nodes][0],starts:starts.length,cancels:cancels.length,actualShrink:progressMax-progressMin,originalRetained:d.originalRetained,total:d.total};
}
function exitWitness(engine,width,theme){return engine==='chromium'?width===1440&&theme==='light':width===577||width===768||width===820&&theme==='light'||width===1440}
function exitIdentity(x){
 must(x.overflow===false&&x.removedIdentity&&x.hide!==null&&x.removed!==null&&x.stages.length>=3,'exit_phase_complete');
 const first=x.stages[0],last=x.stages.at(-1),active=x.stages.find(q=>q.active&&q.connected);
 must(first.connected&&!first.show&&first.t===x.hide&&last.connected===false&&last.t===x.removed&&active&&active.t-x.hide>=350&&active.opacity!==null&&active.opacity<=.02,'exit_first_visible_phase');
 const firstTracks=first.animations.filter(a=>a.kind==='transition'&&['opacity','transform'].includes(a.property));must(new Set(firstTracks.map(a=>a.property)).size===2&&firstTracks.every(a=>a.duration===400),'exit_visible_400');
 const known=new Set(firstTracks.map(a=>a.id)),early=x.events.filter(v=>v.event&&v.event.trusted&&v.event.kind==='transitionstart'&&['opacity','transform'].includes(v.event.property)&&v.t<=active.t);
 must(new Set(early.map(v=>v.event.property)).size===2,'exit_visible_native');
 const after=x.stages.filter(v=>v.connected&&v.t>=active.t);
 must(after.every(v=>['0s','0ms'].includes(v.transitionDuration)&&v.animations.filter(a=>a.kind==='transition').every(a=>known.has(a.id))),'exit_hidden_no_new_transition');
 const late=x.events.filter(v=>v.event&&v.event.kind==='transitionstart'&&v.t>active.t);
 must(late.every(v=>v.animations.filter(a=>a.kind==='transition').every(a=>known.has(a.id)))&&x.removed-x.hide>=350&&x.removed-x.hide<=850,'exit_hidden_native_no_restart');
 const sawTo=x.stages.some(v=>v.to)||x.classBefore.some(v=>v.to);
 // A synchronous Vue resolve may remove leave-to within the same mutation batch. The trusted removal identity still must hold.
 return {hide:x.hide,active:active.t,removed:x.removed,first400:1,opacityAtActive:active.opacity,transitionNone:1,secondNewTracks:0,visibleNative:early.length,sawTo,removedIdentity:x.removedIdentity,wall:x.removed-x.hide};
}
async function natural(br,base,engine,open,width,theme,lane){
 const mobile=width<=768;let ctx,page,reported=false,exitReported=false;
 const routeWitness=async()=>{if(!(engine==='webkit'&&width===320&&theme==='light'))return;try{const v=await page.evaluate(()=>window.__toastNativeEvidence.routeWitness());console.log('HARK_TOAST_ROUTE_WITNESS '+JSON.stringify(v))}catch{console.log('HARK_TOAST_ROUTE_UNAVAILABLE')}}
 const emitExit=async()=>{const v=await page.evaluate(()=>window.__toastNativeEvidence.exitDiagnostic());console.log('HARK_TOAST_EXIT_DIAG '+JSON.stringify({engine,width,theme,lane,...v}));exitReported=true;return v;};
 const emit=async()=>{const v=await page.evaluate(()=>window.__toastNativeEvidence.diagnostic());console.log('HARK_TOAST_STATUS_DIAG '+JSON.stringify({engine,width,theme,lane,...v}));reported=true;return v;};
 try{
  [ctx,page]=await open(br,base,{fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,fixtureAccumulationObserver:true,viewport:viewport(width),hasTouch:mobile,isMobile:mobile,deviceScaleFactor:1,colorScheme:theme,reducedMotion:'no-preference'},true);
  await page.waitForFunction(()=>window.__toastNativeEvidence?.removed!==null,undefined,{timeout:7000});
  const diag=await emit();const exit=await emitExit();const v=await evidence(page),summary=baseCheck(v,width,theme,lane);
  const identity=progressIdentity(diag,width);
  must(v.mount!==null&&v.show!==null&&v.hide!==null&&v.removed!==null&&v.hide>=v.show&&v.removed>=v.hide,'toast_lifecycle');
  const duration=v.hide-v.mount,leave=v.removed-v.hide;
  console.log('HARK_TOAST_NATIVE_OBS '+JSON.stringify({...summary,engine,duration,leave,physicalInsets:false}));
  if(lane==='candidate')must(summary.toolbarHit>0&&summary.closeHit>0&&summary.blocked===0,'toast_auth_occlusion');
  must(duration>=2900&&duration<=3500&&leave>=350&&leave<=850,'toast_wall_time');
  if(exitWitness(engine,width,theme)){const q=exitIdentity(exit);console.log('HARK_B12_EXIT_PHASE '+JSON.stringify({engine,width,theme,lane,...q,pass:true}));}
  console.log('HARK_TOAST_PROGRESS_IDENTITY '+JSON.stringify({engine,width,theme,lane,...identity,pass:true}));
  console.log('HARK_TOAST_NATIVE '+JSON.stringify({...summary,engine,duration,leave,physicalInsets:false,pass:true}));
  await routeWitness();return {...summary,pass:true};
 }catch(e){if(page&&!reported){try{await emit()}catch{}}if(page&&!exitReported){try{await emitExit()}catch{}}console.log('HARK_TOAST_NATIVE_FAIL '+JSON.stringify({engine,width,theme,lane,code:typeof e?.message==='string'&&/^[a-z0-9_]{1,48}$/.test(e.message)?e.message:'deadline_or_other'}));await routeWitness();return {pass:false}}
 finally{if(ctx)await ctx.close()}
}
async function lifecycle(br,base,engine,open,width,theme,kind){
 let ctx,page,armed=false,diagnosticPage,stage='fixtureOpenReturn',witnessEmitted=false;
  const stageWitness=async(error)=>{if(witnessEmitted||!(engine==='webkit'&&width===1440&&theme==='light'&&kind==='language'))return;witnessEmitted=true;let v=null;try{const p=diagnosticPage??page;if(p)v=await p.evaluate(()=>window.__toastNativeEvidence.read())}catch{}const c=error?.name==='TimeoutError'?'timeout':error?.name==='AssertionError'?'assertion':error?.name==='TypeError'?'type':error?'other':'none';const clicks=v?.inputs?.filter(x=>x.what==='language'&&x.trusted&&x.kind==='click').length??0;console.log('HARK_TOAST_LANGUAGE_WITNESS '+JSON.stringify({stage,errorClass:c,readAvailable:!!v,armed,languageClicks:clicks,mount:v?.mount!=null,show:v?.show!=null,hide:v?.hide!=null,removed:v?.removed!=null}));};
 const mobile=width<=768,prearm=async p=>{try{
  // One actual UI operation only. No Toast dismiss before early admission.
  diagnosticPage=p;stage='firstEligibleAuthHit';
   const handle=await p.waitForFunction(({kind})=>{
   const s=window.__toastNativeEvidence?.current();if(!s?.auth||!s.visible)return false;
   const q=kind==='close'?document.querySelector('.toast-close button'):kind==='card'||kind==='hover'?document.querySelector('.toast-content'):kind==='language'?document.querySelector('.static-layout .language-btn'):document.querySelector('.static-layout .avatar-wrapper');
   if(!q)return false;const r=q.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,h=document.elementFromPoint(x,y);
   if(!h||!q.contains(h)||x<0||y<0||x>=innerWidth||y>=innerHeight)return false;
   return {x,y,t:performance.now()}
  },{kind},{timeout:20000});const actual=await handle.jsonValue();
  if(kind==='hover'){
   must(!mobile,'hover_mobile');await p.mouse.move(actual.x,actual.y);
   await p.waitForFunction(()=>document.querySelector('.toast-progress-bar')&&getComputedStyle(document.querySelector('.toast-progress-bar')).animationPlayState==='paused',undefined,{timeout:1000});
   await p.waitForTimeout(3400);must(await p.evaluate(()=>!!document.querySelector('.toast.toast-show')),'toast_hover_not_paused');
   await p.mouse.move(1,1);
   await p.waitForFunction(()=>document.querySelector('.toast-progress-bar')&&getComputedStyle(document.querySelector('.toast-progress-bar')).animationPlayState==='running',undefined,{timeout:1000});
  }else{
   stage='firstClick';if(mobile)await p.touchscreen.tap(actual.x,actual.y);else await p.mouse.click(actual.x,actual.y);
   if(kind==='language'||kind==='avatar'){
    stage='openVisible';if(kind==='language')await p.locator('.language-dropdown').waitFor({state:'visible',timeout:1000});
    else await p.locator('.avatar-wrapper[aria-expanded="true"]').waitFor({state:'visible',timeout:1000});
    stage='secondHit';const second=await p.evaluate(kind=>{const q=document.querySelector(kind==='language'?'.static-layout .language-btn':'.static-layout .avatar-wrapper');if(!q)return null;const r=q.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,h=document.elementFromPoint(x,y);return h&&q.contains(h)?{x,y}:null},kind);
    must(second,'toast_toolbar_close_hit');stage='secondClick';if(mobile)await p.touchscreen.tap(second.x,second.y);else await p.mouse.click(second.x,second.y);
    stage='closeHidden';if(kind==='language')await p.locator('.language-dropdown').waitFor({state:'hidden',timeout:1000});
    else await p.locator('.avatar-wrapper[aria-expanded="false"]').waitFor({state:'visible',timeout:1000});
   }
  }
  armed=true;stage='fixtureOpenReturn';
 }catch(e){await stageWitness(e);throw e}
 };
 try{
  [ctx,page]=await open(br,base,{fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,fixtureAccumulationObserver:true,fixtureEarlyArm:prearm,viewport:viewport(width),hasTouch:mobile,isMobile:mobile,deviceScaleFactor:1,colorScheme:theme,reducedMotion:'no-preference'},true);
  must(armed,'toast_lifecycle_native_dispatch');
  stage='removed';await page.waitForFunction(()=>window.__toastNativeEvidence?.removed!==null,undefined,{timeout:8000});
  stage='evidence';const v=await evidence(page),target=kind==='hover'?'card':kind;
  const input=v.inputs.filter(x=>x.what===target&&x.trusted);
  if(kind==='hover')must(input.some(x=>x.kind==='pointerenter')&&v.hide-v.mount>=3400,'toast_hover_native');
  else {
   const clicks=input.filter(x=>x.kind==='click');must(clicks.length>=(kind==='language'||kind==='avatar'?2:1),'toast_native_click_missing');
   if(kind==='close'||kind==='card')must(v.hide>=clicks[0].t&&v.hide-clicks[0].t<=500,'toast_click_hide');
  }
  console.log('HARK_TOAST_LIFECYCLE '+JSON.stringify({engine,width,theme,kind,pass:true,wall:v.hide-v.mount,native:input.length}));
  await stageWitness(null);return true;
 }catch(e){console.log('HARK_TOAST_LIFECYCLE_FAIL '+JSON.stringify({engine,width,theme,kind,code:typeof e?.message==='string'&&/^[a-z0-9_]{1,48}$/.test(e.message)?e.message:'deadline_or_other'}));await stageWitness(e);return false}
 finally{if(ctx)await ctx.close()}
}
async function run(br,base,engine,open){
 const lane=process.env.HARK_TOAST_LANE;must(lane==='candidate','toast_lane');
 must(engine==='webkit','diagnostic_engine');
 const x=await natural(br,base,engine,open,320,'light',lane);
 console.log('HARK_TOAST_SINGLE_DIAG_COMPLETE '+JSON.stringify({naturalPass:x.pass,nativeVote:false}));
}
module.exports={install,run};
