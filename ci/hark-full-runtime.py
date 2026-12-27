"""Stage reviewed public generic templates into isolated public test checkout."""
from pathlib import Path
import os,runpy,sys,re,subprocess
HERE=Path(__file__).resolve().parent;S=runpy.run_path(str(HERE/"hark-full-scope.py"));req=S["req"]
def main():
 w=Path(os.environ["GITHUB_WORKSPACE"]);ctl=w/"v2-control";runtime=w/"v2-runtime";t=Path(os.environ["RUNNER_TEMP"])
 req(ctl.is_dir() and runtime.is_dir() and not ctl.is_symlink() and not runtime.is_symlink() and (runtime/"ci").is_dir())
 def head(p):return subprocess.check_output(["git","-C",str(p),"rev-parse","HEAD"],stderr=subprocess.DEVNULL,text=True).strip()
 req(head(ctl)==os.environ["GITHUB_SHA"] and head(runtime)=="ab5c09d7b85709d64a33d937cdacc6100909954f")
 x=S["load"](os.environ["HARK_FULL_SCOPE_FILE"],os.environ["HARK_FULL_SCOPE_SHA256"]);v=S["values"](x,os.environ["HARK_FULL_SCOPE_SHA256"])
 src=ctl/"ci/full-templates";dest=t/"hark-full-rendered";req(src.is_dir() and not src.is_symlink() and not dest.exists());dest.mkdir(mode=0o700)
 for q in sorted(src.iterdir()):
  req(q.is_file() and not q.is_symlink() and re.fullmatch(r"[a-zA-Z0-9_.-]+\.template",q.name))
  raw=subprocess.check_output(["git","-C",str(ctl),"show","HEAD:"+q.relative_to(ctl).as_posix()],stderr=subprocess.DEVNULL);req(q.read_bytes()==raw)
  s=raw.decode("utf-8");used=set(re.findall(r"@@([A-Z0-9_]+)@@",s));req(used<=v.keys());s=re.sub(r"@@([A-Z0-9_]+)@@",lambda m:v[m[1]],s);req("@@" not in s)
  name=q.name.removesuffix(".template");p=dest/name[5:] if name.startswith("gate-") else runtime/"ci"/name
  req(p.parent in (dest,runtime/"ci") and not p.is_symlink())
  if p.exists():req(p.is_file());p.unlink()
  fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  with os.fdopen(fd,"w",encoding="utf-8") as z:z.write(s)
 print("HARK_FULL_RUNTIME_READY exact_public_reference=1 typed_scope=1 no_values=1",flush=True)
if __name__=="__main__":
 try:main()
 except Exception:print("HARK_FULL_RUNTIME_REJECTED no_values=1",flush=True);raise SystemExit(78)
