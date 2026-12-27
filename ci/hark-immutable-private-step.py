"""Run a reviewed generic gate without publishing raw output or command files."""
from pathlib import Path
import json,os,re,runpy,signal,stat,subprocess,sys,tempfile
# Stable lane/gate names are generic, no target identity.
GATES={
 "dist_integrity","prior_bytes","historical_bytes","rollback_bytes","old_fixed_entry",
 "node_setup","oci_prepare","native_resolver","historical_wire_stage","sterile_scheduler",
 "browser_bootstrap","evidence_codec","convergence_input","control_auth_removed","target_metadata",
 "access_proof","immutable_convergence","natural_entry_bytes","static_early","cors_preflight",
 "https_smoke_3","loyalty_e2e_3","classic_route","qr_native","classic_matrix",
 "width_matrix","ui_accessibility","notice_shop","snow_motion","snow_evidence"
}
def require(x):
 if not x:raise RuntimeError("Private gate scope rejected")
# Diagnostic telemetry is read only after original gate execution and never
# substitutes for, retries, or changes its verdict. All text is re-projected.
def project_diagnostics(gate,raw,t):
 if gate not in ("loyalty_e2e_3","notice_shop","classic_matrix"):return
 names={"run_hark_loyalty_e2e.mjs","hark-demo-snow-live-notice-release.cjs","hark-demo-snow-live-shop-release.cjs","smoke-hark-winter-composition.cjs","smoke-demo-oldlayout-calendar.cjs","hark-full-micro.cjs","hark-sleigh-live.cjs"}
 stages={"scope_valid","runtime_check","shadow_prepare","adapt","syntax","fixture","auth_start","env_check","docker","auth_finish","evidence","complete"}
 netkeys=set("continue_calls continue_candidate continue_historical continue_scope_reject continue_transport_reject fetch_calls fetch_candidate fetch_historical fetch_scope_reject fetch_header_reject fetch_request_header_reject fetch_broker_reject fetch_transport_reject fetch_response_reject request_calls request_candidate request_historical request_reject".split())
 streamkeys=set("bad isolated controls mounts direct_flags proxy_flags formal_flags policies policy_rows policy_pass".split())
 # Exact historical notice/shop harness stage vocabulary; never inspect/output where JSON.
 blocked_stages={"notice":set("init snapshot contrast-check runtime-theme-switch visible-theme-control login stack-open stack-ink stack-close dashboard-open shot theme-flip before-after-manual before-after-theme-flip before-after-theme-return browser pair".split()),"period":set("init login shop-route notice first-geometry layout screenshot keyboard pointer disabled browser compare layout-compare pair".split())}
 blocked_kinds={"timeout","assert","type","other"}
 phases=set("phase_sem phase_peer phase_connect_read phase_connect_target phase_connect_headers phase_connect_host phase_connect_reply phase_tls_hello phase_tls_extension_length phase_tls_sni_missing phase_tls_alpn_missing phase_tls_ech phase_tls_early_data phase_tls_sni_mismatch phase_tls_alpn_h2_or_multi phase_tls_alpn_other phase_dns phase_upstream phase_traffic".split())
 paths=[("primary",raw)]
 if gate=="notice_shop":paths.extend((n,t/("hark-fixed-live-"+n+".raw")) for n in ("notice","shop"))
 if gate=="classic_matrix":
  paths.extend((n+"_"+e,t/("v2-"+n+"-"+e+".log")) for n in ("width","calendar","micro") for e in ("chromium","webkit"))
  paths.extend(("static_"+e,t/("hark-sleigh-live-"+e+".log")) for e in ("chromium","webkit"))
 def numbers(x,keys):
  require(type(x) is dict and set(x)==keys and all(type(v) is int and 0<=v<=100000000 for v in x.values()))
  return {k:x[k] for k in sorted(keys)}
 for role,path in paths:
  if not path.exists():continue
  if not path.is_file() or path.is_symlink() or path.stat().st_size>64*1024*1024:
   print("IMMUTABLE_DIAGNOSTIC "+json.dumps({"gate":gate,"role":role,"bounded":False,"raw_export":0},separators=(",",":")),flush=True);continue
  result={"gate":gate,"role":role,"bounded":True,"raw_export":0}
  invalid=0;observations=0
  try:
   with path.open("r",encoding="utf-8",errors="replace") as f:
    for line in f:
     l=line.rstrip("\r\n")
     if len(l)>65536:continue
     try:
      if l.startswith("HARK_IMMUTABLE_WRAPPER_STAGE "):
       m=re.fullmatch(r"HARK_IMMUTABLE_WRAPPER_STAGE file=([a-z0-9_.-]+) stage=([a-z_]+)",l);require(m and m[1] in names and m[2] in stages)
       result["wrapper_file"],result["wrapper_stage"]=m[1],m[2]
      elif l.startswith("HARK_IMMUTABLE_WRAPPER_RC "):
       m=re.fullmatch(r"HARK_IMMUTABLE_WRAPPER_RC file=([a-z0-9_.-]+) stage=(docker|auth_finish) rc=([0-9]{1,3})",l);require(m and m[1] in names and int(m[3])<=255)
       result[m[2]+"_rc"]=int(m[3])
      elif l.startswith("HARK_IMMUTABLE_SUITE_STAGE "):
       m=re.fullmatch(r"HARK_IMMUTABLE_SUITE_STAGE suite=(notice|shop) stage=(wrapper|receipt|complete)",l);require(m)
       result["suite"],result["suite_stage"]=m[1],m[2]
      elif l.startswith("HARK_IMMUTABLE_E2E_PHASE "):
       m=re.fullmatch(r"HARK_IMMUTABLE_E2E_PHASE ([1-3]) (admin|direct|mobile) ([0-9]{1,2})",l);require(m and (1<=int(m[3])<=11 if m[2]=="admin" else int(m[3])==1))
       result["round"],result["flow"],result["phase"]=int(m[1]),m[2],int(m[3])
      elif l.startswith(("HARK_NOTICE_BLOCKED ","HARK_PERIOD_BLOCKED ")):
       suite="notice" if l.startswith("HARK_NOTICE_BLOCKED ") else "period"
       tag="HARK_NOTICE_BLOCKED " if suite=="notice" else "HARK_PERIOD_BLOCKED "
       # Partition only the two source-defined enum fields. Ignore all where text.
       parts=l[len(tag):].split(" ",2)
       stage=parts[0] if len(parts)>=1 and parts[0] in blocked_stages[suite] else "other"
       kind=parts[1] if len(parts)>=2 and parts[1] in blocked_kinds else "other"
       recognized=len(parts)==(3 if suite=="notice" else 2) and stage!="other" and len(parts)>=2 and parts[1] in blocked_kinds
       q=result.setdefault("blocked",{}).setdefault(suite,{"count":0,"other_count":0,"stage":"other","kind":"other"})
       q["count"]+=1;q["other_count"]+=int(not recognized)
       q["stage"],q["kind"]=(stage,kind) if recognized else ("other","other")
      elif l.startswith("HARK_IMMUTABLE_NET_DIAG "):
       result["net"]=numbers(json.loads(l.split(" ",1)[1]),netkeys)
       result["fetch_transport_reject_includes_request_header_broker_response"]=1
      elif l.startswith("HARK_IMMUTABLE_STREAM_DIAG "):
       result["stream"]=numbers(json.loads(l.split(" ",1)[1]),streamkeys)
      elif l.startswith("HARK_CANDIDATE_AUTH_CLEANUP "):
       x=json.loads(l.split(" ",1)[1]);require(type(x) is dict and set(x)=={"mode","formal_rc","broker","relay","engine_relay","window_live"} and x["mode"] in ("browser","http") and type(x["formal_rc"]) is int and 0<=x["formal_rc"]<=255 and type(x["window_live"]) is int and x["window_live"] in (0,1))
       broker=numbers(x["broker"],{"issued","served","denied"});relay=numbers(x["relay"],{"accepted","sni_h1","denied"})
       er=x["engine_relay"];require(type(er) is dict and set(er)<={"chromium","webkit"});detail={}
       for e,z in er.items():
        require(type(z) is dict and {"accepted","sni_h1","denied"}<=z.keys())
        ks=({"accepted","sni_h1","denied"}|phases)&z.keys();detail[e]=numbers({k:z[k] for k in ks},ks)
       result["auth"]={"mode":x["mode"],"formal_rc":x["formal_rc"],"window_live":x["window_live"],"broker":broker,"relay":relay,"engines":detail}
      elif l.startswith("HARK_V2_LIVE "):
       m=re.fullmatch(r"HARK_V2_LIVE phase=(width|calendar|micro) engine=(chromium|webkit) exit=([0-9]{1,3})",l);require(m and int(m[3])<=255);result["matrix_phase"],result["matrix_engine"],result["matrix_rc"]=m[1],m[2],int(m[3])
      else:continue
      observations+=1
     except Exception:invalid+=1
     if observations+invalid>512:result={"gate":gate,"role":role,"bounded":False,"raw_export":0};break
  except Exception:result={"gate":gate,"role":role,"bounded":False,"raw_export":0}
  result["observations"]=min(observations,513);result["invalid"]=min(invalid,513)
  print("IMMUTABLE_DIAGNOSTIC "+json.dumps(result,sort_keys=True,separators=(",",":")),flush=True)
