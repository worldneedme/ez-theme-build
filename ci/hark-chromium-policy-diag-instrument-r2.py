from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text();old=s
def once(a,b):
 global s
 assert s.count(a)==1
 s=s.replace(a,b,1)
once("async function candidateLoopbackControl(type,opts={}){","function __harkP(stage,x={}){console.log('HARK_CHROMIUM_PROXY_DIAG '+JSON.stringify({stage,...x}))}\nasync function candidateLoopbackControl(type,opts={}){")
once("const port=await listen(s4,'127.0.0.1');","__harkP('sentinel_begin');const port=await listen(s4,'127.0.0.1');")
once("const pp=await listen(deny,'127.0.0.1');b=await type.launch(launchOpts(engine,opts));","const pp=await listen(deny,'127.0.0.1');__harkP('sentinel_ready');__harkP('control_launch');b=await type.launch(launchOpts(engine,opts));__harkP('control_launch_ok');")
once("const history=await b.newContext({serviceWorkers:'block'});","__harkP('history_begin');const history=await b.newContext({serviceWorkers:'block'});")
once("assert(r?.status()===200&&(await p.locator('body').textContent())==='auth-free-loopback'&&via===v0&&direct>d0);","__harkP('history_response',{directDelta:direct-d0,proxyDelta:via-v0});assert(r?.status()===200&&(await p.locator('body').textContent())==='auth-free-loopback'&&via===v0&&direct>d0);")
once("assert((await history.cookies()).some(x=>x.name==='hark_context_canary'))","__harkP('history_cookie');assert((await history.cookies()).some(x=>x.name==='hark_context_canary'))")
once("const anchor=direct,cases=[];const ctx=await b.newContext","__harkP('history_closed');const anchor=direct,cases=[];__harkP('candidate_begin');const ctx=await b.newContext")
once("assert((await ctx.cookies()).length===0,'candidate inherited historical cookie');","__harkP('candidate_cookie');assert((await ctx.cookies()).length===0,'candidate inherited historical cookie');")
once("p=await ctx.newPage();try{try{await p.goto(scheme+","p=await ctx.newPage();const family=host==='127.0.0.1'?'v4':host==='localhost'?'localhost':'v6';__harkP('case_begin',{family,scheme});try{try{await p.goto(scheme+")
once("assert(count>0&&direct===anchor,'candidate context loopback proxy bypass detected');","__harkP('case_done',{family,scheme,proxyDelta:count,directDelta:direct-anchor,unknown});assert(count>0&&direct===anchor,'candidate context loopback proxy bypass detected');")
once("const k='CONNECT example.invalid:443',before=seen.get(k)||0,p=await ctx.newPage();","__harkP('foreign_begin');const k='CONNECT example.invalid:443',before=seen.get(k)||0,p=await ctx.newPage();")
once("assert(count>0&&direct===anchor,'candidate context foreign proxy not observed');","__harkP('foreign_done',{family:'foreign',scheme:'https',proxyDelta:count,directDelta:direct-anchor,unknown});assert(count>0&&direct===anchor,'candidate context foreign proxy not observed');")
once("await b.close();b=null;assert(direct===anchor&&cases.length===7&&unknown===0);","__harkP('candidate_closed');await b.close();b=null;__harkP('control_finalize',{directDelta:direct-anchor,unknown});assert(direct===anchor&&cases.length===7&&unknown===0);__harkP('control_ok');")
once("const b=await type.launch(launchOpts(engine,opts));const open=","__harkP('formal_launch');const b=await type.launch(launchOpts(engine,opts));__harkP('formal_launch_ok');const open=")
assert old!=s;p.chmod(0o600);p.write_text(s);p.chmod(0o400)
