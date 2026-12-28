const expectedIndex=process.env.EXPECTED_COMBINED_INDEX_SHA;
assert(/^[a-f0-9]{64}$/.test(expectedIndex)&&online&&process.env.NOTICE_BASE_URL===demourl&&process.env.HARK_UI_ONLY==='1');
const lane=process.env.PREVIEW_LANE;assert(['desktop-light','desktop-dark','mobile-light','mobile-dark'].includes(lane));
const mobile=lane.startsWith('mobile'),theme=lane.split('-')[1],w=mobile?390:1440,h=mobile?844:900;
const OUT=path.join(runner,'ez-merge-preview-evidence');fs.mkdirSync(OUT,{mode:0o700});const fixture=JSON.parse(fs.readFileSync('/hark-in/doc-fixture.json','utf8'));assert(fixture.assets.length===18);
const rows=[];let fatal=false;
const options=(extras={})=>({viewport:{width:w,height:h},deviceScaleFactor:1,hasTouch:mobile,isMobile:mobile,colorScheme:theme,fixtureInitialTheme:theme,locale:'zh-CN',serviceWorkers:'block',...extras});
function kind(e){return e?.name==='TimeoutError'?'timeout':e?.code==='ERR_ASSERTION'?'assert':'other'}
async function snap(p,name,row){assert(/^[a-z0-9-]+$/.test(name));const file=name+'.png',dest=path.join(OUT,file);assert(!fs.existsSync(dest));const b=await p.screenshot({path:dest,scale:'css',caret:'hide',timeout:12000});assert(b.subarray(0,8).toString('hex')==='89504e470d0a1a0a'&&b.length<=8388608);row.images.push(file)}
async function clean(p){await p.waitForFunction(()=>document.querySelectorAll('.toast-container .toast').length===0,undefined,{timeout:12000});await p.evaluate(()=>document.fonts.ready)}
async function run(browser,item,extra,imports,action){let ctx,p,errors;const row={item,status:'blocked',images:[],observations:{}};rows.push(row);try{
 [ctx,p,errors]=await open(browser,demourl,options(extra),imports);p.setDefaultTimeout(12000);await clean(p);await action(p,ctx,row);assert.deepEqual(errors,[]);row.status='observed';
 }catch(e){row.category=kind(e);if(errors?.length||String(e?.message||'').includes('fixed host wrong document index'))fatal=true;if(p&&!fatal){try{await snap(p,item+'-blocked',row)}catch{}}}
 finally{if(ctx)await ctx.close()}console.log('EZ_MERGE_PREVIEW '+item+' '+row.status+' png='+row.images.length)}
