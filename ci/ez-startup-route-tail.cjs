 
 const startupVariant=process.env.HARK_STARTUP_VARIANT;
 assert(['a','b'].includes(startupVariant)&&!online&&!process.env.NOTICE_BASE_URL);
 const width=1440,height=900,theme='light',mode='normal',profile={engine:which,width,theme,mode};
 const expectedIndex=process.env.HARK_GEOMETRY_INDEX;
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync('dist/index.html')).digest('hex'),expectedIndex);
 const opts={fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,viewport:{width,height},colorScheme:theme,hasTouch:false,isMobile:false,reducedMotion:'no-preference'};
 const check=async(p,name,expectTransition)=>{
   const r=await probe(p,profile);verify(r,width,theme,mode);
   const snap=await p.evaluate(()=>{
    const c=document.querySelector('.dashboard-container .welcome-card'),w=c?.closest('.view-wrapper');
    const a=document.querySelector('.winter-snow-origin.is-active .winter-snow-anchor'),o=a?.closest('.winter-snow-origin');
    if(!c||!w||!a||!o)throw Error('startup_route_missing');
    const x=c.getBoundingClientRect(),y=a.getBoundingClientRect(),cs=getComputedStyle(c);
    const events=window.__startupRouteEvents;
    return {delta:[y.left-x.left,y.top-x.top,y.width-x.width],portal:o.parentElement===c.closest('.main-board'),settled:![...w.classList].some(t=>/^content-transition-(?:enter|leave)-(?:from|active|to)$/.test(t)),cardOpacity:Number(cs.opacity),cardFade:cs.animationName==='cardFadeUp'&&cs.animationDuration==='0.35s',events:events?.rows||[],lost:events?.lost||0};
   });
   assert(snap.delta.every(v=>Math.abs(v)<=.2)&&snap.portal&&snap.settled&&snap.cardOpacity>=.99&&snap.cardFade&&snap.lost===0);
   const wrapper=snap.events.filter(x=>x.role==='wrapper-dashboard'),card=snap.events.filter(x=>x.role==='card');
   assert(wrapper.every(x=>x.trusted)&&card.every(x=>x.trusted));
   const starts=wrapper.filter(x=>x.kind==='transitionstart').length,ends=wrapper.filter(x=>x.kind==='transitionend').length;
   const cardStarts=card.filter(x=>x.kind==='animationstart').length,cardEnds=card.filter(x=>x.kind==='animationend').length;
   assert(cardStarts>=1&&cardEnds>=1);
   if(expectTransition)assert(starts>=1&&ends>=1);else assert(wrapper.length===0);
   console.log('EZ_STARTUP_ROUTE '+JSON.stringify({name,ready:r.ready.readyMs,frames:r.ready.readyFrames,maxCenterError:r.maxCenterError,wrapperStarts:starts,wrapperEnds:ends,cardStarts,cardEnds,portal:snap.portal,settled:snap.settled,delta:snap.delta}));
 };
 const clear=async p=>p.evaluate(()=>{window.__startupRouteEvents.rows.length=0;window.__startupRouteEvents.lost=0});
 const initialExpected=startupVariant==='a';
 try{
  browser=await launch();assert.equal(browser.version(),which==='webkit'?'26.0':'141.0.7390.37');
  let state;
  {const [ctx,p]=await open(browser,site.base,opts,true);
   try{await check(p,'login-dashboard',initialExpected);state=await ctx.storageState();assert(state.origins.some(x=>x.origin===site.base&&x.localStorage.length>0))}finally{await ctx.close()}}
  {const [ctx,p]=await open(browser,site.base,{...opts,storageState:state,fixtureAuthenticatedRoute:'dashboard'},true);
   try{
    await check(p,'direct-dashboard',initialExpected);
    await clear(p);await p.evaluate(()=>{location.hash='#/shop'});await p.waitForURL(/#\/shop(?:\?|$)/);
    await p.locator('.dashboard-container .welcome-card').waitFor({state:'detached',timeout:7000});
    await p.waitForFunction(()=>window.__startupRouteEvents.rows.some(x=>x.role.startsWith('wrapper-')&&x.kind==='transitionend'),null,{timeout:2500});
    await clear(p);await p.evaluate(()=>{location.hash='#/dashboard'});await p.waitForURL(/#\/dashboard(?:\?|$)/);
    await check(p,'site-return-dashboard',true);
   }finally{await ctx.close()}}
  {const [ctx,p]=await open(browser,site.base,{...opts,storageState:state,fixtureAuthenticatedRoute:'shop'},true);
   try{
    await p.waitForFunction(()=>document.querySelector('.shop-container')&&window.__startupRouteEvents.rows.some(x=>x.role==='wrapper-shop'&&x.kind==='transitionstart')&&window.__startupRouteEvents.rows.some(x=>x.role==='wrapper-shop'&&x.kind==='transitionend'),null,{timeout:2500});
    const q=await p.evaluate(()=>({events:window.__startupRouteEvents.rows.filter(x=>x.role==='wrapper-shop'),lost:window.__startupRouteEvents.lost}));
    assert(q.lost===0&&q.events.every(x=>x.trusted));console.log('EZ_STARTUP_SHOP '+JSON.stringify({start:q.events.filter(x=>x.kind==='transitionstart').length,end:q.events.filter(x=>x.kind==='transitionend').length}));
    await clear(p);await p.evaluate(()=>{location.hash='#/dashboard'});await p.waitForURL(/#\/dashboard(?:\?|$)/);
    await check(p,'shop-return-dashboard',true);
   }finally{await ctx.close()}}
  console.log('EZ_STARTUP_ROUTE_VERDICT pass scenarios=4 shop_initial=1 strict=1 production=0');
 }finally{if(browser)await browser.close();await site.close();}
})().catch(e=>{console.error('EZ_STARTUP_ROUTE_FAILED kind='+((e?.name==='AssertionError')?'assertion':(e?.name==='TimeoutError'?'timeout':'other')));process.exitCode=1});
