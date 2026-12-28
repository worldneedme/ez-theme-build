"""Exact reviewed merged private source ancestry; no identifiers exported."""
import json,os,re,subprocess,sys
from pathlib import Path
def req(v):
 if not v:raise RuntimeError()
def main():
 d=json.loads(os.environ["SOURCE_GUARD_SCOPE"]);root=Path(os.environ["GITHUB_WORKSPACE"]);name=sys.argv[1]
 req(name in (".demo-source",".geometry-source",".ez-period-candidate"))
 src=root/name;req(src.is_dir() and not src.is_symlink() and (src/".git").is_dir())
 def git(*args):return subprocess.check_output(["git","-C",str(src),*args],stderr=subprocess.DEVNULL,text=True).strip()
 fields=("candidate_source","candidate_parent","merge_base","prior_source","previous_source")
 for k in fields:req(type(d[k]) is str and re.fullmatch(r"[a-f0-9]{40}",d[k]))
 req(len(set(d[k] for k in fields))==5)
 req(git("rev-parse","HEAD")==d["candidate_source"] and git("show","-s","--format=%P","HEAD")==d["candidate_parent"] and git("show","-s","--format=%P","HEAD^")==d["merge_base"] and git("show","-s","--format=%P","HEAD^^")==d["prior_source"])
 final=["src/components/common/WinterCardSnow.vue","src/views/dashboard/Dashboard.vue","src/views/dashboard/noticeTactileRelease.js","src/views/layout/MainBoard.vue","src/views/shop/Shop.vue"]
 seasonal=["src/assets/winter-paper/B-cabin.webp","src/components/common/winterPaperScene.js"]
 merged=sorted(final+seasonal)
 full=sorted(set(merged+["index.html","public/landing01.html","public/seasonal-pointer-20261210-demo-overlap-r7.js","src/views/docs/DocDetail.vue"]))
 def delta(a,b,paths):req(git("merge-base",a,b)==git("rev-parse",a) and git("diff","--name-status","--no-renames",a,b).splitlines()==["M\t"+p for p in paths])
 delta("HEAD^","HEAD",final);delta("HEAD^^","HEAD^",seasonal)
 delta(d["merge_base"],"HEAD",merged);delta(d["prior_source"],"HEAD",merged)
 delta(d["previous_source"],"HEAD",full)
 req(not git("status","--porcelain"))
 for a in [("--get","core.sshCommand"),("--get-regexp",r"^http\..*\.extraheader$")]:
  q=subprocess.run(["git","-C",str(src),"config","--local",*a],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)
 print("EZ_MERGED_SOURCE_GUARD pass direct_two_commit_chain=1 prior_guide=1 final_paths=5 seasonal_paths=2 merged_paths=7 full_paths=11 no_values=1")
if __name__=="__main__":
 try:main()
 except Exception:print("EZ_MERGED_SOURCE_GUARD rejected no_values=1");sys.exit(78)
