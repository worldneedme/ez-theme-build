'use strict';
const assert=require('node:assert/strict'),net=require('node:net'),tls=require('node:tls');
const HOST='ez1105-hark-demo-oplh2rowy-tw02.vercel.app',ORIGIN='https://'+HOST,HEADER='x-vercel-trusted-oidc-idp-token';
const expiry=Number(process.env.HARK_OIDC_EXPIRES_UTC_MS);assert(Number.isSafeInteger(expiry)&&Date.now()<expiry);
const broker='/hark-auth/token.sock';const bridgePorts=new Map(),bridgePending=new Map();let tokenCache=null,pendingToken=null;
function validWindow(){assert(Date.now()<expiry,'candidate OIDC window expired')}
const originalTls=tls.connect;tls.connect=function(...args){
 const i=args.findIndex(v=>v&&typeof v==='object'&&!Buffer.isBuffer(v)&&('servername' in v||'host' in v));
 if(i>=0&&(args[i].servername===HOST||args[i].host===HOST)){
  validWindow();assert(args[i].rejectUnauthorized!==false);args[i]={...args[i],servername:HOST,ALPNProtocols:['http/1.1'],rejectUnauthorized:true};
  const s=originalTls.apply(this,args);s.once('secureConnect',()=>{if(s.alpnProtocol!=='http/1.1'||!s.authorized)s.destroy(new Error('candidate native H1 TLS rejected'))});return s;
 }
 return originalTls.apply(this,args);
};
function safeURL(raw){const u=new URL(raw);assert(!u.username&&!u.password&&!u.hash,'unsafe candidate request');return u}
function candidate(u){return u.origin===ORIGIN}
function loopback(u){return u.protocol==='http:'&&['127.0.0.1','localhost'].includes(u.hostname)&&![...bridgePorts.values()].includes(Number(u.port))}
async function bridgeStart(engine){
 assert(['chromium','webkit'].includes(engine));const relay='/hark-auth/relay-'+engine+'.sock';
 if(bridgePorts.has(engine))return bridgePorts.get(engine);
 if(!bridgePending.has(engine))bridgePending.set(engine,(async()=>{const bridge=net.createServer(s=>{s.on('error',()=>{});const up=net.createConnection(relay);up.on('error',()=>s.destroy());s.once('close',()=>up.destroy());up.once('close',()=>s.destroy());s.pipe(up);up.pipe(s)});await new Promise((res,rej)=>{bridge.once('error',rej);bridge.listen(0,'127.0.0.1',res)});const port=bridge.address().port;bridgePorts.set(engine,port);bridge.unref();return port})());
 return bridgePending.get(engine);
}
async function token(){
 validWindow();if(tokenCache&&tokenCache.exp*1000-Date.now()>60000)return tokenCache.value;
 if(!pendingToken)pendingToken=(async()=>{const raw=await new Promise((res,rej)=>{const s=net.createConnection(broker);let data='';const fail=()=>{s.destroy();rej(new Error('candidate OIDC broker unavailable'))};s.setTimeout(5000,fail);s.on('error',fail);s.on('connect',()=>s.write('TOKEN\n'));s.on('data',b=>{data+=b.toString('ascii');if(data.length>16385)return fail();if(data.endsWith('\n')){s.destroy();res(data.slice(0,-1))}});s.on('end',()=>{if(!data.endsWith('\n'))fail()})});assert(/^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/.test(raw));const claims=JSON.parse(Buffer.from(raw.split('.')[1],'base64url').toString('utf8'));assert(Number.isInteger(claims.exp)&&claims.exp*1000-Date.now()>60000);validWindow();tokenCache={value:raw,exp:claims.exp};return raw;})().catch(()=>{throw new Error('candidate OIDC broker rejected')}).finally(()=>{pendingToken=null});return pendingToken;
}
function cleanHeaders(h){const out={...h};for(const k of Object.keys(out)){const key=k.toLowerCase();if(key==='host'||key===':authority'){const v=out[k];assert(typeof v==='string'&&(v.toLowerCase()===HOST||v.toLowerCase()===HOST+':443'),'candidate header authority mismatch');delete out[k];}else if(key===HEADER||key==='authorization'||key==='proxy-authorization')delete out[k]}return out}
const PW_FEATURES=['AcceptCHFrame','AvoidUnnecessaryBeforeUnloadCheckSync','DestroyProfileOnBrowserClose','DialMediaRouteProvider','GlobalMediaControls','HttpsUpgrades','LensOverlay','MediaRouter','PaintHolding','ThirdPartyStoragePartitioning','Translate','AutoDeElevate','RenderDocument'];
const PW_DEFAULT_SWITCH='--disable-features='+PW_FEATURES.join(','),TARGET_SWITCH=PW_DEFAULT_SWITCH+',PreconnectToSearch,AimEnabled';
async function verifyLaunch(browser,kind){
 const session=await browser.newBrowserCDPSession();try{
  const v=await session.send('Browser.getVersion'),cmd=await session.send('Browser.getBrowserCommandLine');
  assert(/^(Chrome|HeadlessChrome)\/141\.0\.7390\.37$/.test(v.product)&&browser.version()==='141.0.7390.37');
  assert(Array.isArray(cmd.arguments)&&cmd.arguments[0]==='/ms-playwright/chromium-1194/chrome-linux/chrome'&&cmd.arguments.some(s=>s==='--headless'||s.startsWith('--headless=')));
  const features=cmd.arguments.filter(x=>x.startsWith('--disable-features='));
  const expected=[...PW_FEATURES,'PreconnectToSearch','AimEnabled'];
  const actual=features.length===1?features[0].slice('--disable-features='.length).split(','):[];
  const defaultsExact=features.length===1&&actual.length===expected.length&&actual.every((x,i)=>x===expected[i]);
  const networkFlags=['--disable-http2','--disable-quic','--disable-background-networking','--disable-component-update','--disable-client-side-phishing-detection','--no-service-autorun','--disable-field-trial-config'].every(x=>cmd.arguments.includes(x));
  console.log('HARK_CANDIDATE_CHROMIUM_LAUNCH_FLAGS '+JSON.stringify({kind,disableFeaturesCount:features.length,disabledFeaturesCount:actual.length,pwDefaultFeaturesCount:actual.filter(x=>PW_FEATURES.includes(x)).length,diagnosticFeaturesCount:actual.filter(x=>['PreconnectToSearch','AimEnabled'].includes(x)).length,defaultsExact,preconnectToSearchDisabled:actual.includes('PreconnectToSearch'),aimEnabledDisabled:actual.includes('AimEnabled'),networkFlags,obsoleteEchArg:features.some(x=>x.includes('EncryptedClientHello')),tokenUsed:0}));
  assert(defaultsExact&&networkFlags&&!features.some(x=>x.includes('EncryptedClientHello')));
 }finally{await session.detach()}
}
async function verifyPolicy(browser,kind,open=browser.newContext.bind(browser)){
 const c=await open({locale:'en-US',serviceWorkers:'block'});try{
  const p=await c.newPage();await p.goto('chrome://policy/',{waitUntil:'domcontentloaded',timeout:10000});
  const projection=({requirePass})=>{
   const tables=Array.from(document.querySelectorAll('#policy-ui policy-table')),normal=tables.filter(t=>t.dataModel?.id===null),legacy=tables.filter(t=>t.dataModel?.id==='chrome'),rows=normal.flatMap(t=>Array.from(t.shadowRoot?.querySelectorAll('policy-row')||[])).filter(r=>r.policy?.name==='EncryptedClientHelloEnabled'),r=rows.length===1?rows[0]:null,q=r?.policy,d=r?.shadowRoot;
   const val=q?.value===false?'false':q?.value===true?'true':q?.value===undefined?'unset':'other',level=q?.level==='mandatory'?'mandatory':q?.level==='recommended'?'recommended':q?.level===undefined?'missing':'other',scope=q?.scope==='machine'?'machine':q?.scope==='user'?'user':q?.scope===undefined?'missing':'other',source=q?.source==='platform'?'platform':q?.source==='sourcePlatform'?'legacy_key':q?.source===undefined?'missing':'other';
   const dd=d?.querySelector('.policy.row .source')?.textContent?.trim(),domSource=dd==='Platform'?'platform':dd===undefined?'missing':dd===''?'empty':'other';const dv=d?.querySelector('.policy.row .value')?.textContent?.trim(),ds=d?.querySelector('.policy.row .messages')?.textContent?.trim(),domValue=dv==='false'?'false':dv==='true'?'true':dv===undefined?'missing':dv===''?'empty':'other',domStatus=ds==='OK'?'ok':ds===undefined?'missing':ds===''?'empty':'other';
   const issues=!!(q?.error||q?.warning||q?.ignored||q?.conflicts||q?.superseded||q?.deprecated||q?.future),visible=!!r&&!r.hidden,extension=!!q?.isExtension;
   const pass=rows.length===1&&val==='false'&&level==='mandatory'&&scope==='machine'&&source==='platform'&&domSource==='platform'&&domValue==='false'&&domStatus==='ok'&&!issues&&visible&&!extension;
   const out={tables:tables.length,normalTables:normal.length,legacyChromeTables:legacy.length,matchingRows:rows.length,value:val,level,scope,source,domSource,domValue,domStatus,issues,visible,extension,pass};
   return requirePass?(pass?out:false):out;
  };
  let q;try{await p.waitForFunction(projection,{requirePass:true},{timeout:10000})}finally{q=await p.evaluate(projection,{requirePass:false});console.log('HARK_CANDIDATE_CHROMIUM_POLICY_ROW '+JSON.stringify({kind,...q}))}assert(q.pass);
  console.log('HARK_CANDIDATE_CHROMIUM_POLICY '+JSON.stringify({kind,version:'141.0.7390.37',revision:1194,fullChrome:1,policyValue:false,machine:1,mandatory:1,platform:1,ok:1,productRead:0,tokenUsed:0}));
 }finally{await c.close()}
}
const browsers=new WeakMap(),contexts=new WeakMap(),requests=new WeakMap(),verified=new Set();let chromeIndependentPolicyVerified=false;
function launchOpts(engine,opts={}){assert(['chromium','webkit'].includes(engine)&&!opts.proxy);assert(!process.env.PLAYWRIGHT_DISABLE_FORCED_CHROMIUM_PROXIED_LOOPBACK);const o={...opts};if(engine==='chromium'){assert(!opts.channel&&!opts.ignoreDefaultArgs&&!opts.ignoreAllDefaultArgs&&!opts.executablePath);assert(!(opts.args||[]).some(a=>a.startsWith('--disable-features=')||a.startsWith('--enable-features=')||a.startsWith('--lang=')));o.channel='chromium';o.headless=true;o.ignoreDefaultArgs=[PW_DEFAULT_SWITCH];o.args=[...(opts.args||[]),'--disable-http2','--disable-quic','--lang=en-US',TARGET_SWITCH];}else o.env={...process.env,...(opts.env||{}),SOUP_FORCE_HTTP1:'1'};return o}
async function launchChecked(type,opts,kind){
 const engine=type.name();const b=await type.launch(launchOpts(engine,opts));if(engine==='chromium')try{await verifyLaunch(b,kind)}catch(e){await b.close().catch(()=>{});throw e}return b;
}
function scope(base){if(base==='about:blank'||base==='data:')return {kind:'neutral',base};const u=safeURL(base);assert(u.pathname==='/'&&!u.search&&!u.hash);if(candidate(u))return{kind:'candidate',base:ORIGIN};assert(loopback(u),'unknown candidate browser context origin');return{kind:'historical',base:u.origin}}
function contextProxy(port){return {server:'http://127.0.0.1:'+port,bypass:''}}
async function candidateLaunch(type,opts={}){
 validWindow();const engine=type.name();if(engine==='chromium'&&!chromeIndependentPolicyVerified){const direct=await launchChecked(type,opts,'direct');try{await verifyPolicy(direct,'direct')}finally{await direct.close()}chromeIndependentPolicyVerified=true;}if(!verified.has(engine))await candidateLoopbackControl(type,opts);const b=await launchChecked(type,opts,'formal');const open=b.newContext.bind(b),close=b.close.bind(b),state={engine,open,contexts:[]};browsers.set(b,state);
 b.newContext=async()=>{throw new Error('explicit candidateContext required')};
 let closed=false;b.close=async(...a)=>{if(closed)return close(...a);closed=true;try{if(engine==='chromium')await verifyPolicy(b,'formal_after',open)}finally{await close(...a)}assert(state.contexts.every(x=>!x.violated),'candidate context redirect rejected')};return b
}
async function candidateContext(b,base,opts={}){
 const bs=browsers.get(b);assert(bs);const s=scope(base);assert(!opts.proxy&&opts.ignoreHTTPSErrors!==true&&!opts.storageState&&!Object.keys(opts.extraHTTPHeaders||{}).some(k=>k.toLowerCase()===HEADER));
 if(s.kind==='candidate')assert(!Object.keys(opts.extraHTTPHeaders||{}).some(k=>['host',':authority','authorization','proxy-authorization',HEADER].includes(k.toLowerCase())),'candidate context header authority override forbidden');
 const ctx=await bs.open(s.kind==='candidate'?{...opts,proxy:contextProxy(await bridgeStart(bs.engine))}:opts),close=ctx.close.bind(ctx),st={...s,violated:false,closed:false};contexts.set(ctx,st);requests.set(ctx.request,st);bs.contexts.push(st);
 if(s.kind==='candidate'){
  assert((await ctx.cookies()).length===0,'candidate context cookie not fresh');
  ctx.on('response',r=>{try{const u=safeURL(r.url());if(candidate(u)&&r.status()>=300&&r.status()<400)st.violated=true}catch{st.violated=true}});
  ctx.on('request',r=>{try{if(r.redirectedFrom()&&candidate(safeURL(r.redirectedFrom().url()))&&!candidate(safeURL(r.url())))st.violated=true}catch{st.violated=true}});
 }
 ctx.close=async(...a)=>{await close(...a);st.closed=true;assert(!st.violated,'candidate native redirect rejected')};return ctx
}
function routeScope(route,base){const req=route.request(),st=contexts.get(req.frame().page().context());assert(st,'unmapped network context');if(base!==undefined)assert(scope(base).base===st.base);const u=safeURL(req.url());assert(['GET','HEAD'].includes(req.method()),'non-read scope');if(st.kind==='candidate')assert(candidate(u));else assert(st.kind==='historical'&&u.origin===st.base&&loopback(u));return{st,u,req}}
async function candidateContinue(route,base){const {st,req}=routeScope(route,base);if(st.kind==='historical')return route.continue();try{return await route.continue({headers:{...cleanHeaders(await req.allHeaders()),[HEADER]:await token()}})}catch{throw new Error('candidate native request failed')}}
async function candidateFetch(route,opts={},base){const {st,u,req}=routeScope(route,base);if(st.kind==='historical')return route.fetch(opts);assert(!opts.headers,'candidate route.fetch extra header override forbidden');try{const r=await route.fetch({...opts,maxRedirects:0,maxRetries:0,headers:{...cleanHeaders(await req.allHeaders()),[HEADER]:await token()}});assert(r.url()===u.href&&r.status()>=200&&r.status()<300);return r}catch{throw new Error('candidate protected fetch failed')}}
async function candidateRequestGet(req,url,opts={},base){const st=requests.get(req);assert(st);if(base!==undefined)assert(scope(base).base===st.base);const u=safeURL(url);if(st.kind==='historical'){assert(loopback(u)&&u.origin===st.base);return req.get(url,opts)}assert(st.kind==='candidate'&&candidate(u));try{const r=await req.get(url,{...opts,maxRedirects:0,maxRetries:0,headers:{...cleanHeaders(opts.headers||{}),[HEADER]:await token()}});assert(r.url()===u.href&&!(r.status()>=300&&r.status()<400));return r}catch{throw new Error('candidate protected HTTP request failed')}}
const http=require('node:http');
async function listen(server,host,port=0){await new Promise((res,rej)=>{server.once('error',rej);server.listen({host,port,ipv6Only:host==='::1'},res)});return server.address().port}
async function closeServer(s){await new Promise(res=>s.close(res))}
async function candidateLoopbackControl(type,opts={}){
 const engine=type.name();let direct=0,via=0;const local=(req,res)=>{res.writeHead(200,{'Content-Type':'text/plain','Cache-Control':'no-store'});res.end('auth-free-loopback')};const s4=http.createServer(local),s6=http.createServer(local);for(const s of [s4,s6])s.on('connection',c=>{direct++;c.on('error',()=>{})});
 const expected=new Set(),seen=new Map();let unknown=0;const deny=net.createServer(s=>{let data='',done=false;s.setTimeout(1000,()=>s.destroy());s.on('error',()=>{});s.on('data',q=>{if(done)return;data+=q.toString('ascii');if(data.length>8192){unknown++;done=true;s.destroy();return}const i=data.indexOf('\r\n');if(i<0)return;done=true;const m=data.slice(0,i).match(/^(GET|CONNECT) ([^ ]+) HTTP\/1\.[01]$/);const k=m?m[1]+' '+m[2]:null;if(!k||!expected.has(k)){unknown++;s.destroy();return}seen.set(k,(seen.get(k)||0)+1);via++;s.end('HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')})});let b=null,has6=false;
 try{
  const port=await listen(s4,'127.0.0.1');try{await listen(s6,'::1',port);has6=true}catch(e){assert(['EADDRNOTAVAIL','EAFNOSUPPORT'].includes(e.code),'IPv6 sentinel setup failed')}
  for(const host of ['127.0.0.1','localhost','[::1]']){expected.add('GET http://'+host+':'+port+'/');expected.add('CONNECT '+host+':'+port)}expected.add('CONNECT example.invalid:443');
  const pp=await listen(deny,'127.0.0.1');b=await launchChecked(type,opts,'proxy_control');
  const history=await b.newContext({serviceWorkers:'block'});try{const p=await history.newPage(),v0=via,d0=direct,r=await p.goto('http://127.0.0.1:'+port+'/',{waitUntil:'domcontentloaded',timeout:2000});assert(r?.status()===200&&(await p.locator('body').textContent())==='auth-free-loopback'&&via===v0&&direct>d0);await history.addCookies([{name:'hark_context_canary',value:'local-only',url:'http://127.0.0.1:'+port+'/'}]);assert((await history.cookies()).some(x=>x.name==='hark_context_canary'))}finally{await history.close()}
  const anchor=direct,cases=[];const ctx=await b.newContext({serviceWorkers:'block',proxy:contextProxy(pp)});try{
   assert((await ctx.cookies()).length===0,'candidate inherited historical cookie');
   for(const host of ['127.0.0.1','localhost','[::1]'])for(const scheme of ['http','https']){const k=scheme==='https'?'CONNECT '+host+':'+port:'GET http://'+host+':'+port+'/',before=seen.get(k)||0,p=await ctx.newPage();try{try{await p.goto(scheme+'://'+host+':'+port+'/',{waitUntil:'domcontentloaded',timeout:2000})}catch{}}finally{await p.close()};const count=(seen.get(k)||0)-before;assert(count>0&&direct===anchor,'candidate context loopback proxy bypass detected');cases.push({family:host==='127.0.0.1'?'v4':host==='localhost'?'localhost':'v6',scheme,proxyDenied:count,direct:0})}
   const k='CONNECT example.invalid:443',before=seen.get(k)||0,p=await ctx.newPage();try{try{await p.goto('https://example.invalid/',{waitUntil:'domcontentloaded',timeout:2000})}catch{}}finally{await p.close()};const count=(seen.get(k)||0)-before;assert(count>0&&direct===anchor,'candidate context foreign proxy not observed');cases.push({family:'foreign',scheme:'https',proxyDenied:count,direct:0});assert((await ctx.cookies()).length===0)
  }finally{await ctx.close()}
  await b.close();b=null;assert(direct===anchor&&cases.length===7&&unknown===0);console.log('HARK_CANDIDATE_CONTEXT_PROXY_CONTROL '+JSON.stringify({engine,cases,ipv6Sentinel:has6,historicalDirect:1,crossContextCookie:0,directCandidate:0,unknownDenied:unknown,tokenUsed:0,productRead:0}));verified.add(engine);
 }finally{if(b)await b.close();if(s4.listening)await closeServer(s4);if(s6.listening)await closeServer(s6);if(deny.listening)await closeServer(deny)}
}
module.exports={candidateLaunch,candidateContext,candidateContinue,candidateFetch,candidateRequestGet,candidateLoopbackControl};
