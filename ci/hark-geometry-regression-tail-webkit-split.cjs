
 globalThis.__harkGeometryStage='admission';
 const lane=process.env.HARK_GEOMETRY_LANE, mode=process.env.HARK_GEOMETRY_MODE;
 assert(['old','candidate'].includes(lane)&&['normal','cold-reduced'].includes(mode));
 assert(!online&&!process.env.NOTICE_BASE_URL);
 const motion=mode==='normal'?'no-preference':'reduce',width=1440,height=900,theme='light',profile={engine:which,width,theme,mode};
 const report=(phase,data)=>console.log('HARK_GEOMETRY_REGRESSION '+JSON.stringify({lane,engine:which,mode,phase,...data}));
 const expectedIndex=process.env.HARK_GEOMETRY_INDEX;
 assert(/^[a-f0-9]{64}$/.test(expectedIndex));
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync('dist/index.html')).digest('hex'),expectedIndex);
 const fixtureError=e=>{const m=String(e?.message||'').match(/static-atomic-ready (\{.*\})/);if(!m)return {reason:'other'};try{const v=JSON.parse(m[1]);return {reason:v.reason,readyMs:v.readyMs,frames:v.frames,readyFrames:v.readyFrames,card:v.lastCard,dom:v.dom,frameStates:v.frameStates,rafGaps:v.rafGaps,resourceSummary:v.resourceSummary}}catch{return {reason:'parse'}}};
 let oldKnownNegativeCold=false;
 const runCold=async(p,phase)=>{
   try {const r=await probe(p,profile);verify(r,width,theme,mode);report(phase,{passed:1,ready:r.ready.readyMs,frames:r.ready.readyFrames,settleFrames:r.settleFrames,settleMs:r.settleMs,settleRelative:r.settleRelative,settleShadow:r.settleShadow,maxAbsolute:r.maxAbsolute,maxRelative:r.maxRelative,maxShadow:r.maxShadow,minCenter:r.minCenter,maxCenter:r.maxCenter,static:r.static,wrappers:r.wrappers});return true}
   catch(e){const f=fixtureError(e);report(phase,{passed:0,...f});
     // Old known defect may be seen naturally; retain as a failure, never convert to a cold pass.
     const c=f.dom?.cardRect,a=f.dom?.origins?.[0]?.anchorRect;const exactStale=Array.isArray(c)&&Array.isArray(a)&&f.dom.cardCount===1&&f.dom.activeCount===1&&f.dom.origins[0].parent==='board'&&Math.abs(a[0]-c[0])<=.2&&Math.abs(a[1]-c[1]-3)<=.2&&Math.abs(a[2]-c[2])<=.2;
     if(lane==='old'&&phase==='cold'&&['frame-deadline','deadline'].includes(f.reason)&&f.card?.loaded&&f.card?.fadeDone&&f.card?.identity&&f.card?.opacity>=.99&&f.card?.portal&&!f.card?.aligned&&exactStale){oldKnownNegativeCold=true;return false;} // Existing R6 exact negative exception, not a cold pass.
     if(phase==='cold')return false; // Retain all other strict failures while collecting separate diagnostic evidence.
     throw Error('GEOMETRY_COLD_FAILED_'+phase);
   }
 };
 const seed=async(p)=>{
   // Deliberately separate controlled fixture from cold acceptance. Let the real scheduled rescans drain.
   await p.waitForTimeout(1100);
   await p.evaluate(()=>{
     const card=document.querySelector('.dashboard-container .welcome-card'),wrap=card?.closest('.view-wrapper');
     if(!card||!wrap)throw Error('geometry_missing_wrapper');
     if([...wrap.classList].some(x=>/^content-transition-(?:enter|leave)-(?:from|active|to)$/.test(x)))throw Error('geometry_unfinished_route');
     const cardRect=card.getBoundingClientRect(),origin=document.querySelector('.winter-snow-origin.is-paper-holiday.is-active'),a=origin?.querySelector('.winter-snow-anchor'),img=origin?.querySelector('img.winter-scene-sleigh');
     if(!a||!img?.complete||img.naturalWidth!==220||img.naturalHeight!==114)throw Error('geometry_missing_static_art');
     if(origin.parentElement!==card.closest('.main-board'))throw Error('geometry_not_desktop_portal');
     window.__harkGeometryControl={card,wrap,origin,a,img,baseline:cardRect.top};
     wrap.classList.add('content-transition-enter-from');
   });
   // Native viewport resize, not a dispatched resize or fabricated measure call. Seed the genuine 3px sampled anchor.
   await p.setViewportSize({width:1442,height});
   await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
   await p.setViewportSize({width,height});
   const s=await p.evaluate(async()=>{
     const o=window.__harkGeometryControl,deadline=performance.now()+2500;
     const frame=()=>new Promise((resolve,reject)=>{const left=deadline-performance.now();if(left<=0)return reject(Error('geometry_seed_deadline'));let id;const tm=setTimeout(()=>{cancelAnimationFrame(id);reject(Error('geometry_seed_deadline'))},left);id=requestAnimationFrame(()=>{clearTimeout(tm);resolve()})});
     let consecutive=0,rows=[];
     while(true){
       const y=new DOMMatrixReadOnly(getComputedStyle(o.wrap).transform).m42,card=o.card.getBoundingClientRect(),anchor=o.a.getBoundingClientRect();
       const aligned=[anchor.top-card.top,anchor.left-card.left,anchor.width-card.width].every(x=>Math.abs(x)<=.2);
       const translated=Math.abs(y-3)<=.05&&Math.abs(card.top-o.baseline-3)<=.2;
       rows.push({ms:performance.now(),card:[card.x,card.y,card.width],anchor:[anchor.x,anchor.y,anchor.width],y,aligned,translated});
       consecutive=aligned&&translated?consecutive+1:0;
       if(consecutive>=6)return {rows:rows.slice(-6),stable:consecutive,baseline:o.baseline};
       await frame();
     }
   });report('seed',s);assert.equal(s.stable,6);
 };
 const scenario=async(p,cancel)=>{
  const r=await p.evaluate(async({cancel,candidate})=>{
    const o=window.__harkGeometryControl,rows=[],events=[],start=performance.now(),deadline=start+2500;
    const frame=()=>new Promise(resolve=>{const left=deadline-performance.now();if(left<=0)return resolve(false);let id;const tm=setTimeout(()=>{cancelAnimationFrame(id);resolve(false)},left);id=requestAnimationFrame(()=>{clearTimeout(tm);resolve(true)})});
    const matrix=()=>{const v=getComputedStyle(o.wrap).transform;return v==='none'?0:new DOMMatrixReadOnly(v).m42};
    const on=e=>{if(e.target===o.wrap&&e.propertyName==='transform')events.push({kind:e.type,ms:performance.now()-start,elapsed:e.elapsedTime})};
    for(const k of ['transitionrun','transitionstart','transitionend','transitioncancel'])o.wrap.addEventListener(k,on);
    const measure=()=>{const c=o.card.getBoundingClientRect(),a=o.a.getBoundingClientRect(),w=getComputedStyle(o.wrap);
      const ids=o.card.isConnected&&o.wrap.isConnected&&o.a.isConnected&&o.img.isConnected&&document.querySelector('.dashboard-container .welcome-card')===o.card&&o.card.closest('.view-wrapper')===o.wrap&&o.origin.querySelector('.winter-snow-anchor')===o.a&&o.origin.querySelector('img.winter-scene-sleigh')===o.img;
      const delta=[a.left-c.left,a.top-c.top,a.width-c.width];
      const row={ms:performance.now()-start,card:[c.x,c.y,c.width,c.height],anchor:[a.x,a.y,a.width,a.height],delta,y:matrix(),inlineTranslate:String(o.a.style.translate||'').split(' ').map(x=>Number.parseFloat(x)).filter(Number.isFinite),same:ids,loaded:o.img.complete&&o.img.naturalWidth===220&&o.img.naturalHeight===114,foreground:document.visibilityState==='visible'&&!document.hidden,transforms:w.transitionProperty.split(',').map(x=>x.trim()).includes('transform')||w.transitionProperty==='all'};
      rows.push(row);return row;
    };
    let sawIntermediate=false,reverse=false,release=false,stable=0,stale=0,maxStale=0,firstReady=null;
    try {
      o.wrap.classList.add('content-transition-enter-active');
      if(!await frame())return {kind:'setup_deadline',rows,events};
      const init=measure();if(!init.transforms||Math.abs(init.y-3)>.05)return {kind:'bad_transition_start',rows,events};
      o.wrap.classList.remove('content-transition-enter-from');o.wrap.classList.add('content-transition-enter-to');
      let releaseStamp=performance.now()-start;
      // Genuine CSS transition renders; cancellation uses a real mid-transition class reversal, never a synthetic event.
      do{
        const q=measure();
        if(!q.same||!q.loaded||!q.foreground)return {kind:'identity_or_art',rows,events};
        if(q.y>.02&&q.y<2.98)sawIntermediate=true;
        if(cancel&&!reverse&&sawIntermediate){
          o.wrap.classList.remove('content-transition-enter-to');o.wrap.classList.add('content-transition-enter-from');reverse=true;
        }else if(cancel&&reverse&&!release&&q.y>=2.95){
          o.wrap.classList.remove('content-transition-enter-from');o.wrap.classList.add('content-transition-enter-to');release=true;releaseStamp=performance.now()-start;
        }
        const endObserved=events.some(x=>x.kind==='transitionend'&&x.ms>=releaseStamp);
        const done=endObserved&&(!cancel||release)&&Math.abs(q.y)<=.02&&Math.abs(q.card[1]-o.baseline)<=.2;
        q.postEnd=done;
        const aligned=q.delta.every(x=>Math.abs(x)<=.2);
        stable=done&&aligned?stable+1:0;
        stale=done&&Math.abs(q.delta[1]-3)<=.2&&Math.abs(q.delta[0])<=.2&&Math.abs(q.delta[2])<=.2?stale+1:0;
        maxStale=Math.max(maxStale,stale);
        if(stable>=6&&firstReady===null)firstReady=q.ms;
        if(candidate&&stable>=6){
          if(cancel&&(!sawIntermediate||!events.some(x=>x.kind==='transitioncancel')))return {kind:'missing_real_cancel',rows,events,sawIntermediate,reverse,release,stable,maxStale,firstReady};
          if(!events.some(x=>x.kind==='transitionend'))return {kind:'missing_real_end',rows,events,sawIntermediate,reverse,release,stable,maxStale,firstReady};
          return {kind:'aligned',rows,events,sawIntermediate,reverse,release,stable,maxStale,firstReady};
        }
        if(!await frame())break;
      }while(true);
      const observed=!candidate&&maxStale>=6;
      return {kind:observed&&firstReady!==null?'observed_stale_recovered':observed&&stale>=6?'observed_stale_deadline':'deadline',rows,events,sawIntermediate,reverse,release,stable,stale,maxStale,firstReady,originalDeadlinePassed:firstReady!==null&&firstReady<=2500};
    }finally{
      for(const k of ['transitionrun','transitionstart','transitionend','transitioncancel'])o.wrap.removeEventListener(k,on);
      o.wrap.classList.remove('content-transition-enter-from','content-transition-enter-to','content-transition-enter-active');
    }
  },{cancel,candidate:lane==='candidate'});
  for(let i=0;i<r.rows.length;i++)report('transition-frame',{cancel,ordinal:i,...r.rows[i]});
  const {rows,...rest}=r;report('transition-result',{cancel,...rest,frames:rows.length});
  if(lane==='old'){
    assert(['observed_stale_recovered','observed_stale_deadline'].includes(r.kind),'old must reproduce >=6 consecutive exact +3px frames after own transitionend, no other failure accepted');
    assert(r.maxStale>=6);
    if(r.kind==='observed_stale_deadline')assert(r.stale>=6&&r.firstReady===null&&!r.originalDeadlinePassed);
    else assert(r.firstReady!==null&&r.firstReady<=2500&&r.originalDeadlinePassed);
    assert(r.events.some(x=>x.kind==='transitionend'),'old must actually execute a real transform transition');
    assert(!cancel);
  }else{
    assert.equal(r.kind,'aligned','candidate same controlled transition did not align');
    assert(r.stable>=6&&r.firstReady!==null&&r.firstReady<=2500&&r.maxStale<6);
    assert(r.events.some(x=>x.kind==='transitionend'));
    if(cancel)assert(r.sawIntermediate&&r.reverse&&r.release&&r.events.some(x=>x.kind==='transitioncancel'));
  }
 };
 try{
  globalThis.__harkGeometryStage='launch';report('stage',{step:'launch',state:'begin'});
  browser=await launch();
  assert.equal(browser.version(),which==='webkit'?'26.0':'141.0.7390.37');report('stage',{step:'launch',state:'pass'});
  globalThis.__harkGeometryStage='sterile-global';report('stage',{step:'sterile-global',state:'begin'});
  await harkSterileFrameReady(browser,which,'same-engine-sterile-before-cold-contexts');report('stage',{step:'sterile-global',state:'pass'});
  globalThis.__harkGeometryStage='sterile-profile';report('stage',{step:'sterile-profile',state:'begin'});
  await harkSterileFrameReady(browser,which,'same-profile-sterile-before-fresh-context',{...profile,height,motion});report('stage',{step:'sterile-profile',state:'pass'});
  const opts={fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,viewport:{width,height},colorScheme:theme,hasTouch:false,isMobile:false,reducedMotion:motion};
  globalThis.__harkGeometryStage='open';report('stage',{step:'open',state:'begin'});
  const [ctx,p]=await open(browser,site.base,opts,true);report('stage',{step:'open',state:'pass'});
  try{
    globalThis.__harkGeometryStage='cold';const coldPassed=await runCold(p,'cold');
    globalThis.__harkGeometryStage='controlled';
    // Controlled fixture explicitly runs after the real unmodified cold witness (old failure retained).
    await seed(p);await scenario(p,false);
    if(!coldPassed&&!oldKnownNegativeCold){report('diagnostic-only',{coldPassed:false,controlled:1,releaseEligible:false});globalThis.__harkGeometryStage='diagnostic-cold-failed';throw Error('GEOMETRY_COLD_FAILED_DIAGNOSTIC_ONLY');}
    if(lane==='candidate'){
      assert(coldPassed);
      // A second genuine interrupted normal transition, then actual router leave/reenter.
      if(mode==='normal'){await seed(p);await scenario(p,true);}
      globalThis.__harkGeometryStage='route-reentry';const oldCard=await p.locator('.dashboard-container .welcome-card').elementHandle();assert(oldCard);
      await p.evaluate(()=>{location.hash='#/profile'});await p.waitForURL(/#\/profile(?:\?|$)/);
      await p.locator('.dashboard-container .welcome-card').waitFor({state:'detached',timeout:7000});
      assert.equal(await oldCard.evaluate(n=>n.isConnected),false);
      await p.evaluate(()=>{location.hash='#/dashboard'});await p.waitForURL(/#\/dashboard(?:\?|$)/);
      await runCold(p,'route-reentry');
      const newCard=await p.locator('.dashboard-container .welcome-card').elementHandle();assert(newCard);assert.equal(await newCard.evaluate(n=>n===window.__harkGeometryControl?.card),false);
      report('cleanup-reentry',{oldDetached:true,newCard:true});

      globalThis.__harkGeometryStage='listener-lifecycle';
      // Independent lifecycle instrumentation only after the original cold and first natural reentry gates.
      // Preserve actual EventTarget behavior, record numeric IDs of real own-wrapper registrations, restore exact descriptors.
      await p.evaluate(()=>{
        const proto=EventTarget.prototype,ad=Object.getOwnPropertyDescriptor(proto,'addEventListener'),rd=Object.getOwnPropertyDescriptor(proto,'removeEventListener');
        const ids=new WeakMap();let next=0;const rows=[];let errors=0;
        const id=x=>{if(!ids.has(x))ids.set(x,++next);return ids.get(x)};
        const record=(kind,target,args)=>{
          try{const [type,cb,opt]=args;if((type!=='transitionend'&&type!=='transitioncancel')||!(target instanceof Element)||!target.classList.contains('view-wrapper')||!cb||!['object','function'].includes(typeof cb))return;
          if(rows.length>=128){errors++;return;}
          rows.push({kind,target:id(target),callback:id(cb),type,capture:typeof opt==='boolean'?opt:!!opt?.capture,stamp:performance.now()});
          }catch{errors++}
        };
        const add=function(...args){const result=Reflect.apply(ad.value,this,args);record('add',this,args);return result};
        const rem=function(...args){const result=Reflect.apply(rd.value,this,args);record('remove',this,args);return result};
        Object.defineProperty(proto,'addEventListener',{...ad,value:add});Object.defineProperty(proto,'removeEventListener',{...rd,value:rem});
        window.__harkLifecycle={rows,id,errorCount:()=>errors,restore:()=>{Object.defineProperty(proto,'addEventListener',ad);Object.defineProperty(proto,'removeEventListener',rd);return proto.addEventListener===ad.value&&proto.removeEventListener===rd.value}};
      });
      let lifecycleFailed=false,pairs=[];
      const navigate=async(route)=>{await p.evaluate(r=>{location.hash='#/'+r},route);await p.waitForURL(new RegExp('#/'+route+'(?:\\?|$)'));};
      const leave=async()=>{await navigate('profile');await p.locator('.dashboard-container .welcome-card').waitFor({state:'detached',timeout:7000})};
      let finalLedger=null;
      const enterPair=async(n,final=false)=>{
        await navigate('dashboard');
        await runCold(p,'lifecycle-reentry-'+n);
        // The original real cold+pose witness has already required 6 stable frames at the actual route.
        // Read final active card/anchor/portal and listener pair in one task, not a transient during Vue migration.
        const snap=await p.evaluate(final=>{
          const l=window.__harkLifecycle,card=document.querySelector('.dashboard-container .welcome-card'),w=card?.closest('.view-wrapper');
          const img=window.__harkStaticWitnessElement,origin=img?.closest('.winter-snow-origin'),a=origin?.querySelector('.winter-snow-anchor');
          if(!w||!card||!a||!img?.isConnected||document.querySelector('.winter-snow-origin.is-paper-holiday.is-active .winter-paper-scene > img.winter-scene-sleigh')!==img||origin.parentElement!==card.closest('.main-board')||l.errorCount())throw Error('lifecycle_actual_target');
          const c=card.getBoundingClientRect(),b=a.getBoundingClientRect();
          const delta=[b.left-c.left,b.top-c.top,b.width-c.width];
          if(!delta.every(v=>Math.abs(v)<=.2)||[...w.classList].some(x=>/^content-transition-(?:enter|leave)-(?:from|active|to)$/.test(x)))throw Error('lifecycle_not_stable');
          const target=l.id(w),adds=l.rows.filter(x=>x.kind==='add'&&x.target===target&&!x.capture);
          const callbacks=[...new Set(adds.filter(x=>x.type==='transitionend').map(x=>x.callback))].filter(cb=>adds.some(x=>x.type==='transitioncancel'&&x.callback===cb));
          const current=callbacks.filter(cb=>!l.rows.some(x=>x.kind==='remove'&&x.target===target&&x.callback===cb&&(x.type==='transitionend'||x.type==='transitioncancel')));
          if(current.length!==1)throw Error('lifecycle_active_pair_count');
          const callback=current[0],exact=adds.filter(x=>x.callback===callback);if(exact.length!==2)throw Error('lifecycle_duplicate_registered');
          const pair={target,callback,delta,active:true};
          // Restore in same task as final active-pair snapshot: no post-snapshot race.
          return {pair,ledger:final?{rows:l.rows,errors:l.errorCount(),restored:l.restore()}:null};
        },final);
        if(final)finalLedger=snap.ledger;
        return snap.pair;
      };
      try{
        await leave();
        const first=await enterPair(1);pairs.push(first);
        await leave();
        await p.waitForFunction(({target,callback})=>{
          const l=window.__harkLifecycle,r=l.rows.filter(x=>x.kind==='remove'&&x.target===target&&x.callback===callback&&!x.capture);
          return !l.errorCount()&&r.length===2&&r.some(x=>x.type==='transitionend')&&r.some(x=>x.type==='transitioncancel');
        },first,{timeout:7000});
        const second=await enterPair(2,true);pairs.push(second);
        assert(first.callback!==second.callback,'listener callback must be rebound after detach');
      }catch(e){lifecycleFailed=true;throw e}
      finally{
        const ledger=finalLedger||await p.evaluate(()=>{const l=window.__harkLifecycle;return {rows:l.rows,errors:l.errorCount(),restored:l.restore()}});report('listener-lifecycle',{...ledger,pairs,passed:!lifecycleFailed});
        assert(ledger.restored&&ledger.errors===0);
      }
    }
    report('arm-pass',{negative:lane==='old',controlled:1,routeReentry:lane==='candidate',coldPassed,oldKnownNegativeCold,gateMs:2500,consecutive:6,tolerance:.2});
  }finally{await ctx.close();}
 }finally{if(browser)await browser.close();await site.close();}
})().catch(e=>{console.error('HARK_GEOMETRY_CONTROL result=fail stage='+String(globalThis.__harkGeometryStage||'admission')+' kind='+(/^GEOMETRY_COLD_FAILED_/.test(String(e?.message||''))?'cold':e?.name==='AssertionError'?'assertion':'other'));process.exitCode=1});
