"""Review-only exact ordinary loopback fixture adapter from the existing proven server."""
import hashlib,sys
from pathlib import Path
SERVER_SHA='8a2745c77cb6dc3b1624792e8b648adde951bafd7655993a9ba8de03c63ac92a'
PREFIX_SHA='28039560bd336f03181d22d8a667edbdbe6ab4af329462efc47822d6cf75a614'
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def need(x):
 if not x:raise RuntimeError('exact fixture adapter guard')
def render(server,prefix):
 need(sha(server)==SERVER_SHA and sha(prefix)==PREFIX_SHA)
 s=server
 def once(a,b):
  nonlocal s
  need(s.count(a)==1);s=s.replace(a,b,1)
 # The fixture.cjs input must now be the exact original geometry prefix, never the winter-composition harness.
 once("const raw=fs.readFileSync(path.join(priv,'fixture.cjs'),'utf8'),workflow=fs.readFileSync(path.join(priv,'codec.readonly'),'utf8');",
      "const raw=fs.readFileSync(path.join(priv,'fixture.cjs'),'utf8'),workflow=fs.readFileSync(path.join(priv,'codec.readonly'),'utf8');\nassert.equal(crypto.createHash('sha256').update(raw).digest('hex'),'"+PREFIX_SHA+"');\nconst exact=JSON.parse(fs.readFileSync(path.join(priv,'probe-bundle.json'),'utf8'));\nassert(crypto.createHash('sha256').update(exact.probe).digest('hex')===exact.probe_sha256);\nassert(crypto.createHash('sha256').update(exact.sterile).digest('hex')===exact.sterile_sha256);\nassert(crypto.createHash('sha256').update(exact.verify).digest('hex')===exact.verify_sha256);\nconst verify=new Function('assert','return ('+exact.verify+')')(assert);")
 once("const imports=true,fixtureEditorial=false,fixtureArticleLong=false,fixtureInline=false,errors=[];let servedNotices=0;return {apiPath,route:(", "const imports=true,fixtureDetailsArticle=undefined,fixtureVoucherCredits=0,errors=[],mockCounts={login:0,config:0,check:0,notice:0,other:0};let servedNotices=0;return {apiPath,route:(")
 once("let base,counts={},rejected=0,fixtureErrors=0;","let base,counts={},rejected=0,fixtureErrors=0;let firstArmed=false,productAttempts=0,productFiles=0,productApi=0,productNavigation=0,cold=null,sterile=[];")
 # No favicon or other product asset request is allowed before the entry guard.
 once("<!doctype html><meta charset=utf-8><title>EZ_ORDINARY_PRODUCT_OBSERVER</title>","<!doctype html><meta charset=utf-8><link rel=icon href=data:,><title>EZ_ORDINARY_PRODUCT_OBSERVER</title>")
 once("if(u.pathname==='/__fixture_rpc'&&req.method==='POST'){","""if(u.pathname==='/__probe_bundle'&&req.method==='GET')return send(res,200,{probe:exact.probe,selector:exact.selector});
  if(u.pathname==='/__sterile_bundle'&&req.method==='GET')return send(res,200,{sterile:exact.sterile});
  if(u.pathname==='/__sterile'&&req.method==='GET'){const mode=u.searchParams.get('mode');assert(['global','profile'].includes(mode));return send(res,200,'<!doctype html><meta charset=utf-8><link rel=icon href=data:,><title>EZ_ORDINARY_COLD_STERILE</title><button id=start type=button style="position:fixed;inset:0">Native sample</button><script src="/__sterile.js"></script>','text/html; charset=utf-8');}
  if(u.pathname==='/__sterile.js'&&req.method==='GET')return send(res,200,fs.readFileSync('/hark-run/control/sterile.js'),'text/javascript; charset=utf-8');
  if(u.pathname==='/__driver/sterile-state'&&req.method==='GET')return send(res,200,sterile);
  if(u.pathname==='/__entry'&&req.method==='GET')return send(res,200,'<!doctype html><meta charset=utf-8><link rel=icon href=data:,><title>EZ_ORDINARY_COLD_ENTRY</title><button id=enter type=button style="position:fixed;inset:0">Enter local fixture</button><script src="/__entry.js"></script>','text/html; charset=utf-8');
  if(u.pathname==='/__entry.js'&&req.method==='GET')return send(res,200,"document.getElementById('enter').addEventListener('click',e=>{if(e.isTrusted&&e.button===0)location.assign('/?christmas=1#/dashboard')},{once:true});",'text/javascript; charset=utf-8');
  if(u.pathname==='/__driver/cold-state'&&req.method==='GET')return send(res,200,{firstArmed,productAttempts,productFiles,productApi,productNavigation,cold});
  if(u.pathname==='/__driver/arm'&&req.method==='POST'){assert(!firstArmed&&sterile.length===2&&sterile.every(x=>x.pass)&&productAttempts===0&&productFiles===0&&productApi===0&&productNavigation===0);firstArmed=true;return send(res,200,{armed:true});}
  if(u.pathname==='/__fixture_rpc'&&req.method==='POST'){
   if(!firstArmed||productNavigation!==1){productAttempts++;return send(res,403,{blocked:true});}productApi++;""")
 # Reject a second app document navigation and any before the explicit first-navigation arm.
 once("const bytes=fs.readFileSync(f);if(req.method==='HEAD'){","if(!firstArmed){productAttempts++;return send(res,403,{blocked:true});}\n  if(pathname==='/index.html'&&req.method==='GET'){productNavigation++;assert(productNavigation===1);}\n  if(productNavigation!==1){productAttempts++;return send(res,403,{blocked:true});}productFiles++;\n  const bytes=fs.readFileSync(f);if(req.method==='HEAD'){")
 # Capture only bounded numeric verdicts. Raw q stays local memory and is not added to reports.
 once("assert(reports.length<2048);if(['ack','command'].includes(z.kind))","""if(z.kind==='sterile'){
    assert(['global','profile'].includes(z.mode)&&sterile.length<2&&!sterile.some(x=>x.mode===z.mode)&&!firstArmed);
    const q=z.q;assert(q&&Number.isInteger(q.count)&&q.count>=0&&q.count<=512&&Array.isArray(q.gaps)&&q.gaps.length<=512&&q.gaps.every(x=>Number.isFinite(x)&&x>=0&&x<=1000));
    const firstSix=q.gaps.slice(0,5).reduce((a,b)=>a+b,0),elapsed=q.elapsed;
    const pass=q.visible===true&&q.focused===true&&Number.isFinite(elapsed)&&elapsed<=1000&&(z.mode==='global'?q.count===6:q.count>=6&&firstSix<=1000&&q.gaps.reduce((a,b)=>a+b,0)>=319&&Math.max(...q.gaps)<=100);
    sterile.push({mode:z.mode,pass,count:q.count,elapsed,firstSix,maxGap:Math.max(0,...q.gaps),visible:q.visible,focused:q.focused});return send(res,200,{ok:true});
   }
   if(z.kind==='cold'){
    assert(cold===null&&productNavigation===1);
    if(!z.available){assert(['route_admission','original_probe_error'].includes(z.reason));cold={available:false,reason:z.reason,diagnostic_vote:0};return send(res,200,{ok:true});}
    assert(['hashchange','popstate','currententrychange'].includes(z.event)&&Number.isFinite(z.clickTime)&&Number.isFinite(z.routeTime)&&z.routeTime>=z.clickTime);
    const q=z.q;assert(q&&typeof q==='object');
    let witnessPass=false;if(z.passed===true){try{verify(q,1440,'light','normal');witnessPass=true}catch{}}
    const ready=z.passed===true?q.ready:q;const number=(x)=>typeof x==='number'&&Number.isFinite(x)&&x>=0&&x<=30000?x:null;
    const gaps=Array.isArray(ready?.rafGaps)&&ready.rafGaps.length<=512?ready.rafGaps.map(number):[];
    const frames=Array.isArray(ready?.frameStates)&&ready.frameStates.length<=512?ready.frameStates.map(x=>({ms:number(x.ms),count:number(x.count),eligible:x.eligible===true,cardOK:x.cardOK===true})):[]; 
    cold={available:true,event:z.event,click_to_route_ms:number(z.routeTime-z.clickTime),original_probe_pass:witnessPass,readyMs:number(ready?.readyMs),readyFrames:number(ready?.readyFrames),frames:number(ready?.frames),rafGaps:gaps,frameStates:frames,pose:Object.fromEntries(['settleFrames','settleMs','settleRelative','settleShadow','maxAbsolute','maxRelative','maxShadow','maxCenterError','maxCenterWidthError','maxCenterShadowWidthError','wrappers'].map(k=>[k,number(q[k])])),diagnostic_vote:0};return send(res,200,{ok:true});
   }
   assert(reports.length<2048);if(['ack','command'].includes(z.kind))""")
 need("fixtureEditorial" not in s and "fixtureDetailsArticle=undefined" in s and "productNavigation===1" in s)
 return s
if __name__=='__main__':
 need(len(sys.argv)==4)
 out=Path(sys.argv[3]);need(not out.exists())
 with out.open('x') as f:f.write(render(Path(sys.argv[1]).read_text(),Path(sys.argv[2]).read_text()))
 out.chmod(0o600)
