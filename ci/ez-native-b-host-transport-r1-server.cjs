'use strict';
const http=require('node:http'),fs=require('node:fs'),assert=require('node:assert/strict');
const now=()=>Number(process.hrtime.bigint()/1000000n);
const tags=['n','b','o','e'],posts=['n','p','o','r','e'];
const exact=(x,keys)=>assert.deepEqual(Object.keys(x).sort(),keys.slice().sort());
const finite=n=>Number.isFinite(n)&&n>=0, bool=x=>typeof x==='boolean';
function checkEvent(e){exact(e,['event','trusted','hidden','visibility','focus','time','seq']);assert(['visibilitychange','focus','blur'].includes(e.event)&&e.trusted===true&&bool(e.hidden)&&bool(e.focus)&&['hidden','visible'].includes(e.visibility)&&e.hidden===(e.visibility==='hidden')&&finite(e.time)&&Number.isSafeInteger(e.seq)&&e.seq>0&&e.seq<=88);}
function checkProjection(z){exact(z,['kind','id','sample','documentSame','ringFull','ringCount','sampleTime','actualHidden','actualVisibility','actualFocus','hiddenAnchor','trustedVisibleAfterHidden','visibleTime']);assert(z.kind==='projection'&&z.id===1&&[1,2].includes(z.sample)&&bool(z.documentSame)&&bool(z.ringFull)&&Number.isSafeInteger(z.ringCount)&&z.ringCount>=0&&z.ringCount<=48&&z.ringFull===(z.ringCount===48)&&finite(z.sampleTime)&&bool(z.actualHidden)&&bool(z.actualFocus)&&['hidden','visible'].includes(z.actualVisibility)&&z.actualHidden===(z.actualVisibility==='hidden')&&bool(z.hiddenAnchor)&&bool(z.trustedVisibleAfterHidden));assert(z.visibleTime===null||finite(z.visibleTime)&&z.visibleTime<=z.sampleTime);assert(!z.trustedVisibleAfterHidden||z.documentSame&&z.hiddenAnchor&&z.visibleTime!==null);}

