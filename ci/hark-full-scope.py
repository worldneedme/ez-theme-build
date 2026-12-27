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
BLOBS={"topbar":"src/views/layout/MainBoard.vue","carousel":"src/views/docs/DocDetail.vue","geometry_calendar":"src/components/common/WinterCardSnow.vue","entry":"index.html","landing":"public/landing01.html","pointer":"public/seasonal-pointer-20261210-demo-overlap-r7.js"}
def validate_base(x):
 exact(x,"schema nonce source_repository candidate_source previous_source previous_host refs expected geometry_old_expected blobs")
 req(x["schema"]=="immutable-full-precheck-v1" and len(set(bytes.fromhex(sha(x["nonce"]))))>=16)
 token(x["source_repository"],r"[A-Za-z0-9_.-]{1,100}/[A-Za-z0-9_.-]{1,100}");commit(x["candidate_source"]);commit(x["previous_source"]);req(x["candidate_source"]!=x["previous_source"])
 token(x["previous_host"],r"[a-z0-9][a-z0-9-]{1,100}\.vercel\.app")
 r=exact(x["refs"],"baseline_dist proof_ref historical_fixture snow_baseline_dist geometry_old_dist geometry_old_source");[commit(v) for v in r.values()]
 for name in ("expected","geometry_old_expected"):
  q=exact(x[name],"manifest index wire");[sha(v) for v in q.values()]
 req(x["expected"]!=x["geometry_old_expected"])
 b=exact(x["blobs"]," ".join(BLOBS));[commit(v) for v in b.values()]
 return x
def validate(x):
 exact(x,"schema nonce base_sha256 base reference");req(x["schema"]=="immutable-cold-diagnostic-v1" and len(set(bytes.fromhex(sha(x["nonce"]))))>=16)
 b=validate_base(x["base"]);req(SHA(b)==sha(x["base_sha256"]))
 r=exact(x["reference"],"source dist parent parent_winter_blob previous_blobs registration_blob dashboard_blob expected seal_run seal_job accepted_run accepted_job")
 for k in ("source","dist","parent","parent_winter_blob","registration_blob","dashboard_blob"):commit(r[k])
 req(r["source"] not in (b["candidate_source"],b["previous_source"]) and r["parent"] not in (r["source"],b["previous_source"]))
 old=exact(r["previous_blobs"],"geometry_calendar entry landing pointer");[commit(v) for v in old.values()]
 q=exact(r["expected"],"manifest index wire");[sha(v) for v in q.values()];req(q not in (b["expected"],b["geometry_old_expected"]))
 for k in ("seal_run","seal_job","accepted_run","accepted_job"):req(type(r[k]) is int and 1<=r[k]<10**15)
 return x
def active(x,role=None):
 if role is None:role=os.environ.get("HARK_COLD_ROLE","full_candidate" if os.environ.get("GITHUB_JOB")=="admission" else "")
 req(role in ("date_reference","full_candidate"))
 b=dict(x["base"]);b["_comparison_role"]=role;b["_reference"]=x["reference"]
 if role=="date_reference":
  b["candidate_source"]=x["reference"]["source"];b["expected"]=x["reference"]["expected"]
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
 v["GEOMETRY_OLD_SOURCE_SHORT"]=x["refs"]["geometry_old_source"][:8];v["CANDIDATE_SOURCE_SHORT"]=x["candidate_source"][:8]
 for name,prefix in (("expected","CANDIDATE"),("geometry_old_expected","GEOMETRY_OLD")):
  for k,q in x[name].items():v[prefix+"_"+k.upper()]=q
 for k,q in x["blobs"].items():v["BLOB_"+k.upper()]=q
 r=x["_reference"];v.update({"REFERENCE_SOURCE":r["source"],"REFERENCE_DIST":r["dist"],"REFERENCE_PARENT":r["parent"],"REFERENCE_PARENT_WINTER_BLOB":r["parent_winter_blob"],"REFERENCE_REGISTRATION_BLOB":r["registration_blob"],"REFERENCE_DASHBOARD_BLOB":r["dashboard_blob"],"REFERENCE_SEAL_RUN":str(r["seal_run"]),"REFERENCE_ACCEPTED_RUN":str(r["accepted_run"])})
 for k,q in r["previous_blobs"].items():v["REFERENCE_PREVIOUS_"+k.upper()]=q
 for k,q in r["expected"].items():v["REFERENCE_"+k.upper()]=q
 req(all(re.fullmatch(r"[A-Za-z0-9_.:/-]+",q) for q in v.values()));return v
def verify_candidate(root,x):
 p=Path(root);req(p.is_dir() and not p.is_symlink() and (p/".git").is_dir())
 def git(*a):return subprocess.check_output(["git","-C",str(p),*a],stderr=subprocess.DEVNULL,text=True).strip()
 req(git("rev-parse","HEAD")==x["candidate_source"] and git("merge-base",x["previous_source"],"HEAD")==x["previous_source"])
 diff=git("diff","--name-status","--no-renames",x["previous_source"],"HEAD").splitlines()
 roles={k:v for k,v in BLOBS.items() if x["_comparison_role"]!="date_reference" or k not in ("topbar","carousel")}
 req(diff==["M\t"+k for k in sorted(roles.values())])
 for role,name in roles.items():req(git("hash-object",name)==x["blobs"][role])
 req(not git("status","--porcelain"))
def seal(x,d,run,T,old=False):
 q=x["geometry_old_expected" if old else "expected"];return SHA({"scope_sha":d,"run":run,"T":T,"role":"diagnostic-"+x["_comparison_role"],**q})
def main():
 req(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("RUNNER_ENVIRONMENT")=="github-hosted" and os.environ.get("RUNNER_DEBUG","0")!="1")
 x,d=read_secret();v={**values(active(x,"full_candidate"),d),**{"REFERENCE_MASK_"+k:q for k,q in values(active(x,"date_reference"),d).items()}}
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
