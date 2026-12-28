// Independent settled welcome-card visual/interaction proof, never a cold timing vote.
(async()=>{
 const engine=process.env.HARK_PARITY_ENGINE,role=process.env.EZ_FILL_ROLE;
 assert(['chromium','webkit'].includes(engine)&&['B','C'].includes(role));
 const site=await serve(),browser=await ({chromium,webkit})[engine].launch(),rows=[];
 try{
  assert.equal(browser.version(),engine==='webkit'?'26.0':'141.0.7390.37');
  for(const [width,height,theme] of [[1440,900,'light'],[1440,900,'dark'],[390,844,'light'],[390,844,'dark']]){
   const touch=width<=640;
   for(const motion of ['no-preference','reduce']){
    const [ctx,p]=await open(browser,site.base,{fixtureEntrySearch:'christmas=1',fixtureInitialTheme:theme,viewport:{width,height},colorScheme:theme,hasTouch:touch,isMobile:touch,reducedMotion:motion},true);
    try{
     await p.waitForFunction(()=>{
      const c=document.querySelector('.dashboard-container .welcome-card'),w=c?.closest('.view-wrapper'),n=document.querySelector('.winter-snow-origin.is-paper-holiday.is-active .winter-paper-scene > img.winter-scene-sleigh');
      return !!c&&c.classList.contains('card-animate')&&c.getAnimations().every(a=>a.playState==='finished'&&!a.pending)&&w?.getAnimations().every(a=>a.playState==='finished'&&!a.pending)&&!!n?.complete&&n.naturalWidth===220&&n.naturalHeight===114&&Number(getComputedStyle(c).opacity)>=.99;
     },null,{timeout:12000});
     const q=await p.evaluate(()=>{
      const c=document.querySelector('.dashboard-container .welcome-card'),btn=c?.querySelector('.checkin-btn'),title=c?.querySelector('.card-title'),n=document.querySelector('.winter-snow-origin.is-paper-holiday.is-active .winter-paper-scene > img.winter-scene-sleigh'),o=n?.closest('.winter-snow-origin'),a=o?.querySelector('.winter-snow-anchor');
      if(!c||!btn||!title||!n||!o||!a)throw Error('missing-visual-role');
      const cs=getComputedStyle(c),r=c.getBoundingClientRect(),br=btn.getBoundingClientRect(),ar=a.getBoundingClientRect(),art=n.getBoundingClientRect();
      const rect=e=>{const q=e.getBoundingClientRect();return [q.x,q.y,q.width,q.height]};
      const target=[title,btn,...c.querySelectorAll('.card-body p')].filter(e=>{const q=e.getBoundingClientRect();return q.width>0&&q.height>0});
      const area=(a,b)=>Math.max(0,Math.min(a.right,b.right)-Math.max(a.left,b.left))*Math.max(0,Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top));
      const hit=document.elementFromPoint(br.x+br.width/2,br.y+br.height/2);
      const mobile=innerWidth<=768&&cs.position!=='static',expected=mobile?c:(c.closest('.main-board')||document.body);
      let identity=cs.transform==='none';if(!identity)try{identity=new DOMMatrixReadOnly(cs.transform).isIdentity}catch{}
      const e=window.__ezFillVisualEvents;
      return {fill:cs.animationFillMode,name:cs.animationName,duration:parseFloat(cs.animationDuration),easing:cs.animationTimingFunction,opacity:Number(cs.opacity),identity,transformNone:cs.transform==='none',card:rect(c),button:rect(btn),title:rect(title),anchor:rect(a),delta:[ar.left-r.left,ar.top-(r.top-(mobile&&innerWidth<=360?4:0)),ar.width-r.width],portal:o.parentElement===expected,zeroOverlap:target.every(t=>area(t.getBoundingClientRect(),art)===0),hit:!!hit&&(btn===hit||btn.contains(hit)),artInert:getComputedStyle(n).pointerEvents==='none',buttonEnabled:!btn.disabled,events:e?.animations.slice(0,16)||[],lost:e?.lost||0};
     });
     assert(q.identity&&q.opacity===1&&q.portal&&q.zeroOverlap&&q.hit&&q.artInert&&q.buttonEnabled&&q.lost===0);
     assert(q.delta.every(v=>Math.abs(v)<=.2));
     if(motion==='no-preference'){
      assert.equal(q.fill,role==='B'?'both':'backwards');assert.equal(q.name,'cardFadeUp');assert.equal(q.easing,'ease');
      assert(Math.abs(q.duration-.35)<=.00001);
      const st=q.events.filter(x=>x.event==='animationstart'),en=q.events.filter(x=>x.event==='animationend');
      assert(st.length>=1&&en.length>=1&&st.length===en.length&&q.events.every(x=>x.trusted&&['animationstart','animationend'].includes(x.event)));
      assert(en.every(x=>Math.abs(x.elapsed-.35)<=.001));
     }else if(q.name!=='none'){
      assert.equal(q.fill,role==='B'?'both':'backwards');assert.equal(q.name,'cardFadeUp');
      assert(q.duration>=0&&q.duration<=.00002);
     }
     if(role==='C')assert(q.transformNone,'underlying welcome card must release retained identity transform');
     let png=null;
     if(motion==='reduce'){
      png=engine+'-'+width+'-'+theme+'.png';
      await p.locator('.dashboard-container .welcome-card').screenshot({path:'/hark-output/'+png,animations:'allow'});
     }
     const button=p.locator('.dashboard-container .welcome-card .checkin-btn');
     if(touch)await button.tap();else await button.click();
     const clicked=await p.evaluate(()=>window.__ezFillVisualEvents?.clicks===1);
     assert(clicked,'trusted checkin hit routing');
     rows.push({width,height,theme,motion,touch,png,...q,clicked});
    }finally{await ctx.close()}
   }
  }
  fs.writeFileSync('/hark-output/receipt.json',JSON.stringify({engine,role,rows}));
 }finally{await browser.close();await site.close()}
})().catch(()=>{console.error('EZ_FILL_VISUAL_NATIVE_FAIL production=0');process.exitCode=1});
