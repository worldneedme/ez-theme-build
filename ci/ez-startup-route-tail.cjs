 
 const startupVariant=process.env.HARK_STARTUP_VARIANT;
 assert(startupVariant==='c'&&!online&&!process.env.NOTICE_BASE_URL);
 const width=1440,height=900,theme='light',mode='normal',profile={engine:which,width,theme,mode};
 const expectedIndex=process.env.HARK_GEOMETRY_INDEX;
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync('dist/index.html')).digest('hex'),expectedIndex);
 const opts={fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,viewport:{width,height},colorScheme:theme,hasTouch:false,isMobile:false,reducedMotion:'no-preference'};
 globalThis.__startupStage='launch';
 const mark=(name,part)=>{globalThis.__startupStage=name+'-'+part;console.log('EZ_STARTUP_ROUTE_STAGE '+globalThis.__startupStage)};
 const check=async(p,name,expectTransition)=>{
   mark(name,'probe');
   let r;
   try{r=await probe(p,profile);verify(r,width,theme,mode)}
   catch(e){
    const raw=String(e?.message||''),m=raw.match(/static-atomic-ready (\{.*\})/);
    let reason='other',frames=null,ready=null;
    if(m)try{const q=JSON.parse(m[1]);const known=['route-or-search','foreground-lost','duplicate-active-sleigh','missing-original-shadow','art-violated-static-contract-during-entry','art-drift-during-entry','frame-deadline','deadline'];if(known.includes(q.reason))reason=q.reason;if(Number.isFinite(q.readyMs))ready=q.readyMs;if(Number.isInteger(q.readyFrames))frames=q.readyFrames}catch{}
    else if(raw.startsWith('static sleigh pose failed')||raw.startsWith('static sleigh entrance'))reason='static-pose';
    else if(raw==='static scene settle deadline')reason='settle-deadline';
    console.log('EZ_STARTUP_ROUTE_DIAG '+JSON.stringify({stage:globalThis.__startupStage,reason,ready,frames}));throw e;
   }
   mark(name,'snapshot');
   const snap=await p.evaluate(()=>{
    const c=document.querySelector('.dashboard-container .welcome-card'),w=c?.closest('.view-wrapper');
    const a=document.querySelector('.winter-snow-origin.is-active .winter-snow-anchor'),o=a?.closest('.winter-snow-origin');
    if(!c||!w||!a||!o)throw Error('startup_route_missing');
    const x=c.getBoundingClientRect(),y=a.getBoundingClientRect(),cs=getComputedStyle(c);
    const events=window.__startupRouteEvents;
    return {delta:[y.left-x.left,y.top-x.top,y.width-x.width],portal:o.parentElement===c.closest('.main-board'),settled:![...w.classList].some(t=>/^content-transition-(?:enter|leave)-(?:from|active|to)$/.test(t)),cardOpacity:Number(cs.opacity),cardFade:cs.animationName==='cardFadeUp'&&cs.animationDuration==='0.35s',events:events?.rows||[],lost:events?.lost||0};
   });
   const align=snap.delta.every(v=>Math.abs(v)<=.2),opacity=snap.cardOpacity>=.99,ledger=snap.lost===0;
   console.log('EZ_STARTUP_ROUTE_DIAG '+JSON.stringify({stage:globalThis.__startupStage,align,portal:snap.portal,settled:snap.settled,opacity,cardFade:snap.cardFade,ledger}));
   assert(align&&snap.portal&&snap.settled&&opacity&&snap.cardFade&&ledger);
   mark(name,'events');
   const wrapper=snap.events.filter(x=>x.role==='wrapper-dashboard'),card=snap.events.filter(x=>x.role==='card');

   const starts=wrapper.filter(x=>x.kind==='transitionstart').length,ends=wrapper.filter(x=>x.kind==='transitionend').length;
   const cardStarts=card.filter(x=>x.kind==='animationstart').length,cardEnds=card.filter(x=>x.kind==='animationend').length;
   console.log('EZ_STARTUP_ROUTE_DIAG '+JSON.stringify({stage:globalThis.__startupStage,wrapperStarts:starts,wrapperEnds:ends,cardStarts,cardEnds,expected:expectTransition,wrapperTrusted:wrapper.every(x=>x.trusted),cardTrusted:card.every(x=>x.trusted)}));
   assert(wrapper.every(x=>x.trusted)&&card.every(x=>x.trusted)&&cardStarts>=1&&cardEnds>=1);
   if(expectTransition)assert(starts>=1&&ends>=1);else assert(wrapper.length===0);
   console.log('EZ_STARTUP_ROUTE '+JSON.stringify({name,ready:r.ready.readyMs,frames:r.ready.readyFrames,maxCenterError:r.maxCenterError,wrapperStarts:starts,wrapperEnds:ends,cardStarts,cardEnds,portal:snap.portal,settled:snap.settled,delta:snap.delta}));
 };
 const clear=async p=>p.evaluate(()=>{window.__startupRouteEvents.rows.length=0;window.__startupRouteEvents.lost=0});
 const shopSettled=async(p,stage)=>{
  globalThis.__startupStage=stage;console.log('EZ_STARTUP_ROUTE_STAGE '+stage);
  let withinDeadline=true;try{await p.waitForFunction(()=>{
   const shop=document.querySelector('.shop-container'),w=shop?.closest('.view-wrapper'),l=window.__startupRouteEvents;
   if(!w||!w.isConnected||!l||l.lost)return false;
   const rows=l.rows.filter(x=>x.role==='wrapper-shop'&&x.trusted);
   return rows.some(x=>x.kind==='transitionstart')&&rows.some(x=>x.kind==='transitionend')&&![...w.classList].some(t=>/^content-transition-(?:enter|leave)-(?:from|active|to)$/.test(t));
  },null,{timeout:2500})}catch{withinDeadline=false}
  const q=await p.evaluate(()=>{const w=document.querySelector('.shop-container')?.closest('.view-wrapper'),l=window.__startupRouteEvents,rows=l.rows.filter(x=>x.role==='wrapper-shop');return {start:rows.filter(x=>x.kind==='transitionstart').length,end:rows.filter(x=>x.kind==='transitionend').length,trusted:rows.every(x=>x.trusted),settled:!!w?.isConnected&&![...w.classList].some(t=>/^content-transition-(?:enter|leave)-(?:from|active|to)$/.test(t)),ledger:l.lost===0}});
  console.log('EZ_STARTUP_ROUTE_DIAG '+JSON.stringify({stage,withinDeadline,...q}));assert(withinDeadline&&q.start>=1&&q.end>=1&&q.trusted&&q.settled&&q.ledger);return q;
 };
 const initialExpected=false;
 try{
  browser=await launch();assert.equal(browser.version(),which==='webkit'?'26.0':'141.0.7390.37');
  let state;
  {globalThis.__startupStage='login-open';console.log('EZ_STARTUP_ROUTE_STAGE login-open');const [ctx,p]=await open(browser,site.base,opts,true);
   try{await check(p,'login-dashboard',initialExpected);globalThis.__startupStage='auth-state';console.log('EZ_STARTUP_ROUTE_STAGE auth-state');state=await ctx.storageState();assert(state.origins.some(x=>x.origin===site.base&&x.localStorage.length>0))}finally{await ctx.close()}}
  {globalThis.__startupStage='direct-dashboard-open';console.log('EZ_STARTUP_ROUTE_STAGE direct-dashboard-open');const [ctx,p]=await open(browser,site.base,{...opts,storageState:state,fixtureAuthenticatedRoute:'dashboard'},true);
   try{
    await check(p,'direct-dashboard',initialExpected);
    await clear(p);globalThis.__startupStage='site-shop-nav';console.log('EZ_STARTUP_ROUTE_STAGE site-shop-nav');await p.evaluate(()=>{location.hash='#/shop'});await p.waitForURL(/#\/shop(?:\?|$)/);
    await p.locator('.dashboard-container .welcome-card').waitFor({state:'detached',timeout:7000});
    await shopSettled(p,'site-shop-settled');
    await clear(p);globalThis.__startupStage='site-return-nav';console.log('EZ_STARTUP_ROUTE_STAGE site-return-nav');await p.evaluate(()=>{location.hash='#/dashboard'});await p.waitForURL(/#\/dashboard(?:\?|$)/);
    await check(p,'site-return-dashboard',true);
    globalThis.__startupStage='logout-nav';console.log('EZ_STARTUP_ROUTE_STAGE logout-nav');
    await p.evaluate(()=>{window.__startupSameDocument=true});
    await p.locator('.user-avatar-container .avatar-wrapper').click();
    const menu=p.locator('.user-avatar-container .dropdown-menu button.menu-item');await menu.first().waitFor({state:'visible',timeout:2500});assert.equal(await menu.count(),2);
    await menu.last().click();await p.waitForURL(/#\/login(?:\?|$)/);
    assert(await p.evaluate(()=>window.__startupSameDocument===true&&!localStorage.getItem('token')));
    await clear(p);
    globalThis.__startupStage='relogin-nav';console.log('EZ_STARTUP_ROUTE_STAGE relogin-nav');
    await p.locator('#email').fill('notice-fixture@example.test');await p.locator('#password').fill('FixtureOnlyNoServicePassword!1');await p.locator('button[type=submit]').click();
    await p.waitForURL(/#\/dashboard(?:\?|$)/,{timeout:60000,waitUntil:'domcontentloaded'});
    assert(await p.evaluate(()=>window.__startupSameDocument===true));
    await check(p,'relogin-dashboard',true);
    globalThis.__startupStage='hard-reload-nav';console.log('EZ_STARTUP_ROUTE_STAGE hard-reload-nav');
    await p.reload({waitUntil:'domcontentloaded'});assert(await p.evaluate(()=>window.__startupSameDocument!==true));
    await check(p,'reload-dashboard',false);
   }finally{await ctx.close()}}
  {globalThis.__startupStage='direct-shop-open';console.log('EZ_STARTUP_ROUTE_STAGE direct-shop-open');const [ctx,p]=await open(browser,site.base,{...opts,storageState:state,fixtureAuthenticatedRoute:'shop'},true);
   try{
    const q=await shopSettled(p,'direct-shop-settled');console.log('EZ_STARTUP_SHOP '+JSON.stringify({start:q.start,end:q.end}));
    await clear(p);globalThis.__startupStage='shop-return-nav';console.log('EZ_STARTUP_ROUTE_STAGE shop-return-nav');await p.evaluate(()=>{location.hash='#/dashboard'});await p.waitForURL(/#\/dashboard(?:\?|$)/);
    await check(p,'shop-return-dashboard',true);
   }finally{await ctx.close()}}
  console.log('EZ_STARTUP_ROUTE_VERDICT pass scenarios=6 shop_initial=1 strict=1 production=0');
 }finally{if(browser)await browser.close();await site.close();}
})().catch(e=>{console.error('EZ_STARTUP_ROUTE_FAILED stage='+String(globalThis.__startupStage||'launch')+' kind='+((e?.name==='AssertionError')?'assertion':(e?.name==='TimeoutError'?'timeout':'other')));process.exitCode=1});
