import pathlib,sys
p=pathlib.Path(sys.argv[1]);s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise RuntimeError('startup route anchor')
 s=s.replace(a,b,1)
once('fixtureVoucherCredits=0, ...browserOptions','fixtureVoucherCredits=0, fixtureAuthenticatedRoute, ...browserOptions')
once('  let servedNotices = 0;',"""  await ctx.addInitScript(()=>{
   if(window.top!==window)return;
   const d={rows:[],lost:0};Object.defineProperty(window,'__startupRouteEvents',{value:d});
   const record=e=>{
    const t=e.target;if(!(t instanceof Element))return;
    let role=null;
    if(e.type.startsWith('transition')&&e.propertyName==='transform'&&t.classList.contains('view-wrapper')){
     role=t.querySelector('.dashboard-container')?'wrapper-dashboard':t.querySelector('.shop-container')?'wrapper-shop':'wrapper-other';
    }else if(e.type.startsWith('animation')&&e.animationName==='cardFadeUp'&&t.classList.contains('welcome-card'))role='card';
    if(!role)return;if(d.rows.length>=128){d.lost++;return}
    d.rows.push({role,kind:e.type,trusted:e.isTrusted});
   };
   for(const k of ['transitionrun','transitionstart','transitionend','transitioncancel','animationstart','animationend','animationcancel'])document.addEventListener(k,record,{capture:true,passive:true});
  });
  let servedNotices = 0;""")
once("    await page.goto(base + (fixtureEntrySearch ? '/?'+fixtureEntrySearch+'#/dashboard' : '/#/login'), {waitUntil:'domcontentloaded'});", """    if(fixtureAuthenticatedRoute){
      assert(browserOptions.storageState&&['dashboard','shop'].includes(fixtureAuthenticatedRoute));
      await page.goto(base+'/?'+fixtureEntrySearch+'#/'+fixtureAuthenticatedRoute,{waitUntil:'domcontentloaded'});
      await page.waitForURL(new RegExp('#/'+fixtureAuthenticatedRoute+'(?:\\\\?|$)'));
      assert(new URL(page.url()).search==='?'+fixtureEntrySearch&&mockCounts.login===0);
      assert.deepEqual(errors,[]);return [ctx,page];
    }
    await page.goto(base + (fixtureEntrySearch ? '/?'+fixtureEntrySearch+'#/dashboard' : '/#/login'), {waitUntil:'domcontentloaded'});""")
p.write_text(s)