def main():
 gate=sys.argv[1];require(gate in GATES and len(sys.argv)==3)
 ctl=Path(os.environ["GITHUB_WORKSPACE"])/"v2-control";t=Path(os.environ["RUNNER_TEMP"])
 script=Path(sys.argv[2]);require(script.parent==t/"immutable-rendered-gates" and script.name==gate+".sh" and script.is_file() and not script.is_symlink() and stat.S_IMODE(script.stat().st_mode)==0o600)
 require(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("RUNNER_DEBUG","0")!="1")
 # No source key, general platform token or scope Secret in subprocess gate env.
 env=dict(os.environ)
 for k in ("SOURCE_READ_KEY","VERCEL_TOKEN","HARK_IMMUTABLE_SCOPE_JSON","GH_READ_TOKEN","GITHUB_TOKEN","GH_TOKEN","ACTIONS_RUNTIME_TOKEN","ACTIONS_RUNTIME_URL","ACTIONS_CACHE_URL","ACTIONS_RESULTS_URL","ACTIONS_CACHE_SERVICE_V2"):env.pop(k,None)
 if gate in {"dist_integrity","prior_bytes","historical_bytes","rollback_bytes","old_fixed_entry","node_setup","oci_prepare","native_resolver","historical_wire_stage","sterile_scheduler","browser_bootstrap","evidence_codec","convergence_input","control_auth_removed","target_metadata","snow_evidence"}:
  for k in ("ACTIONS_ID_TOKEN_REQUEST_URL","ACTIONS_ID_TOKEN_REQUEST_TOKEN"):env.pop(k,None)
 # Candidate browser wrapper is responsible for excluding host-only issuer capability.
 # Original gate may read exact pinned host scope but cannot use actual Actions command files.
 require(env.get("HARK_SCOPE_RUNTIME_FILE") and env.get("HARK_IMMUTABLE_SCOPE_SHA256"))
 with tempfile.TemporaryDirectory(prefix="immutable-private-gate.",dir=t) as d:
  p=Path(d);p.chmod(0o700);raw=p/"raw"
  for k in ("GITHUB_OUTPUT","GITHUB_ENV","GITHUB_STEP_SUMMARY","GITHUB_PATH","GITHUB_STATE"):
   f=p/k;f.touch(mode=0o600);f.chmod(0o600);env[k]=str(f)
  rc=78
  with open(raw,"xb") as out:
   raw.chmod(0o600)
   # No xtrace or error output through public stdout. Original source tests
   # still inspect their own raw output and return exact failure status.
   child=subprocess.Popen(["bash",str(script)],cwd=os.environ["GITHUB_WORKSPACE"],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,start_new_session=True)
   def stop(signum,frame):
    try:os.killpg(child.pid,signal.SIGTERM)
    except ProcessLookupError:pass
    try:child.wait(timeout=5)
    except subprocess.TimeoutExpired:
     try:os.killpg(child.pid,signal.SIGKILL)
     except ProcessLookupError:pass
     child.wait()
    raise SystemExit(78)
   old=signal.signal(signal.SIGTERM,stop)
   overflow=False;total=0
   try:
    while True:
     chunk=child.stdout.read(65536)
     if not chunk:break
     total+=len(chunk)
     if total>64*1024*1024:
      overflow=True
      try:os.killpg(child.pid,signal.SIGTERM)
      except ProcessLookupError:pass
      try:child.wait(timeout=5)
      except subprocess.TimeoutExpired:
       try:os.killpg(child.pid,signal.SIGKILL)
       except ProcessLookupError:pass
       child.wait()
      break
     out.write(chunk)
    rc=child.wait()
   finally:signal.signal(signal.SIGTERM,old)
  commands_clean=all((p/k).is_file() and not (p/k).is_symlink() and (p/k).stat().st_size==0 for k in ("GITHUB_OUTPUT","GITHUB_ENV","GITHUB_STEP_SUMMARY","GITHUB_PATH","GITHUB_STATE"))
  bounded=not overflow and raw.is_file() and not raw.is_symlink() and raw.stat().st_size<=64*1024*1024
  ok=rc==0 and commands_clean and bounded
  if ok and gate=="access_proof":
   S=runpy.run_path(str(ctl/"ci/hark-immutable-scope.py"))
   scope=S["load_runtime"](env["HARK_SCOPE_RUNTIME_FILE"],env["HARK_IMMUTABLE_SCOPE_SHA256"])
   r=re.compile(r"HARK_CANDIDATE_OIDC_ACCESS anonymous_status=(401|403|302|303|307|308) wrong_aud_status=(401|403|302|303|307|308) correct_aud_status=200 index="+re.escape(scope["candidate"]["index_sha256"])+r" actual_signed_wrong_aud=1 exact_host=1 no_redirect=1 native_h1=1 alias_write=0 production=0")
   matches=[m for l in raw.read_text(errors="replace").splitlines() if (m:=r.fullmatch(l))]
   if len(matches)!=1:ok=False
   else:
    a,b=map(int,matches[0].groups())
    print("HARK_IMMUTABLE_ACCESS_GATE anonymous_status="+str(a)+" wrong_aud_status="+str(b)+" correct_aud_status=200 index_exact=1 actual_signed_wrong_aud=1 exact_host=1 no_redirect=1 native_h1=1 alias_write=0 production=0",flush=True)
  # Only diagnostic enums and bounded numeric projection, never raw text.
  try:project_diagnostics(gate,raw,t)
  except Exception:print('IMMUTABLE_DIAGNOSTIC_REJECTED raw_export=0',flush=True)
  # Don't hash or print raw contents; exact original validators already ran.
  print("IMMUTABLE_PRIVATE_GATE "+json.dumps({"gate":gate,"rc":rc if type(rc) is int and -255<=rc<=255 else 78,"commands_clean":bool(commands_clean),"bounded":bool(bounded),"original_validators_pass":bool(ok),"raw_export":0},separators=(",",":")),flush=True)
  return 0 if ok else 78
if __name__=="__main__":
 try:raise SystemExit(main())
 except Exception:print("IMMUTABLE_PRIVATE_GATE_REJECTED raw_export=0",flush=True);raise SystemExit(78)
