
 assert(which==='webkit'&&!online&&!process.env.NOTICE_BASE_URL);
 const order=process.env.HARK_PROFILE_ORDER;
 assert(['normal-first','reduced-first'].includes(order));
 const expectedIndex=process.env.HARK_GEOMETRY_INDEX;
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync('dist/index.html')).digest('hex'),expectedIndex);
 const getSession=p=>{
  assert(typeof p?._connection?.toImpl==='function');
  const impl=p._connection.toImpl(p),s=impl?.delegate?._session;
  assert(s&&typeof s.send==='function'&&typeof s.on==='function'&&typeof s.removeListener==='function');
  return s;
 };
 const validNum=(v,max=1e12)=>typeof v==='number'&&Number.isFinite(v)&&v>=0&&v<=max;
 const stats=xs=>{assert(Array.isArray(xs)&&xs.length<=512&&xs.every(x=>validNum(x,30000)));const q=[...xs].sort((a,b)=>a-b);return {n:q.length,max:q.length?q.at(-1):null,p50:q.length?q[Math.ceil(q.length*.5)-1]:null,p90:q.length?q[Math.ceil(q.length*.9)-1]:null}};
 const groups={RenderingFrame:'frame',Paint:'paint',Composite:'composite',Layout:'layout',RecalculateStyles:'style',ScheduleStyleRecalculation:'style',InvalidateLayout:'layout',FunctionCall:'script',EvaluateScript:'script',FireAnimationFrame:'raf',RequestAnimationFrame:'raf',CancelAnimationFrame:'raf',ObserverCallback:'observer',EventDispatch:'event',TimerFire:'timer',TimerInstall:'timer',TimerRemove:'timer',TimeStamp:'marker',Time:'other',TimeEnd:'other',ConsoleProfile:'other',ProbeSample:'other',Screenshot:'other'};
 const groupNames=[...new Set(Object.values(groups)),'unknown'];
 function stream(s){
  const rows=[],markers={start:[],end:[]};let seen=0,dropped=0,layerChanges=0;
  function visit(r,depth){
   if(!r||depth>12||seen>=2048){dropped++;return}
   seen++;
   const key=Object.hasOwn(groups,r.type)?groups[r.type]:'unknown';
   let start=null,end=null;
   if(validNum(r.startTime)&&validNum(r.endTime)&&r.endTime>=r.startTime&&r.endTime-r.startTime<=120){start=r.startTime;end=r.endTime}
   rows.push({key,start,end});
   if(key==='marker'&&validNum(r.startTime)){
    if(r.data?.message==='ez-profile-cold-start')markers.start.push(r.startTime);
    if(r.data?.message==='ez-profile-cold-end')markers.end.push(r.startTime);
   }
   if(Array.isArray(r.children))for(const c of r.children){if(seen>=2048){dropped++;break}visit(c,depth+1)}
  }
  const record=e=>{try{visit(e.record,0)}catch{dropped++}};
  const change=()=>{if(layerChanges<100000)layerChanges++};
  s.on('Timeline.eventRecorded',record);s.on('LayerTree.layerTreeDidChange',change);
  return {stop(){s.removeListener('Timeline.eventRecorded',record);s.removeListener('LayerTree.layerTreeDidChange',change)},summary(){
   const windowBound=markers.start.length===1&&markers.end.length===1&&markers.end[0]>=markers.start[0]&&markers.end[0]-markers.start[0]<=10;
   const lo=windowBound?markers.start[0]:0,hi=windowBound?markers.end[0]:Number.MAX_VALUE;
   function union(intervals){
    const a=intervals.sort((x,y)=>x[0]-y[0]);let end=-Infinity,total=0;
    for(const [l,r] of a){if(r>end){total+=r-Math.max(l,end);end=r}}
    return Math.round(total*1e6)/1000;
   }
   const data={};
   for(const key of groupNames){
    const q=rows.filter(x=>x.key===key),timed=q.filter(x=>x.start!==null&&x.end>=lo&&x.start<=hi);
    data[key]={n:q.length,timed:timed.length,unionMs:timed.length?union(timed.map(x=>[Math.max(lo,x.start),Math.min(hi,x.end)])):null};
   }
   return {seen,dropped,layerChanges,windowBound,markerStart:markers.start.length,markerEnd:markers.end.length,windowMs:windowBound?Math.round((hi-lo)*1e6)/1000:null,groups:data};
  }};
 }
 const reasons=['transform3D','backfaceVisibilityHidden','clipsCompositingDescendants','animation','filters','positionFixed','positionSticky','stacking','overlap','negativeZIndexChildren','transformWithCompositedDescendants','opacityWithCompositedDescendants','maskWithCompositedDescendants','filterWithCompositedDescendants','blendingWithCompositedDescendants','isolatesCompositedBlendingDescendants','perspective','preserve3D','willChange','root','blending','backdropRoot'];
 const roles=[['snowFlakes','.winter-fall-flake'],['snowStar','.winter-paper-star-light'],['paperArt','.winter-paper-art,.winter-paper-shadow,.winter-paper-edge-prop'],['snowAnchor','.winter-snow-anchor'],['sky','.hark-frost-bg'],['cards','.dashboard-card'],['header','.site-logo,.top-toolbar'],['root',null]];
 async function layerSnapshot(s,page,mark,mode){
  mark('layer-document','none');const d=await s.send('DOM.getDocument',{}),root=d?.root?.nodeId;
  assert(Number.isInteger(root)&&root>0);
  const result={},seen=new Set();let dropped=0,uncertain=false;
  for(const [role,selector] of roles){
   mark('layer-selector',role);const nodes=selector?(await s.send('DOM.querySelectorAll',{nodeId:root,selector})).nodeIds:[root];
   assert(Array.isArray(nodes)&&nodes.length<=128&&nodes.every(Number.isInteger));
   if(mode==='cold-reduced'&&(role==='snowFlakes'||role==='snowStar')){
    mark('layer-hidden-witness',role);
    const hidden=await page.evaluate(k=>{
     const rows=[...document.querySelectorAll(k==='snowFlakes'?'.winter-fall-flake':'.winter-paper-star-light')];
     return {total:rows.length,contractHidden:rows.filter(n=>{const z=k==='snowFlakes'?n.closest('.winter-snow-fall-zone'):n;return z&&getComputedStyle(z).display==='none'}).length,
      rectless:rows.filter(n=>n.getClientRects().length===0).length,reduced:matchMedia('(prefers-reduced-motion: reduce)').matches};
    },role);
    assert(Number.isInteger(hidden.total)&&hidden.total>=0&&hidden.total<=128&&Number.isInteger(hidden.contractHidden)&&Number.isInteger(hidden.rectless)&&hidden.contractHidden<=hidden.total&&hidden.rectless<=hidden.total&&typeof hidden.reduced==='boolean');
    let noRenderer=false;
    if(hidden.reduced&&hidden.total>0&&hidden.total===nodes.length&&hidden.contractHidden===hidden.total&&hidden.rectless===hidden.total){
     mark('layer-hidden-query',role);
     try{await s.send('LayerTree.layersForNode',{nodeId:nodes[0]})}
     catch(e){noRenderer=String(e?.message||'').includes('Missing renderer of node for given nodeId')}
    }
    const status=noRenderer?'not_applicable':'unknown';
    const out={status,hidden,noRenderer,nodeCountMatch:hidden.total===nodes.length};
    result[role]=out;
    console.log('EZ_PROFILE_LAYER_ROLE '+JSON.stringify({mode,role,record:out,diagnosticOnly:true,releaseEligible:false}));
    // No inferred layer count or memory. If hidden semantics are unproven, subsequent
    // deduplication may be ambiguous; their numeric observations are not paired.
    if(status==='unknown')uncertain=true;
    continue;
   }
   const out={status:'observed',attributionCertain:!uncertain,nodes:nodes.length,layers:0,memory:0,area:0,paintCount:0,reasons:Object.fromEntries(reasons.map(k=>[k,0])),reasonUnavailable:0};
   for(const nodeId of nodes){
    mark('layer-query',role);const q=await s.send('LayerTree.layersForNode',{nodeId});assert(Array.isArray(q.layers)&&q.layers.length<=512);
    for(const l of q.layers){
     if(seen.has(l.layerId))continue;
     if(seen.size>=128){dropped++;continue}
     mark('layer-identity',role);assert(typeof l.layerId==='string'&&l.layerId.length<=256);
     seen.add(l.layerId);const b=l.compositedBounds;
     mark('layer-bounds',role);assert(validNum(b?.width,100000)&&validNum(b?.height,100000));
     mark('layer-memory',role);assert(validNum(l.memory));mark('layer-paint-count',role);assert(validNum(l.paintCount,1000000));
     out.layers++;out.memory+=l.memory;out.area+=b.width*b.height;out.paintCount+=l.paintCount;
     try{const v=(await s.send('LayerTree.reasonsForCompositingLayer',{layerId:l.layerId})).compositingReasons;assert(v&&typeof v==='object');for(const k of reasons)if(v[k]===true)out.reasons[k]++}catch{out.reasonUnavailable++}
    }
   }
   result[role]=out;
   console.log('EZ_PROFILE_LAYER_ROLE '+JSON.stringify({mode,role,record:out,diagnosticOnly:true,releaseEligible:false}));
  }
  return {uniqueObserved:seen.size,dropped,attributionComplete:!uncertain,roles:result};
 }
 async function feature(){
  let b=null,c=null,s=null,l=null;
  try{
   b=await launch();assert.equal(b.version(),'26.0');c=await b.newContext({viewport:{width:1440,height:900},serviceWorkers:'block'});
   const p=await c.newPage();await p.goto('about:blank',{waitUntil:'domcontentloaded'});s=getSession(p);
   await s.send('LayerTree.enable',{});await s.send('Timeline.enable',{});l=stream(s);
   await s.send('Timeline.start',{maxCallStackDepth:0});
   await p.setContent('<div style="width:32px;height:32px;transform:translate3d(0,0,0)">fixture</div>');
   await p.evaluate(()=>{document.body.getBoundingClientRect();if(typeof console.timeStamp==='function')console.timeStamp('ez-profile-cold-start')});
   await s.send('Timeline.stop',{});const q=l.summary();const d=await s.send('DOM.getDocument',{}),r=await s.send('LayerTree.layersForNode',{nodeId:d.root.nodeId});
   assert(Array.isArray(r.layers)&&q.seen>0);
   console.log('EZ_PROFILE_FEATURE '+JSON.stringify({timeline:true,layerTree:true,dom:true,records:q.seen,layerCount:r.layers.length}));
   return true;
  }catch{console.log('EZ_PROFILE_UNAVAILABLE feature=protocol');return false}
  finally{if(l)l.stop();if(s){await s.send('Timeline.disable',{}).catch(()=>{});await s.send('LayerTree.disable',{}).catch(()=>{})}if(c)await c.close();if(b)await b.close()}
 }
 function coldResult(ok,r,why){
  let ready=null,frames=null,total=null,clock=null,reason='other';
  if(ok){ready=r.ready.readyMs;frames=r.ready.readyFrames;total=r.ready.frames;clock=r.ready.clockLedger;reason='pass'}
  else{if(r?.ready){ready=r.ready.readyMs;frames=r.ready.readyFrames;total=r.ready.frames;clock=r.ready.clockLedger;reason='static-pose'}const raw=String(why?.message||''),m=raw.match(/static-atomic-ready (\{.*\})/);if(m)try{const q=JSON.parse(m[1]);if(['route-or-search','foreground-lost','duplicate-active-sleigh','missing-original-shadow','art-violated-static-contract-during-entry','art-drift-during-entry','frame-deadline','deadline'].includes(q.reason))reason=q.reason;ready=q.readyMs;frames=q.readyFrames;total=q.frames;clock=q.clockLedger}catch{}else if(raw.startsWith('static sleigh pose failed')||raw.startsWith('static sleigh entrance'))reason='static-pose';else if(raw==='static scene settle deadline')reason='settle-deadline'}
  const out={passed:ok,reason,ready:validNum(ready,30000)?ready:null,frames:Number.isInteger(frames)&&frames>=0&&frames<=512?frames:null,total:Number.isInteger(total)&&total>=0&&total<=512?total:null,clock:null};
  if(clock&&clock.lost===0&&Array.isArray(clock.wait)&&clock.wait.length<=512&&clock.wait.every(x=>typeof x.expired==='boolean'&&validNum(x.ms,30000))){out.clock={work:stats(clock.work),wait:stats(clock.wait.filter(x=>!x.expired).map(x=>x.ms)),deadlineWait:stats(clock.wait.filter(x=>x.expired).map(x=>x.ms))}}
  return out;
 }
 async function runProfile(mode){
  let b=null,c=null,p=null,s=null,l=null,stopped=false,result=null,stage='launch',role='none';
  const mark=(a,b='none')=>{stage=a;role=b};
  try{
   b=await launch();assert.equal(b.version(),'26.0');
   globalThis.__ezProfileStart=async(page)=>{
    mark('login-session');s=getSession(page);mark('login-layer-enable');await s.send('LayerTree.enable',{});mark('login-timeline-enable');await s.send('Timeline.enable',{});l=stream(s);mark('login-timeline-start');await s.send('Timeline.start',{maxCallStackDepth:0});mark('login-click');
   };
   const profile={engine:which,width:1440,theme:'light',mode};
   const opts={fixtureEntrySearch:'christmas=1',fixtureInitialTheme:'light',viewport:{width:1440,height:900},colorScheme:'light',hasTouch:false,isMobile:false,reducedMotion:mode==='normal'?'no-preference':'reduce'};
   mark('open');[c,p]=await open(b,site.base,opts,true);
   mark('session-after-login');assert(s&&l&&s===getSession(p));
   mark('native-cold');let r=null;try{r=await probe(p,profile);verify(r,1440,'light',mode);result=coldResult(true,r,null)}
   catch(e){result=coldResult(false,r,e)}
   console.log('EZ_PROFILE_COLD '+JSON.stringify({mode,cold:result,diagnosticOnly:true,releaseEligible:false}));
   mark('session-after-cold');assert(s===getSession(p));mark('timeline-stop');await s.send('Timeline.stop',{});stopped=true;mark('timeline-summary');const timing=l.summary();l.stop();l=null;
   console.log('EZ_PROFILE_TIMING '+JSON.stringify({mode,timing,diagnosticOnly:true,releaseEligible:false}));
   const layers=await layerSnapshot(s,p,mark,mode);
   console.log('EZ_PROFILE_LAYERS '+JSON.stringify({mode,layers,diagnosticOnly:true,releaseEligible:false}));
   if(!layers.attributionComplete){const bad=Object.keys(layers.roles).find(k=>layers.roles[k].status==='unknown');assert(['snowFlakes','snowStar'].includes(bad));console.log('EZ_PROFILE_UNAVAILABLE mode='+mode+' stage=layer-hidden-unproven role='+bad);return false}
   return true;
  }catch{console.log('EZ_PROFILE_UNAVAILABLE mode='+mode+' stage='+stage+' role='+role);return false}
  finally{delete globalThis.__ezProfileStart;if(l)l.stop();if(s){if(!stopped)await s.send('Timeline.stop',{}).catch(()=>{});await s.send('Timeline.disable',{}).catch(()=>{});await s.send('LayerTree.disable',{}).catch(()=>{})}if(c)await c.close();if(b)await b.close()}
 }
 try{
  assert(await feature());
  const modes=order==='normal-first'?['normal','cold-reduced']:['cold-reduced','normal'];
  let ok=true;for(const mode of modes){if(!await runProfile(mode))ok=false}
  assert(ok);console.log('EZ_PROFILE_COMPLETE diagnostic_only=1 release_eligible=0 production=0');
 }finally{await site.close()}
})().catch(()=>{console.error('EZ_PROFILE_FAILURE diagnostic_only=1 release_eligible=0 production=0');process.exitCode=1});
