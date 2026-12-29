'use strict';
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),crypto=require('node:crypto'),vm=require('node:vm'),assert=require('node:assert/strict');
const receiptTrace=[],streamTrace=[];let traceOverflow=false,streamOverflow=false;
function streamMark(role,kind,flags=null){if(streamTrace.length<64)streamTrace.push({role,kind,time:Date.now(),flags});else streamOverflow=true;}
function streamWindow(start,end){const out={A_open:0,A_close:0,B_open:0,B_close:0};for(const a of streamTrace)if(a.time>=start&&a.time<=end)out[a.role+'_'+a.kind]++;return out;}
function closureWindow(start,end){return streamTrace.filter(a=>a.kind==='close'&&a.time>=start&&a.time<=end).map((a,i)=>({role:a.role,order:i+1,relative_ms:a.time-start,flags:a.flags}));}
function traceWindow(rows,start,end){
 assert(Number.isSafeInteger(start)&&Number.isSafeInteger(end)&&end-start===3000);
 const out={entered:0,parse_ok:0,parse_reject:0,schema_reject:0,accepted:0,pending:0,a_foreground:0,a_sample:0,other:0,unknown:0,pre_enter_completed:0,pre_enter_accepted_a:0};
 for(const a of rows){
  if(a.enter<start){if(a.done!==null&&a.done>=start&&a.done<=end){out.pre_enter_completed++;if(a.result==='accepted'&&['a_foreground','a_sample'].includes(a.kind))out.pre_enter_accepted_a++;}continue;}if(a.enter>end)continue;
  out.entered++;
  if(a.parsed!==null&&a.parsed<=end)out.parse_ok++;
  if(a.done!==null&&a.done<=end){out[a.result]++;if(a.result==='accepted')out[a.kind]++;}
  else out.pending++;
 }
 return out;
}
if(process.argv.includes('--receipt-selftest')){
 const x=traceWindow([{enter:100,parsed:101,done:102,result:'accepted',kind:'a_foreground'},{enter:200,parsed:null,done:201,result:'parse_reject',kind:'unknown'},{enter:300,parsed:301,done:302,result:'schema_reject',kind:'a_sample'},{enter:2000,parsed:2001,done:4000,result:'accepted',kind:'a_sample'},{enter:3101,parsed:3102,done:3103,result:'accepted',kind:'other'}],100,3100);
 assert.deepEqual(x,{entered:4,parse_ok:3,parse_reject:1,schema_reject:1,accepted:1,pending:1,a_foreground:1,a_sample:0,other:0,unknown:0,pre_enter_completed:0,pre_enter_accepted_a:0});streamTrace.push({role:'A',kind:'close',time:102},{role:'B',kind:'open',time:3101});assert.deepEqual(streamWindow(100,3100),{A_open:0,A_close:1,B_open:0,B_close:0});assert.deepEqual(closureWindow(100,3100),[{role:'A',order:1,relative_ms:2,flags:undefined}]);console.log('EZ_CH_RECEIPT_SELFTEST pass=1 window_only=1 closed_counts=1 closure_order=1');process.exit(0);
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
let reports=[],counter=0,streams=new Map(),issued=new Map(),diagStore=new Map(),reportAudit=new Map(),reportParseFailures=0,diagFailures=0,fixtureDiag={decode:0,unrecognized:0,route:0,response:0,server:0};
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
   const role=u.searchParams.get('role');assert(['A','B'].includes(role)&&!streams.has(role));res.writeHead(200,{'Content-Type':'text/event-stream','Cache-Control':'no-store','Connection':'keep-alive'});res.write(':\n\n');streams.set(role,res);streamMark(role,'open');
   res.on('close',()=>{streamMark(role,'close',{writable_ended:res.writableEnded,request_aborted:req.aborted,response_destroyed:res.destroyed,socket_destroyed:req.socket?req.socket.destroyed:null});if(streams.get(role)===res)streams.delete(role);});return;
  }
  if(u.pathname==='/__report'&&req.method==='POST'){
   const a={start:Date.now()};let z;
   const tr={enter:a.start,parsed:null,done:null,result:null,kind:'unknown'};if(receiptTrace.length<2048)receiptTrace.push(tr);else traceOverflow=true;
   try{z=await parse(req,a);a.parsed=Date.now();tr.parsed=a.parsed;}catch(e){tr.done=Date.now();tr.result='parse_reject';reportParseFailures++;throw e;}
   tr.kind=z?.role==='A'&&z?.kind==='foreground'?'a_foreground':z?.role==='A'&&z?.kind==='foreground_sample'?'a_sample':'other';
   try{
   assert(reports.length<2048);if(['ack','command'].includes(z.kind)){assert(issued.get(z.id)?.role===z.role);assert(!reports.some(r=>r.kind===z.kind&&r.id===z.id));}
   if(z.kind==='foreground'){
    assert.deepEqual(Object.keys(z).sort(),['event','focus','hidden','kind','role','seq','time','trusted','visibility'].sort());
    assert(Number.isSafeInteger(z.seq)&&z.seq>0&&z.seq<=88&&z.role==='A'&&['visibilitychange','focus','blur'].includes(z.event)&&z.trusted===true&&Number.isFinite(z.time)&&z.time>=0&&typeof z.hidden==='boolean'&&typeof z.focus==='boolean'&&['hidden','visible'].includes(z.visibility)&&reports.filter(r=>r.kind==='foreground').length<48);
   }
   if(z.kind==='foreground_sample'){
    assert.deepEqual(Object.keys(z).sort(),['focus','hidden','kind','role','seq','time','visibility','visibleSeq','visibleTime'].sort());
    assert(z.role==='A'&&Number.isSafeInteger(z.seq)&&z.seq>0&&z.seq<=88&&Number.isSafeInteger(z.visibleSeq)&&z.visibleSeq>0&&z.visibleSeq<z.seq&&Number.isFinite(z.time)&&Number.isFinite(z.visibleTime)&&z.visibleTime>=0&&z.time>=z.visibleTime&&typeof z.hidden==='boolean'&&typeof z.focus==='boolean'&&['visible','hidden'].includes(z.visibility)&&reports.filter(r=>r.kind==='foreground_sample').length<40);
   }
   if(['foreground','foreground_sample'].includes(z.kind))assert(!reports.some(r=>['foreground','foreground_sample'].includes(r.kind)&&r.seq===z.seq));
   reports.push({received:Date.now(),...z});tr.done=Date.now();tr.result='accepted';
   if(z.kind==='command'&&issued.get(z.id)?.diag){assert(!reportAudit.has(z.id));a.status=200;a.responseStart=Date.now();reportAudit.set(z.id,a);res.on('finish',()=>{a.finish=Date.now();});}
   return send(res,200,{ok:true});
   }catch(e){if(tr.result!=='accepted'){tr.done=Date.now();tr.result='schema_reject';}throw e;}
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
  if(u.pathname==='/__driver/receipt-window'&&req.method==='GET'){const start=Number(u.searchParams.get('start')),end=Number(u.searchParams.get('end'));assert(Date.now()>=end&&Date.now()-end<120000);return send(res,200,{...traceWindow(receiptTrace,start,end),...streamWindow(start,end),close_records:closureWindow(start,end),overflow:traceOverflow||streamOverflow});}
  if(u.pathname==='/__driver/reports'&&req.method==='GET')return send(res,200,[...reports.filter(x=>['ready','open','fail','channel'].includes(x.kind)),...reports.filter(x=>['foreground','foreground_sample'].includes(x.kind)).slice(-88),...reports.filter(x=>['ack','command'].includes(x.kind)).slice(-16)]);
  if(u.pathname==='/__driver/login'&&req.method==='GET')return send(res,200,login);
  if(u.pathname==='/__driver/theme'&&req.method==='GET')return send(res,200,{theme});
  if(u.pathname==='/__driver/counts'&&req.method==='GET')return send(res,200,{login:counts['/passport/auth/login']||0,user:counts['/user/info']||0,subscribe:counts['/user/getSubscribe']||0,fixtureErrors:fixtureErrors+fixture.errors.length,rejected,diagnostic:fixtureDiag});
  if(u.pathname==='/__driver/command'&&req.method==='POST'){
   const z=await parse(req);const stream=streams.get(z.role);assert(stream&&['snapshot','attach','target'].includes(z.op));assert(typeof z.diag==='boolean'&&(!z.diag||z.op==='snapshot'));const diag=z.diag;if(diag)assert([...issued.values()].filter(q=>q.diag).length<192);const id=++counter,sent=Date.now();issued.set(id,{role:z.role,sent,diag});stream.write('data: '+JSON.stringify({id,role:z.role,op:z.op,diag})+'\n\n');return send(res,200,{id,sent});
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
