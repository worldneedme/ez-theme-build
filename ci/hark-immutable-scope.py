"""Typed, user-committed, noncredential immutable deployment scope.
Only the protected runner supplies the canonical document; never print it.
"""
from pathlib import Path
import hashlib,json,os,re,stat,sys,urllib.parse
SCHEMA="immutable-preflight-v1"
DUMP=lambda x:json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
SHA=lambda x:hashlib.sha256(DUMP(x).encode("utf-8")).hexdigest()
def req(x): 
 if not x:raise RuntimeError("Immutable scope rejected")
def keys(x,k):req(type(x) is dict and set(x)==set(k.split()));return x
def string(x,pat):req(type(x) is str and re.fullmatch(pat,x) is not None);return x
def sha(x):return string(x,r"[a-f0-9]{64}")
def commit(x):return string(x,r"[a-f0-9]{40}")
def ident(x,prefix):return string(x,re.escape(prefix)+r"[A-Za-z0-9]{12,96}")
def integer(x):req(type(x) is int and 0<x<=9007199254740991);return x
def host(x):return string(x,r"(?=.{4,253}$)[a-z0-9](?:[a-z0-9-]{0,62})(?:\.[a-z0-9](?:[a-z0-9-]{0,62}))+")
def origin(x):
 req(type(x) is str);u=urllib.parse.urlsplit(x)
 req(u.scheme=="https" and not u.username and not u.password and u.port is None and not u.path and not u.query and not u.fragment and u.netloc==u.hostname)
 host(u.hostname);return x
def repo(x):return string(x,r"[A-Za-z0-9_.-]{1,100}/[A-Za-z0-9_.-]{1,100}")
def branch(x):return string(x,r"ci/[a-z0-9][a-z0-9-]{1,150}")
def record(x):
 keys(x,"run control trigger branch jobs")
 integer(x["run"]);commit(x["control"]);commit(x["trigger"]);branch(x["branch"])
 req(type(x["jobs"]) is dict and 1<=len(x["jobs"])<=32)
 for k,v in x["jobs"].items():string(k,r"[a-z_][a-z0-9_]{0,48}");integer(v)
 req(len(set(x["jobs"].values()))==len(x["jobs"]));return x
