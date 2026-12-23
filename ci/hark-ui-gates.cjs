'use strict';
const A=require('node:assert/strict'),F=require('node:fs'),P=require('node:path');
const account='button.avatar-wrapper[aria-expanded]', items='.dropdown-menu .menu-item', radios='.period-radio', eyes='button.password-toggle[type=button]';
async function focusByTab(page,selector){
 for(let i=0;i<60;i++){
  await page.keyboard.press('Tab');
  if(await page.evaluate(s=>document.activeElement?.matches(s),selector))return;
 }
 throw new Error('not in keyboard sequence');
}
async function dimension(l,w,h){const b=await l.boundingBox();A(b&&b.width>=w-.15&&b.height>=h-.15);return [b.width,b.height].map(x=>+x.toFixed(2))}
async function eye(page){
 const v=page.locator(eyes).first();await v.waitFor({state:'visible'});await dimension(v,44,44);
 const id=await v.getAttribute('aria-controls');A(/^[A-Za-z][A-Za-z0-9_-]{0,47}$/.test(id??''));
 const field=page.locator('#'+id);A.equal(await field.getAttribute('type'),'password');
 await focusByTab(page,eyes);await page.keyboard.press('Space');await field.evaluate(e=>e.type==='text').then(A);
 A.equal(await v.getAttribute('aria-pressed'),'true');await page.keyboard.press('Enter');A.equal(await field.getAttribute('type'),'password');
}
async function ratio(locator,pseudo=null){return locator.evaluate((e,pseudo)=>{
 const rgba=s=>{const m=s.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,\s\/]+([\d.]+))?\s*\)$/);if(!m)throw Error('unknown CSS colour');return m.slice(1,4).map(Number).concat(m[4]===undefined?1:Number(m[4]))};
 const over=(f,b)=>{const a=f[3]+b[3]*(1-f[3]);return a?[0,1,2].map(i=>(f[i]*f[3]+b[i]*b[3]*(1-f[3]))/a).concat(a):[0,0,0,0]};
 let b=[0,0,0,0];for(let el=e;el&&b[3]<.999;el=el.parentElement){const s=getComputedStyle(el);if(s.backgroundImage!=='none')throw Error('unmeasured gradient');b=over(b,rgba(s.backgroundColor))}
 if(b[3]<.999)throw Error('unmeasured surface');
 const L=x=>x.slice(0,3).map(t=>t/255).map(t=>t<=.04045?t/12.92:((t+.055)/1.055)**2.4).reduce((s,t,i)=>s+t*[.2126,.7152,.0722][i],0);
 const x=L(over(rgba(getComputedStyle(e,pseudo).color),b)),y=L(b);return +((Math.max(x,y)+.05)/(Math.min(x,y)+.05)).toFixed(3);
 },pseudo)}
