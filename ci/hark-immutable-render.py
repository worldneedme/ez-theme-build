"""Render typed config placeholders in reviewed public generic test templates.
The public template is logic; the scope contributes only strictly lexical metadata.
"""
from pathlib import Path
import os,re,runpy,subprocess,sys,stat
S=runpy.run_path(str(Path(__file__).resolve().with_name("hark-immutable-scope.py")))
req=S["req"]
def values(scope,sd,identity,b):
 p,c,o,f,co,h=(scope[k] for k in ("project","candidate","previous","fixtures","cors","history"))
 out={
 "PROJECT_ID":p["project_id"],"TEAM_ID":p["team_id"],"PROJECT_NAME":p["project_name"],
 "CANDIDATE_ID":c["deployment_id"],"CANDIDATE_HOST":c["host"],"CANDIDATE_SOURCE":c["source_commit"],"CANDIDATE_DIST":c["dist_commit"],"CANDIDATE_INDEX":c["index_sha256"],"CANDIDATE_WIRE":c["wire_sha256"],"CANDIDATE_MANIFEST":c["canonical_manifest_sha256"],"CANDIDATE_RELEASE":c["release_digest"],"CANDIDATE_BUILD_RUN":str(c["build_run"]),"CANDIDATE_FULL_RUN":str(c["full_run"]),
 "PREVIOUS_ID":o["deployment_id"],"PREVIOUS_HOST":o["host"],"PREVIOUS_SOURCE":o["source_commit"],"PREVIOUS_DIST":o["dist_commit"],"PREVIOUS_INDEX":o["index_sha256"],"PREVIOUS_WIRE":o["wire_sha256"],"PREVIOUS_RELEASE":o["release_digest"],"PREVIOUS_SEAM":o["seam_sha256"],
 "SOURCE_REPOSITORY":f["source_repository"],"PRIOR_DIST_REF":f["prior_dist"],"PRIOR_SOURCE":f["prior_source"],"PRIOR_INDEX":f["prior_index_sha256"],"PRIOR_WIRE":f["prior_wire_sha256"],"HISTORICAL_DIST_REF":f["historical_dist"],"HISTORICAL_SOURCE":f["historical_source"],"HISTORICAL_INDEX":f["historical_index_sha256"],"HISTORICAL_WIRE":f["historical_wire_sha256"],"ROLLBACK_DIST_REF":f["rollback_dist"],"NOTICE_HARNESS_REF":f["notice_harness"],"PROOF_REF":f["proof_ref"],"HISTORICAL_FIXTURE_REF":f["historical_fixture"],"FIXTURE_SUBSCRIBE_ORIGIN":f["subscribe_origin"],
 "CORS_TARGET_ORIGIN":co["target_origin"],"CORS_TARGET_HOST":co["target_origin"].split("://",1)[1],"CORS_FIXED_ORIGIN":"https://"+o["host"],"HISTORY_REVOKE_PREVIOUS_RULE":h["revoke"]["previous_rule_sha256"],
 "CURRENT_REPO":identity["repo"],"CURRENT_REPO_ID":identity["repo_id"],"CURRENT_OWNER_ID":identity["owner_id"],"CURRENT_ACTOR":identity["actor"],
 "SCOPE_SHA":sd,"BINDING_SHA":b["binding_sha"],"AUDIENCE":b["audience"],
 }
 for k,r in h.items():
  prefix="HISTORY_"+k.upper()
  for name in ("run","control","trigger","branch"):out[prefix+"_"+name.upper()]=str(r[name])
  for name,job in r["jobs"].items():out[prefix+"_JOB_"+name.upper()]=str(job)
 for k,v in out.items():
  req(re.fullmatch("[A-Z0-9_]+",k) is not None and type(v) is str and 1<=len(v)<=1024 and re.fullmatch(r"[A-Za-z0-9_./:@-]+",v) is not None)
 return out
def render(text,v):
 used=set(re.findall(r"@@([A-Z0-9_]+)@@",text));req(used<=v.keys())
 out=re.sub(r"@@([A-Z0-9_]+)@@",lambda m:v[m.group(1)],text)
 req("@@" not in out);return out
def main():
 root=Path(os.environ["GITHUB_WORKSPACE"])/"v2-control";p=Path(os.environ["HARK_SCOPE_RUNTIME_FILE"]);sd=os.environ["HARK_IMMUTABLE_SCOPE_SHA256"]
 s=S["load_runtime"](p,sd);i=S["github_identity"]();ref=os.environ["GITHUB_REF"];wf=os.environ["GITHUB_WORKFLOW_REF"];worker=wf.replace(".yml@","-worker.yml@")
 b=S["binding"](sd,i,int(os.environ["GITHUB_RUN_ID"]),os.environ["GITHUB_SHA"],ref,wf,worker);v=values(s,sd,i,b)
 # Only an exact reviewed template under this control tree, never a private script.
 rel=sys.argv[1];req(re.fullmatch(r"ci/immutable-templates/[a-z0-9_.-]+\.template",rel) is not None)
 source=root/rel;req(source.is_file() and not source.is_symlink() and source.stat().st_size<=2*1024*1024)
 expected=subprocess.check_output(["git","-C",str(root),"show","HEAD:"+rel],stderr=subprocess.DEVNULL);req(source.read_bytes()==expected)
 text=expected.decode("utf-8");result=render(text,v);dest=Path(sys.argv[2]);t=Path(os.environ["RUNNER_TEMP"])
 req(dest.parent==t/"immutable-rendered-gates" and dest.name==Path(rel).name.removesuffix(".template") and dest.parent.is_dir() and not dest.parent.is_symlink() and not dest.exists() and not dest.is_symlink())
 fd=os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"w",encoding="utf-8") as f:f.write(result)
 print("IMMUTABLE_TEMPLATE_RENDER exact_public_template=1 typed_scope=1 no_values=1",flush=True)
if __name__=="__main__":
 try:main()
 except Exception:print("IMMUTABLE_TEMPLATE_REJECTED no_values=1",flush=True);raise SystemExit(78)
