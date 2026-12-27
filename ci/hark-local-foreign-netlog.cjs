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
 let status='missing',bytes=0,events=0,seedCount=0,clipped=false,links=[],tunnelRows={},initiatorRows={},annotationCounts={},graphNodes=0,graphEdges=0;
 try{
  const st=fs.lstatSync(FILE);a(st.isFile()&&!st.isSymbolicLink());bytes=st.size;
  if(bytes>=7*1024*1024){clipped=true;status='near_cap';return}
  if(!bytes){status='empty';return}
  const doc=JSON.parse(fs.readFileSync(FILE,'utf8'));a(doc&&Array.isArray(doc.events)&&doc.events.length<=100000);
  const em=map(doc.constants?.logEventTypes),sm=map(doc.constants?.logSourceType),pm=map(doc.constants?.logEventPhase);
  const list=doc.events;events=list.length;const src=e=>e.source&&isid(e.source.id)&&isid(e.source.type)?e.source:null;
  const key=s=>s.type+':'+s.id,nodes=new Map(),adj=new Map(),seeds=new Set(),tunnels=[],reqs=new Map(),controllers=new Map();
  function node(s){const k=key(s);if(!nodes.has(k)){if(nodes.size>=4096){clipped=true;return null}nodes.set(k,{source:s.id,sourceTypeId:s.type,sourceKind:name(sm,s.type,TYPE)})}return k}
  function edge(x,y,via){if(!adj.has(x))adj.set(x,new Map());const m=adj.get(x);if(!m.has(y)){if(graphEdges>=16384){clipped=true;return}m.set(y,via);graphEdges++}else if(m.get(y)!==via)m.set(y,'both')}
  const originEvents=new Set(['REQUEST_ALIVE','URL_REQUEST_START_JOB','HTTP_STREAM_JOB_CONTROLLER','HTTP_STREAM_POOL_JOB_CONTROLLER_ALIVE','HTTP_STREAM_JOB']);
  const foreign=k=>!['candidate','missing','chrome_internal','chrome_extension','about','none'].includes(k);
  function count(o,k){if(!Object.hasOwn(o,k)&&Object.keys(o).length>=512){clipped=true;return}o[k]=(o[k]||0)+1}
  function item(m,k){if(!m.has(k))m.set(k,[]);return m.get(k)}
  for(let i=0;i<list.length;i++){
   const e=list[i],s=src(e),p=e.params;if(!s||!p||typeof p!=='object')continue;const k=node(s);if(k===null)continue;
   const t=em.get(e.type),cats=originEvents.has(t)?['url','origin_destination','destination','logical_destination'].map(x=>origin(p[x],HOST)):[];
   const tun=t==='HTTP_TRANSACTION_SEND_TUNNEL_HEADERS'||t==='HTTP_TRANSACTION_TUNNEL_SEND_REQUEST'?tunnel(p,HOST):'missing';
   if(foreign(tun)){seeds.add(k);count(tunnelRows,tun);if(tunnels.length>=64)clipped=true;else tunnels.push({ordinal:i,key:k,category:tun,event:t})}
   if(cats.some(foreign)){seeds.add(k);if(t==='REQUEST_ALIVE'||t==='URL_REQUEST_START_JOB')for(const c of new Set(cats.filter(foreign)))count(initiatorRows,(t==='REQUEST_ALIVE'?'request_alive_':'url_request_')+c)}
   if(t==='REQUEST_ALIVE'&&sm.get(s.type)==='URL_REQUEST'&&isint(p.traffic_annotation)){count(annotationCounts,String(p.traffic_annotation));const r=item(reqs,k);if(r.length>=32)clipped=true;else r.push({ordinal:i,annotation:p.traffic_annotation,origin:origin(p.url,HOST),initiator:'missing',event:'REQUEST_ALIVE'})}
   if(t==='URL_REQUEST_START_JOB'&&sm.get(s.type)==='URL_REQUEST'){const r=item(reqs,k);if(r.length>=32)clipped=true;else r.push({ordinal:i,annotation:null,origin:origin(p.url,HOST),initiator:origin(p.initiator,HOST),event:'URL_REQUEST_START_JOB'})}
   if(t==='HTTP_STREAM_JOB_CONTROLLER'&&typeof p.is_preconnect==='boolean'||t==='HTTP_STREAM_JOB'&&['main','preconnect','alternative','dns_alpn_h3'].includes(p.type)){
    const r=item(controllers,k);if(r.length>=32)clipped=true;else r.push({ordinal:i,event:t,preconnect:t==='HTTP_STREAM_JOB_CONTROLLER'&&typeof p.is_preconnect==='boolean'?p.is_preconnect:null,jobType:t==='HTTP_STREAM_JOB'?p.type:'missing'});
   }
   const dep=p.source_dependency;if(dep&&isid(dep.id)&&isid(dep.type)){const d=node(dep);if(d!==null){edge(k,d,'source_to_dependency');edge(d,k,'dependency_to_source')}}
  }
  seedCount=seeds.size;graphNodes=nodes.size;
  // Complete bounded explicit dependency graph. Linked routes are not causal claims.
  for(const tun of tunnels){
   const start=tun.key,prev=new Map([[start,null]]),via=new Map(),queue=[start];for(let i=0;i<queue.length;i++)for(const [n,v] of adj.get(queue[i])||[]){if(prev.has(n))continue;prev.set(n,queue[i]);via.set(n,v);queue.push(n)}
   function path(n){const reverse=[];for(let k=n;k!==null;k=prev.get(k)){if(reverse.length>=128){clipped=true;return []}reverse.push({...nodes.get(k),via:via.get(k)||'root'})}return reverse.reverse()}
   const associated=[],linkedControllers=[];
   for(const n of queue){
    if(reqs.has(n)){
     for(const r of reqs.get(n)){if(associated.length>=128){clipped=true;break}associated.push({...r,...nodes.get(n),dependencyPath:path(n)})}
    }
    if(controllers.has(n)){
     for(const r of controllers.get(n)){if(linkedControllers.length>=128){clipped=true;break}linkedControllers.push({...r,...nodes.get(n),dependencyPath:path(n)})}
    }
   }
   links.push({ordinal:tun.ordinal,...nodes.get(start),category:tun.category,event:tun.event,associated,controllers:linkedControllers,linkedRequests:associated.filter(x=>x.event==='REQUEST_ALIVE').length,interpretation:'dependency_link_not_causal'});
  }
  if(JSON.stringify(links).length>1024*1024){clipped=true;links=[]}
  status='parsed';
 }catch(e){status=e&&e.code==='ENOENT'?'missing':'invalid';links=[]}
 finally{
  for(const f of [FILE,FILE+'.inprogress'])try{fs.rmSync(f,{force:true,recursive:true})}catch{}
  const deleted=!fs.existsSync(FILE)&&!fs.existsSync(FILE+'.inprogress');
  for(const q of links)console.log('HARK_LOCAL_FOREIGN_TUNNEL_LINK '+JSON.stringify(q));
  console.log('HARK_LOCAL_FOREIGN_NETLOG '+JSON.stringify({status,bytes,events,seedCount,tunnelRows,initiatorRows,annotationCounts,clipped,links:links.length,graphNodes,graphEdges,graphComplete:status==='parsed'&&!clipped,deleted,rawExport:0}));
 }
}
module.exports={consume};
