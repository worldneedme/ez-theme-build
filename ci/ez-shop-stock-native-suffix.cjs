const OUT=path.join(runner,'hark-shop-period-evidence');
assert(process.env.GITHUB_ACTIONS==='true' && process.env.HARK_UI_ONLY==='1');
assert(!online && !process.env.NOTICE_BASE_URL && !process.env.IMAGE_OUTPUT);
const defs=[[1440,900],[390,1000],[320,1000],[768,1024],[769,1024]],shotDefs=[[1440,900],[390,1000]],themes=['light','dark'];
function checkPNG(p,w,h){const b=fs.readFileSync(p),s=fs.lstatSync(p);assert(s.isFile()&&!s.isSymbolicLink()&&b.length>500&&b.length<=8388608);assert.equal(b.subarray(0,8).toString('hex'),'89504e470d0a1a0a');assert.deepEqual([b.readUInt32BE(16),b.readUInt32BE(20)],[w,h]);return b}
async function take(p,name,w,h){const f=path.join(OUT,name+'.png');assert(!fs.existsSync(f));await p.screenshot({path:f,animations:'disabled',caret:'hide',scale:'css',timeout:15000});return checkPNG(f,w,h)}
async function settled(p,timeout=9000){await p.waitForFunction(()=>{const ds=[...document.querySelectorAll('dialog.shop-popup-layer')];return ds.every(e=>{const s=getComputedStyle(e),overlay=s.getPropertyValue('overlay').trim();return !e.open&&!e.matches(':modal')&&s.display==='none'&&(!overlay||overlay==='none')})},undefined,{timeout,polling:'raf'})}
let stage='init';
async function actionability(p,btn){
 try{
 const d=await btn.evaluate(e=>{
  const r=e.getBoundingClientRect(),s=getComputedStyle(e),cx=(r.left+r.right)/2,cy=(r.top+r.bottom)/2;
  const hit=document.elementFromPoint(cx,cy),cl=hit?.closest('dialog[open]');
  const hitKind=!hit?'none':e.contains(hit)?'target':cl?'dialog':hit.closest('.plan-card')?'other-card':hit.closest('header,nav,[role="navigation"]')?'navigation':hit.closest('.shop-container')?'shop-other':'other';
  const n=x=>Number.isFinite(x)?Math.round(x*100)/100:null;
  return {rect:[n(r.left),n(r.top),n(r.width),n(r.height)],center:[n(cx),n(cy)],viewport:[innerWidth,innerHeight],hit:hitKind,display:s.display==='none'?0:1,visibility:s.visibility==='visible'?1:0,pointer:s.pointerEvents==='none'?0:1,disabled:+e.disabled,opacity:n(Number(s.opacity)),dialogs:document.querySelectorAll('dialog[open]').length,activeAnimations:e.getAnimations({subtree:true}).filter(a=>a.playState==='running'||a.pending).length,ancestorAnimations:[e.parentElement,e.closest('.plan-card')].filter(Boolean).reduce((n,x)=>n+x.getAnimations().filter(a=>a.playState==='running'||a.pending).length,0)}
 });
 assert(['none','target','dialog','other-card','navigation','shop-other','other'].includes(d.hit));
 console.log('EZ_SHOP_STOCK_ACTIONABILITY '+stage+' '+JSON.stringify(d));
 }catch(e){console.log('EZ_SHOP_STOCK_ACTIONABILITY '+stage+' unavailable=1')}
}
// ShopPopup opens from a 500ms deferred watcher after route mount. Two RAFs
// are not a settlement signal. Wait through the real lifecycle, not a forced
// click or a DOM hide. Unexpected modal types remain hard failures.
async function readyForPurchase(p){
 const deadline=performance.now()+12000;let quiet=null,closed=0;
 while(performance.now()<deadline){
  const d=await p.evaluate(()=>{
   const open=[...document.querySelectorAll('dialog[open]')];
   const shop=open.filter(e=>e.matches('.shop-popup-layer')&&e.querySelector('.shop-popup-container .popup-action-btn'));
   return {open:open.length,expected:shop.length,unexpected:open.length-shop.length}
  });
  if(d.unexpected!==0||d.expected>1){console.log('EZ_SHOP_STOCK_POPUP '+stage+' '+JSON.stringify(d));throw new Error('unexpected modal')}
  if(d.expected===1){
   quiet=null;
   const modal=p.locator('dialog.shop-popup-layer[open]'),close=modal.locator('.shop-popup-container .popup-action-btn');
   if(await modal.isVisible()&&await close.isVisible()&&await close.isEnabled()){
    // The actual footer button is the only permitted dismissal mechanism.
    await close.click({timeout:Math.max(1,Math.min(3000,deadline-performance.now()))});
    closed++;await settled(p,Math.max(1,Math.min(9000,deadline-performance.now())));
    console.log('EZ_SHOP_STOCK_POPUP '+stage+' expected_native_closed='+closed);
   }
  }else{
   if(quiet===null)quiet=performance.now();
   if(performance.now()-quiet>=800){
    await settled(p,Math.max(1,Math.min(9000,deadline-performance.now())));
    const remaining=await p.evaluate(()=>document.querySelectorAll('dialog[open]').length);
    if(remaining===0)return;
    quiet=null
   }
  }
  await new Promise(resolve=>setTimeout(resolve,50))
 }
 console.log('EZ_SHOP_STOCK_POPUP '+stage+' bounded_lifecycle_timeout=1');
 throw new Error('shop popup lifecycle timeout')
}
async function centerNativeTarget(p,btn){
 await btn.evaluate(e=>e.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'}));
 await btn.evaluate(e=>new Promise((resolve,reject)=>{
  let prev=null,stable=0,frames=0,done=false,raf=0;const start=performance.now();
  const finish=ok=>{if(done)return;done=true;clearTimeout(timer);cancelAnimationFrame(raf);ok?resolve():reject(new Error('native target actionability'))};
  const timer=setTimeout(()=>finish(false),5500);
  function step(){if(done)return;
   const r=e.getBoundingClientRect(),s=getComputedStyle(e),cx=(r.left+r.right)/2,cy=(r.top+r.bottom)/2,hit=document.elementFromPoint(cx,cy);
   const current=[r.left,r.top,r.width,r.height];const same=prev&&current.every((v,i)=>Math.abs(v-prev[i])<=.25);
   const good=e.isConnected&&!e.disabled&&r.width>0&&r.height>0&&s.display!=='none'&&s.visibility==='visible'&&s.pointerEvents!=='none'&&cx>=0&&cx<innerWidth&&cy>=0&&cy<innerHeight&&hit&&e.contains(hit);
   stable=good&&same?stable+1:0;prev=current;
   if(stable>=3){finish(true);return}
   if(++frames>=180||performance.now()-start>=5000){finish(false);return}
   raf=requestAnimationFrame(step)
  }
  raf=requestAnimationFrame(step)
 }))
}
async function readCards(p,side){
 const rows=await p.locator('.shop-container .plan-card').evaluateAll(cards=>cards.map(card=>{
  const visible=e=>{if(!e)return false;let s=getComputedStyle(e),r=e.getBoundingClientRect();return s.display!=='none'&&s.visibility!=='hidden'&&r.width>0&&r.height>0&&Number(s.opacity)>0};
  const badge=cls=>[...card.querySelectorAll('.card-badge.'+cls)].filter(visible).length;
  const btn=card.querySelector('.btn-purchase'), tags=[...card.querySelectorAll('button.period-tag')], grid=card.querySelector('.period-labels'), cr=card.getBoundingClientRect(),gr=grid.getBoundingClientRect(),rows=[];
  const periods=tags.map(e=>{const r=e.getBoundingClientRect();let row=rows.find(x=>Math.abs(x.y-r.y)<=.75);if(!row){row={y:r.y,n:0};rows.push(row)}row.n++;return {w:r.width,h:r.height,pressed:e.getAttribute('aria-pressed'),active:e.classList.contains('active'),check:e.querySelectorAll('.tag-icon.check').length,err:e.querySelectorAll('.tag-icon.error').length,disabled:e.disabled,within:r.left>=gr.left-1&&r.right<=gr.right+1}});
  return {tier:card.dataset.shopPlanTier,healthy:badge('stock-plenty'),healthyNodes:card.querySelectorAll('.stock-plenty').length,warning:badge('stock-warning'),sold:badge('stock-danger'),disabled:btn.disabled,disabledClass:btn.classList.contains('btn-disabled'),button:btn.textContent.trim(),price:card.querySelector('.price-display .amount')?.textContent?.trim(),periods,rows:rows.map(x=>x.n),grid:getComputedStyle(grid).display,cardWidth:cr.width,cardHeight:cr.height,overflow:grid.scrollWidth>grid.clientWidth+1}
 }));assert.equal(rows.length,4);
 assert.deepEqual(rows.map(x=>x.healthy),side==='before'?[1,1,0,0]:[0,0,0,0]);
 assert.deepEqual(rows.map(x=>x.healthyNodes),[1,1,0,0]);
 assert.deepEqual(rows.map(x=>x.warning),[0,0,1,0]);assert.deepEqual(rows.map(x=>x.sold),[0,0,0,1]);
 assert.deepEqual(rows.map(x=>x.disabled),[false,false,false,true]);assert.deepEqual(rows.map(x=>x.disabledClass),[false,false,false,true]);
 for(const r of rows){assert(r.price&&r.price!=='--');assert.equal(r.grid,'grid');assert.deepEqual(r.rows,[3,3]);assert(!r.overflow);assert.equal(r.periods.length,6);assert.equal(r.periods.filter(x=>x.active).length,1);assert.equal(r.periods.filter(x=>x.pressed==='true').length,1);for(const x of r.periods){assert(x.w>=63.85&&x.h>=43.85&&x.within);assert.equal(x.active,x.pressed==='true');assert.equal(x.check,+(!x.disabled&&x.active));assert.equal(x.err,+x.disabled)}}
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1),false);return rows
}
async function capture(browser,base,side,engine,w,h,theme){
 const opts={viewport:{width:w,height:h},locale:'zh-CN',colorScheme:theme,fixtureInitialTheme:theme,hasTouch:w<=390,isMobile:w<=390,deviceScaleFactor:1,serviceWorkers:'block'};
 let ctx,p,errors;try{
 stage='login';[ctx,p,errors]=await open(browser,base,opts,true);p.setDefaultTimeout(10000);
 stage='shop-route';await p.evaluate(()=>location.hash='/shop');const cards=p.locator('.shop-container .plan-card'),first=cards.first(),tags=first.locator('button.period-tag');await tags.first().waitFor({state:'visible',timeout:15000});await p.waitForFunction(()=>document.querySelectorAll('.shop-container .plan-card').length===4);
 stage='notice';const m=p.locator('dialog.shop-popup-layer[open]');await m.waitFor({state:'visible',timeout:10000});await m.locator('.popup-action-btn').click();await settled(p);await p.evaluate(()=>document.fonts.ready);
 stage='read';await first.evaluate(e=>e.scrollIntoView({block:'start',inline:'nearest',behavior:'instant'}));await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));const initial=await readCards(p,side);
 await p.waitForFunction(()=>![...document.querySelectorAll('.toast')].some(e=>Number(getComputedStyle(e).opacity)>.01&&e.getBoundingClientRect().height>0),undefined,{timeout:12000});
 stage='screenshot';const name=[engine,w+'x'+h,theme,side].join('-'),image=shotDefs.some(([sw,sh])=>sw===w&&sh===h)?await take(p,name,w,h):null;
 stage='keyboard';await tags.first().focus();await p.keyboard.press('Tab');assert(await tags.nth(1).evaluate(e=>document.activeElement===e&&e.matches(':focus-visible')&&parseFloat(getComputedStyle(e).outlineWidth)>=2));await p.keyboard.press('Enter');await p.waitForFunction(()=>document.querySelector('.shop-container .plan-card button.period-tag:nth-child(2)')?.getAttribute('aria-pressed')==='true');const chosen=await readCards(p,side);assert.notEqual(chosen[0].price,initial[0].price);assert.deepEqual(chosen.slice(1).map(x=>x.price),initial.slice(1).map(x=>x.price));
 stage='sold-out';const disabled=cards.nth(3).locator('.btn-purchase');assert(await disabled.isDisabled());const hash=await p.evaluate(()=>location.hash);await disabled.evaluate(e=>e.click());assert.equal(await p.evaluate(()=>location.hash),hash);
 stage='purchase';const periodMap={'月付':'month_price','季度':'quarter_price','半年':'half_year_price','一年':'year_price','两年':'two_year_price','三年':'three_year_price'},names=['Air（演示数据）','Plus（演示数据）','Pro（演示数据）'];
 for(let i=0;i<3;i++){
  const identity=[engine,w,h,theme,side,i+1].join('-'),at=phase=>{stage='purchase-'+identity+'-'+phase};
  at('card');const card=cards.nth(i),btn=card.locator('.btn-purchase');assert(await btn.isEnabled());const selected=(await card.locator('button.period-tag[aria-pressed="true"]').innerText()).trim(),period=periodMap[selected];assert(period);
  at('pre-purchase-popup');await readyForPurchase(p);
  at('scroll');try{await centerNativeTarget(p,btn)}catch(e){await actionability(p,btn);throw e}
  at('click-url');const nav=p.waitForURL(u=>{const a=u.hash.split('?');if(a[0]!=='#/order-confirm')return false;const q=new URLSearchParams(a[1]);return q.get('id')===String(7+i)&&q.get('period')===period},{timeout:12000}).catch(e=>{e.stockPhase='url';throw e});
  const input=(w<=390?btn.tap():btn.click()).catch(e=>{e.stockPhase='click';throw e});
  try{await Promise.all([nav,input])}catch(e){at(e.stockPhase==='url'?'url':e.stockPhase==='click'?'click':'click-url');if(e.stockPhase==='click')await actionability(p,btn);throw e}
  at('detail');await p.locator('.order-confirm-container .plan-card .card-title').filter({hasText:names[i]}).waitFor({state:'visible',timeout:12000});assert.equal((await p.locator('.order-confirm-container .plan-card .card-title').innerText()).trim(),names[i]);
  at('return-url');await Promise.all([p.waitForURL(u=>u.hash.split('?')[0]==='#/shop',{timeout:12000}),p.evaluate(()=>location.hash='/shop')]);
  at('return-cards');await p.waitForFunction(()=>document.querySelectorAll('.shop-container .plan-card').length===4,undefined,{timeout:15000});
  await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
  at('return-popup');await readyForPurchase(p);
  at('return-eligibility');await readCards(p,side);
 }
 assert.deepEqual(errors,[]);return {initial,chosen,image}
 }finally{if(ctx)await ctx.close()}
}
function compare(a,b){assert.equal(a.length,b.length);for(let i=0;i<a.length;i++){const x=a[i],y=b[i];for(const k of ['tier','warning','sold','disabled','disabledClass','button','price','healthyNodes','grid','overflow'])assert.deepEqual(x[k],y[k]);assert(Math.abs(x.cardWidth-y.cardWidth)<=1.01&&y.cardHeight<=x.cardHeight+1.01);for(let j=0;j<x.periods.length;j++){const u=x.periods[j],v=y.periods[j];for(const k of ['pressed','active','check','err','disabled','within'])assert.equal(u[k],v[k]);assert(Math.abs(u.w-v.w)<=1.01)}}}
async function pair(browser,engine,w,h,theme,pre,post){const wide=2*w+24,tall=h+80,c=await browser.newContext({viewport:{width:wide,height:tall},deviceScaleFactor:1,serviceWorkers:'block'});try{await c.route('**/*',r=>r.abort());const p=await c.newPage(),data=x=>'data:image/png;base64,'+x.toString('base64');await p.setContent('<!doctype html><meta charset=utf-8><style>body{margin:0;background:#e9edf3;font:22px sans-serif;color:#172b4a}.title,.label{height:40px;padding-left:10px;line-height:40px;font-weight:600}.row{display:flex;gap:24px}img{display:block;width:'+w+'px;height:'+h+'px}</style><div class=title>EZ Shop stock badge | synthetic fixture | '+engine+' '+w+'x'+h+' '+theme+'</div><div class=row><section><div class=label>BEFORE: production-source</div><img src="'+data(pre)+'"></section><section><div class=label>AFTER: hide healthy badge only</div><img src="'+data(post)+'"></section></div>',{waitUntil:'load'});await p.evaluate(()=>Promise.all([...document.images].map(x=>x.decode())));await take(p,[engine,w+'x'+h,theme,'comparison'].join('-'),wide,tall)}finally{await c.close()}}
(async()=>{assert(!fs.existsSync(OUT));fs.mkdirSync(OUT,{mode:0o700});const before=await serve(path.join(runner,'shop-period-before')),after=await serve(path.join(runner,'shop-period-after')),rows=[];try{for(const engine of ['chromium','webkit']){const browser=await ({chromium,webkit}[engine]).launch();try{for(const [w,h] of defs)for(const theme of themes){const a=await capture(browser,before.base,'before',engine,w,h,theme),b=await capture(browser,after.base,'after',engine,w,h,theme);stage='compare';compare(a.initial,b.initial);compare(a.chosen,b.chosen);if(a.image&&b.image)await pair(browser,engine,w,h,theme,a.image,b.image);else assert(!a.image&&!b.image);rows.push({engine,w,h,theme,healthy_before:2,healthy_after:0,warning:1,sold_out:1,purchase_enabled:3,purchase_disabled:1,period_3x3:4,keyboard:1,no_overflow:true})}}finally{await browser.close()}}}finally{await before.close();await after.close()}assert.equal(rows.length,20);const names=[];for(const e of ['chromium','webkit'])for(const [w,h] of shotDefs)for(const t of themes)for(const s of ['before','after','comparison'])names.push([e,w+'x'+h,t,s].join('-')+'.png');assert.deepEqual(fs.readdirSync(OUT).sort(),names.sort());fs.writeFileSync(path.join(OUT,'receipt.json'),JSON.stringify({rows,screenshots:names.length,synthetic:true,deployed:false,production:false},null,2)+'\n',{mode:0o600});console.log('EZ_SHOP_STOCK_NATIVE rows=20 png=24 synthetic=1 production=0')})().catch(e=>{console.error('EZ_SHOP_STOCK_BLOCKED '+stage+' '+(e?.name==='TimeoutError'?'timeout':e?.code==='ERR_ASSERTION'?'assert':'other'));process.exitCode=1});
