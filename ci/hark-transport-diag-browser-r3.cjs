'use strict';
const a=require('node:assert/strict'),os=require('node:os'),fs=require('node:fs'),cp=require('node:child_process');
const HOST='ez1105-hark-demo-oplh2rowy-tw02.vercel.app',TARGET_URL='https://'+HOST+'/';
a(Object.entries(os.networkInterfaces()).every(([k,v])=>k==='lo'&&v.every(x=>x.internal)));
for(const k of ['ACTIONS_ID_TOKEN_REQUEST_URL','ACTIONS_ID_TOKEN_REQUEST_TOKEN','VERCEL_TOKEN','SOURCE_READ_KEY','SOURCE_WRITE_KEY','GH_READ_TOKEN','GITHUB_TOKEN'])a(!process.env[k]);
a(fs.statSync('/hark-auth/relay.sock').isSocket()&&!fs.existsSync('/hark-auth/token.sock'));
const helper=require('./hark-candidate-net.cjs'),pw=require('/tmp/pw-hark-e2e/node_modules/playwright');
const engine=process.argv[2];a(['webkit','chromium'].includes(engine));
let currentPhase='init';const phase=(name)=>{currentPhase=name;console.log('HARK_TRANSPORT_DIAG_PHASE '+JSON.stringify({engine,phase:name}));};
function errorKind(e){const name=e&&typeof e.name==='string'?e.name:'';const m=e&&typeof e.message==='string'?e.message:'';return ['AssertionError','TypeError','ReferenceError','RangeError','SyntaxError','TimeoutError'].includes(name)?name:m.includes('Connection terminated unexpectedly')?'connection_terminated':m.includes('Target page, context or browser has been closed')?'target_closed':m.includes('candidate native redirect rejected')?'expected_redirect_rejected':m.includes('explicit candidateContext required')?'context_scope':m.includes('candidate OIDC window expired')?'window_expired':'other';}
function fatal(e){console.log('HARK_TRANSPORT_DIAG_BROWSER_FATAL '+JSON.stringify({engine,phase:currentPhase,error:errorKind(e)}));process.exitCode=1;}
process.on('uncaughtException',e=>{fatal(e);process.exit(1)});process.on('unhandledRejection',e=>{fatal(e);process.exit(1)});
function nativeMeta(){
 let packages=[];for(const n of ['libsoup-3.0-0','libsoup-3.0-0t64']){const x=cp.spawnSync('dpkg-query',['-W','-f=${Version}',n],{encoding:'utf8',timeout:2000});const v=(x.stdout||'').trim();if(x.status===0&&/^[0-9][A-Za-z0-9.+:~\-]{0,79}$/.test(v))packages.push(v)}
 let n=0,force=0,mapped=0,chrome=0,chromeNetwork=0,disableFeatureArgs=0,lastDisableEch=0,anyDisableEch=0,disableH2=0,disableQuic=0;
 for(const p of fs.readdirSync('/proc').filter(x=>/^\d+$/.test(x))){try{const q=fs.readFileSync('/proc/'+p+'/comm','utf8').trim();const cmd=fs.readFileSync('/proc/'+p+'/cmdline').toString('utf8').split('\0');const exe=cmd[0]||'';if(exe.startsWith('/ms-playwright/')&&/(?:headless_shell|chrome-headless-shell|chrome)$/.test(exe)){chrome++;if(cmd.some(x=>x==='--utility-sub-type=network.mojom.NetworkService'))chromeNetwork++;const flags=cmd.filter(x=>x.startsWith('--disable-features='));disableFeatureArgs+=flags.length;const has=x=>x.slice('--disable-features='.length).split(',').includes('EncryptedClientHello');if(flags.some(has))anyDisableEch++;if(flags.length&&has(flags.at(-1)))lastDisableEch++;if(cmd.includes('--disable-http2'))disableH2++;if(cmd.includes('--disable-quic'))disableQuic++;}if(!q.startsWith('WebKitNetwork')&&!/(?:WebKitNetworkProcess|NetworkProcess)$/.test(exe))continue;n++;const env=fs.readFileSync('/proc/'+p+'/environ');if(env.includes(Buffer.from('SOUP_FORCE_HTTP1=1\0')))force++;if(/\/libsoup-3\.0\.so(?:\.|\s|$)/.test(fs.readFileSync('/proc/'+p+'/maps','utf8')))mapped++;}catch{}}
 return {libsoupPackageVersions:[...new Set(packages)],networkProcesses:n,forceH1Env:force,libsoupMapped:mapped,chromiumProcesses:chrome,chromiumNetworkProcesses:chromeNetwork,disableFeatureArgs,lastDisableEch,anyDisableEch,disableH2,disableQuic};
}
async function main(){
 let browser,ctx,page;let response=null,failed=0,foreignRequests=0,known=0,routeErrors=0,error=null,navResult='not_started',meta=null,routeContinue=0,closeRejected=0;
 try{
  phase('launch');browser=await helper.candidateLaunch(pw[engine]);phase('launch_ok');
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
 finally{phase('cleanup');if(ctx)try{await ctx.close()}catch{closeRejected++}if(browser)try{await browser.close()}catch{closeRejected++};phase('cleanup_ok')}
 const p={engine,response,knownProtected:known,routeContinue,documentFailures:failed,foreignRequests,navResult,closeRejected,routeErrors,error,meta:meta||{libsoupPackageVersions:[],networkProcesses:0,forceH1Env:0,libsoupMapped:0,chromiumProcesses:0,chromiumNetworkProcesses:0,disableFeatureArgs:0,lastDisableEch:0,anyDisableEch:0,disableH2:0,disableQuic:0},tokenUsed:0,ruleWrite:0,aliasWrite:0,production:0};
 console.log('HARK_TRANSPORT_DIAG_BROWSER '+JSON.stringify(p));if(!known)process.exitCode=1;
}
main().catch(fatal);
