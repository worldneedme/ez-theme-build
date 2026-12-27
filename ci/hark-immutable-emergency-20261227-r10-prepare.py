"""Prepare only the immutable original-run cleanup template in runner-private storage."""
import os,runpy,subprocess,sys,stat
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
S=runpy.run_path(str(ROOT/"ci/hark-immutable-scope.py"))
R=runpy.run_path(str(ROOT/"ci/hark-immutable-render.py"))
req=S["req"]
def exact_file(rel):
    p=ROOT/rel
    req(p.is_file() and not p.is_symlink() and p.stat().st_size<=2*1024*1024)
    raw=subprocess.check_output(["git","-C",str(ROOT),"show","HEAD:"+rel],stderr=subprocess.DEVNULL)
    req(raw==p.read_bytes())
    return raw
def write(p,data):
    req(not p.exists() and not p.is_symlink() and p.parent.is_dir() and not p.parent.is_symlink())
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"wb") as f:f.write(data)
def main():
    req(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("RUNNER_DEBUG","0")!="1" and os.environ["GITHUB_RUN_ATTEMPT"]=="1" and os.environ["GITHUB_RUN_NUMBER"]=="1")
    w=Path(os.environ["GITHUB_WORKSPACE"]);t=Path(os.environ["RUNNER_TEMP"])
    req(ROOT==w/"v2-control" and ROOT.is_dir() and not ROOT.is_symlink())
    req(subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],stderr=subprocess.DEVNULL,text=True).strip()==os.environ["GITHUB_SHA"])
    scope,sd=S["read_secret"]();i=S["github_identity"]()
    run=S["integer"](int(os.environ["ORIGINAL_RUN"]));T=S["commit"](os.environ["ORIGINAL_T"])
    req(run!=int(os.environ["GITHUB_RUN_ID"]))
    marker=exact_file("ci/hark-immutable-emergency-20261227-r10.request").decode("utf-8").splitlines()
    req(len(marker)==4 and marker[0]=="operation=authorized_cleanup_only" and marker[2]=="main_trigger="+T and marker[3]=="scope_sha="+sd)
    mainref="refs/heads/ci/hark-immutable-preflight-20261227-r10"
    mainwf=i["repo"]+"/.github/workflows/hark-immutable-preflight-20261227-r10.yml@"+mainref
    worker=mainwf.replace(".yml@","-worker.yml@")
    b=S["binding"](sd,i,run,T,mainref,mainwf,worker)
    # Mask the actual ORIGINAL main audience, not the emergency job audience.
    S["mask"](scope,(b["audience"],"https://"+scope["candidate"]["host"],"https://"+scope["previous"]["host"]))
    p=Path(os.environ["HARK_SCOPE_RUNTIME_FILE"])
    req(p.parent==t and p.name=="immutable-scope."+os.environ["GITHUB_RUN_ID"]+"."+os.environ["GITHUB_JOB"]+".json")
    S["secure_write"](p,scope)
    runtime=w/"v2-runtime"
    req(not runtime.exists() and not runtime.is_symlink())
    runtime.mkdir(mode=0o700);(runtime/"ci").mkdir(mode=0o700)
    for rel in ("ci/hark-immutable-scope.py","ci/hark-immutable-proof.py"):
        write(runtime/rel,exact_file(rel))
    source=exact_file("ci/immutable-templates/hark-immutable-admit.py.template").decode("utf-8")
    values=R["values"](scope,sd,i,b)
    rendered=R["render"](source,values).encode("utf-8")
    write(runtime/"ci/hark-immutable-admit.py",rendered)
    print("IMMUTABLE_EMERGENCY_RUNTIME_READY exact_public_template=1 typed_scope=1 original_binding=1 templates=1 no_values=1",flush=True)
    return 0
if __name__=="__main__":
    try:sys.exit(main())
    except Exception:print("IMMUTABLE_EMERGENCY_RUNTIME_REJECTED no_values=1",flush=True);sys.exit(78)
