"""Prepare ephemeral runner-local copies of reviewed public generic templates.
No private policy code is fetched; existing authorized fixture checkouts remain separate.
"""
from pathlib import Path
import os,re,runpy,subprocess,sys,stat
HERE=Path(__file__).resolve().parent
R=runpy.run_path(str(HERE/"hark-immutable-render.py"))
S=R["S"];req=S["req"]
def main():
 w=Path(os.environ["GITHUB_WORKSPACE"]);root=w/"v2-control";runtime=w/"v2-runtime";t=Path(os.environ["RUNNER_TEMP"])
 req(root.is_dir() and not root.is_symlink() and not runtime.exists() and not runtime.is_symlink())
 req(subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],stderr=subprocess.DEVNULL,text=True).strip()==os.environ["GITHUB_SHA"])
 p=Path(os.environ["HARK_SCOPE_RUNTIME_FILE"]);sd=os.environ["HARK_IMMUTABLE_SCOPE_SHA256"];s=S["load_runtime"](p,sd);i=S["github_identity"]()
 ref=os.environ["GITHUB_REF"];wf=os.environ["GITHUB_WORKFLOW_REF"];worker=wf.replace(".yml@","-worker.yml@")
 b=S["binding"](sd,i,int(os.environ["GITHUB_RUN_ID"]),os.environ["GITHUB_SHA"],ref,wf,worker);v=R["values"](s,sd,i,b)
 ci=root/"ci";req(ci.is_dir() and not ci.is_symlink())
 runtime.mkdir(mode=0o700);(runtime/"ci").mkdir(mode=0o700)
 # Only audited direct/transitive public control scripts needed by this worker.
 for rel in ["ci/hark-immutable-scope.py","ci/hark-immutable-proof.py","ci/adapt-hark-route-online.py","ci/adapt-hark-winter-timing-online.py","ci/hark-adapt-combined-calendar-r2.py","ci/hark-adapt-fixed-date-natural-landing.py","ci/hark-artifact-transport-snow-b-r4.py","ci/hark-candidate-auth-shell.sh","ci/hark-candidate-browser-adapt.py","ci/hark-candidate-connect-relay.py","ci/hark-candidate-convergence-r6.py","ci/hark-candidate-global-ch-sterile.sh","ci/hark-candidate-global-launch.cjs","ci/hark-candidate-http-sha.py","ci/hark-candidate-live-oci-r6.sh","ci/hark-candidate-net.cjs","ci/hark-candidate-oci-guard.cjs","ci/hark-candidate-oidc-access-control.py","ci/hark-candidate-oidc-broker.py","ci/hark-candidate-safe-stream.py","ci/hark-candidate-seasonal-live-bytes-r6.py","ci/hark-candidate-static-profile-r6-split.sh","ci/hark-candidate-target-metadata.py","ci/hark-candidate-ui-fixed-run.sh","ci/hark-combined-cold-diagnostics-r2.py","ci/hark-combined-rollback-files.py","ci/hark-demo-notice-touch-r4.py","ci/hark-demo-snow-live-notice-release.cjs","ci/hark-demo-snow-live-notice-receipt.py","ci/hark-demo-snow-live-shop-release.cjs","ci/hark-demo-snow-live-shop-receipt.py","ci/hark-demo-touch-proof-r4.py","ci/hark-demo-width-matrix-snow-b-r4.cjs","ci/hark-fixed-date-infra-blank.sh","ci/hark-fixed-date-infra-prewarm.sh","ci/hark-fixed-date-landing-receipt.py","ci/hark-fixed-live-oci-r4.sh","ci/hark-full-micro.cjs","ci/hark-host-quiescence.py","ci/hark-live-oci-output-r4.py","ci/hark-live-oci-prepare-r4.sh","ci/hark-live-oci-resolver-r5.cjs","ci/hark-live-oci-stage-assets-r4.py","ci/hark-notice-shop-old-files.py","ci/hark-paper-route-r3-adapter.py","ci/hark-paper-route-r3-receipt.py","ci/hark-snow-b-current-files.py","ci/hark-snow-b-live-receipt.py","ci/hark-snow-b-live-run.cjs","ci/hark-snow-b-release-files.py","ci/hark-snow-fixed-convergence-r2.py","ci/hark-snow-gif-r4.py","ci/hark-snow-live-classic-adapt.py","ci/hark-snow-live-timed-capture.cjs","ci/hark-snow-static-online-atomic-witness-r3.cjs","ci/hark-static-browser-ready-r3.cjs","ci/hark-static-online-open-diagnostic-r3.cjs","ci/hark-static-profile-r6-adapter.py","ci/hark-static-profile-r6-receipt.py","ci/hark-ui-gates.cjs","ci/hark-v2-live-adapt.py","ci/hark-v2-live-bootstrap.cjs","ci/hark-webkit-infra-prewarm-r4.cjs","ci/hark-winter-timed-capture.cjs","ci/hark_candidate_http.py"]:
  f=root/rel;req(f.is_file() and not f.is_symlink() and f.stat().st_size<=2*1024*1024)
  raw=subprocess.check_output(["git","-C",str(root),"show","HEAD:"+rel],stderr=subprocess.DEVNULL);req(f.read_bytes()==raw)
  dest=runtime/rel
  fd=os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  with os.fdopen(fd,"wb") as out:out.write(raw)
 templates=ci/"immutable-templates";req(templates.is_dir() and not templates.is_symlink())
 req(all(x.is_file() and not x.is_symlink() for x in templates.iterdir()))
 expected=Path(t/"immutable-rendered-gates");req(not expected.exists() and not expected.is_symlink());expected.mkdir(mode=0o700)
 count=0
 for src in sorted(templates.iterdir()):
  req(re.fullmatch(r"[a-z0-9_.-]+\.template",src.name) is not None and src.stat().st_size<=2*1024*1024)
  rel=src.relative_to(root).as_posix();expected_blob=subprocess.check_output(["git","-C",str(root),"show","HEAD:"+rel],stderr=subprocess.DEVNULL);req(src.read_bytes()==expected_blob)
  out=R["render"](expected_blob.decode("utf-8"),v)
  name=src.name.removesuffix(".template")
  if name.startswith("gate-"):
   dest=expected/name.removeprefix("gate-")
  else:dest=runtime/"ci"/name
  req(dest.parent in (runtime/"ci",expected) and not dest.is_symlink())
  # Only runner-local staged control copy, never public checkout or Git commit.
  if dest.exists():req(dest.is_file());dest.unlink()
  fd=os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  with os.fdopen(fd,"w",encoding="utf-8") as f:f.write(out)
  count+=1
 print("IMMUTABLE_RUNTIME_READY templates="+str(count)+" exact_public_control=1 typed_scope=1 no_values=1",flush=True)
if __name__=="__main__":
 try:main()
 except Exception:print("IMMUTABLE_RUNTIME_REJECTED no_values=1",flush=True);raise SystemExit(78)
