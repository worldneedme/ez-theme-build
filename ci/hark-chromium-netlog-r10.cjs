'use strict';
const fs=require('node:fs'),a=require('node:assert/strict');
const DIR='/hark-netlog',FILE=DIR+'/control.json';
const limit=12*1024*1024;
const flags=['--log-net-log='+FILE,'--net-log-capture-mode=Default','--net-log-max-size-mb=8'];
const TYPE=['URL_REQUEST','HTTP_STREAM_JOB_CONTROLLER','HTTP_STREAM_JOB','HTTP_STREAM_REQUEST','HTTP_PROXY_CONNECT_JOB','CONNECT_JOB','SOCKET','SOCKET_POOL','HTTP_TRANSACTION','HTTP_STREAM_POOL_JOB_CONTROLLER','HTTP_STREAM_POOL_JOB','HTTP_STREAM_POOL_GROUP','TCP_CONNECT','SSL_CONNECT','HOST_RESOLVER_IMPL_JOB','HOST_RESOLVER_MANAGER_JOB','PROXY_RESOLUTION_SERVICE','HTTP_STREAM_POOL_ATTEMPT_MANAGER','TRANSPORT_CONNECT_JOB','SSL_CONNECT_JOB'];
const EVT=['URL_REQUEST_START_JOB','REQUEST_ALIVE','HTTP_STREAM_JOB_CONTROLLER','HTTP_STREAM_JOB_CONTROLLER_BOUND','HTTP_STREAM_JOB_CONTROLLER_PROXY_SERVER_RESOLVED','HTTP_STREAM_JOB','HTTP_STREAM_JOB_BOUND_TO_REQUEST','HTTP_STREAM_REQUEST','HTTP_STREAM_REQUEST_BOUND_TO_JOB','HTTP_STREAM_JOB_INIT_CONNECTION','HTTP_TRANSACTION_TUNNEL_SEND_REQUEST','HTTP_TRANSACTION_SEND_TUNNEL_HEADERS','HTTP_TRANSACTION_READ_TUNNEL_RESPONSE_HEADERS','HTTP_PROXY_CONNECT_JOB_CONNECT','HTTP_PROXY_CONNECT_JOB','CONNECT_JOB','CONNECT_JOB_SET_SOCKET','SOCKET_POOL_BOUND_TO_CONNECT_JOB','SOCKET_POOL_BOUND_TO_SOCKET','SOCKET_POOL_CONNECT_JOB_CREATED','SOCKET_ALIVE','TCP_CONNECT','SSL_CONNECT','HTTP_STREAM_POOL_JOB_CONTROLLER_ALIVE','HTTP_STREAM_POOL_JOB_CONTROLLER_JOB_BOUND','HTTP_STREAM_POOL_JOB_CONTROLLER_PRECONNECT_BOUND','HTTP_STREAM_POOL_JOB_ALIVE','PROXY_RESOLUTION_SERVICE','PROXY_RESOLUTION_SERVICE_RESOLVED_PROXY_LIST','HTTP_TRANSACTION_SEND_REQUEST','HTTP_TRANSACTION_SEND_REQUEST_HEADERS'];
const isid=x=>Number.isSafeInteger(x)&&x>=0&&x<=4294967295;
const isint=x=>Number.isInteger(x)&&x>=-2147483648&&x<=2147483647;
function map(o){a(o&&typeof o==='object'&&!Array.isArray(o));return new Map(Object.entries(o).filter(([k,v])=>isid(v)).map(([k,v])=>[v,k]));}
function name(m,n,allow){const k=m.get(n);return allow.includes(k)?k:'other'}
function google(s){if(typeof s!=='string')return false;try{const u=new URL(s);return u.hostname==='www.google.com'&&u.protocol==='https:'&&(!u.port||u.port==='443')&&!u.username&&!u.password}catch{return s==='www.google.com:443'||s==='www.google.com'}}
function tunnel(p){return typeof p?.line==='string'&&/^CONNECT www\.google\.com:443 HTTP\/1\.[01](?:\r\n)?$/.test(p.line)}
function path(s){if(typeof s!=='string')return 'missing';try{const u=new URL(s);if(!google(s))return 'other';return ({'/':'root','/generate_204':'generate204','/gen_204':'gen204','/searchdomaincheck':'searchdomaincheck','/search':'search','/complete/search':'suggest','/async/newtab':'newtab','/async/folae':'aim_folae','/favicon.ico':'favicon','/chrome':'chrome','/chrome/newtab':'chrome_newtab'})[u.pathname]||'other'}catch{return 'missing'}}
function initiator(s){if(s===undefined)return 'missing';if(s==='not an origin'||s==='null')return 'none';if(typeof s!=='string')return 'other';try{const u=new URL(s);if(u.protocol==='chrome:')return 'chrome_internal';if(u.protocol==='chrome-extension:')return 'chrome_extension';if(u.hostname==='www.google.com')return 'google_www';if(u.hostname==='127.0.0.1'||u.hostname==='localhost'||u.hostname==='[::1]')return 'loopback';if(u.protocol==='about:')return 'about';return 'other'}catch{return 'other'}}
function collect(){
 let status='missing',bytes=0,events=0,seedCount=0,aimAnnotationRows=0,clipped=false,rows=[];
 try{
  const st=fs.lstatSync(FILE);a(st.isFile()&&!st.isSymbolicLink());bytes=st.size;if(bytes>limit){status='oversize';return}if(bytes>=7*1024*1024)clipped=true;if(!bytes){status='empty';return}
  const doc=JSON.parse(fs.readFileSync(FILE,'utf8'));a(doc&&Array.isArray(doc.events)&&doc.events.length<=100000);
  const em=map(doc.constants?.logEventTypes),sm=map(doc.constants?.logSourceType),pm=map(doc.constants?.logEventPhase);
  const list=doc.events;events=list.length;const src=e=>e.source&&isid(e.source.id)&&isid(e.source.type)?e.source:null;
  const key=s=>s.type+':'+s.id;const seeds=new Set(),adj=new Map();function edge(x,y){if(!adj.has(x))adj.set(x,new Set());adj.get(x).add(y)}
  for(const e of list){const s=src(e),p=e.params;if(!s||!p||typeof p!=='object')continue;
   const t=em.get(e.type);if(t==='REQUEST_ALIVE'&&sm.get(s.type)==='URL_REQUEST'&&p.traffic_annotation===109231476)aimAnnotationRows++;
   if(((t==='REQUEST_ALIVE'||t==='URL_REQUEST_START_JOB'||t==='HTTP_STREAM_JOB_CONTROLLER'||t==='HTTP_STREAM_POOL_JOB_CONTROLLER_ALIVE'||t==='HTTP_STREAM_JOB')&&['url','origin_destination','destination','logical_destination'].some(k=>google(p[k])))||(t==='HTTP_TRANSACTION_SEND_TUNNEL_HEADERS'&&tunnel(p)))seeds.add(key(s));
   const d=p.source_dependency;if(d&&isid(d.id)&&isid(d.type)){edge(key(s),key(d));edge(key(d),key(s))}
  }
  seedCount=seeds.size;const seen=new Set(seeds),queue=[...seeds].map(id=>[id,0]);for(let i=0;i<queue.length;i++){const [id,depth]=queue[i];if(depth>=6){if([...(adj.get(id)||[])].some(n=>!seen.has(n)))clipped=true;continue}for(const n of adj.get(id)||[]){if(seen.has(n))continue;if(seen.size>=128){clipped=true;continue}seen.add(n);queue.push([n,depth+1])}}
  for(let i=0;i<list.length;i++){const e=list[i],s=src(e);if(!s||!seen.has(key(s)))continue;const p=e.params||{},kind=name(em,e.type,EVT),d=p.source_dependency,seed=seeds.has(key(s));
   if(kind==='other'&&!(d&&isid(d.id)&&isid(d.type)))continue;if(rows.length>=240){clipped=true;continue}
   const q={ordinal:i,source:s.id,sourceTypeId:s.type,sourceKind:name(sm,s.type,TYPE),event:kind,eventId:isid(e.type)?e.type:null,phase:name(pm,e.phase,['PHASE_BEGIN','PHASE_END','PHASE_NONE','BEGIN','END','NONE']),seed,dependency:d&&isid(d.id)&&isid(d.type)?d.id:null,dependencyTypeId:d&&isid(d.id)&&isid(d.type)?d.type:null,dependencyKind:d&&isid(d.id)&&isid(d.type)?name(sm,d.type,TYPE):'other',path:google(p.url)?path(p.url):'missing',initiator:kind==='URL_REQUEST_START_JOB'?initiator(p.initiator):'missing',requestType:['main frame','subframe','other'].includes(p.request_type)?p.request_type:'missing',annotation:kind==='REQUEST_ALIVE'&&name(sm,s.type,TYPE)==='URL_REQUEST'&&isint(p.traffic_annotation)?p.traffic_annotation:null,tunnelGoogle:kind==='HTTP_TRANSACTION_SEND_TUNNEL_HEADERS'&&tunnel(p),googleDestination:kind==='HTTP_STREAM_JOB'&&['destination','logical_destination'].some(k=>google(p[k])),jobType:kind==='HTTP_STREAM_JOB'&&['main','preconnect','alternative','dns_alpn_h3'].includes(p.type)?p.type:'missing',preconnect:typeof p.is_preconnect==='boolean'?p.is_preconnect:null,netError:isint(p.net_error)?p.net_error:null};
   rows.push(q)
  }
  status='parsed'
 }catch(e){status=e&&e.code==='ENOENT'?'missing':'invalid';rows=[]}
 finally{
  // File and any Chromium spill fragments remain in the dedicated disposable tmpfs; no host copy.
  for(const f of [FILE,FILE+'.inprogress'])try{fs.rmSync(f,{force:true,recursive:true})}catch{}
  const deleted=!fs.existsSync(FILE)&&!fs.existsSync(FILE+'.inprogress');
  for(const r of rows)console.log('HARK_CHROMIUM_NETLOG_EVENT '+JSON.stringify(r));
  console.log('HARK_CHROMIUM_NETLOG_SUMMARY '+JSON.stringify({status,bytes,events,seedCount,aimAnnotationRows,clipped,rows:rows.length,annotationRows:rows.filter(x=>x.annotation!==null&&x.seed).length,googleTunnelRows:rows.filter(x=>x.tunnelGoogle).length,deleted,tokenUsed:0,rawExport:0}));
 }
}
module.exports={flags,collect};