const A_JS=`'use strict';
document.title='EZ_STERILE_A';
let seq=0,n=0,hiddenSince=null,timer=null,visibleEvent=null;
const post=x=>fetch('/report',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(x),keepalive:true}).catch(()=>{});
const current=()=>({hidden:document.hidden,visibility:document.visibilityState,focus:document.hasFocus(),time:performance.now()});
const clear=()=>{if(timer!==null){clearTimeout(timer);timer=null;}};
const poll=()=>{timer=null;const x=current();if(!visibleEvent||n>=40||x.time-visibleEvent.time>3000)return;n++;post({kind:'A_sample',...x,seq:++seq,visibleSeq:visibleEvent.seq,visibleTime:visibleEvent.time});if(!x.hidden&&x.visibility==='visible')timer=setTimeout(poll,100);};
const foreground=e=>{if(!e.isTrusted||seq>=48||(e.type!=='visibilitychange'&&e.target!==window&&e.target!==document))return;const x=current(),row={kind:'A_event',event:e.type,trusted:true,...x,seq:++seq};post(row);if(e.type!=='visibilitychange')return;if(x.hidden){hiddenSince=x.time;visibleEvent=null;clear();return;}if(x.visibility==='visible'&&hiddenSince!==null&&x.time-hiddenSince>=1700){clear();visibleEvent=row;timer=setTimeout(poll,100);}};
for(const k of ['visibilitychange'])document.addEventListener(k,foreground,{capture:true,passive:true});
for(const k of ['focus','blur'])window.addEventListener(k,foreground,{capture:true,passive:true});`;
const B_JS=`'use strict';
document.title='EZ_STERILE_B';
const open=document.getElementById('open');let A=null,attached=null,ring=[],attachCount=0,stream=null,done=false;
const post=x=>fetch('/report',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(x),keepalive:true});
const safePost=x=>post(x).catch(()=>{});
const same=()=>!!A&&!A.closed&&A.location.origin===location.origin&&A.opener===window;
const attach=()=>{if(!same()||A.location.pathname!=='/a'||A.document.readyState!=='complete')return false;if(attached===A.document)return true;if(attached!==null)return false;attached=A.document;attachCount++;attached.addEventListener('visibilitychange',e=>{if(ring.length>=48)return;const row={event:e.type,trusted:e.isTrusted,hidden:attached.hidden,visibility:attached.visibilityState,focus:attached.hasFocus(),time:A.performance.now(),seq:ring.length+1};ring.push(row);if(row.trusted)safePost({kind:'B_event',...row});},{capture:true,passive:true});safePost({kind:'attached',same:true,count:attachCount,hidden:attached.hidden,visibility:attached.visibilityState,focus:attached.hasFocus()});return true;};
let st=['n','n'],ps=['n','n'],is=['u','u'],vs=['u','u'],er=['n','n'];
const title=()=>{document.title='EZ_B_ACK_1_R1_S'+st.join('')+'_P'+ps.join('')+'_I'+is.join('')+'_V'+vs.join('')+'_E'+er.join('');};
function project(i){st[i]='b';title();try{if(!same()||attached!==A.document||attachCount!==1)throw new Error('identity');const d=A.document,t=A.performance.now();const hidden=[...ring].reverse().find(e=>e.trusted&&e.hidden&&e.visibility==='hidden');const visible=hidden&&ring.find(e=>e.trusted&&!e.hidden&&e.visibility==='visible'&&e.time>=hidden.time);const row={kind:'projection',id:1,sample:i+1,documentSame:true,ringFull:ring.length===48,ringCount:ring.length,sampleTime:t,actualHidden:d.hidden,actualVisibility:d.visibilityState,actualFocus:d.hasFocus(),hiddenAnchor:!!hidden,trustedVisibleAfterHidden:!!visible,visibleTime:visible?.time??null};st[i]='o';is[i]=row.documentSame&&!!hidden&&!row.ringFull?'1':'0';vs[i]=visible?'1':'0';ps[i]='p';title();let pending;try{pending=post(row);}catch(e){ps[i]='e';er[i]='t';title();return;}pending.then(r=>{ps[i]=r.ok?'o':'r';title();}).catch(()=>{ps[i]='e';title();});}catch(e){st[i]='e';er[i]=e?.message==='identity'?'i':e?.name==='SecurityError'?'s':e?.name==='TypeError'?'t':'o';title();}}
stream=new EventSource('/stream');stream.addEventListener('open',()=>{open.disabled=false;safePost({kind:'ready'});});
stream.onmessage=e=>{let q;try{q=JSON.parse(e.data);}catch(_){return;}if(q.id!==1||q.op!=='ring'||done)return;done=true;title();project(0);setTimeout(()=>project(1),1800);};
open.addEventListener('click',e=>{if(!e.isTrusted||!e.shiftKey||e.button!==0||A)return;A=window.open('/a','ezsterileA');safePost({kind:'opened',trusted:e.isTrusted,shift:e.shiftKey,opened:!!A});const t=setInterval(()=>{if(attach())clearInterval(t);},50);});`;
if(process.argv.includes('--selftest')){
 const e={event:'visibilitychange',trusted:true,hidden:false,visibility:'visible',focus:true,time:42,seq:2};checkEvent(e);assert.throws(()=>checkEvent({...e,trusted:false}));assert.throws(()=>checkEvent({...e,hidden:true}));assert.throws(()=>checkEvent({...e,seq:89}));
 const z={kind:'projection',id:1,sample:1,documentSame:true,ringFull:false,ringCount:2,sampleTime:100,actualHidden:false,actualVisibility:'visible',actualFocus:true,hiddenAnchor:true,trustedVisibleAfterHidden:true,visibleTime:90};checkProjection(z);assert.throws(()=>checkProjection({...z,id:2}));assert.throws(()=>checkProjection({...z,ringFull:true}));assert.throws(()=>checkProjection({...z,documentSame:false}));assert.throws(()=>checkProjection({...z,extra:true}));assert.throws(()=>checkProjection({...z,visibleTime:101}));new Function(A_JS);new Function(B_JS);console.log('EZ_STERILE_SCHEMA_SELFTEST pass=1');process.exit(0);
}
let stream=null,events=[],projections=[],trace={issued:0,stream_present:false,write_return:null,write_callback:0,drain:0,stream_close:0,stream_error:0,report_enter:0,parse_ok:0,parse_reject:0,schema_reject:0,projection_enter:0,projection_accepted:0,projection_rejected:0,projection_reject_reason:{schema:0,id:0,duplicate:0}};
const send=(r,status,body,type='application/json')=>{const x=type==='application/json'?JSON.stringify(body):body;r.writeHead(status,{'Content-Type':type,'Cache-Control':'no-store'});r.end(x);};
async function parse(req){let a=[],n=0;for await(const b of req){n+=b.length;assert(n<=16384);a.push(b);}return JSON.parse(Buffer.concat(a).toString('utf8'));}
const server=http.createServer(async(req,res)=>{try{assert(req.socket.remoteAddress==='127.0.0.1');const p=new URL(req.url,'http://localhost').pathname;
 if(p==='/b'&&req.method==='GET')return send(res,200,'<!doctype html><meta charset=utf-8><title>EZ_STERILE_B</title><button id=open style="position:fixed;inset:0" disabled>Open ordinary window</button><script src="/b.js"></script>','text/html');
 if(p==='/a'&&req.method==='GET')return send(res,200,'<!doctype html><meta charset=utf-8><title>EZ_STERILE_A</title><div>Ordinary window observation</div><script src="/a.js"></script>','text/html');
 if(p==='/a.js'&&req.method==='GET')return send(res,200,A_JS,'text/javascript');
 if(p==='/b.js'&&req.method==='GET')return send(res,200,B_JS,'text/javascript');
 if(p==='/stream'&&req.method==='GET'){assert(!stream);res.writeHead(200,{'Content-Type':'text/event-stream','Cache-Control':'no-store','Connection':'keep-alive'});res.write(':\n\n');stream=res;res.on('close',()=>{trace.stream_close++;});res.on('error',()=>{trace.stream_error++;});return;}
 if(p==='/driver/command'&&req.method==='POST'){const z=await parse(req);exact(z,['op']);assert(z.op==='ring'&&!trace.issued&&stream);trace.issued=1;trace.stream_present=true;stream.once('drain',()=>trace.drain++);trace.write_return=stream.write('data: '+JSON.stringify({id:1,op:'ring'})+'\n\n',()=>trace.write_callback++);return send(res,200,{id:1});}
 if(p==='/report'&&req.method==='POST'){
  trace.report_enter++;assert(trace.report_enter<=300);let z;try{z=await parse(req);trace.parse_ok++;}catch(_){trace.parse_reject++;return send(res,400,{error:'parse'});}
  try{assert(events.length<256);
   if(z.kind==='projection'){trace.projection_enter++;let why='schema';try{if(z.id!==1||trace.issued!==1){why='id';throw Error('id');}if(projections.some(v=>v.sample===z.sample)){why='duplicate';throw Error('duplicate');}checkProjection(z);projections.push({...z,received:now()});trace.projection_accepted++;}catch(_){trace.projection_rejected++;trace.projection_reject_reason[why]++;throw _;}}
   else if(z.kind==='A_event'||z.kind==='B_event'){const {kind,...v}=z;checkEvent(v);assert(kind!=='B_event'||v.seq<=48);assert(!events.some(e=>e.kind===kind&&e.seq===v.seq));events.push({...z,received:now()});}
   else if(z.kind==='A_sample'){exact(z,['kind','hidden','visibility','focus','time','seq','visibleSeq','visibleTime']);assert(bool(z.hidden)&&bool(z.focus)&&['visible','hidden'].includes(z.visibility)&&z.hidden===(z.visibility==='hidden')&&finite(z.time)&&finite(z.visibleTime)&&z.time>=z.visibleTime&&Number.isSafeInteger(z.seq)&&Number.isSafeInteger(z.visibleSeq)&&z.visibleSeq<z.seq&&z.seq<=88&&!events.some(e=>['A_event','A_sample'].includes(e.kind)&&e.seq===z.seq));events.push({...z,received:now()});}
   else if(z.kind==='ready'){exact(z,['kind']);events.push({...z,received:now()});}
   else if(z.kind==='opened'){exact(z,['kind','trusted','shift','opened']);assert(z.trusted===true&&z.shift===true&&z.opened===true);events.push({...z,received:now()});}
   else if(z.kind==='attached'){exact(z,['kind','same','count','hidden','visibility','focus']);assert(z.same===true&&z.count===1&&bool(z.hidden)&&bool(z.focus)&&['hidden','visible'].includes(z.visibility));events.push({...z,received:now()});}
   else throw Error('schema');
   return send(res,200,{ok:true});
  }catch(_){trace.schema_reject++;return send(res,400,{error:'schema'});}
 }
 if(p==='/driver/status'&&req.method==='GET')return send(res,200,{trace,events,projections,serverTime:now()});
 return send(res,404,{missing:true});
}catch(_){return send(res,500,{error:'guard'});}});
server.listen(0,'127.0.0.1',()=>fs.writeFileSync('/hark-run/work/port',String(server.address().port),{mode:0o600,flag:'wx'}));
