from pathlib import Path
import sys,hashlib,re,ast
control=Path(sys.argv[1]); dest=Path(sys.argv[2])
def exact(name,sha):
 p=control/name;assert p.is_file() and not p.is_symlink();x=p.read_bytes();assert hashlib.sha256(x).hexdigest()==sha;return x.decode()
def once(s,a,b):
 assert s.count(a)==1;return s.replace(a,b,1)
# Git blob verification occurs in caller against exact parent, not republishing IDs.
net=(control/'hark-candidate-net.cjs').read_text()
assert 'async function token(){' in net
# Diagnostic removes the broker implementation entirely and route fetch helpers cannot obtain credentials.
a=net.index('async function token(){');b=net.index('function cleanHeaders',a)
net=net[:a]+"async function token(){throw new Error('diagnostic forbids tokens')}\n"+net[b:]
net=once(net,"const broker='/hark-auth/token.sock';const bridgePorts=new Map(),bridgePending=new Map();let tokenCache=null,pendingToken=null;","const bridgePorts=new Map(),bridgePending=new Map();")
# Run both arms with the same exact Chromium defaults. Only B adds one named feature.
net=once(net,"const PW_DEFAULT_SWITCH='--disable-features='+PW_FEATURES.join(','),TARGET_SWITCH=PW_DEFAULT_SWITCH+',PreconnectToSearch,AimEnabled';","const arm=process.env.HARK_LOCAL_FOREIGN_ARM;assert(['A','B'].includes(arm));const extra=arm==='B'?['AutofillServerCommunication']:[];const PW_DEFAULT_SWITCH='--disable-features='+PW_FEATURES.join(','),TARGET_SWITCH=PW_DEFAULT_SWITCH+',PreconnectToSearch,AimEnabled'+(extra.length?','+extra.join(','):'');")
net=once(net,"const expected=[...PW_FEATURES,'PreconnectToSearch','AimEnabled'];","const expected=[...PW_FEATURES,'PreconnectToSearch','AimEnabled',...extra];")
net=once(net,"['PreconnectToSearch','AimEnabled'].includes(x)","['PreconnectToSearch','AimEnabled',...extra].includes(x)")
net=once(net,"obsoleteEchArg:features.some(x=>x.includes('EncryptedClientHello')),tokenUsed:0","obsoleteEchArg:features.some(x=>x.includes('EncryptedClientHello')),autofillDisabled:actual.includes('AutofillServerCommunication'),tokenUsed:0,arm")
net=once(net,"const b=await type.launch(launchOpts(engine,opts));","const launch=launchOpts(engine,opts);if(kind==='formal'){assert(engine==='chromium');launch.args=[...launch.args,'--log-net-log=/hark-netlog/control.json','--net-log-capture-mode=Default','--net-log-max-size-mb=8'];}const b=await type.launch(launch);")
net=once(net,"finally{await close(...a)}assert(state.contexts.every(x=>!x.violated)","finally{try{await close(...a)}finally{require('./hark-local-foreign-netlog.cjs').consume(HOST)}}assert(state.contexts.every(x=>!x.violated)")
a=net.index('async function candidateContinue');b=net.index('const http=require',a)
net=net[:a]+r"""const fixtureFS=require('node:fs'),fixturePath=require('node:path');
let served=0,missed=0;
function foreignKind(host){
 if(host===HOST)return 'candidate';
 if(host==='ez1105-hark-demo.vercel.app')return 'fixed_demo';
 if(host==='v1.wonderx.link')return 'production_api';
 if(['127.0.0.1','localhost','[::1]'].includes(host))return 'loopback';
 if(host==='ipwho.is')return 'ipwho';
 if(host==='crisp.chat'||host.endsWith('.crisp.chat'))return 'crisp';
 if(host==='google.com'||host.endsWith('.google.com')||host==='gstatic.com'||host.endsWith('.gstatic.com')||host==='googleapis.com'||host.endsWith('.googleapis.com')||host==='recaptcha.net'||host.endsWith('.recaptcha.net'))return 'google_public';
 return 'other';
}
async function candidateContinue(route,base){
 const {st,u,req}=routeScope(route,base);assert(st.kind==='candidate');
 const h=await req.allHeaders();assert(!Object.keys(h).some(k=>k.toLowerCase()===HEADER),'unexpected OIDC header');
 let rel;try{rel=decodeURIComponent(u.pathname);assert(!rel.includes('\\')&&!rel.includes('\0'))}catch{missed++;return route.abort()}
 if(rel==='/')rel='/index.html';
 const p=fixturePath.resolve('/hark-dist','.'+rel);
 if(!p.startsWith('/hark-dist/')||!fixtureFS.existsSync(p)||!fixtureFS.statSync(p).isFile()||fixtureFS.realpathSync(p)!==p){missed++;return route.fulfill({status:404,body:''})}
 served++;return route.fulfill({status:200,path:p});
}
async function candidateFetch(){throw new Error('diagnostic forbids fetch')}
async function candidateRequestGet(){throw new Error('diagnostic forbids APIRequest')}
function localSummary(){console.log('HARK_LOCAL_FOREIGN_FIXTURE '+JSON.stringify({served,missed,upstream:0,oidc:0,raw:0}))}
process.on('exit',localSummary);
"""+net[b:]
# Observe only safe category, resource and native initiator counts on each actual candidate page.
net=once(net,"if(s.kind==='candidate'){\n  assert((await ctx.cookies()).length===0",r"""if(s.kind==='candidate'){
  const counts={};ctx.on('request',r=>{try{const u=new URL(r.url()),kind=foreignKind(u.hostname);if(kind==='candidate')return;const type=r.resourceType(),safe=['document','stylesheet','image','media','font','script','xhr','fetch','websocket','other'].includes(type)?type:'other';const key=kind+'_'+safe;counts[key]=(counts[key]||0)+1}catch{counts.invalid=(counts.invalid||0)+1}});
  const initiators={},newPage=ctx.newPage.bind(ctx);ctx.newPage=async(...args)=>{const page=await newPage(...args),session=await ctx.newCDPSession(page);session.on('Network.requestWillBeSent',e=>{try{const u=new URL(e.request.url),kind=foreignKind(u.hostname);if(kind==='candidate')return;const t=e.initiator?.type,safe=['parser','script','preload','preflight','other','SignedExchange'].includes(t)?t:'other';const k=kind+'_'+safe;initiators[k]=(initiators[k]||0)+1}catch{initiators.invalid=(initiators.invalid||0)+1}});await session.send('Network.enable');return page;};
  ctx.on('close',()=>console.log('HARK_LOCAL_FOREIGN_PAGE '+JSON.stringify({kind:'candidate',counts,initiators,raw:0})));
  assert((await ctx.cookies()).length===0""")
