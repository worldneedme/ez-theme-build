"""Exact noncredential bootstrap-v1 schema; recipient is public key only."""
import hashlib,json,os,re,stat,sys
from pathlib import Path
DUMP=lambda x:json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
SHA=lambda x:hashlib.sha256(DUMP(x).encode()).hexdigest()
BLOBS={"topbar":"src/views/layout/MainBoard.vue","carousel":"src/views/docs/DocDetail.vue","geometry_calendar":"src/components/common/WinterCardSnow.vue","entry":"index.html","landing":"public/landing01.html","pointer":"public/seasonal-pointer-20261210-demo-overlap-r7.js","dashboard":"src/views/dashboard/Dashboard.vue"}
def req(v):
 if not v:raise RuntimeError("bootstrap scope rejected")
def unique(pairs):
 out={}
 for k,v in pairs:req(k not in out);out[k]=v
 return out
def fmt(x,p):req(type(x) is str and re.fullmatch(p,x) is not None);return x
def sha(x):return fmt(x,r"[a-f0-9]{64}")
def commit(x):return fmt(x,r"[a-f0-9]{40}")
def exact(x,k):req(type(x) is dict and set(x)==set(k.split()));return x
def validate(x):
 exact(x,"schema nonce salt source_repository candidate_source candidate_parent previous_source proof_ref proof_manifest_sha256 blobs recipient recipient_sha256")
 req(x["schema"]=="bootstrap-v1")
 for k in ("nonce","salt"):req(len(set(bytes.fromhex(sha(x[k]))))>=16)
 req(x["nonce"]!=x["salt"])
 fmt(x["source_repository"],r"[A-Za-z0-9_.-]{1,100}/[A-Za-z0-9_.-]{1,100}")
 for k in ("candidate_source","candidate_parent","previous_source","proof_ref"):commit(x[k])
 req(len({x[k] for k in ("candidate_source","candidate_parent","previous_source")})==3)
 sha(x["proof_manifest_sha256"]);b=exact(x["blobs"]," ".join(BLOBS));[commit(v) for v in b.values()]
 fmt(x["recipient"],r"age1[0-9a-z]{58}");sha(x["recipient_sha256"])
 req(hashlib.sha256((x["recipient"]+"\n").encode()).hexdigest()==x["recipient_sha256"])
 return x
def load(p,d):
 p=Path(p);req(p.is_file() and not p.is_symlink() and stat.S_IMODE(p.stat().st_mode)==0o600 and 0<p.stat().st_size<=8192)
 x=validate(json.loads(p.read_text(),object_pairs_hook=unique));req(SHA(x)==sha(d));return x
def main():
 req(os.environ["GITHUB_ACTIONS"]=="true" and os.environ["RUNNER_ENVIRONMENT"]=="github-hosted" and os.environ["GITHUB_RUN_ATTEMPT"]=="1" and os.environ["GITHUB_RUN_NUMBER"]=="1")
 raw=os.environ.get("HARK_BOOTSTRAP_SCOPE_JSON","");d=sha(os.environ["HARK_BOOTSTRAP_SCOPE_SHA256"]);req(0<len(raw.encode())<=8192)
 x=validate(json.loads(raw,object_pairs_hook=unique));req(DUMP(x)==raw and SHA(x)==d)
 vals=[v for v in x.values() if type(v) is str and v not in ("bootstrap-v1",d)]+list(x["blobs"].values())
 for q in sorted(set(vals),key=len,reverse=True):req(8<=len(q)<=1024 and "%" not in q);print("::add-mask::"+q,flush=True)
 p=Path(os.environ["RUNNER_TEMP"])/"hark-bootstrap-scope.json"
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"w") as f:f.write(raw)
 print("HARK_BOOTSTRAP_SCOPE result=pass canonical=1 no_values=1",flush=True)
if __name__=="__main__":
 try:main()
 except Exception:print("HARK_BOOTSTRAP_SCOPE result=fail no_values=1",flush=True);sys.exit(78)
