'use strict';
const fs=require('node:fs'),a=require('node:assert/strict');
const DIR='/hark-netlog',FILE=DIR+'/control.json';
const TYPE=['URL_REQUEST','HTTP_STREAM_JOB_CONTROLLER','HTTP_STREAM_JOB','HTTP_STREAM_REQUEST','HTTP_PROXY_CONNECT_JOB','CONNECT_JOB','SOCKET','SOCKET_POOL','HTTP_TRANSACTION','HTTP_STREAM_POOL_JOB_CONTROLLER','HTTP_STREAM_POOL_JOB','HTTP_STREAM_POOL_GROUP','TCP_CONNECT','SSL_CONNECT','HOST_RESOLVER_IMPL_JOB','HOST_RESOLVER_MANAGER_JOB','PROXY_RESOLUTION_SERVICE','HTTP_STREAM_POOL_ATTEMPT_MANAGER','TRANSPORT_CONNECT_JOB','SSL_CONNECT_JOB'];
const EVT=['URL_REQUEST_START_JOB','REQUEST_ALIVE','HTTP_STREAM_JOB_CONTROLLER','HTTP_STREAM_JOB_CONTROLLER_BOUND','HTTP_STREAM_JOB_CONTROLLER_PROXY_SERVER_RESOLVED','HTTP_STREAM_JOB','HTTP_STREAM_JOB_BOUND_TO_REQUEST','HTTP_STREAM_REQUEST','HTTP_STREAM_REQUEST_BOUND_TO_JOB','HTTP_STREAM_JOB_INIT_CONNECTION','HTTP_TRANSACTION_TUNNEL_SEND_REQUEST','HTTP_TRANSACTION_SEND_TUNNEL_HEADERS','HTTP_TRANSACTION_READ_TUNNEL_RESPONSE_HEADERS','HTTP_PROXY_CONNECT_JOB_CONNECT','HTTP_PROXY_CONNECT_JOB','CONNECT_JOB','CONNECT_JOB_SET_SOCKET','SOCKET_POOL_BOUND_TO_CONNECT_JOB','SOCKET_POOL_BOUND_TO_SOCKET','SOCKET_POOL_CONNECT_JOB_CREATED','SOCKET_ALIVE','TCP_CONNECT','SSL_CONNECT','HTTP_STREAM_POOL_JOB_CONTROLLER_ALIVE','HTTP_STREAM_POOL_JOB_CONTROLLER_JOB_BOUND','HTTP_STREAM_POOL_JOB_CONTROLLER_PRECONNECT_BOUND','HTTP_STREAM_POOL_JOB_ALIVE','PROXY_RESOLUTION_SERVICE','PROXY_RESOLUTION_SERVICE_RESOLVED_PROXY_LIST','HTTP_TRANSACTION_SEND_REQUEST','HTTP_TRANSACTION_SEND_REQUEST_HEADERS'];
const isid=x=>Number.isSafeInteger(x)&&x>=0&&x<=4294967295;
const isint=x=>Number.isInteger(x)&&x>=-2147483648&&x<=2147483647;
function map(o){a(o&&typeof o==='object'&&!Array.isArray(o));return new Map(Object.entries(o).filter(([k,v])=>isid(v)).map(([k,v])=>[v,k]));}
function name(m,n,allow){const k=m.get(n);return allow.includes(k)?k:'other'}

