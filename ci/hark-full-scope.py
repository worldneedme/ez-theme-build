"""Canonical, build-only noncredential source commitment; no hosting scope."""
from pathlib import Path
import hashlib,json,os,re,stat,sys,subprocess
DUMP=lambda x:json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
SHA=lambda x:hashlib.sha256(DUMP(x).encode("utf-8")).hexdigest()
def req(v):
 if not v:raise RuntimeError("full source scope rejected")
def unique(pairs):
 d={}
 for k,v in pairs:req(k not in d);d[k]=v
 return d
def exact(x,keys):req(type(x) is dict and set(x)==set(keys.split()));return x
def token(x,pat):req(type(x) is str and re.fullmatch(pat,x) is not None);return x
def sha(x):return token(x,r"[a-f0-9]{64}")
def commit(x):return token(x,r"[a-f0-9]{40}")
BLOBS={"topbar":"src/views/layout/MainBoard.vue","carousel":"src/views/docs/DocDetail.vue","geometry_calendar":"src/components/common/WinterCardSnow.vue","entry":"index.html","landing":"public/landing01.html","pointer":"public/seasonal-pointer-20261210-demo-overlap-r7.js","notice_guide":"src/views/dashboard/Dashboard.vue"}
def validate_base(x):
 exact(x,"schema nonce source_repository candidate_source previous_source previous_host refs prior_full_expected geometry_old_expected blobs")
 req(x["schema"]=="immutable-full-precheck-v1" and len(set(bytes.fromhex(sha(x["nonce"]))))>=16)
 token(x["source_repository"],r"[A-Za-z0-9_.-]{1,100}/[A-Za-z0-9_.-]{1,100}");commit(x["candidate_source"]);commit(x["previous_source"]);req(x["candidate_source"]!=x["previous_source"])
 token(x["previous_host"],r"[a-z0-9][a-z0-9-]{1,100}\.vercel\.app")
 r=exact(x["refs"],"baseline_dist proof_ref historical_fixture snow_baseline_dist geometry_old_dist geometry_old_source");[commit(v) for v in r.values()]
 for name in ("prior_full_expected","geometry_old_expected"):
  q=exact(x[name],"manifest index wire");[sha(v) for v in q.values()]
 req(x["prior_full_expected"]!=x["geometry_old_expected"])
 b=exact(x["blobs"]," ".join(BLOBS));[commit(v) for v in b.values()]
 return x
def validate(x):
 exact(x,"schema nonce base_sha256 base baseline_parent baseline_parent_dashboard_blob optimized");req(x["schema"]=="immutable-fastmeasure-abba-v1" and len(set(bytes.fromhex(sha(x["nonce"]))))>=16)
 b=validate_base(x["base"]);req(SHA(b)==sha(x["base_sha256"]))
 commit(x["baseline_parent"]);commit(x["baseline_parent_dashboard_blob"]);req(x["baseline_parent"] not in (b["candidate_source"],b["previous_source"]) and x["baseline_parent_dashboard_blob"]!=b["blobs"]["notice_guide"])
 o=exact(x["optimized"],"source parent winter_blob");[commit(v) for v in o.values()]
 req(o["parent"]==b["candidate_source"] and o["source"] not in (b["candidate_source"],b["previous_source"]) and o["winter_blob"]!=b["blobs"]["geometry_calendar"])
 return x
def active(x,role=None):
 role=role or os.environ.get("HARK_DEDUP_ROLE","baseline" if os.environ.get("GITHUB_JOB")=="admission" else "")
 req(role in ("baseline","optimized"))
 b=dict(x["base"]);b["blobs"]=dict(b["blobs"]);b["_comparison_role"]=role;b["_original_candidate"]=x["base"]["candidate_source"];b["_original_winter_blob"]=x["base"]["blobs"]["geometry_calendar"];b["_baseline_parent"]=x["baseline_parent"];b["_baseline_parent_dashboard_blob"]=x["baseline_parent_dashboard_blob"]
 if role=="optimized":
  b["candidate_source"]=x["optimized"]["source"];b["blobs"]["geometry_calendar"]=x["optimized"]["winter_blob"]
 return b
def read_secret():
 raw=os.environ.get("HARK_FULL_SCOPE_JSON","");digest=os.environ.get("HARK_FULL_SCOPE_SHA256","");sha(digest);req(0<len(raw.encode())<=8192)
 x=validate(json.loads(raw,object_pairs_hook=unique));req(DUMP(x)==raw and SHA(x)==digest);return x,digest
