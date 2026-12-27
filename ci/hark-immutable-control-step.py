"""Stream only validated, digest-only control receipts.
The armed receipt is projected immediately (not buffered until completion).
"""
from pathlib import Path
import json,os,re,runpy,signal,stat,subprocess,sys,tempfile,time,hashlib
HERE=Path(__file__).resolve().parent
S=runpy.run_path(str(HERE/"hark-immutable-scope.py"));P=runpy.run_path(str(HERE/"hark-immutable-proof.py"))
req=S["req"]
def main():
 mode=sys.argv[1];req(mode in ("install","verdict","cleanup","emergency"))
 t=Path(os.environ["RUNNER_TEMP"]);w=Path(os.environ["GITHUB_WORKSPACE"]);runtime=w/"v2-runtime/ci"
 sd=os.environ["HARK_IMMUTABLE_SCOPE_SHA256"];scope=S["load_runtime"](os.environ["HARK_SCOPE_RUNTIME_FILE"],sd);i=S["github_identity"]()
 run=int(os.environ["GITHUB_RUN_ID"]);T=os.environ["GITHUB_SHA"]
 mainref="refs/heads/ci/hark-immutable-preflight-20261227-r12"
 mainwf=i["repo"]+"/.github/workflows/hark-immutable-preflight-20261227-r12.yml@"+mainref
 worker=mainwf.replace(".yml@","-worker.yml@")
 if mode=="emergency":
  # Emergency caller separately pins and verifies exact original run/T.
  req(len(sys.argv)==4);run=int(sys.argv[2]);T=sys.argv[3]
 else:req(len(sys.argv)==2 and os.environ["GITHUB_REF"]==mainref and os.environ["GITHUB_WORKFLOW_REF"]==mainwf)
 bound=S["binding"](sd,i,run,T,mainref,mainwf,worker);bd=bound["binding_sha"]
 def ident(q):req(q.get("run")==run and q.get("T")==T and q.get("scope_sha")==sd and q.get("binding_sha")==bd)
 def digest(v):P["digest"](v)
 def boolnum(v):req(type(v) is int and v in (0,1));return v
 safe_baseline=hashlib.sha256(b"null").hexdigest()
 observed={};proof=None
 def emit(tag,q):
  nonlocal proof
  if tag=="HARK_IMMUTABLE_OIDC_INSTALL_ARMED":
   req(mode=="install" and set(q)=={"run","T","scope_sha","binding_sha","starts_ms","tests_end_ms","expires_ms","expected_sha","baseline_sha","native_no_rule","dedicated_null","alias_write"});ident(q);digest(q["expected_sha"])
   req(type(q["starts_ms"]) is int and q["starts_ms"]>0 and q["tests_end_ms"]-q["starts_ms"]==4500000 and q["expires_ms"]-q["starts_ms"]==5400000 and q["baseline_sha"]==safe_baseline and q["native_no_rule"]==q["dedicated_null"]==1 and q["alias_write"]==0)
  elif tag=="HARK_IMMUTABLE_PREFLIGHT_ADMISSION":
   req(mode=="install");ident(q);proof=P["verify_admission"](q,run,T,sd,bd,time.time_ns()//1000000)
  elif tag=="HARK_IMMUTABLE_PREFLIGHT_VERDICT":
   req(mode=="verdict");ident(q);base={k:q[k] for k in ("run","T","attempt","scope_sha","binding_sha","rule_sha","starts_ms","tests_end_ms","expires_ms","alias_write","production","stage_verified","recreate")}
   p0=P["verify_admission"](base,run,T,sd,bd,time.time_ns()//1000000);req(q==P["verdict"](p0,10,17,46,49));proof=q
  elif tag=="HARK_IMMUTABLE_OIDC_REVOKED":
   req(mode in ("cleanup","emergency") and set(q)=={"run","T","scope_sha","binding_sha","cleared","dedicated_null","native_absent","native_explicit_null","native_no_rule","sso_unchanged","alias_write"});ident(q)
   req(all(type(q[k]) is int and q[k] in (0,1) for k in ("cleared","native_absent","native_explicit_null","sso_unchanged")) and q["native_absent"]+q["native_explicit_null"]==1 and q["dedicated_null"]==q["native_no_rule"]==1 and q["alias_write"]==0)
  elif tag=="HARK_IMMUTABLE_OIDC_CLEANUP":
   req(mode in ("cleanup","emergency") and set(q)=={"run","T","scope_sha","binding_sha","cleared","already_absent","dedicated_null","native_absent","native_explicit_null","native_no_rule","baseline_sha","sso_unchanged","old_alias_unchanged","alias_write","production","finished_ms","deadline_verified","install_window_known","no_install_armed"});ident(q)
   req(all(type(q[k]) is int and q[k] in (0,1) for k in ("cleared","already_absent","native_absent","native_explicit_null","deadline_verified","install_window_known","no_install_armed")) and q["cleared"]+q["already_absent"]==q["native_absent"]+q["native_explicit_null"]==q["install_window_known"]+q["no_install_armed"]==1)
   req(q["dedicated_null"]==q["native_no_rule"]==q["sso_unchanged"]==q["old_alias_unchanged"]==1 and q["baseline_sha"]==safe_baseline and q["alias_write"]==q["production"]==0 and type(q["finished_ms"]) is int and q["finished_ms"]>0)
   proof=q
  elif tag=="HARK_IMMUTABLE_TRUST_PATCH_RESPONSE":
   req(mode in ("install","cleanup","emergency") and set(q)=={"http","request_clear","shape","attempts"} and q["attempts"]==1 and q["request_clear"]==(0 if mode=="install" else 1))
   req(q["http"] is None or type(q["http"]) is int and 100<=q["http"]<=599);req(q["shape"] in ("null","exact_request","other","http_error","transport_or_parse_error"))
  elif tag=="HARK_IMMUTABLE_TRUST_CLEAR_READBACK":
   req(mode in ("cleanup","emergency") and set(q)=={"delay_seconds","native","dedicated","sso_unchanged","settings_write"} and q["delay_seconds"] in (0,1,2,4,8) and q["native"] in ("absent","null","owned","other") and q["dedicated"] in ("null","owned","other") and q["sso_unchanged"] in (0,1) and q["settings_write"]==0)
  else:return
  observed[tag]=observed.get(tag,0)+1;req(observed[tag]<= (5 if tag=="HARK_IMMUTABLE_TRUST_CLEAR_READBACK" else 1))
  print(tag+" "+json.dumps(q,sort_keys=True,separators=(",",":")),flush=True)
 script=runtime/("hark-immutable-verdict.py" if mode=="verdict" else "hark-immutable-admit.py")
 req(script.is_file() and not script.is_symlink() and stat.S_IMODE(script.stat().st_mode)==0o600)
 env=dict(os.environ);env.pop("HARK_IMMUTABLE_SCOPE_JSON",None);env.pop("SOURCE_READ_KEY",None)
 realout=os.environ.get("GITHUB_OUTPUT")
 with tempfile.TemporaryDirectory(prefix="immutable-control-private.",dir=t) as d:
  p=Path(d);p.chmod(0o700)
  for k in ("GITHUB_OUTPUT","GITHUB_ENV","GITHUB_STEP_SUMMARY","GITHUB_STATE","GITHUB_PATH"):
   f=p/k;f.touch(mode=0o600);env[k]=str(f)
  cmd=["python3","-u",str(script)]+([] if mode=="verdict" else ["cleanup"] if mode=="cleanup" else ["install"] if mode=="install" else ["emergency-cleanup",str(run),T])
  ch=subprocess.Popen(cmd,env=env,cwd=w,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,start_new_session=True)
  count=0;bad=False
  def stop(signum,frame):
   try:os.killpg(ch.pid,signal.SIGTERM)
   except ProcessLookupError:pass
   try:ch.wait(timeout=5)
   except subprocess.TimeoutExpired:
    try:os.killpg(ch.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    ch.wait()
   raise SystemExit(78)
  prev=signal.signal(signal.SIGTERM,stop)
  try:
   while True:
    raw=ch.stdout.readline(65537)
    if not raw:break
    count+=len(raw)
    if len(raw)>65536 or count>16*1024*1024:bad=True;stop(None,None)
    try:
     line=raw.decode("utf-8").rstrip("\r\n")
     a=line.split(" ",1)
     if len(a)==2 and a[0] in {"HARK_IMMUTABLE_OIDC_INSTALL_ARMED","HARK_IMMUTABLE_PREFLIGHT_ADMISSION","HARK_IMMUTABLE_PREFLIGHT_VERDICT","HARK_IMMUTABLE_OIDC_REVOKED","HARK_IMMUTABLE_OIDC_CLEANUP","HARK_IMMUTABLE_TRUST_PATCH_RESPONSE","HARK_IMMUTABLE_TRUST_CLEAR_READBACK"}:
      emit(a[0],json.loads(a[1],object_pairs_hook=S["unique"]))
    except Exception:bad=True;stop(None,None)
   rc=ch.wait()
  finally:signal.signal(signal.SIGTERM,prev)
  req(not bad and all((p/k).stat().st_size==0 for k in ("GITHUB_ENV","GITHUB_STEP_SUMMARY","GITHUB_STATE","GITHUB_PATH")))
  output=(p/"GITHUB_OUTPUT").read_text();req(len(output.encode())<=8192)
  if proof is not None:
   q=json.loads(output.removeprefix("proof=").strip());req(output.startswith("proof=") and q==proof)
   if realout:
    with open(realout,"a") as f:f.write("proof="+json.dumps(proof,sort_keys=True,separators=(",",":"))+"\n")
  else:req(not output)
  ok=rc==0 and proof is not None
  print("IMMUTABLE_CONTROL_STEP "+json.dumps({"mode":mode,"rc":rc if -255<=rc<=255 else 78,"complete":bool(ok),"raw_export":0},separators=(",",":")),flush=True)
  return 0 if ok else 78
if __name__=="__main__":
 try:raise SystemExit(main())
 except Exception:print("IMMUTABLE_CONTROL_REJECTED raw_export=0",flush=True);raise SystemExit(78)