module.exports=async({browser,base,open,engine,runTemp,index,seam,digest})=>{
 A.equal(process.env.GITHUB_ACTIONS,'true');A(['chromium','webkit'].includes(engine));A(/^http:\/\/127\.0\.0\.1:[0-9]{1,5}$/.test(base)||base==='https://ez1105-hark-demo.vercel.app');
 A(/^[0-9a-f]{64}$/.test(index)&&/^[0-9a-f]{64}$/.test(seam));
 const out=P.join(runTemp,'hark-ui-evidence');F.mkdirSync(out,{mode:0o700});A.equal(F.realpathSync(out),out);const rows=[];let stage='init', registration=0,otherAuth=0;
 const seen=()=>{const rs={};return {rs,onResponse:r=>{const u=new URL(r.url());if(r.status()!==200||u.origin!==base)return;if(u.pathname==='/'&&r.request().resourceType()==='document')rs.index??=r;if(u.pathname==='/css/hark-ios-fade.css')rs.seam??=r}}};
 async function verify(p,v,glass=false){await p.evaluate(()=>document.fonts.ready);A(v.rs.index);A.equal(digest(await v.rs.index.body()),index);if(glass){A(v.rs.seam);A.equal(digest(await v.rs.seam.body()),seam);}}
 async function shot(p,w,h,where){const f=P.join(out,engine+'-'+w+'x'+h+'-'+where+'.png');await p.screenshot({path:f,timeout:12000,animations:'disabled',caret:'hide',scale:'css'});const st=F.lstatSync(f),b=F.readFileSync(f);A(st.isFile()&&!st.isSymbolicLink()&&b.length>500&&b.length<=8388608);A.equal(b.subarray(0,8).toString('hex'),'89504e470d0a1a0a');A.deepEqual([b.readUInt32BE(16),b.readUInt32BE(20)],[w,h]);}
 const overflow=p=>p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1);
 try{for(const [w,h] of [[1440,900],[390,1000]])for(const theme of ['light','dark']){
  const opts={viewport:{width:w,height:h},colorScheme:theme,fixtureInitialTheme:theme,hasTouch:w===390,isMobile:w===390,deviceScaleFactor:1,serviceWorkers:'block'};
  const ev=seen();stage='dashboard';const [ctx,p,errors]=await open(browser,base,{...opts,fixtureEntrySearch:'christmas=1',onResponse:ev.onResponse},true);p.setDefaultTimeout(7500);
  try{
   const av=p.locator(account).first();await av.waitFor({state:'visible'});await verify(p,ev,true);
   const hits=[];for(const l of await p.locator('.top-toolbar :is(.avatar-wrapper,.gift-btn,.theme-toggle,.language-btn)').all())if(await l.isVisible())hits.push(await dimension(l,44,44));A(hits.length>=3);
   stage='menu-focus';await focusByTab(p,account);A(await av.evaluate(e=>{const s=getComputedStyle(e);return s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>=2}));stage='menu-open';await p.keyboard.press('Enter');await p.locator(items).first().waitFor({state:'visible'});
   A.equal(await av.getAttribute('aria-expanded'),'true');stage='menu-tab-first';const pos=()=>p.evaluate(s=>Array.from(document.querySelectorAll(s)).indexOf(document.activeElement),items);
   if(await pos()<0)await p.keyboard.press('Tab');const first=await pos();A(first>=0);
   stage='menu-tab-next';await p.keyboard.press('Tab');A(await pos()>=0&&await pos()!==first);if(theme==='light')await shot(p,w,h,'account-menu');
   stage='menu-esc';await p.keyboard.press('Escape');await p.waitForFunction(s=>document.querySelector(s)?.getAttribute('aria-expanded')==='false',account);stage='menu-restore';A(await av.evaluate(e=>e===document.activeElement));
   stage='shop-mount';await p.evaluate(()=>location.hash='/shop');
   const pick=p.locator('.shop-container .plan-card').first(), sel='button.period-tag:not(:disabled)', shop=pick.locator(sel);
   await shop.first().waitFor({state:'visible'});A(await shop.count()>=2);
   stage='shop-notice-open';const modal=p.locator('dialog.shop-popup-layer[open]');
   await modal.waitFor({state:'visible',timeout:9000});A(await modal.evaluate(e=>e.matches(':modal')));
   stage='shop-notice-dismiss';const dismiss=modal.locator('.popup-action-btn');
   await dismiss.click({timeout:7500});
   await p.waitForFunction(()=>!document.querySelector('dialog.shop-popup-layer[open],dialog.shop-popup-layer:modal'),undefined,{timeout:7500});
   stage='shop-notice-settle';
   const waitShopExit=()=>p.waitForFunction(()=>{
    const dialogs=[...document.querySelectorAll('dialog.shop-popup-layer')];
    return dialogs.every(e=>{
     const style=getComputedStyle(e),overlay=style.getPropertyValue('overlay').trim();
     return !e.open&&!e.matches(':modal')&&style.display==='none'&&(!overlay||overlay==='none');
    });
   },undefined,{timeout:1500,polling:'raf'});
   await waitShopExit();
   stage='shop-targets';const shopSizes=[];for(const l of await shop.all())shopSizes.push(await dimension(l,64,44));
   stage='shop-tab';const current=pick.locator('.price-display .amount').first();
   await focusByTab(p,'.shop-container '+sel);
   A(await p.evaluate(()=>document.activeElement instanceof HTMLButtonElement));
   if(await p.evaluate(()=>document.activeElement.classList.contains('active')))await p.keyboard.press('Tab');
   const keyboardIndex=await shop.evaluateAll(ns=>ns.indexOf(document.activeElement));
   A(keyboardIndex>=0);
   const keyboard=shop.nth(keyboardIndex), keysBefore=(await current.innerText()).trim();
   A.equal(await keyboard.getAttribute('aria-pressed'),'false');
   A(await keyboard.evaluate(e=>{const s=getComputedStyle(e);return e.matches(':focus-visible')&&s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>=2}));
   stage='shop-activate';await p.keyboard.press('Enter');
   await p.waitForFunction(([sel,idx])=>document.querySelector('.shop-container .plan-card')?.querySelectorAll(sel)[idx]?.getAttribute('aria-pressed')==='true',[sel,keyboardIndex],{timeout:6000});
   const keysAfter=(await current.innerText()).trim();
   A(keysBefore&&keysAfter&&keysBefore!=='--'&&keysAfter!=='--'&&keysBefore!==keysAfter);
   const idx=await shop.evaluateAll(ns=>ns.findIndex(e=>!e.classList.contains('active')));
   A(idx>=0);const other=shop.nth(idx);
   stage='shop-scroll';await waitShopExit();await other.evaluate(e=>e.scrollIntoView({block:'center',inline:'center',behavior:'instant'}));
   stage='shop-hit';
   const probe=await other.evaluate(e=>new Promise(resolve=>{
    let last=null, stable=0, code='unstable';const start=performance.now();
    function scan(){
     if(!e.isConnected){resolve({code:'absent'});return;}
     const b=e.getBoundingClientRect(),x=b.left+4,y=b.top+b.height/2,v=window.visualViewport;
     const next=[x,y,b.width,b.height,v?.offsetLeft??0,v?.offsetTop??0];
     stable=last&&next.every((n,i)=>Math.abs(n-last[i])<=.5)?stable+1:0;last=next;
     const h=document.elementFromPoint(x,y);
     if(x<0||y<0||x>=innerWidth||y>=innerHeight)code='outside-layout';
     else if(v&&(x<v.offsetLeft||y<v.offsetTop||x>=v.offsetLeft+v.width||y>=v.offsetTop+v.height))code='outside-visual';
     else if(h&&e.contains(h)){
      code='unstable';
      if(stable>=2){
       const controller=new AbortController(),n={down:0,click:0,wrong:0};
       for(const [type,key] of [['pointerdown','down'],['touchstart','down'],['click','click']]){
        document.addEventListener(type,ev=>{
         if(ev.isTrusted&&ev.target instanceof Element&&e.contains(ev.target))n[key]++;else n.wrong++;
        },{capture:true,passive:true,signal:controller.signal});
       }
       window.__harkUiTrusted={n,stop:()=>controller.abort()};resolve({code:'hit',x,y});return;
      }
     }else if(h?.closest('dialog.shop-popup-layer'))code='dialog';
     else if(h?.closest('nav,.top-toolbar,.mobile-tabbar,[role=navigation]'))code='fixed-nav';
     else if(h?.closest('.period-tag'))code='other-period';else code='other';
     if(performance.now()-start>1500)resolve({code});else requestAnimationFrame(scan);
    }
    requestAnimationFrame(scan);
   }));
   if(probe.code!=='hit')console.log('HARK_SHOP_HIT engine='+engine+' viewport='+w+'x'+h+' theme='+theme+' result='+probe.code);
   A.equal(probe.code,'hit');const point=probe;
   stage='shop-input';if(w===390)await p.touchscreen.tap(point.x,point.y);else await p.mouse.click(point.x,point.y);
   stage='shop-events';
   try{await p.waitForFunction(()=>window.__harkUiTrusted?.n.down>=1&&window.__harkUiTrusted?.n.click===1,undefined,{timeout:5500});
    A.equal(await p.evaluate(()=>window.__harkUiTrusted?.n.wrong),0);
   }finally{await p.evaluate(()=>{window.__harkUiTrusted?.stop();delete window.__harkUiTrusted;});}
   stage='shop-state';
   await p.waitForFunction(([sel,idx])=>document.querySelector('.shop-container .plan-card')?.querySelectorAll(sel)[idx]?.getAttribute('aria-pressed')==='true',[sel,idx],{timeout:5500});
   A.equal(await other.getAttribute('aria-pressed'),'true');
   A.equal(await pick.locator(sel+'.active').count(),1);
   stage='shop-price';const after=(await current.innerText()).trim();
   A(after&&after!=='--'&&keysAfter!==after);
   if(theme==='light')await shot(p,w,h,'shop');
   stage='billing';await p.evaluate(()=>location.hash='/order-confirm?id=7&period=year_price');
   const g=p.locator('fieldset.period-selection');await g.waitFor({state:'visible'});const checked=g.locator(radios+':checked'), labels=g.locator('label.period-card'), active=g.locator('label.period-card.active');
   A.equal(await checked.count(),1);A.equal(await checked.getAttribute('value'),'year_price');const sizes=[];for(const l of await labels.all())sizes.push(await dimension(l,64,44));A(sizes.length>=2);
   A.equal(await active.locator('svg,.period-selected-mark,.selection-dot,.selected-badge,.period-check').count(),0);
   A(await checked.evaluate(e=>{const b=e.getBoundingClientRect(),s=getComputedStyle(e);return (b.width<=1&&b.height<=1)||s.opacity==='0'||s.clipPath!=='none'}));
   const colors=await g.evaluate(e=>{
    const a=e.querySelector('.period-card.active'),n=e.querySelector('.period-card:not(.active)'),probe=document.createElement('span');
    a.append(probe);probe.style.color='var(--theme-color)';probe.style.backgroundColor='rgba(var(--theme-color-rgb),.1)';
    const want=[getComputedStyle(probe).color,getComputedStyle(probe).backgroundColor];probe.remove();
    n.append(probe);probe.style.backgroundColor='var(--card-bg-color)';want.push(getComputedStyle(probe).backgroundColor);probe.remove();
    return {want,got:[getComputedStyle(a).borderTopColor,getComputedStyle(a.querySelector('.period-card-inner')).backgroundColor,getComputedStyle(n.querySelector('.period-card-inner')).backgroundColor]};
   });A.deepEqual(colors.got,colors.want);A.notEqual(colors.got[1],colors.got[2]);
   await focusByTab(p,radios+':checked');
   const outline=await active.evaluate(x=>{const s=getComputedStyle(x);return [s.outlineStyle,parseFloat(s.outlineWidth),parseFloat(s.outlineOffset),s.outlineColor]});
   A(outline[0]!=='none'&&outline[1]>=2&&outline[2]>0&&outline[3]!==colors.got[0]);
   await p.keyboard.press('ArrowLeft');A.notEqual(await checked.getAttribute('value'),'year_price');await p.keyboard.press('ArrowRight');A.equal(await checked.getAttribute('value'),'year_price');
   await g.locator('label.period-card:not(.active)').first().click({position:{x:4,y:20}});A.notEqual(await checked.getAttribute('value'),'year_price');
   await g.locator('label.period-card:has(input[value=year_price])').click();A.equal(await active.locator(radios+':checked').getAttribute('value'),'year_price');
   stage='contrast';const inv=p.locator('.card-badge.stock-plenty span').first(),coupon=p.locator('.coupon-field').first(),discount=p.locator('.summary-value.discount').first(),label=p.locator('.summary-label .coupon-name').first();
   await inv.waitFor({state:'visible'});await coupon.waitFor({state:'visible'});const ratios=await Promise.all([ratio(inv),ratio(coupon,'::placeholder')]);
   await coupon.fill('UIFIXTURE');await p.locator('.coupon-input .btn-verify').click();await discount.waitFor({state:'visible'});await label.waitFor({state:'visible'});ratios.push(...await Promise.all([ratio(discount),ratio(label)]));A(ratios.every(n=>n>=4.5));
   A.equal(await overflow(p),false);A.deepEqual(errors,[]);if(theme==='light')await shot(p,w,h,'checkout');rows.push({w,h,theme,hits,cycles:[Math.min(...sizes.map(x=>x[0])),Math.min(...sizes.map(x=>x[1]))],shopCycles:[Math.min(...shopSizes.map(x=>x[0])),Math.min(...shopSizes.map(x=>x[1]))],focus:outline.slice(1,3),ratios});
   // Use the exact normal order route with a fully intercepted synthetic Max plan.
   for(const [variant,label] of [['1','direct'],['2','ornament']]){
    stage='max-'+label;
    await p.evaluate(()=>location.hash='/dashboard');await p.locator('.dashboard-container').waitFor({state:'visible'});
    await p.evaluate(v=>location.hash='/order-confirm?id=5&period=month_price&order_max_visual_fixture='+v,variant);
    const panel=p.locator('.order-confirm-container .plan-card');const body=panel.locator('.html-content');
    await body.waitFor({state:'visible'});await panel.locator('.card-title').filter({hasText:'演示数据'}).waitFor({state:'visible'});
    A.match(await panel.locator('.card-title').innerText(),/𝑴𝒂𝒙/);
    const txt=await body.innerText();for(const item of ['RMB 3.13 /天','380 GB','4个设备','尊享线路使用权限','包含游戏线路'])A(txt.includes(item));
    A(!txt.includes('推荐'));A.equal(await panel.locator('.synthetic-badge-ornament,.synthetic-empty-box,.shop-recommend-pill,.order-recommend-pill').count(),0);
    A.equal(await p.locator('fieldset.period-selection input:checked').getAttribute('value'),'month_price');
    A.match(await p.getByTestId('summary-total').innerText(),/94\.00/);A.equal(await overflow(p),false);
    A.deepEqual(errors,[]);await shot(p,w,h,'max-'+label+'-'+theme);
   }
  }finally{await ctx.close()}
  for(const found of [false,true]){
   // Both actual auth layout implementations and both runtime defaults.
   // The current production configuration enables autoAgree, while its
   // compiled default remains false. Test the authoritative override.
   const layout=w===390?'split':'center',autoAgree=theme==='light',inject=!(layout==='split'&&autoAgree);
   const regStage='register-prod-'+layout+'-'+(found?'present':'missing');stage=regStage+'-mount';
   const ev=seen(),t='/__hark-ui-test-terms';
   const [c,g,logs,receipt]=await open(browser,base,{...opts,fixtureGuestRoute:'/register',fixtureUiAuth:true,fixtureTosUrl:found?t:'',fixtureProdRegistration:{layout,autoAgree,inject},onResponse:ev.onResponse});g.setDefaultTimeout(7500);
   try{
    const code=g.locator('#verificationCode');await code.waitFor({state:'visible'});await verify(g,ev);
    stage=regStage+'-config';const observed=await g.evaluate(()=>({layout:window.EZ_CONFIG?.AUTH_LAYOUT_CONFIG?.layoutType,autoAgree:window.EZ_CONFIG?.AUTH_CONFIG?.autoAgreeTerms,assignments:window.__harkRegistrationConfigAssignments??0}));A.equal(observed.layout,layout);A.equal(observed.autoAgree,autoAgree);A(inject?observed.assignments>=1:observed.assignments===0);stage=regStage+'-placeholder';A.equal(await code.getAttribute('placeholder'),'请输入邮箱验证码');stage=regStage+'-eye';await eye(g);
    stage=regStage+'-layout';A.equal(await g.locator('.register-view-container').count(),layout==='split'?1:0);
    const check=g.locator('#register-agree-terms'),link=g.locator('#register-terms-link'),submit=g.locator('button[type=submit]');
    stage=regStage+'-consent';A.equal(await check.count(),1);A.equal(await link.count(),1);
    A.equal(await check.isChecked(),autoAgree);
    A.equal(await submit.isDisabled(),!autoAgree);
    stage=regStage+'-link';A.equal(await link.getAttribute('href'),found?t:'#');
    A.equal(await link.getAttribute('target'),'_blank');A.match(await link.getAttribute('rel'),/\bnoopener\b/);
    A.equal(await g.locator('.terms-unavailable').count(),0);
    stage=regStage+'-size';await dimension(g.locator('.checkbox-consent'),44,44);await dimension(link,44,44);
    if(theme==='light'&&!found)await shot(g,w,h,'register');
    // Explicit unchecked state still blocks the same old submit gate.
    stage=regStage+'-toggle';if(await check.isChecked())await g.locator('.checkbox-consent').click();
    A.equal(await check.isChecked(),false);A(await submit.isDisabled());
    await g.locator('.checkbox-consent').click();A.equal(await check.isChecked(),true);A.equal(await submit.isDisabled(),false);
    A.equal(receipt.posts,0);A.equal(receipt.fixtureOnly,true);
    stage=regStage+'-fields';await g.locator('#email').fill('registration-fixture@example.test');
    await code.fill('123456');await g.locator('#password').fill('FixtureOnlySyntheticPass!27');
    await g.locator('#confirmPassword').fill('FixtureOnlySyntheticPass!27');
    stage=regStage+'-submit';const response=g.waitForResponse(r=>r.status()===422&&r.request().method()==='POST',{timeout:8000});
    await submit.click();await response;
    stage=regStage+'-receipt';A.equal(receipt.posts,1);A.deepEqual(logs,[]);A.equal(await overflow(g),false);
    console.log('HARK_SG_REGISTRATION '+JSON.stringify({engine,layout,autoAgree,termsPresent:found,legacyLink:!found,usedActualConfig:!inject,syntheticPosts:1,accountCreated:0,upstreamWrites:0}));
    registration++;
   }finally{await c.close()}
  }
  if(theme==='light')for(const route of ['/login','/forgot-password']){
   stage='auth-eye';const ev=seen(),[c,g,logs]=await open(browser,base,{...opts,fixtureGuestRoute:route,fixtureUiAuth:true,onResponse:ev.onResponse});g.setDefaultTimeout(7500);
   try{await eye(g);await verify(g,ev);A.deepEqual(logs,[]);otherAuth++;}finally{await c.close()}
  }
 }
 A.equal(rows.length,4);A.equal(registration,8);A.equal(otherAuth,4);
 const expected=['1440x900','390x1000'].flatMap(v=>['account-menu','shop','checkout','register','max-direct-light','max-direct-dark','max-ornament-light','max-ornament-dark'].map(x=>[engine,v,x].join('-')+'.png')).sort();
 A.deepEqual(F.readdirSync(out).sort(),expected);
 console.log('HARK_UI_RESULT '+JSON.stringify({engine,index,rows,registration,otherAuth,screenshots:16}));
 }catch(e){const kind=e?.name==='TimeoutError'?'timeout':e?.code==='ERR_ASSERTION'?'assert':e instanceof TypeError?'type':'other';throw Error('HARK_UI_BLOCKED '+stage+' '+kind)}
};
