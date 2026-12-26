'use strict';
const a=require('node:assert/strict'),os=require('node:os'),fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto');
const HOST='ez1105-hark-demo-oplh2rowy-tw02.vercel.app',TARGET_URL='https://'+HOST+'/';
a(Object.entries(os.networkInterfaces()).every(([k,v])=>k==='lo'&&v.every(x=>x.internal)));
for(const k of ['ACTIONS_ID_TOKEN_REQUEST_URL','ACTIONS_ID_TOKEN_REQUEST_TOKEN','VERCEL_TOKEN','SOURCE_READ_KEY','SOURCE_WRITE_KEY','GH_READ_TOKEN','GITHUB_TOKEN'])a(!process.env[k]);
a(fs.statSync('/hark-auth/relay.sock').isSocket()&&!fs.existsSync('/hark-auth/token.sock'));
const nl=require('./hark-chromium-netlog-r10.cjs');
const helper=require('./hark-candidate-net.cjs'),pw=require('/tmp/pw-hark-e2e/node_modules/playwright');
const engine=process.argv[2];a(engine==='chromium');
let currentPhase='init';const phase=(name)=>{currentPhase=name;console.log('HARK_TRANSPORT_DIAG_PHASE '+JSON.stringify({engine,phase:name}));};
function errorKind(e){const name=e&&typeof e.name==='string'?e.name:'';const m=e&&typeof e.message==='string'?e.message:'';return ['AssertionError','TypeError','ReferenceError','RangeError','SyntaxError','TimeoutError'].includes(name)?name:m.includes('Connection terminated unexpectedly')?'connection_terminated':m.includes('Target page, context or browser has been closed')?'target_closed':m.includes('candidate native redirect rejected')?'expected_redirect_rejected':m.includes('explicit candidateContext required')?'context_scope':m.includes('candidate OIDC window expired')?'window_expired':'other';}
function fatal(e){console.log('HARK_TRANSPORT_DIAG_BROWSER_FATAL '+JSON.stringify({engine,phase:currentPhase,error:errorKind(e)}));process.exitCode=1;}
process.on('uncaughtException',e=>{fatal(e);process.exit(1)});process.on('unhandledRejection',e=>{fatal(e);process.exit(1)});
function nativeMeta(){
 let packages=[];for(const n of ['libsoup-3.0-0','libsoup-3.0-0t64']){const x=cp.spawnSync('dpkg-query',['-W','-f=${Version}',n],{encoding:'utf8',timeout:2000});const v=(x.stdout||'').trim();if(x.status===0&&/^[0-9][A-Za-z0-9.+:~\-]{0,79}$/.test(v))packages.push(v)}
 let n=0,force=0,mapped=0;
 for(const p of fs.readdirSync('/proc').filter(x=>/^\d+$/.test(x))){try{const q=fs.readFileSync('/proc/'+p+'/comm','utf8').trim();if(!q.startsWith('WebKitNetwork'))continue;n++;const env=fs.readFileSync('/proc/'+p+'/environ');if(env.includes(Buffer.from('SOUP_FORCE_HTTP1=1\0')))force++;if(/\/libsoup-3\.0\.so(?:\.|\s|$)/.test(fs.readFileSync('/proc/'+p+'/maps','utf8')))mapped++;}catch{}}
 return {libsoupPackageVersions:[...new Set(packages)],networkProcesses:n,forceH1Env:force,libsoupMapped:mapped};
}
const PW_FEATURES=['AcceptCHFrame','AvoidUnnecessaryBeforeUnloadCheckSync','DestroyProfileOnBrowserClose','DialMediaRouteProvider','GlobalMediaControls','HttpsUpgrades','LensOverlay','MediaRouter','PaintHolding','ThirdPartyStoragePartitioning','Translate','AutoDeElevate','RenderDocument'];
const PW_DEFAULT_SWITCH='--disable-features='+PW_FEATURES.join(','),TARGET_SWITCH=PW_DEFAULT_SWITCH+',PreconnectToSearch,AimEnabled';
async function verifyLaunch(browser,kind){
 phase(kind+'_cdp');const session=await browser.newBrowserCDPSession();try{
  const v=await session.send('Browser.getVersion'),cmd=await session.send('Browser.getBrowserCommandLine');
  a(/^(Chrome|HeadlessChrome)\/141\.0\.7390\.37$/.test(v.product)&&browser.version()==='141.0.7390.37');
  a(Array.isArray(cmd.arguments)&&cmd.arguments[0]==='/ms-playwright/chromium-1194/chrome-linux/chrome'&&cmd.arguments.some(s=>s==='--headless'||s.startsWith('--headless=')));
  if(kind==='proxy_control')a(nl.flags.every(x=>cmd.arguments.filter(y=>y===x).length===1));
  const features=cmd.arguments.filter(x=>x.startsWith('--disable-features='));
  const expected=[...PW_FEATURES,'PreconnectToSearch','AimEnabled'];
  const actual=features.length===1?features[0].slice('--disable-features='.length).split(','):[];
  const defaultsExact=features.length===1&&actual.length===expected.length&&actual.every((x,i)=>x===expected[i]);
  const networkFlags=['--disable-http2','--disable-quic','--disable-background-networking','--disable-component-update','--disable-client-side-phishing-detection','--no-service-autorun','--disable-field-trial-config'].every(x=>cmd.arguments.includes(x));
  console.log('HARK_CHROMIUM_LAUNCH_FLAGS '+JSON.stringify({kind,disableFeaturesCount:features.length,disabledFeaturesCount:actual.length,pwDefaultFeaturesCount:actual.filter(x=>PW_FEATURES.includes(x)).length,diagnosticFeaturesCount:actual.filter(x=>['PreconnectToSearch','AimEnabled'].includes(x)).length,defaultsExact,preconnectToSearchDisabled:actual.includes('PreconnectToSearch'),aimEnabledDisabled:actual.includes('AimEnabled'),networkFlags,obsoleteEchArg:features.some(x=>x.includes('EncryptedClientHello')),tokenUsed:0}));
  a(defaultsExact&&networkFlags&&!features.some(x=>x.includes('EncryptedClientHello')));
 }finally{await session.detach()}
}
async function verifyPolicy(browser,kind){await verifyLaunch(browser,kind);
 phase(kind+'_policy_context');const c=kind==='direct'?await browser.newContext({locale:'en-US',serviceWorkers:'block'}):await helper.candidateContext(browser,'about:blank',{locale:'en-US',serviceWorkers:'block'});try{
  phase(kind+'_policy_page');const p=await c.newPage();await p.goto('chrome://policy/',{waitUntil:'domcontentloaded',timeout:10000});
  const projection=({requirePass})=>{
   const tables=Array.from(document.querySelectorAll('#policy-ui policy-table')),normal=tables.filter(t=>t.dataModel?.id===null),legacy=tables.filter(t=>t.dataModel?.id==='chrome'),rows=normal.flatMap(t=>Array.from(t.shadowRoot?.querySelectorAll('policy-row')||[])).filter(r=>r.policy?.name==='EncryptedClientHelloEnabled'),r=rows.length===1?rows[0]:null,q=r?.policy,d=r?.shadowRoot;
   const val=q?.value===false?'false':q?.value===true?'true':q?.value===undefined?'unset':'other',level=q?.level==='mandatory'?'mandatory':q?.level==='recommended'?'recommended':q?.level===undefined?'missing':'other',scope=q?.scope==='machine'?'machine':q?.scope==='user'?'user':q?.scope===undefined?'missing':'other',source=q?.source==='platform'?'platform':q?.source==='sourcePlatform'?'legacy_key':q?.source===undefined?'missing':'other';
   const dd=d?.querySelector('.policy.row .source')?.textContent?.trim(),domSource=dd==='Platform'?'platform':dd===undefined?'missing':dd===''?'empty':'other';const dv=d?.querySelector('.policy.row .value')?.textContent?.trim(),ds=d?.querySelector('.policy.row .messages')?.textContent?.trim(),domValue=dv==='false'?'false':dv==='true'?'true':dv===undefined?'missing':dv===''?'empty':'other',domStatus=ds==='OK'?'ok':ds===undefined?'missing':ds===''?'empty':'other';
   const issues=!!(q?.error||q?.warning||q?.ignored||q?.conflicts||q?.superseded||q?.deprecated||q?.future),visible=!!r&&!r.hidden,extension=!!q?.isExtension;
   const pass=rows.length===1&&val==='false'&&level==='mandatory'&&scope==='machine'&&source==='platform'&&domSource==='platform'&&domValue==='false'&&domStatus==='ok'&&!issues&&visible&&!extension;
   const out={tables:tables.length,normalTables:normal.length,legacyChromeTables:legacy.length,matchingRows:rows.length,value:val,level,scope,source,domSource,domValue,domStatus,issues,visible,extension,pass};
   return requirePass?(pass?out:false):out;
  };
  phase(kind+'_policy_row');let q;try{await p.waitForFunction(projection,{requirePass:true},{timeout:10000})}finally{q=await p.evaluate(projection,{requirePass:false});console.log('HARK_CHROMIUM_POLICY_ROW '+JSON.stringify({kind,...q}))}a(q.pass);
  phase(kind+'_policy_ok');console.log('HARK_CHROMIUM_POLICY '+JSON.stringify({kind,version:'141.0.7390.37',revision:1194,fullChrome:1,policyValue:false,machine:1,mandatory:1,platform:1,ok:1,productRead:0,tokenUsed:0}));
 }finally{await c.close()}
}
function checkMounts(){const expected=Buffer.from(JSON.stringify({EncryptedClientHelloEnabled:false})+String.fromCharCode(10));for(const [kind,path] of [['chromium','/etc/chromium/policies/managed/hark-ech.json'],['cft','/etc/opt/chrome_for_testing/policies/managed/hark-ech.json']]){const st=fs.lstatSync(path),b=fs.readFileSync(path);a(st.isFile()&&!st.isSymbolicLink()&&(st.mode&0o777)===0o444&&b.equals(expected));console.log('HARK_CHROMIUM_POLICY_MOUNT '+JSON.stringify({kind,mode:444,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex'),exact:1}));}}
async function main(){
 let directBrowser,browser,ctx,page;let response=null,failed=0,foreignRequests=0,known=0,routeErrors=0,error=null,navResult='not_started',meta=null,routeContinue=0,closeRejected=0;
 try{
  phase('policy_mounts');checkMounts();phase('direct_launch');directBrowser=await pw.chromium.launch({channel:'chromium',headless:true,ignoreDefaultArgs:[PW_DEFAULT_SWITCH],args:['--disable-http2','--disable-quic','--lang=en-US',TARGET_SWITCH]});phase('direct_launch_ok');await verifyPolicy(directBrowser,'direct');await directBrowser.close();directBrowser=null;phase('direct_closed');let n=0;phase('launch');browser=await helper.candidateLaunch({name:()=> 'chromium',launch:async opts=>{n++;phase(n===1?'proxy_control_launch':'formal_launch');const args=opts.args||[];a(args.filter(x=>x==='--disable-features=EncryptedClientHello').length===1);a(!opts.ignoreDefaultArgs&&!opts.ignoreAllDefaultArgs);const b=await pw.chromium.launch({...opts,channel:'chromium',ignoreDefaultArgs:[PW_DEFAULT_SWITCH],args:[...args.filter(x=>x!=='--disable-features=EncryptedClientHello'),'--lang=en-US',TARGET_SWITCH,...(n===1?nl.flags:[])]});if(n===1){const close=b.close.bind(b);let collected=false;b.close=async(...args)=>{try{return await close(...args)}finally{if(!collected){collected=true;nl.collect()}}};try{await verifyLaunch(b,'proxy_control')}catch(e){await b.close();throw e}}return b}});phase('launch_ok');a(n===2);await verifyPolicy(browser,'formal');
  phase('context');ctx=await helper.candidateContext(browser,TARGET_URL,{viewport:{width:320,height:700},colorScheme:'light',reducedMotion:'reduce',serviceWorkers:'block',locale:'zh-CN',timezoneId:'Asia/Shanghai',isMobile:true,hasTouch:true});phase('context_ok');
  // Exact native anonymous navigation. Defense in depth: only root GET, no auth header, no request body.
  // Any automatic redirect which is not routed is still physically rejected by the exact CONNECT/SNI relay.
  phase('route_setup');await ctx.route('**/*',async route=>{try{phase('route_enter');const r=route.request(),u=new globalThis.URL(r.url());if(u.href!==TARGET_URL||r.method()!=='GET'){foreignRequests++;await route.abort();return;}const h=await r.allHeaders();a(!Object.keys(h).some(k=>['authorization','proxy-authorization','x-vercel-trusted-oidc-idp-token','cookie'].includes(k.toLowerCase())));routeContinue++;phase('route_continue');await route.continue();phase('route_continue_ok');}catch(e){routeErrors++;error=errorKind(e);phase('route_error');try{await route.abort()}catch{}}});phase('route_setup_ok');
  phase('new_page');page=await ctx.newPage();phase('new_page_ok');await page.bringToFront();phase('foreground_ok');page.on('requestfailed',r=>{if(r.resourceType()==='document')failed++;});
  let notify;const observed=new Promise(r=>notify=r);
  page.on('response',async r=>{try{if(r.url()!==TARGET_URL)return;const status=r.status();const loc=(await r.headerValue('location'))||'';let allowed=false;if(loc){const u=new globalThis.URL(loc);allowed=u.origin==='https://vercel.com'&&(u.pathname==='/login'||u.pathname==='/sso-api'||u.pathname.startsWith('/sso-api/'))&&!u.username&&!u.password;}
   response={status,location:allowed?'vercel_sso_or_login':loc?'other':'none'};known=((status===401||status===403)&&(!loc||allowed))||([302,303,307,308].includes(status)&&allowed)?1:0;notify();}catch{response={status:0,location:'invalid'};notify();}});
  phase('goto');const nav=page.goto(TARGET_URL,{waitUntil:'domcontentloaded',timeout:10000}).then(()=>{navResult='resolved';phase('goto_ok')}).catch(e=>{navResult='rejected';error=errorKind(e);phase('goto_error')});
  await Promise.race([observed,nav]);phase('native_meta');meta=nativeMeta();phase('native_meta_ok');
  if(response===null&&navResult!=='rejected')await Promise.race([observed,new Promise(r=>setTimeout(r,500))]);
 }catch(e){error=errorKind(e);navResult='setup_rejected';phase('setup_error');try{meta=nativeMeta()}catch(x){error=errorKind(x);phase('meta_error')}}
 finally{phase('cleanup');if(directBrowser)try{await directBrowser.close()}catch{closeRejected++}if(ctx)try{await ctx.close()}catch{closeRejected++}if(browser)try{await browser.close()}catch{closeRejected++};phase('cleanup_ok')}
 const p={engine,response,knownProtected:known,routeContinue,documentFailures:failed,foreignRequests,navResult,closeRejected,routeErrors,error,meta:meta||{libsoupPackageVersions:[],networkProcesses:0,forceH1Env:0,libsoupMapped:0},tokenUsed:0,ruleWrite:0,aliasWrite:0,production:0};
 console.log('HARK_TRANSPORT_DIAG_BROWSER '+JSON.stringify(p));if(!known)process.exitCode=1;
}
main().catch(fatal);