assert 'token.sock' not in net and 'net-log-capture-mode=Default' in net
(dest/'hark-candidate-net.cjs').write_text(net)
relay=(control/'hark-candidate-connect-relay.py').read_text()
relay=once(relay,"phase='connect_target';need(lines[0]==", "phase='connect_target';classify_target(lines[0],counts);need(lines[0]==")
a=relay.index("  phase='dns';");b=relay.index(" except (",a)
relay=relay[:a]+"  bump(counts,'would_forward_exact');return # diagnostic has zero upstream egress\n"+relay[b:]
pos=relay.index('async def tunnel(')
relay=relay[:pos]+r"""def classify_target(line,counts):
 m=re.fullmatch(rb'CONNECT ([^ ]+) HTTP/1\.[01]',line)
 if not m:bump(counts,'target_malformed');return
 try:
  target=m.group(1).decode('ascii').lower()
  host,port=target.rsplit(':',1)
  if not port.isdigit():raise ValueError()
 except (UnicodeError,ValueError):bump(counts,'target_malformed');return
 if host==HOST:kind='candidate_exact' if port=='443' else 'candidate_wrong_port'
 elif host=='ez1105-hark-demo.vercel.app':kind='fixed_demo'
 elif host=='v1.wonderx.link':kind='production_api'
 elif host in ('localhost','127.0.0.1','[::1]'):kind='loopback'
 elif host=='ipwho.is':kind='ipwho'
 elif host=='crisp.chat' or host.endswith('.crisp.chat'):kind='crisp'
 elif any(host==x or host.endswith('.'+x) for x in ('google.com','gstatic.com','googleapis.com','recaptcha.net')):kind='google_public'
 else:kind='other'
 bump(counts,'target_'+kind)
"""+relay[pos:]
assert 'asyncio.open_connection(' not in relay and 'getaddrinfo(' not in relay
ast.parse(relay);(dest/'relay.py').write_text(relay)
