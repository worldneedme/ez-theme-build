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
  # Don't hash or print raw contents; exact original validators already ran.
  print("IMMUTABLE_PRIVATE_GATE "+json.dumps({"gate":gate,"rc":rc if type(rc) is int and -255<=rc<=255 else 78,"commands_clean":bool(commands_clean),"bounded":bool(bounded),"original_validators_pass":bool(ok),"raw_export":0},separators=(",",":")),flush=True)
  return 0 if ok else 78
if __name__=="__main__":
 try:raise SystemExit(main())
 except Exception:print("IMMUTABLE_PRIVATE_GATE_REJECTED raw_export=0",flush=True);raise SystemExit(78)
