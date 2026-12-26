'use strict';
const a=require('node:assert/strict'),os=require('node:os'),fs=require('node:fs'),cp=require('node:child_process');
const HOST='ez1105-hark-demo-oplh2rowy-tw02.vercel.app',URL='https://'+HOST+'/';
a(Object.entries(os.networkInterfaces()).every(([k,v])=>k==='lo'&&v.every(x=>x.internal)));
for(const k of ['ACTIONS_ID_TOKEN_REQUEST_URL','ACTIONS_ID_TOKEN_REQUEST_TOKEN','VERCEL_TOKEN','SOURCE_READ_KEY','SOURCE_WRITE_KEY','GH_READ_TOKEN','GITHUB_TOKEN'])a(!process.env[k]);
a(fs.statSync('/hark-auth/relay.sock').isSocket()&&!fs.existsSync('/hark-auth/token.sock'));
const helper=require('./hark-candidate-net.cjs'),pw=require('/tmp/pw-hark-e2e/node_modules/playwright');
const engine=process.argv[2];a(['webkit','chromium'].includes(engine));
function nativeMeta(){
 let packages=[];for(const n of ['libsoup-3.0-0','libsoup-3.0-0t64']){const x=cp.spawnSync('dpkg-query',['-W','-f=${Version}',n],{encoding:'utf8',timeout:2000});const v=(x.stdout||'').trim();if(x.status===0&&/^[0-9][A-Za-z0-9.+:~\-]{0,79}$/.test(v))packages.push(v)}
 let n=0,force=0,mapped=0;
 for(const p of fs.readdirSync('/proc').filter(x=>/^\d+$/.test(x))){try{const q=fs.readFileSync('/proc/'+p+'/comm','utf8').trim();if(!q.startsWith('WebKitNetwork'))continue;n++;const env=fs.readFileSync('/proc/'+p+'/environ');if(env.includes(Buffer.from('SOUP_FORCE_HTTP1=1\0')))force++;if(/\/libsoup-3\.0\.so(?:\.|\s|$)/.test(fs.readFileSync('/proc/'+p+'/maps','utf8')))mapped++;}catch{}}
 return {libsoupPackageVersions:[...new Set(packages)],networkProcesses:n,forceH1Env:force,libsoupMapped:mapped};
}
async function main(){
 let browser,ctx,page;let response=null,failed=0,foreignRequests=0,known=0,navResult='not_started',meta=null,routeContinue=0,closeRejected=0;
 try{
  browser=await helper.candidateLaunch(pw[engine]);
  ctx=await helper.candidateContext(browser,URL,{viewport:{width:320,height:700},colorScheme:'light',reducedMotion:'reduce',serviceWorkers:'block',locale:'zh-CN',timezoneId:'Asia/Shanghai',isMobile:true,hasTouch:true});
  // Exact native anonymous navigation. Defense in depth: only root GET, no auth header, no request body.
  // Any automatic redirect which is not routed is still physically rejected by the exact CONNECT/SNI relay.
  await ctx.route('**/*',async route=>{const r=route.request(),u=new URL(r.url());if(u.href!==URL||r.method()!=='GET'){foreignRequests++;await route.abort();return;}const h=await r.allHeaders();a(!Object.keys(h).some(k=>['authorization','proxy-authorization','x-vercel-trusted-oidc-idp-token','cookie'].includes(k.toLowerCase())));routeContinue++;await route.continue();});
  page=await ctx.newPage();await page.bringToFront();page.on('requestfailed',r=>{if(r.resourceType()==='document')failed++;});
  let notify;const observed=new Promise(r=>notify=r);
  page.on('response',async r=>{try{if(r.url()!==URL)return;const status=r.status();const loc=(await r.headerValue('location'))||'';let allowed=false;if(loc){const u=new URL(loc);allowed=u.origin==='https://vercel.com'&&(u.pathname==='/login'||u.pathname==='/sso-api'||u.pathname.startsWith('/sso-api/'))&&!u.username&&!u.password;}
   response={status,location:allowed?'vercel_sso_or_login':loc?'other':'none'};known=((status===401||status===403)&&(!loc||allowed))||([302,303,307,308].includes(status)&&allowed)?1:0;notify();}catch{response={status:0,location:'invalid'};notify();}});
  const nav=page.goto(URL,{waitUntil:'domcontentloaded',timeout:10000}).then(()=>{navResult='resolved'}).catch(()=>{navResult='rejected'});
  await Promise.race([observed,nav]);meta=nativeMeta();
  if(response===null&&navResult!=='rejected')await Promise.race([observed,new Promise(r=>setTimeout(r,500))]);
 }catch{navResult='setup_rejected';meta=nativeMeta()}
 finally{if(ctx)try{await ctx.close()}catch{closeRejected++}if(browser)try{await browser.close()}catch{closeRejected++}}
 const p={engine,response,knownProtected:known,routeContinue,documentFailures:failed,foreignRequests,navResult,closeRejected,meta:meta||nativeMeta(),tokenUsed:0,ruleWrite:0,aliasWrite:0,production:0};
 console.log('HARK_TRANSPORT_DIAG_BROWSER '+JSON.stringify(p));if(!known)process.exitCode=1;
}
main().catch(()=>{console.log('HARK_TRANSPORT_DIAG_BROWSER_FATAL safe=1');process.exitCode=1});