def load(path,digest):
 p=Path(path);req(p.is_file() and not p.is_symlink() and stat.S_IMODE(p.stat().st_mode)==0o600 and 0<p.stat().st_size<=8192)
 x=validate(json.loads(p.read_text(),object_pairs_hook=unique));req(SHA(x)==sha(digest));return active(x)
def values(x,d):
 v={"SOURCE_REPOSITORY":x["source_repository"],"CANDIDATE_SOURCE":x["candidate_source"],"PREVIOUS_SOURCE":x["previous_source"],"PREVIOUS_HOST":x["previous_host"],"SCOPE_SHA":d}
 for k,q in x["refs"].items():v[k.upper()]=q
 v["BASELINE_PARENT"]=x["_baseline_parent"];v["BASELINE_PARENT_DASHBOARD_BLOB"]=x["_baseline_parent_dashboard_blob"]
 v["GEOMETRY_OLD_SOURCE_SHORT"]=x["refs"]["geometry_old_source"][:8];v["CANDIDATE_SOURCE_SHORT"]=x["candidate_source"][:8]
 for name,prefix in (("prior_full_expected","CANDIDATE"),("geometry_old_expected","GEOMETRY_OLD")):
  for k,q in x[name].items():v[prefix+"_"+k.upper()]=q
 for k,q in x["blobs"].items():v["BLOB_"+k.upper()]=q
 req(all(re.fullmatch(r"[A-Za-z0-9_.:/-]+",q) for q in v.values()));return v
def verify_candidate(root,x):
 p=Path(root);req(p.is_dir() and not p.is_symlink() and (p/".git").is_dir())
 def git(*a):return subprocess.check_output(["git","-C",str(p),*a],stderr=subprocess.DEVNULL,text=True).strip()
 req(git("rev-parse","HEAD")==x["candidate_source"] and git("merge-base",x["previous_source"],"HEAD")==x["previous_source"])
 diff=git("diff","--name-status","--no-renames",x["previous_source"],"HEAD").splitlines()
 req(diff==["M\t"+k for k in sorted(BLOBS.values())])
 for role,name in BLOBS.items():req(git("hash-object",name)==x["blobs"][role])
 baseA=x["_original_candidate"];parentA=x["_baseline_parent"]
 req(git("rev-list","--parents","-n1",baseA)==baseA+" "+parentA)
 req(git("diff","--name-status","--no-renames",parentA,baseA)=="M\tsrc/views/dashboard/Dashboard.vue")
 req(git("diff","--numstat","--no-renames",parentA,baseA)=="40\t0\tsrc/views/dashboard/Dashboard.vue")
 req(git("rev-parse",parentA+":src/views/dashboard/Dashboard.vue")==x["_baseline_parent_dashboard_blob"])
 if x["_comparison_role"]=="optimized":
  req(git("rev-list","--parents","-n1","HEAD")==x["candidate_source"]+" "+x["_original_candidate"])
  req(git("diff","--name-status","--no-renames",x["_original_candidate"],"HEAD")=="M\tsrc/components/common/WinterCardSnow.vue")
  req(git("diff","--numstat","--no-renames",x["_original_candidate"],"HEAD")=="35\t1\tsrc/components/common/WinterCardSnow.vue")
  req(git("rev-parse",x["_original_candidate"]+":src/components/common/WinterCardSnow.vue")==x["_original_winter_blob"])
 req(not git("status","--porcelain"))
def seal(x,d,run,T,old=False):
 q=x["geometry_old_expected" if old else "prior_full_expected"];return SHA({"scope_sha":d,"run":run,"T":T,"role":"old" if old else "candidate",**q})
def main():
 req(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("RUNNER_ENVIRONMENT")=="github-hosted" and os.environ.get("RUNNER_DEBUG","0")!="1")
 x,d=read_secret();v={**values(active(x,"baseline"),d),**{"OPTIMIZED_MASK_"+k:q for k,q in values(active(x,"optimized"),d).items()}}
 # GitHub workflow commands mask every protected value before private checkout.
 for q in sorted(set(v.values())-{d},key=len,reverse=True):
  req(8<=len(q)<=1024 and "%" not in q);print("::add-mask::"+q,flush=True)
 p=Path(sys.argv[1]);req(p.parent==Path(os.environ["RUNNER_TEMP"]) and p.name.startswith("hark-full-scope.") and p.name.endswith(".json") and not p.exists() and not p.is_symlink())
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"w",encoding="utf-8") as z:z.write(DUMP(x))
 print("HARK_FULL_SCOPE_READY canonical=1 source_commitment=1 no_values=1",flush=True)
if __name__=="__main__":
 try:main()
 except Exception:print("HARK_FULL_SCOPE_REJECTED no_values=1",flush=True);raise SystemExit(78)