def validate(s):
 keys(s,"schema nonce project candidate previous fixtures cors history")
 req(s["schema"]==SCHEMA);n=sha(s["nonce"]);req(len(set(bytes.fromhex(n)))>=16)
 p=keys(s["project"],"project_id team_id project_name environment")
 ident(p["project_id"],"prj_");ident(p["team_id"],"team_");string(p["project_name"],r"[a-z0-9][a-z0-9-]{1,100}");req(p["environment"]=="production")
 c=keys(s["candidate"],"deployment_id host source_commit dist_commit index_sha256 wire_sha256 canonical_manifest_sha256 release_digest build_run full_run")
 ident(c["deployment_id"],"dpl_");host(c["host"]);req(c["host"].endswith(".vercel.app"))
 for k in ("source_commit","dist_commit"):commit(c[k])
 for k in ("index_sha256","wire_sha256","canonical_manifest_sha256","release_digest"):sha(c[k])
 for k in ("build_run","full_run"):integer(c[k])
 o=keys(s["previous"],"deployment_id host source_commit dist_commit index_sha256 wire_sha256 release_digest seam_sha256")
 ident(o["deployment_id"],"dpl_");host(o["host"]);req(o["host"].endswith(".vercel.app") and o["host"]!=c["host"] and o["deployment_id"]!=c["deployment_id"])
 for k in ("source_commit","dist_commit"):commit(o[k])
 for k in ("index_sha256","wire_sha256","release_digest","seam_sha256"):sha(o[k])
 f=keys(s["fixtures"],"source_repository prior_dist prior_source prior_index_sha256 prior_wire_sha256 historical_dist historical_source historical_index_sha256 historical_wire_sha256 rollback_dist notice_harness proof_ref historical_fixture subscribe_origin")
 repo(f["source_repository"]);origin(f["subscribe_origin"])
 for k in ("prior_dist","prior_source","historical_dist","historical_source","rollback_dist","notice_harness","proof_ref","historical_fixture"):commit(f[k])
 for k in ("prior_index_sha256","prior_wire_sha256","historical_index_sha256","historical_wire_sha256"):sha(f[k])
 req(f["rollback_dist"]==o["dist_commit"])
 cors=keys(s["cors"],"target_origin allowed_origins")
 origin(cors["target_origin"]);req(type(cors["allowed_origins"]) is list and len(cors["allowed_origins"])==2 and len(set(cors["allowed_origins"]))==2)
 for x in cors["allowed_origins"]:origin(x)
 req("https://"+o["host"] in cors["allowed_origins"] and cors["target_origin"] in cors["allowed_origins"])
 histories=keys(s["history"],"stage baseline revoke webkit_transport chromium_transport autofill_ab prior_preflight revoked_preflight")
 for k,x in histories.items():
  if k=="revoke":
   req(type(x) is dict and "previous_rule_sha256" in x);sha(x["previous_rule_sha256"]);record({a:b for a,b in x.items() if a!="previous_rule_sha256"})
  else:record(x)
 required_jobs={"stage":{"admission","stage"},"baseline":{"baseline"},"revoke":{"readback"},"webkit_transport":{"transport"},"chromium_transport":{"transport"},"autofill_ab":{"diagnostic"},"prior_preflight":{"preflight","admission","cleanup"},"revoked_preflight":{"preflight","admission","cleanup"}}
 req(all(set(histories[k]["jobs"])==v for k,v in required_jobs.items()))
 req(len({x["run"] for x in histories.values()})==len(histories))
 return s
def read_secret():
 raw=os.environ.get("HARK_IMMUTABLE_SCOPE_JSON","");expected=os.environ.get("HARK_IMMUTABLE_SCOPE_SHA256","")
 req(len(raw.encode("utf-8"))<=24576 and bool(raw));sha(expected)
 try:
  obj=json.loads(raw,object_pairs_hook=unique)
  validate(obj)
 except Exception:raise RuntimeError("Immutable scope malformed") from None
 req(DUMP(obj)==raw and SHA(obj)==expected)
 return obj,expected
def unique(pairs):
 out={}
 for k,v in pairs:req(k not in out);out[k]=v
 return out
def github_identity():
 ev=Path(os.environ["GITHUB_EVENT_PATH"]);req(ev.is_file() and ev.stat().st_size<=2*1024*1024)
 try:e=json.loads(ev.read_text())
 except Exception:raise RuntimeError("GitHub scope event malformed") from None
 r=e["repository"];owner=r["owner"];name=repo(os.environ["GITHUB_REPOSITORY"])
 rid=integer(int(os.environ["GITHUB_REPOSITORY_ID"]));oid=integer(int(os.environ["GITHUB_REPOSITORY_OWNER_ID"]))
 req(r["full_name"]==name and r["id"]==rid and owner["id"]==oid and owner["login"]==os.environ["GITHUB_REPOSITORY_OWNER"])
 req(e["sender"]["login"]==os.environ["GITHUB_ACTOR"]==os.environ["GITHUB_TRIGGERING_ACTOR"]==owner["login"])
 req(os.environ["GITHUB_EVENT_NAME"]=="push" and r["private"] is False and os.environ["RUNNER_ENVIRONMENT"]=="github-hosted")
 req(e["ref"]==os.environ["GITHUB_REF"] and e["after"]==os.environ["GITHUB_SHA"] and e["forced"] is False and e["created"] is False and e["deleted"] is False)
 return {"repo":name,"repo_id":str(rid),"owner_id":str(oid),"actor":owner["login"]}
