"""Generic private source ancestry/allowed delta guard, no values exported."""
import json,os,re,subprocess,sys
from pathlib import Path
def req(x):
 if not x:raise RuntimeError()
def main():
 d=json.loads(os.environ["SOURCE_GUARD_SCOPE"]);root=Path(os.environ["GITHUB_WORKSPACE"]);name=sys.argv[1]
 req(name in (".demo-source",".geometry-source",".ez-period-candidate"))
 src=root/name;req(src.is_dir() and not src.is_symlink() and (src/".git").is_dir())
 def git(*args):return subprocess.check_output(["git","-C",str(src),*args],stderr=subprocess.DEVNULL,text=True).strip()
 for k in ("candidate_source","candidate_parent","prior_source","previous_source"):req(type(d[k]) is str and re.fullmatch(r"[a-f0-9]{40}",d[k]))
 req(len(set(d[k] for k in ("candidate_source","candidate_parent","prior_source","previous_source")))==4)
 req(git("rev-parse","HEAD")==d["candidate_source"] and git("show","-s","--format=%P","HEAD")==d["candidate_parent"] and git("show","-s","--format=%P","HEAD^")==d["prior_source"])
 req(git("diff","--name-status","--no-renames","HEAD^","HEAD")=="M\tsrc/components/common/WinterCardSnow.vue")
 req(git("diff","--name-status","--no-renames","HEAD^^","HEAD^")=="M\tsrc/views/dashboard/Dashboard.vue")
 expected=["index.html","public/landing01.html","public/seasonal-pointer-20261210-demo-overlap-r7.js","src/components/common/WinterCardSnow.vue","src/views/dashboard/Dashboard.vue","src/views/docs/DocDetail.vue","src/views/layout/MainBoard.vue"]
 req(git("merge-base",d["previous_source"],"HEAD")==d["previous_source"] and git("diff","--name-status","--no-renames",d["previous_source"],"HEAD").splitlines()==["M\t"+p for p in expected])
 req(not git("status","--porcelain"))
 for a in [("--get","core.sshCommand"),("--get-regexp",r"^http\..*\.extraheader$")]:
  q=subprocess.run(["git","-C",str(src),"config","--local",*a],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)
 print("EZ_GEOMETRY_SOURCE_GUARD pass direct_parent=1 prior_guide=1 paths=7 no_values=1")
if __name__=="__main__":
 try:main()
 except Exception:print("EZ_GEOMETRY_SOURCE_GUARD rejected no_values=1");sys.exit(78)