async function topbar(p,ctx,r){await p.locator('.main-board').waitFor({state:'visible'});await p.evaluate(()=>{window.scrollTo(0,0);document.body.scrollTop=0;document.documentElement.scrollTop=0});await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));await snap(p,'topbar-top',r);await p.evaluate(()=>{const y=Math.min(160,Math.max(document.documentElement.scrollHeight-innerHeight,document.body.scrollHeight-document.body.clientHeight,0));window.scrollTo(0,y);if(Math.max(window.scrollY,document.documentElement.scrollTop,document.body.scrollTop)<=12)document.body.scrollTop=y;});await p.waitForFunction(()=>document.querySelector('.main-board')?.classList.contains('is-scrolled'),undefined,{timeout:5000});await snap(p,'topbar-scrolled',r);r.observations.scrolled=true}
async function date(p,ctx,r,name){await p.locator('.dashboard-container').waitFor({state:'visible'});await p.waitForTimeout(350);r.observations=await p.evaluate(()=>({holidayActive:!!document.querySelector('.winter-snow-origin.is-christmas.is-active'),snow:document.querySelectorAll('.winter-fall-flake').length,sleigh:document.querySelectorAll('.winter-scene-sleigh').length}));await snap(p,name,r)}
async function guide(p,ctx,r){const front=p.locator(STACK+' .notice-stack-card-0');if(mobile)await front.tap();else await front.click();await p.locator('dialog[open].notice-modal-layer #fixture-guide').waitFor({state:'visible'});const region=p.locator('#fixture-guide');await region.scrollIntoViewIfNeeded();await snap(p,'guide',r);r.observations=await region.evaluate(e=>{const st=getComputedStyle(e),bar=getComputedStyle(e.querySelector('.wxa-h'),'::before');return {background:st.backgroundColor,barContent:bar.content,barWidth:bar.width,barColor:bar.backgroundColor}})}
async function doc(p,ctx,r){await p.evaluate(()=>location.hash='/docs/71003');await p.locator('.doc-body.legacy-knowledge-base').waitFor({state:'visible'});await clean(p);
 if(!mobile){const img=p.locator('.ez-tut-img-col img').first();await img.scrollIntoViewIfNeeded();await p.waitForFunction(()=>{const e=document.querySelector('.ez-tut-img-col img');return e&&e.complete&&e.naturalWidth>0});await snap(p,'doc-article',r);r.observations.desktopImage=true;return}
 const g=p.locator('.doc-body .special-img-scroll').nth(fixture.rows[0].target);const summaries=g.locator('xpath=ancestor::details[not(@open)]/summary');while(await summaries.count())await summaries.last().tap();
 await g.scrollIntoViewIfNeeded();const dots=g.locator('.pagination-dot');await dots.first().waitFor({state:'visible'});const images=g.locator('.img-scroll,[aria-label="img-scroll"]').locator('img');await images.first().evaluate(e=>e.decode());await snap(p,'doc-first',r);
 if(await dots.count()>1){await dots.nth(1).tap();await g.locator('.img-scroll,[aria-label="img-scroll"]').evaluate(e=>new Promise(resolve=>{const start=performance.now();function next(){if(e.scrollLeft>2||performance.now()-start>=4000){resolve();return}requestAnimationFrame(next)}requestAnimationFrame(next)}));await p.waitForTimeout(350);await snap(p,'doc-next',r)}
 r.observations={dots:await dots.count(),decoded:await images.evaluateAll(es=>es.filter(e=>e.complete&&e.naturalWidth>0).length)}
}
async function tilt(p,ctx,r){const front=p.locator(STACK+' .notice-stack-card-0');await front.waitFor({state:'visible'});await snap(p,'tilt-idle',r);const b=await front.boundingBox();assert(b&&b.width>0&&b.height>0);const x=b.x+b.width*.57,y=b.y+b.height*.6;
 let sess=null;try{if(mobile){sess=await ctx.newCDPSession(p);await sess.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y,id:1}]})}else{await p.mouse.move(x,y);await p.mouse.down()}
 await front.evaluate(e=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));r.observations=await front.evaluate(e=>({pressed:e.hasAttribute('data-notice-press-optics'),transform:getComputedStyle(e).transform,origin:getComputedStyle(e).transformOrigin}));await snap(p,'tilt-held',r);
 }finally{if(sess){await sess.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]}).catch(()=>{});await sess.detach().catch(()=>{})}else await p.mouse.up().catch(()=>{})}
 assert(r.observations.pressed)
}
async function shop(p,ctx,r){await p.evaluate(()=>location.hash='/shop');const cards=p.locator('.shop-container .plan-card');await p.waitForFunction(()=>document.querySelectorAll('.shop-container .plan-card').length===4);const modal=p.locator('dialog.shop-popup-layer[open]');
 // Retain expected popup closing through native button; no injected dismissal.
 await modal.waitFor({state:'visible',timeout:1000}).catch(()=>{});if(await modal.isVisible())await modal.locator('.popup-action-btn').click();await p.waitForFunction(()=>document.querySelectorAll('dialog[open]').length===0);await clean(p);await cards.first().scrollIntoViewIfNeeded();await snap(p,'shop',r);r.observations=await cards.evaluateAll(es=>{const v=e=>{if(!e)return false;const b=e.getBoundingClientRect(),s=getComputedStyle(e);return b.width>0&&b.height>0&&s.display!=='none'&&s.visibility!=='hidden'};return {healthy:es.filter(e=>v(e.querySelector('.stock-plenty'))).length,warning:es.filter(e=>v(e.querySelector('.stock-warning'))).length,soldout:es.filter(e=>v(e.querySelector('.stock-danger'))).length,disabled:es.filter(e=>e.querySelector('.btn-purchase')?.disabled).length}});
}
(async()=>{const general=await (mobile?webkit:chromium).launch();let touch=null;try{
 await run(general,'topbar',{},true,topbar);
 await run(general,'date-current',{},true,(p,c,r)=>date(p,c,r,'date-current'));
 await run(general,'date-30',{fixtureClock:'2026-12-30T12:00:00+08:00'},true,(p,c,r)=>date(p,c,r,'date-30'));
 await run(general,'date-31',{fixtureClock:'2026-12-31T12:00:00+08:00'},true,(p,c,r)=>date(p,c,r,'date-31'));
 await run(general,'guide',{fixtureDetailsArticle:fixtureArticle},false,guide);
 await run(general,'doc',{fixtureDocBody:fixture.body},true,doc);
 if(mobile)touch=await chromium.launch();
 await run(mobile?touch:general,'tilt',{},false,tilt);
 await run(general,'shop',{},true,shop);
 }finally{if(touch)await touch.close();await general.close()}
 assert(!fatal,'security or fixture guard failed');assert(rows.length===8);const files=rows.flatMap(r=>r.images);assert(new Set(files).size===files.length&&files.length<=24);fs.writeFileSync(path.join(OUT,'receipt.json'),JSON.stringify({lane,viewport:[w,h],synthetic:true,previewOnly:true,strictPass:false,iphone:false,rows},null,2)+'\n',{mode:0o600});console.log('EZ_MERGE_PREVIEW_RECEIPT observed='+rows.filter(r=>r.status==='observed').length+' blocked='+rows.filter(r=>r.status==='blocked').length+' png='+files.length+' strict_pass=0 production=0')
})().catch(e=>{console.error('EZ_MERGE_PREVIEW_REJECTED '+kind(e));process.exitCode=1});