def binding(scope_sha,identity,run,T,ref,workflow_ref,worker_ref):
 sha(scope_sha);integer(run);commit(T)
 req(type(ref) is str and ref.startswith("refs/heads/ci/") and ref[11:]==branch(ref[11:]))
 req(workflow_ref.startswith(identity["repo"]+"/.github/workflows/") and workflow_ref.endswith("@"+ref))
 req(worker_ref.startswith(identity["repo"]+"/.github/workflows/") and worker_ref.endswith("@"+ref))
 ctx={"scope_sha":scope_sha,"repository":identity["repo"],"repository_id":identity["repo_id"],"repository_owner_id":identity["owner_id"],"ref":ref,"workflow_ref":workflow_ref,"workflow_sha":T,"job_workflow_ref":worker_ref,"job_workflow_sha":T,"run_id":str(run),"run_attempt":"1","run_number":"1","event_name":"push","runner_environment":"github-hosted","ref_type":"branch"}
 audience="urn:immutable-preflight:"+SHA(ctx)
 return {"context":ctx,"audience":audience,"binding_sha":SHA({**ctx,"audience":audience})}
def mask(obj,derived=()):
 # Workflow commands are consumed by GitHub runner; first Secret-bearing step
 # only, after no-debug guard; no printing raw metadata as ordinary text.
 allowed=[]
 def walk(x):
  if type(x) is dict:
   for k,v in x.items():
    if k not in ("schema","environment"):walk(v)
  elif type(x) is list:
   for y in x:walk(y)
  elif type(x) is str and len(x)>=8:allowed.append(x)
  elif type(x) is int and x>=100000000:allowed.append(str(x))
 walk(obj);allowed.extend(derived)
 for v in sorted(set(allowed),key=len,reverse=True):
  req(type(v) is str and 8<=len(v)<=1024 and all(ord(c)>=33 and ord(c)<127 for c in v) and "%" not in v)
  print("::add-mask::"+v,flush=True)
def secure_write(p,obj):
 req(not p.exists() and not p.is_symlink() and p.parent.is_dir() and not p.parent.is_symlink())
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"w",encoding="utf-8") as f:f.write(DUMP(obj))
def load_runtime(path,expected):
 p=Path(path);req(p.is_file() and not p.is_symlink() and stat.S_IMODE(p.stat().st_mode)==0o600 and p.stat().st_size<=24576)
 try:s=json.loads(p.read_text(),object_pairs_hook=unique);validate(s)
 except Exception:raise RuntimeError("Immutable runtime scope malformed") from None
 req(SHA(s)==sha(expected));return s
def main():
 req(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("RUNNER_ENVIRONMENT")=="github-hosted" and os.environ.get("RUNNER_DEBUG","0")!="1")
 s,d=read_secret();i=github_identity();run=integer(int(os.environ["GITHUB_RUN_ID"]));T=commit(os.environ["GITHUB_SHA"])
 req(os.environ["GITHUB_RUN_ATTEMPT"]=="1" and os.environ["GITHUB_RUN_NUMBER"]=="1")
 wf=os.environ["GITHUB_WORKFLOW_REF"];ref=os.environ["GITHUB_REF"];req(wf.endswith(".yml@"+ref))
 worker=wf.replace(".yml@","-worker.yml@")
 b=binding(d,i,run,T,ref,wf,worker)
 mask(s,(b["audience"],"https://"+s["candidate"]["host"],"https://"+s["previous"]["host"]))
 p=Path(sys.argv[1]);req(p.parent==Path(os.environ["RUNNER_TEMP"]) and p.name.startswith("immutable-scope.") and p.name.endswith(".json"))
 secure_write(p,s);print("IMMUTABLE_SCOPE_READY digest_verified=1 context_verified=1 no_values=1",flush=True)
if __name__=="__main__":
 try:main()
 except Exception:print("IMMUTABLE_SCOPE_REJECTED no_values=1",flush=True);raise SystemExit(78)
