'use strict';
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),crypto=require('node:crypto'),vm=require('node:vm'),assert=require('node:assert/strict');
function ringReportGuard(z,trace,rows,issuedMap){
 if(!trace||z.id!==trace.id||z.role!=='B')throw Error('id');
 if(rows.some(r=>r.kind==='calendar_ring'&&r.id===z.id&&r.sample===z.sample))throw Error('duplicate');
    assert.deepEqual(Object.keys(z).sort(),['attachmentCount','currentFocus','currentHidden','currentVisibility','documentSame','events','id','kind','ringCount','ringFull','role','sameOrigin','sample','sampleTime'].sort());
    assert(z.role==='B'&&issuedMap.get(z.id)?.role==='B'&&issuedMap.get(z.id)?.op==='calendar_ring'&&[1,2].includes(z.sample)&&!rows.some(r=>r.kind==='calendar_ring'&&r.id===z.id&&r.sample===z.sample)&&rows.filter(r=>r.kind==='calendar_ring').length<2);
    assert(typeof z.documentSame==='boolean'&&typeof z.sameOrigin==='boolean'&&Number.isSafeInteger(z.attachmentCount)&&z.attachmentCount>=0&&Number.isSafeInteger(z.ringCount)&&z.ringCount>=0&&z.ringCount<=48&&z.ringFull===(z.ringCount===48)&&Array.isArray(z.events)&&z.events.length===z.ringCount);
    assert(!z.documentSame||(z.sameOrigin&&z.attachmentCount===1));
    if(z.sameOrigin)assert(Number.isFinite(z.sampleTime)&&z.sampleTime>=0&&typeof z.currentHidden==='boolean'&&typeof z.currentFocus==='boolean'&&['hidden','visible'].includes(z.currentVisibility)&&z.currentHidden===(z.currentVisibility==='hidden'));
    else assert(z.sampleTime===null&&z.currentHidden===null&&z.currentFocus===null&&z.currentVisibility===null);
    for(const [i,v] of z.events.entries()){assert.deepEqual(Object.keys(v).sort(),['hidden','seq','time','trusted','visibility'].sort());assert(v.seq===i+1&&typeof v.trusted==='boolean'&&typeof v.hidden==='boolean'&&['hidden','visible'].includes(v.visibility)&&v.hidden===(v.visibility==='hidden')&&Number.isFinite(v.time)&&v.time>=0&&(i===0||v.time>=z.events[i-1].time));}
    if(z.documentSame&&z.events.length)assert(z.events[z.events.length-1].time<=z.sampleTime);

}
function reportView(rows,trace){
 return [...rows.filter(x=>['ready','open','fail','channel'].includes(x.kind)),...rows.filter(x=>['foreground','foreground_sample'].includes(x.kind)).slice(-88),...rows.filter(x=>['ack','command'].includes(x.kind)).slice(-16),...rows.filter(x=>x.kind==='calendar_ring'&&trace&&x.id===trace.id&&x.role==='B').slice(0,2),...(trace?[{kind:'calendar_ring_trace',...trace}]:[])];
}
if(process.argv.includes('--ring-selftest')){
 const id=7,trace={id},issuedMap=new Map([[id,{role:'B',op:'calendar_ring'}]]);
 const z={kind:'calendar_ring',role:'B',id,sample:1,attachmentCount:1,currentFocus:false,currentHidden:true,currentVisibility:'hidden',documentSame:true,events:[{hidden:true,seq:1,time:5,trusted:true,visibility:'hidden'}],ringCount:1,ringFull:false,sameOrigin:true,sampleTime:10};
 ringReportGuard(z,trace,[],issuedMap);assert.throws(()=>ringReportGuard({...z,id:8},trace,[],issuedMap));assert.throws(()=>ringReportGuard(z,trace,[z],issuedMap));assert.throws(()=>ringReportGuard({...z,ringCount:2},trace,[],issuedMap));
 const old=[{kind:'ready'},{kind:'foreground',role:'A',seq:1},{kind:'ack',role:'A',id:4},{kind:'command',role:'B',id:6}],oldView=[...old.filter(x=>['ready','open','fail','channel'].includes(x.kind)),...old.filter(x=>['foreground','foreground_sample'].includes(x.kind)).slice(-88),...old.filter(x=>['ack','command'].includes(x.kind)).slice(-16)];
 assert.deepEqual(reportView(old,null),oldView);assert.deepEqual(reportView([...old,z,{...z,id:8}],trace),[...oldView,z,{kind:'calendar_ring_trace',id}]);
 console.log('EZ_PRODUCT_RING_ROUTE_SELFTEST accepted_matching=1 invalid_id_rejected=1 original_A_filter_exact=1 no_product_vote=1');process.exit(0);
}
const wire='/hark-run/dist',priv='/hark-run/private-fixture',work='/hark-run/work',theme=process.env.ORDINARY_THEME;
assert(['light','dark'].includes(theme));
const raw=fs.readFileSync(path.join(priv,'fixture.cjs'),'utf8'),workflow=fs.readFileSync(path.join(priv,'codec.readonly'),'utf8');
const once=(needle)=>{assert(raw.indexOf(needle)>=0&&raw.indexOf(needle)===raw.lastIndexOf(needle));return raw.indexOf(needle);};
const cut=(a,b)=>{const i=once(a),j=raw.indexOf(b,i+a.length);assert(j>i);return raw.slice(i,j);};
const constants=['A','B','SUB'].map(k=>{const x=raw.split('\n').filter(l=>l.startsWith('const '+k+' = '));assert.equal(x.length,1);return x[0];}).join('\n');
const codec=workflow.match(/const EZ_KEY = Buffer\.from\('([^']+)', '([^']+)'\);/);assert(codec);
const key=Buffer.from(codec[1],codec[2]);
const aa=once("  await ctx.route('**/*', async route => {"),bb=raw.indexOf('\n  });',aa);assert(bb>aa);
const routeFn=raw.slice(aa+"  await ctx.route('**/*', ".length,bb+4);assert(routeFn.startsWith('async route => {')&&routeFn.trim().endsWith('}'));
const api=cut('function apiPath(req) {','async function serve()');
const getLogin=(field)=>{const m=[...raw.matchAll(new RegExp("await page\\.locator\\('#"+field+"'\\)\\.fill\\(('(?:[^'\\\\]|\\\\.)*')\\);",'g'))];assert.equal(m.length,1);const val=vm.runInNewContext(m[0][1],Object.create(null),{timeout:50});assert(typeof val==='string'&&val.length>=1&&val.length<=128);return val;};
const login={email:getLogin('email'),password:getLogin('password')};
assert(login.email.endsWith('@example.test'));
let base,counts={},rejected=0,fixtureErrors=0;
const build=new Function('crypto','Buffer','key','base',constants+'\n'+api+'\nconst imports=true,fixtureEditorial=false,fixtureArticleLong=false,fixtureInline=false,errors=[];let servedNotices=0;return {apiPath,route:('+routeFn+'),errors};');
let fixture;
const worker=fs.readFileSync('/hark-run/control/worker.js','utf8');
const observer=fs.readFileSync('/hark-run/control/observer.js','utf8');
let ringTrace=null,reports=[],counter=0,streams=new Map(),issued=new Map(),diagStore=new Map(),reportAudit=new Map(),reportParseFailures=0,diagFailures=0,fixtureDiag={decode:0,unrecognized:0,route:0,response:0,server:0};
const max=1024*1024;
const parse=async(req,measure)=>{let bufs=[],n=0;for await(const c of req){n+=c.length;assert(n<=max);bufs.push(c);}if(measure)measure.bytes=n;return JSON.parse(Buffer.concat(bufs).toString('utf8'));};
const send=(res,status,body,mime='application/json')=>{const b=Buffer.isBuffer(body)?body:Buffer.from(typeof body==='string'?body:JSON.stringify(body));res.writeHead(status,{'Content-Type':mime,'Content-Length':b.length,'Cache-Control':'no-store'});res.end(b);};
const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json','.webp':'image/webp','.png':'image/png','.svg':'image/svg+xml','.woff2':'font/woff2','.woff':'font/woff','.ttf':'font/ttf','.ico':'image/x-icon'};
const server=http.createServer(async(req,res)=>{
 try{
  assert(req.socket.remoteAddress==='127.0.0.1');
  const u=new URL(req.url,base);
  if(u.pathname==='/__calendar_entry'&&req.method==='GET'){const raw=fs.readFileSync(path.join(wire,'index.html'));assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),process.env.DATE_INDEX_SHA256);const html=raw.toString('utf8'),tag='<head>',add='<script src="/__calendar_clock.js"></script>';assert(Buffer.from(html).equals(raw)&&html.split(tag).length===2&&!html.includes(add));const injected=html.replace(tag,tag+add);assert.equal(injected.replace(add,''),html);return send(res,200,injected,'text/html; charset=utf-8');}
  if(u.pathname==='/__calendar_clock.js'&&req.method==='GET'){const days={dec_start:'2026-12-09',year_turn:'2026-12-31',jan_end:'2027-01-15'};const date=days[process.env.DATE_CASE];assert(date);const iso=JSON.stringify(date+'T23:58:30+08:00');const script=`(()=>{const Real=Date,offset=Real.parse(${iso})-Real.now();function CalendarDate(...args){if(!new.target)return new Real(Real.now()+offset).toString();return Reflect.construct(Real,args.length?args:[Real.now()+offset],new.target===CalendarDate?Real:new.target)}Object.setPrototypeOf(CalendarDate,Real);CalendarDate.prototype=Real.prototype;Object.defineProperty(CalendarDate,'now',{value:()=>Real.now()+offset});Date=CalendarDate;})();`;return send(res,200,script,'text/javascript; charset=utf-8');}
  if(u.pathname==='/__observer'&&req.method==='GET')return send(res,200,'<!doctype html><meta charset=utf-8><title>EZ_ORDINARY_PRODUCT_OBSERVER</title><button id=open type=button style="position:fixed;inset:0;font-size:22px" disabled>Open local synthetic test</button><script src="/__observer.js"></script>','text/html; charset=utf-8');
  if(u.pathname==='/__observer.js'&&req.method==='GET')return send(res,200,observer,'text/javascript; charset=utf-8');
  if(u.pathname==='/__fixture_worker.js'&&req.method==='GET')return send(res,200,worker,'text/javascript; charset=utf-8');
  if(u.pathname==='/__fixture_rpc'&&req.method==='POST'){
   const z=await parse(req);
   assert.deepEqual(Object.keys(z).sort(),['acr','iv','method','url']);
   assert(typeof z.url==='string'&&z.url.length<=8192&&['GET','POST','OPTIONS'].includes(z.method)&&typeof z.iv==='string'&&z.iv.length<=16&&typeof z.acr==='string'&&z.acr.length<=1024);
   const u=new URL(z.url);assert(['https:','http:'].includes(u.protocol)&&!u.username&&!u.password);
   const request={url:()=>z.url,method:()=>z.method,headers:()=>({'x-iv':z.iv,'access-control-request-headers':z.acr}),resourceType:()=> 'fetch'};
   let endpoint;try{endpoint=fixture.apiPath(request);}catch(e){fixtureErrors++;fixtureDiag.decode++;return send(res,403,{blocked:true});}
   if(!endpoint){rejected++;fixtureDiag.unrecognized++;return send(res,403,{blocked:true});}
   assert(/^\/(?:guest|passport|user)\/[A-Za-z0-9/_-]+$/.test(endpoint)||endpoint==='/fixture-options');
   let response=null;await fixture.route({request:()=>request,abort:()=>{fixtureErrors++;fixtureDiag.route++;},continue:()=>{fixtureErrors++;fixtureDiag.route++;},fulfill:q=>{response=q;}});
   if(!(response&&fixture.errors.length===0&&fixtureErrors===0&&[200,204].includes(response.status)))fixtureDiag.response++;
   assert(response&&fixture.errors.length===0&&fixtureErrors===0&&[200,204].includes(response.status));
   counts[endpoint]=(counts[endpoint]||0)+1;
   return send(res,200,{status:response.status,headers:response.headers,body:response.body||''});
  }
  if(u.pathname==='/__event_stream'&&req.method==='GET'){
   const role=u.searchParams.get('role');assert(['A','B'].includes(role)&&!streams.has(role));res.writeHead(200,{'Content-Type':'text/event-stream','Cache-Control':'no-store','Connection':'keep-alive'});res.write(':\n\n');streams.set(role,res);
   res.on('close',()=>{if(streams.get(role)===res)streams.delete(role);});return;
  }
  if(u.pathname==='/__report'&&req.method==='POST'){
   if(ringTrace)ringTrace.report_enter++;
   const a={start:Date.now()};let z;
   try{z=await parse(req,a);a.parsed=Date.now();if(ringTrace)ringTrace.parse_ok++;}catch(e){reportParseFailures++;if(ringTrace)ringTrace.parse_reject++;throw e;}
   assert(reports.length<2048);if(['ack','command'].includes(z.kind)){assert(issued.get(z.id)?.role===z.role);assert(!reports.some(r=>r.kind===z.kind&&r.id===z.id));}
   if(z.kind==='calendar_ring'){
    if(ringTrace)ringTrace.ring_enter++;
    try{ringReportGuard(z,ringTrace,reports,issued);ringTrace.ring_accepted++;}
    catch(e){if(ringTrace){const reason=['id','duplicate'].includes(e?.message)?e.message:'schema';ringTrace.ring_rejected++;ringTrace.reject_reason[reason]++;}throw e;}
   }
   if(z.kind==='foreground'){
    assert.deepEqual(Object.keys(z).sort(),['event','focus','hidden','kind','role','seq','time','trusted','visibility'].sort());
    assert(Number.isSafeInteger(z.seq)&&z.seq>0&&z.seq<=88&&z.role==='A'&&['visibilitychange','focus','blur'].includes(z.event)&&z.trusted===true&&Number.isFinite(z.time)&&z.time>=0&&typeof z.hidden==='boolean'&&typeof z.focus==='boolean'&&['hidden','visible'].includes(z.visibility)&&reports.filter(r=>r.kind==='foreground').length<48);
   }
   if(z.kind==='foreground_sample'){
    assert.deepEqual(Object.keys(z).sort(),['focus','hidden','kind','role','seq','time','visibility','visibleSeq','visibleTime'].sort());
    assert(z.role==='A'&&Number.isSafeInteger(z.seq)&&z.seq>0&&z.seq<=88&&Number.isSafeInteger(z.visibleSeq)&&z.visibleSeq>0&&z.visibleSeq<z.seq&&Number.isFinite(z.time)&&Number.isFinite(z.visibleTime)&&z.visibleTime>=0&&z.time>=z.visibleTime&&typeof z.hidden==='boolean'&&typeof z.focus==='boolean'&&['visible','hidden'].includes(z.visibility)&&reports.filter(r=>r.kind==='foreground_sample').length<40);
   }
   if(['foreground','foreground_sample'].includes(z.kind))assert(!reports.some(r=>['foreground','foreground_sample'].includes(r.kind)&&r.seq===z.seq));
   reports.push({received:Date.now(),...z});
   if(z.kind==='command'&&issued.get(z.id)?.diag){assert(!reportAudit.has(z.id));a.status=200;a.responseStart=Date.now();reportAudit.set(z.id,a);res.on('finish',()=>{a.finish=Date.now();});}
   return send(res,200,{ok:true});
  }
  if(u.pathname==='/__diag'&&req.method==='POST'){
   try{
    const rows=await parse(req);assert(Array.isArray(rows)&&rows.length>=1&&rows.length<=3);assert(rows.every(z=>z.id===rows[0].id&&z.role===rows[0].role));
    for(const z of rows){const q=issued.get(z.id);assert(q?.diag&&q.role===z.role&&Number.isFinite(z.t)&&z.t>=0);
    const keys={snapshot_enter:[],snapshot_return:['elapsed'],serialize:['elapsed','bytes'],fetch_begin:['t0'],fetch_resolve:['status'],fetch_reject:['class'],snapshot_exception:['class','returned'],diagnostic_exception:['class']};
    assert(Object.hasOwn(keys,z.stage));assert.deepEqual(Object.keys(z).sort(),['id','role','stage','t',...keys[z.stage]].sort());
    for(const k of ['elapsed','t0'])if(k in z)assert(Number.isFinite(z[k])&&z[k]>=0);
    if('bytes' in z)assert(Number.isSafeInteger(z.bytes)&&z.bytes>=0&&z.bytes<=max);
    if('status' in z)assert(Number.isInteger(z.status)&&z.status>=100&&z.status<=599);
    if('class' in z)assert(['TypeError','AbortError','NetworkError','QuotaExceededError','SyntaxError','RangeError','SecurityError','OtherError'].includes(z.class));
    if('returned' in z)assert(typeof z.returned==='boolean');
    const d=diagStore.get(z.id)||{};assert(!Object.hasOwn(d,z.stage));d[z.stage]={received:Date.now(),...z};diagStore.set(z.id,d);}
    return send(res,200,{ok:true});
   }catch(e){diagFailures++;return send(res,400,{error:'diagnostic_guard'});}
  }
  if(u.pathname==='/__driver/diag'&&req.method==='GET'){
   const id=Number(u.searchParams.get('id'));assert(Number.isSafeInteger(id)&&issued.get(id)?.diag);
   const q=issued.get(id);return send(res,200,{id,role:q.role,sent:q.sent,events:diagStore.get(id)||{},server:reportAudit.get(id)||{},reportParseFailures,diagFailures});
  }
  if(u.pathname==='/__driver/diag-summary'&&req.method==='GET'){
   const ids=[...issued].filter(([,q])=>q.diag).map(([id])=>id);const values=ids.map(id=>diagStore.get(id)||{});const complete=values.filter(d=>['snapshot_enter','snapshot_return','serialize','fetch_begin'].every(k=>Object.hasOwn(d,k))&&Boolean(d.fetch_resolve)!==Boolean(d.fetch_reject)).length;
   return send(res,200,{total:ids.length,complete,maxBytes:Math.max(0,...values.map(d=>d.serialize?.bytes||0)),maxSnapshotMs:Math.max(0,...values.map(d=>d.snapshot_return?.elapsed||0)),maxSerializeMs:Math.max(0,...values.map(d=>d.serialize?.elapsed||0)),resolved:values.filter(d=>d.fetch_resolve).length,rejected:values.filter(d=>d.fetch_reject).length,serverReports:ids.filter(id=>reportAudit.has(id)).length,reportParseFailures,diagFailures});
  }
  if(u.pathname==='/__driver/reports'&&req.method==='GET')return send(res,200,reportView(reports,ringTrace));
  if(u.pathname==='/__driver/login'&&req.method==='GET')return send(res,200,login);
  if(u.pathname==='/__driver/theme'&&req.method==='GET')return send(res,200,{theme});
  if(u.pathname==='/__driver/counts'&&req.method==='GET')return send(res,200,{login:counts['/passport/auth/login']||0,user:counts['/user/info']||0,subscribe:counts['/user/getSubscribe']||0,fixtureErrors:fixtureErrors+fixture.errors.length,rejected,diagnostic:fixtureDiag});
  if(u.pathname==='/__driver/command'&&req.method==='POST'){
   const z=await parse(req);const stream=streams.get(z.role);assert(stream&&(['snapshot','attach','target'].includes(z.op)||(z.role==='B'&&z.op==='calendar_ring'&&!z.diag)));assert(typeof z.diag==='boolean'&&(!z.diag||z.op==='snapshot'));if(z.op==='calendar_ring')assert(![...issued.values()].some(q=>q.op==='calendar_ring'));const diag=z.diag;if(diag)assert([...issued.values()].filter(q=>q.diag).length<192);const id=++counter,sent=Date.now();issued.set(id,{role:z.role,sent,diag,op:z.op});if(z.op==='calendar_ring'){assert(!ringTrace);ringTrace={id,issued:1,stream_present:true,write_return:null,write_callback:0,drain:0,stream_close:0,stream_error:0,report_enter:0,parse_ok:0,parse_reject:0,ring_enter:0,ring_accepted:0,ring_rejected:0,reject_reason:{id:0,duplicate:0,schema:0}};stream.once('drain',()=>ringTrace.drain++);stream.once('close',()=>ringTrace.stream_close++);stream.once('error',()=>ringTrace.stream_error++);ringTrace.write_return=stream.write('data: '+JSON.stringify({id,role:z.role,op:z.op,diag})+'\n\n',()=>ringTrace.write_callback++);}else stream.write('data: '+JSON.stringify({id,role:z.role,op:z.op,diag})+'\n\n');return send(res,200,{id,sent});
  }
  if(!['GET','HEAD'].includes(req.method))return send(res,403,{blocked:true});
  const pathname=decodeURIComponent(u.pathname).replace(/^\/$/,'/index.html');
  const f=path.resolve(wire,'.'+pathname);
  if(!f.startsWith(wire+path.sep)||!fs.existsSync(f)||!fs.statSync(f).isFile()||fs.lstatSync(f).isSymbolicLink())return send(res,404,'');
  const bytes=fs.readFileSync(f);if(req.method==='HEAD'){res.writeHead(200,{'Content-Length':bytes.length,'Content-Type':mime[path.extname(f)]||'application/octet-stream'});return res.end();}
  return send(res,200,bytes,mime[path.extname(f)]||'application/octet-stream');
 }catch(e){fixtureErrors++;fixtureDiag.server++;if(!res.headersSent)send(res,500,{error:'fixture_guard'});else res.end();}
});
server.listen(0,'127.0.0.1',()=>{base='http://127.0.0.1:'+server.address().port;fixture=build(crypto,Buffer,key,base);fs.writeFileSync(path.join(work,'port'),String(server.address().port),{flag:'wx',mode:0o600});});
