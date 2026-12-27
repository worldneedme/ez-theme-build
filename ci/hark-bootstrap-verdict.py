"""Exact two independent build outputs and encrypted artifact metadata only."""
import json,os,re,sys,urllib.request
def req(v):
 if not v:raise RuntimeError("bootstrap verdict rejected")
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
def get(path):
 repo=os.environ["GITHUB_REPOSITORY"];t=os.environ["GH_READ_TOKEN"];req(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo) and t and all("!"<=c<="~" for c in t))
 u="https://api.github.com/repos/"+repo+path
 q=urllib.request.Request(u,headers={"Authorization":"Bearer "+t,"Accept":"application/vnd.github+json"},method="GET")
 with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(q,timeout=25) as r:
  req(r.status==200 and r.geturl()==u);b=r.read(4*1024*1024+1)
 req(len(b)<=4*1024*1024);return json.loads(b)
def main():
 n=json.loads(os.environ["NEEDS_JSON"]);req(set(n)=={"preflight","build_a","build_b"} and all(z["result"]=="success" for z in n.values()))
 run=int(os.environ["GITHUB_RUN_ID"]);T=os.environ["GITHUB_SHA"];sd=os.environ["HARK_BOOTSTRAP_SCOPE_SHA256"];proofs=[];ids=[];digests=[]
 for arm in ("a","b"):
  o=n["build_"+arm]["outputs"];req(set(o)=={"proof","artifact_id","artifact_digest"})
  p=json.loads(o["proof"]);req(set(p)=={"arm","scope_sha","run","T","attempt","commitment","cipher_sha","cipher_bytes","files","wire_files","builds","production"})
  req((p["arm"],p["scope_sha"],p["run"],p["T"],p["attempt"],p["files"],p["wire_files"],p["builds"],p["production"])==(arm,sd,run,T,1,413,409,1,0))
  req(all(re.fullmatch(r"[a-f0-9]{64}",p[k]) for k in ("commitment","cipher_sha")) and type(p["cipher_bytes"]) is int and 128<p["cipher_bytes"]<=8192)
  req(o["artifact_id"].isdigit() and re.fullmatch(r"(?:sha256:)?[a-f0-9]{64}",o["artifact_digest"]))
  proofs.append(p);ids.append(int(o["artifact_id"]));digests.append(o["artifact_digest"].removeprefix("sha256:"))
 req(proofs[0]["commitment"]==proofs[1]["commitment"] and proofs[0]["cipher_sha"]!=proofs[1]["cipher_sha"] and len(set(ids))==len(set(digests))==2)
 item=get(f"/actions/runs/{run}")
 repo=os.environ["GITHUB_REPOSITORY"];rid=os.environ["GITHUB_REPOSITORY_ID"];oid=os.environ["GITHUB_REPOSITORY_OWNER_ID"];owner=os.environ["GITHUB_REPOSITORY_OWNER"]
 req(item["id"]==run and item["head_sha"]==T and item["head_branch"]=="ci/hark-full-bootstrap-20261228-r2" and item["event"]=="push" and item["run_attempt"]==item["run_number"]==1 and item["status"]=="in_progress")
 req(item["actor"]["login"]==item["triggering_actor"]["login"]==owner)
 for k in ("repository","head_repository"):
  q=item[k];req(q["full_name"]==repo and str(q["id"])==rid and str(q["owner"]["id"])==oid)
 jobs=get(f"/actions/runs/{run}/attempts/1/jobs?per_page=100")
 expected_jobs={"preflight","build_a / arm","build_b / arm","verdict"};req(jobs["total_count"]==4 and len(jobs["jobs"])==4)
 req({j["name"] for j in jobs["jobs"]}==expected_jobs and len({j["id"] for j in jobs["jobs"]})==4)
 for j in jobs["jobs"]:
  req(type(j["id"]) is int and j["id"]>0 and j["head_sha"]==T and j["run_id"]==run and j["run_attempt"]==1)
  req((j["status"],j["conclusion"])==(("in_progress",None) if j["name"]=="verdict" else ("completed","success")))
 r=get(f"/actions/runs/{run}/artifacts?per_page=100");req(r["total_count"]==2 and len(r["artifacts"])==2)
 by={a["id"]:a for a in r["artifacts"]};req(set(by)==set(ids))
 for i,arm in enumerate(("a","b")):
  a=by[ids[i]];req(a["name"]==f"bootstrap-{arm}-{run}-1" and a["expired"] is False and 128<a["size_in_bytes"]<=16384)
  req(a["digest"]=="sha256:"+digests[i])
 print("HARK_BOOTSTRAP_VERDICT "+json.dumps({"run":run,"T":T,"scope_sha":sd,"attempt":1,"arms":2,"files":413,"wire_files":409,"commitment":proofs[0]["commitment"],"commitment_equal":1,"artifact_count":2,"jobs_exact":4,"artifact_ids":ids,"cipher_sha":[p["cipher_sha"] for p in proofs],"raw_export":0,"deployment":0,"production":0},sort_keys=True,separators=(",",":")),flush=True)
if __name__=="__main__":
 try:main()
 except Exception:print("HARK_BOOTSTRAP_VERDICT result=fail no_values=1",flush=True);sys.exit(78)
