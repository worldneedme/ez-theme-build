const expectedIndex=process.env.EXPECTED_COMBINED_INDEX_SHA;
assert(/^[a-f0-9]{64}$/.test(expectedIndex)&&online&&process.env.NOTICE_BASE_URL===demourl&&process.env.HARK_UI_ONLY==='1');
const lane=process.env.PREVIEW_LANE;
assert(/^(desktop|mobile390)-(light|dark)$/.test(lane));
const mobile=lane.startsWith('mobile'),theme=lane.split('-')[1],w=mobile?390:1440,h=mobile?844:900;
const OUT=path.join(runner,'ez-b18-fixed-visual-evidence');fs.mkdirSync(OUT,{mode:0o700});
const options={viewport:{width:w,height:h},deviceScaleFactor:1,hasTouch:mobile,isMobile:mobile,colorScheme:theme,fixtureInitialTheme:theme,locale:'zh-CN',serviceWorkers:'block'};
let visualPhase='launch',visualRoute={fetch:0,fulfill:0,redirect:0},guestOK=false,dashboardOK=false,emitted=false;
const phases=new Set(['launch','guest_context','guest_route','guest_goto','guest_doc_proof','guest_visible','guest_theme','guest_capture','dashboard_context','dashboard_route','dashboard_goto','dashboard_login','dashboard_doc_proof','dashboard_visible','dashboard_theme','dashboard_capture','receipt','cleanup','complete']);
function errorClass(e){return e?.name==='TimeoutError'?'timeout':e?.code==='ERR_ASSERTION'?'assert':'other'}
function closed(cls){if(emitted)return;emitted=true;assert(phases.has(visualPhase));console.log('EZ_B18_FIXED_VISUAL_CLOSED phase='+visualPhase+' class='+cls+' fetch='+visualRoute.fetch+' fulfill='+visualRoute.fulfill+' redirect='+visualRoute.redirect+' guest='+Number(guestOK)+' dashboard='+Number(dashboardOK))}
async function capture(p,name){
 const dest=path.join(OUT,name+'.png');assert(!fs.existsSync(dest));
 const buf=await p.screenshot({path:dest,scale:'css',caret:'hide',timeout:12000});
 assert(buf.length>24&&buf.length<=8388608&&buf.subarray(0,8).toString('hex')==='89504e470d0a1a0a');
}
async function ready(p,guest=false){
 await p.waitForFunction(({theme,guest})=>!document.body.classList.contains('theme-switching')&&(guest?document.documentElement.classList.contains('dark-theme')===(theme==='dark'):document.documentElement.dataset.theme===theme),{theme,guest});
 await p.evaluate(()=>document.fonts.ready);
}
function receipt(complete,failedPhase,cls,seasonal){
 const images=complete?['guest-login.png','dashboard.png']:['guest-login.png'];
 fs.writeFileSync(path.join(OUT,'receipt.json'),JSON.stringify({lane,viewport:[w,h],theme,actualFixedHost:true,guestLoginUnsubmitted:true,syntheticDashboardAccount:complete,productionTraffic:false,physicalIphone:false,strictPass:false,complete,failedPhase,errorClass:cls,observed:seasonal,images})+'\n',{mode:0o600,flag:'wx'});
}
(async()=>{
 const browser=await (mobile?webkit:chromium).launch();let guest,authed,p,errors;
 try{
  [guest,p,errors]=await open(browser,demourl,{...options,fixtureGuestRoute:'login'},true);
  visualPhase='guest_visible';
  assert(new URL(p.url()).origin===demourl&&new URL(p.url()).hash==='#/login');
  await p.locator('#email').waitFor({state:'visible'});visualPhase='guest_theme';await ready(p,true);
  assert.deepEqual(errors,[]);visualPhase='guest_capture';await capture(p,'guest-login');guestOK=true;
  await guest.close();guest=null;
  [authed,p,errors]=await open(browser,demourl,{...options,fixtureEntrySearch:'christmas=1'},true);
  visualPhase='dashboard_visible';
  assert(new URL(p.url()).origin===demourl&&new URL(p.url()).hash==='#/dashboard');
  await p.locator('.dashboard-container .welcome-card').waitFor({state:'visible'});
  visualPhase='dashboard_theme';await ready(p);await p.waitForFunction(()=>document.querySelectorAll('.toast-container .toast').length===0);
  const seasonal=await p.evaluate(()=>({winterScene:!!document.querySelector('.winter-paper-scene'),snowCap:!!document.querySelector('svg.winter-paper-accumulation[data-snow-phase]')}));
  assert.deepEqual(errors,[]);visualPhase='dashboard_capture';await capture(p,'dashboard');dashboardOK=true;
  visualPhase='receipt';receipt(true,null,'none',seasonal);
 }catch(e){
  const cls=errorClass(e);closed(cls);
  if(guestOK&&!dashboardOK&&!fs.existsSync(path.join(OUT,'receipt.json'))){
   const bad=path.join(OUT,'dashboard.png');if(fs.existsSync(bad))fs.unlinkSync(bad);
   receipt(false,visualPhase,cls,null);
  }
  process.exitCode=1;
 }finally{if(guest)await guest.close();if(authed)await authed.close();await browser.close()}
 if(!process.exitCode){visualPhase='complete';closed('none');console.log('EZ_B18_FIXED_VISUAL screenshots=2 fixed_host=1 guest_unsubmitted=1 synthetic_dashboard=1 production=0 strict_vote=0')}
})().catch(e=>{closed(errorClass(e));process.exitCode=1});
