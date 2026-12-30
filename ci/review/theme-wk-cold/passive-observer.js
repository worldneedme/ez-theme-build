() => {
  const rows=[], entries=[], seen=new Set(), supported={longtask:false,paint:false};
  let stopped=false,overflow=false,mutations=0,visits=0,card=null,origin=null,art=null;
  const selectors={card:'.dashboard-container .welcome-card',origin:'.winter-snow-origin',art:'img.winter-scene-sleigh'};
  const push=(kind,trusted=false,once=false)=>{
    if(stopped||(once&&seen.has(kind)))return;
    if(rows.length>=64){overflow=true;return}
    rows.push([kind,performance.now(),trusted===true]);if(once)seen.add(kind)
  };
  const route=()=>{
    if(/^#\/login(?:\?|$)/.test(location.hash))push('login-route',false,true);
    if(/^#\/dashboard(?:\?|$)/.test(location.hash)&&seen.has('login-route')&&(seen.has('login-click')||seen.has('login-submit')))push('dashboard-route',false,true);
  };
  const attrs=new MutationObserver(()=>{
    if(stopped)return;
    if(card?.classList.contains('card-animate'))push('card-loaded',false,true);
    if(origin?.classList.contains('is-active'))push('portal-active',false,true);
  });
  const visit=root=>{
    if(stopped||root.nodeType!==1)return;
    if(++visits>4096){overflow=true;mo.disconnect();return}
    const find=s=>root.matches(s)?root:root.querySelector(s);
    if(!card){const e=find(selectors.card);if(e?.isConnected){card=e;push('card',false,true);attrs.observe(e,{attributes:true,attributeFilter:['class']});if(e.classList.contains('card-animate'))push('card-loaded',false,true)}}
    if(!origin||!seen.has('portal')){const e=find(selectors.origin);if(e?.isConnected){origin=e;attrs.observe(e,{attributes:true,attributeFilter:['class']});if(e.parentElement?.matches('.main-board,.welcome-card'))push('portal',false,true);if(e.classList.contains('is-active'))push('portal-active',false,true)}}
    if(!art){const e=find(selectors.art);if(e?.isConnected){art=e;push('art',false,true);if(e.complete&&e.naturalWidth>0)push('art-ready-at-observation',false,true)}}
  };
  const mo=new MutationObserver(rs=>{
    if(stopped)return;if(++mutations>512){mutations=512;overflow=true;mo.disconnect();return}
    route();
    for(const r of rs)for(const node of r.addedNodes)visit(node);
  });
  mo.observe(document,{subtree:true,childList:true});
  const listeners=[];
  const listen=(target,type,fn)=>{target.addEventListener(type,fn,true);listeners.push([target,type,fn])};
  listen(window,'hashchange',route);listen(window,'popstate',route);
  listen(document,'click',e=>{if(e.isTrusted&&/^#\/login(?:\?|$)/.test(location.hash)&&e.target?.closest?.('button[type=submit]')&&document.querySelector('#email')&&document.querySelector('#password'))push('login-click',true,true)});
  listen(document,'submit',e=>{if(e.isTrusted&&e.target?.querySelector('#email')&&e.target?.querySelector('#password'))push('login-submit',true,true)});
  for(const k of ['load','error'])listen(document,k,e=>{if(e.target?.matches?.(selectors.art))push(k==='load'?'art-load':'art-error',e.isTrusted,true)});
  for(const [event,kind] of [['animationstart','start'],['animationend','end'],['animationcancel','cancel']])listen(document,event,e=>{if(/^cardFadeUp(?:-[a-f0-9]{8})?$/.test(e.animationName)&&e.target?.matches?.(selectors.card))push('card-'+kind,e.isTrusted)});
  for(const [event,kind] of [['transitionstart','start'],['transitionend','end'],['transitioncancel','cancel']])listen(document,event,e=>{if(e.propertyName==='transform'&&e.target?.matches?.('.view-wrapper'))push('wrapper-'+kind,e.isTrusted)});
  listen(document,'visibilitychange',e=>push('visibility',e.isTrusted));listen(window,'focus',e=>push('focus',e.isTrusted));listen(window,'blur',e=>push('blur',e.isTrusted));
  const po=[];
  const collect=(kind,list)=>{for(const e of list){if(entries.length>=64){overflow=true;break}entries.push([kind,e.startTime,e.duration])}};
  for(const kind of Object.keys(supported)){try{if(typeof PerformanceObserver==='function'&&PerformanceObserver.supportedEntryTypes?.includes(kind)){const o=new PerformanceObserver(list=>collect(kind,list.getEntries()));o.observe({type:kind,buffered:true});po.push([kind,o]);supported[kind]=true}}catch{}}
  route();if(document.documentElement)visit(document.documentElement);
  let receipt=null;
  Object.defineProperty(window,'__ezPassiveColdReceipt',{value:(readyStart)=>{
    if(receipt)return null;const stop=performance.now();
    mo.disconnect();attrs.disconnect();for(const [kind,o] of po){collect(kind,o.takeRecords());o.disconnect()}for(const [target,type,fn] of listeners)target.removeEventListener(type,fn,true);
    stopped=true;const eventKinds=["login-route","dashboard-route","login-submit","card","card-loaded","portal","portal-active","art","art-ready-at-observation","art-load","art-error","card-start","card-end","card-cancel","wrapper-start","wrapper-end","wrapper-cancel","visibility","focus","blur","login-click"],entryKinds=["longtask","paint"];
    receipt={readyStart,stop,rows:rows.map(([kind,t,trust])=>[eventKinds.indexOf(kind),t,trust]),entries:entries.map(([kind,t,d])=>[entryKinds.indexOf(kind),t,d]),supported,mutations,overflow,visible:document.visibilityState==='visible'&&!document.hidden,focused:document.hasFocus()};return receipt;
  },configurable:false});
}