const CATS=['candidate','fixed_demo','production_api','loopback','ipwho','crisp','google_public','other','missing','chrome_internal','chrome_extension','about','none'];
function category(host,HOST){
 if(host===HOST)return 'candidate';
 if(host==='ez1105-hark-demo.vercel.app')return 'fixed_demo';
 if(host==='v1.wonderx.link')return 'production_api';
 if(['127.0.0.1','localhost','[::1]'].includes(host))return 'loopback';
 if(host==='ipwho.is')return 'ipwho';
 if(host==='crisp.chat'||host.endsWith('.crisp.chat'))return 'crisp';
 if(['google.com','gstatic.com','googleapis.com','recaptcha.net'].some(x=>host===x||host.endsWith('.'+x)))return 'google_public';
 return 'other';
}
function origin(s,HOST){
 if(s===undefined||s===null)return 'missing';
 if(s==='not an origin'||s==='null')return 'none';
 if(typeof s!=='string')return 'other';
 try{const u=new URL(s);if(u.protocol==='chrome:')return 'chrome_internal';if(u.protocol==='chrome-extension:')return 'chrome_extension';if(u.protocol==='about:')return 'about';if(u.protocol==='http:'||u.protocol==='https:')return category(u.hostname,HOST)}catch{}
 const m=s.match(/^([A-Za-z0-9.-]+|\[[0-9a-f:]+\])(?::[0-9]+)?$/i);return m?category(m[1].toLowerCase(),HOST):'other';
}
function tunnel(p,HOST){
 if(typeof p?.line!=='string')return 'missing';
 const m=p.line.match(/^CONNECT ([a-z0-9.\-]+|\[[0-9a-f:]+\]):([0-9]+) HTTP\/1\.[01](?:\r\n)?$/i);
 return m?category(m[1].toLowerCase(),HOST):'missing';
}
function consume(HOST){
 let status='missing',bytes=0,events=0,seedCount=0,clipped=false,rows=[],tunnelRows={},initiatorRows={};
 try{
  const st=fs.lstatSync(FILE);a(st.isFile()&&!st.isSymbolicLink());bytes=st.size;
  if(bytes>=7*1024*1024){clipped=true;status='near_cap';return}
  if(!bytes){status='empty';return}
  const doc=JSON.parse(fs.readFileSync(FILE,'utf8'));a(doc&&Array.isArray(doc.events)&&doc.events.length<=100000);
  const em=map(doc.constants?.logEventTypes),sm=map(doc.constants?.logSourceType),pm=map(doc.constants?.logEventPhase);
  const list=doc.events;events=list.length;const src=e=>e.source&&isid(e.source.id)&&isid(e.source.type)?e.source:null;
  const key=s=>s.type+':'+s.id,seeds=new Set(),adj=new Map();function edge(x,y){if(!adj.has(x))adj.set(x,new Set());adj.get(x).add(y)}
  const originEvents=new Set(['REQUEST_ALIVE','URL_REQUEST_START_JOB','HTTP_STREAM_JOB_CONTROLLER','HTTP_STREAM_POOL_JOB_CONTROLLER_ALIVE','HTTP_STREAM_JOB']);
  const foreign=k=>!['candidate','missing','chrome_internal','chrome_extension','about','none'].includes(k);
  function count(o,k){o[k]=(o[k]||0)+1}
  for(const e of list){const s=src(e),p=e.params;if(!s||!p||typeof p!=='object')continue;const t=em.get(e.type),cats=originEvents.has(t)?['url','origin_destination','destination','logical_destination'].map(k=>origin(p[k],HOST)):[];const tun=t==='HTTP_TRANSACTION_SEND_TUNNEL_HEADERS'||t==='HTTP_TRANSACTION_TUNNEL_SEND_REQUEST'?tunnel(p,HOST):'missing';
   if(foreign(tun)){seeds.add(key(s));count(tunnelRows,tun)}
   if(cats.some(foreign)){seeds.add(key(s));if(t==='REQUEST_ALIVE'||t==='URL_REQUEST_START_JOB')for(const c of new Set(cats.filter(foreign)))count(initiatorRows,(t==='REQUEST_ALIVE'?'request_alive_':'url_request_')+c)}
   const d=p.source_dependency;if(d&&isid(d.id)&&isid(d.type)){edge(key(s),key(d));edge(key(d),key(s))}
  }
  seedCount=seeds.size;const seen=new Set(seeds),queue=[...seeds].map(id=>[id,0]);if(seen.size>128){clipped=true;status='graph_cap';return}
  for(let i=0;i<queue.length;i++){const [id,depth]=queue[i];if(depth>=6){if([...(adj.get(id)||[])].some(n=>!seen.has(n)))clipped=true;continue}for(const n of adj.get(id)||[]){if(seen.has(n))continue;if(seen.size>=128){clipped=true;continue}seen.add(n);queue.push([n,depth+1])}}
  for(let i=0;i<list.length;i++){const e=list[i],s=src(e);if(!s||!seen.has(key(s)))continue;const p=e.params||{},kind=name(em,e.type,EVT),d=p.source_dependency,seed=seeds.has(key(s));
   if(kind==='other'&&!(d&&isid(d.id)&&isid(d.type)))continue;if(rows.length>=240){clipped=true;continue}
   const q={ordinal:i,source:s.id,sourceTypeId:s.type,sourceKind:name(sm,s.type,TYPE),event:kind,eventId:isid(e.type)?e.type:null,phase:name(pm,e.phase,['PHASE_BEGIN','PHASE_END','PHASE_NONE','BEGIN','END','NONE']),seed,dependency:d&&isid(d.id)&&isid(d.type)?d.id:null,dependencyTypeId:d&&isid(d.id)&&isid(d.type)?d.type:null,dependencyKind:d&&isid(d.id)&&isid(d.type)?name(sm,d.type,TYPE):'other',
    url:originEvents.has(kind)?origin(p.url,HOST):'missing',destination:originEvents.has(kind)?origin(p.destination,HOST):'missing',logicalDestination:originEvents.has(kind)?origin(p.logical_destination,HOST):'missing',originDestination:originEvents.has(kind)?origin(p.origin_destination,HOST):'missing',
    initiator:kind==='URL_REQUEST_START_JOB'?origin(p.initiator,HOST):'missing',requestType:['main frame','subframe','other'].includes(p.request_type)?p.request_type:'missing',
    annotation:kind==='REQUEST_ALIVE'&&name(sm,s.type,TYPE)==='URL_REQUEST'&&isint(p.traffic_annotation)?p.traffic_annotation:null,
    tunnel:kind==='HTTP_TRANSACTION_SEND_TUNNEL_HEADERS'||kind==='HTTP_TRANSACTION_TUNNEL_SEND_REQUEST'?tunnel(p,HOST):'missing',
    jobType:kind==='HTTP_STREAM_JOB'&&['main','preconnect','alternative','dns_alpn_h3'].includes(p.type)?p.type:'missing',
    preconnect:kind==='HTTP_STREAM_JOB_CONTROLLER'&&typeof p.is_preconnect==='boolean'?p.is_preconnect:null,
    netError:isint(p.net_error)?p.net_error:null};
   a(['url','destination','logicalDestination','originDestination','initiator','tunnel'].every(k=>CATS.includes(q[k])));rows.push(q);
  }
  status='parsed';
 }catch(e){status=e&&e.code==='ENOENT'?'missing':'invalid';rows=[]}
 finally{
  for(const f of [FILE,FILE+'.inprogress'])try{fs.rmSync(f,{force:true,recursive:true})}catch{}
  const deleted=!fs.existsSync(FILE)&&!fs.existsSync(FILE+'.inprogress');
  for(const q of rows)console.log('HARK_LOCAL_FOREIGN_NETLOG_EVENT '+JSON.stringify(q));
  console.log('HARK_LOCAL_FOREIGN_NETLOG '+JSON.stringify({status,bytes,events,seedCount,tunnelRows,initiatorRows,clipped,rows:rows.length,deleted,rawExport:0}));
 }
}
module.exports={consume};
