import copy,hashlib,json,os,re,subprocess,time,urllib.error,urllib.parse,urllib.request
assert __debug__
REPO="worldneedme/ez-theme-build"; PROJECT="prj_6IlDneXRlnw1PhhUpFJ9JHzgq0YS"; TEAM="team_roW16jzAbMJ9OtqETdQUYhKH"
CAND="dpl_4C4B6MqFG5nG5nJ6y9cbY4DdJR2j"; HOST="ez1105-hark-demo-oplh2rowy-tw02.vercel.app"; OLD="dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk"
SOURCE="de8a5faba80e11a6c713b44f7e5b1cfab2129603"; DIST="332022b3858d8c9b37f6ff85443a95e5d227ca7a"; INDEX="a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47"; WIRE="b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05"; RELEASE="75aaa1c6ad640fd351a48f2dacf9b8bb4e5cda37477d772f7bae5996f541af65"
R5=52006454433; R5T="1c52e00040367d7ddd62b1feab950746fac1c420"; R5C="1aadd5f9711abd90bd0c4b816680776dc8100759"
R5_BRANCH="ci/hark-demo-date-geometry-immutable-stage-20261227-r5"
ISSUER="https://token.actions.githubusercontent.com"; AUD="urn:worldneedme:ez-hark:dpl_4C4B6MqFG5nG5nJ6y9cbY4DdJR2j:r8"
CLOCK=lambda:time.time_ns()//1000000
DUMP=lambda v:json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
DIGEST=lambda v:hashlib.sha256(DUMP(v).encode("utf-8")).hexdigest()
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kw):return None
def gh_bearer():
 # Treat installation tokens as opaque; GitHub may change format or length.
 # Transport bound only, no token shape/prefix/meaning checks and no local JWT parse.
 # ASCII visible non-whitespace, no quote/backslash, CR/LF/control, to protect header syntax.
 t=os.environ.get("GH_READ_TOKEN","")
 assert 0<len(t)<=16384 and all(33<=ord(ch)<=126 and ch not in ('"',chr(92)) for ch in t),"GitHub generated Bearer is absent or not header-safe"
 return t
def get(base,path,header):
 url=base+path
 req=urllib.request.Request(url,headers={"Authorization":"Bearer "+(gh_bearer() if header=="GH_READ_TOKEN" else os.environ[header]),"Accept":"application/json","User-Agent":"hark-readonly-preflight"})
 try:
  with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(req,timeout=25) as r:
   assert r.status==200 and r.geturl()==url
   b=r.read(8*1024*1024+1);assert len(b)<=8*1024*1024
   return json.loads(b)
 except (urllib.error.URLError,TimeoutError,ValueError,OSError):
  raise RuntimeError("Pinned read-only API failed, no mutation permitted") from None
def gh(path):return get("https://api.github.com/repos/"+REPO,path,"GH_READ_TOKEN")
def vc(path):return get("https://api.vercel.com",path+"?"+urllib.parse.urlencode({"teamId":TEAM}),"VERCEL_TOKEN")
def logs(job):
 # GitHub's official logs endpoint redirects to signed HTTPS storage.
 # curl's --location (not --location-trusted) does not forward Authorization
 # to another origin. Supply header through stdin, not process arguments/log.
 t=gh_bearer()
 c=subprocess.run(["curl","--disable","--noproxy","*","--silent","--fail","--location","--proto","=https","--proto-redir","=https","--max-redirs","2","--max-time","40","--max-filesize","16777216","--header","@-",f"https://api.github.com/repos/{REPO}/actions/jobs/{job}/logs"],input='Authorization: Bearer '+t+'\nAccept: application/vnd.github+json\n',text=True,capture_output=True)
 assert c.returncode==0 and len(c.stdout.encode("utf-8"))<=16777216,"Pinned job logs unavailable"
 return [m.group(1) for line in c.stdout.splitlines() if (m:=re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z (.+)",line))]
def check_stage():
 a=gh(f"/actions/runs/{R5}")
 assert (a["id"],a["head_sha"],a["head_branch"],a["event"],a["status"],a["conclusion"],a["run_attempt"])==(R5,R5T,R5_BRANCH,"push","completed","success",1)
 assert a["repository"]["full_name"]==REPO and a["head_repository"]["full_name"]==REPO
 assert a["actor"]["login"]==a["triggering_actor"]["login"]=="worldneedme"
 c=gh("/commits/"+R5T)
 assert c["sha"]==R5T and [p["sha"] for p in c["parents"]]==[R5C] and [(f["filename"],f["status"]) for f in c["files"]]==[("ci/hark-demo-date-geometry-immutable-stage-20261227-r5.request","added")]
 j=gh(f"/actions/runs/{R5}/attempts/1/jobs?per_page=100")
 assert j["total_count"]==2 and len(j["jobs"])==2
 by={x["id"]:x for x in j["jobs"]};assert set(by)=={160798456993,160798610241}
 assert by[160798456993]["name"]=="admission" and by[160798610241]["name"]=="stage-candidate / Stage exact immutable candidate (no alias, no share)"
 assert all((x["status"],x["conclusion"],x["run_attempt"],x["head_sha"])==("completed","success",1,R5T) for x in by.values())
 steps={x["number"]:(x["name"],x["conclusion"]) for x in by[160798610241]["steps"]}
 assert steps[14]==("Stage immutable date geometry Hark candidate and verify exact files without assigning alias or creating access","success") and steps[15]==("Remove runner-only checkout and stage material","success")
 ls=logs(160798610241)
 expected={"T":R5T,"access_created":0,"alias_write":0,"attempt":1,"candidate_host":HOST,"candidate_id":CAND,"dist":DIST,"files":409,"index":INDEX,"live_verified":0,"manifest":WIRE,"old_alias_id":OLD,"production":0,"release":RELEASE,"release_eligible":0,"run":R5,"source":SOURCE}
 assert [json.loads(l[len("HARK_IMMUTABLE_STAGE_ONLY "):]) for l in ls if l.startswith("HARK_IMMUTABLE_STAGE_ONLY ")]==[expected]
 assert ls.count(f"VERCEL_FILE_TREE_MATCH deployment={CAND} files=409 inlined=0 recovered_bytes_verified=0 sha1=all-match api_src_prefix=normalized")==1
 assert ls.count("VERCEL_IMMUTABLE_ENTRY result=pass direct=0 protected_api=8 total=8 no_share=1")==1
 assert ls.count("HARK_IMMUTABLE_STAGE_CLEANUP result=pass alias_write=0 access_created=0 production=0")==1
 print("HARK_IMMUTABLE_PREFLIGHT_PRIOR_STAGE run=52006454433 exact_receipt=1 files=409 protected=8 live_verified=0 recreate=0",flush=True)
def check_current():
 for did,expected_id,meta in [(CAND,CAND,{"ezHarkRelease":RELEASE,"ezHarkSource":SOURCE,"ezHarkDist":DIST,"ezHarkManifest":WIRE,"ezHarkFullRun":"51990044053","ezHarkFullAttempt":"1"}),("ez1105-hark-demo.vercel.app",OLD,{"ezHarkRelease":"b589ac416bfb0d99e1678b9d975646bebc2f87032608e918b65e2ee0e14610ae","ezHarkSource":"7b7318f5debc84ae59ad3f319092f1d4b35aea87","ezHarkDist":"8fd68e2ed752ba9744f5d6f216b2040e9cef9a40","ezHarkManifest":"ad2f0a83509d8093aab85326de9eec431c235caa99f9c2571d2606ec2bd628bc"})]:
  d=vc("/v13/deployments/"+did); assert (d.get("id") or d.get("uid"))==expected_id and (d.get("projectId") or (d.get("project") or {}).get("id"))==PROJECT and d.get("target")=="production" and (d.get("readyState") or d.get("state"))=="READY" and all((d.get("meta") or {}).get(k)==v for k,v in meta.items())
  if expected_id==CAND:assert d.get("url")==HOST
 a=vc("/v2/deployments/"+CAND+"/aliases");assert a.get("aliases")==[]
 print("HARK_IMMUTABLE_PREFLIGHT_CURRENT candidate_exact=1 old_alias_exact=1 candidate_alias_count=0 provenance=1",flush=True)
WF="hark-demo-date-geometry-immutable-oidc-preflight-20261227-r8"
REF="refs/heads/ci/"+WF
WR=REPO+"/.github/workflows/"+WF+".yml@"+REF
JWR=REPO+"/.github/workflows/"+WF+"-worker.yml@"+REF
BASELINE_RUN=52010540179; BASELINE_T="abddda5fd57cfd039299cab7e0baea5503d41d23"
BASELINE_C="d3d7ec8e57232520e47ce2469aab9b6e364ac6c6"
BASELINE_BRANCH="ci/hark-demo-oidc-baseline-read-20261227-r1"
TRUST_PATH="/v1/projects/"+PROJECT+"/trusted-sources"
NULL_SHA=DIGEST(None)
def check_baseline_history():
 a=gh(f"/actions/runs/{BASELINE_RUN}")
 assert (a["id"],a["head_sha"],a["head_branch"],a["event"],a["status"],a["conclusion"],a["run_attempt"])==(BASELINE_RUN,BASELINE_T,BASELINE_BRANCH,"push","completed","success",1)
 assert a["repository"]["full_name"]==REPO and a["head_repository"]["full_name"]==REPO and a["actor"]["login"]==a["triggering_actor"]["login"]=="worldneedme"
 c=gh("/commits/"+BASELINE_T)
 assert c["sha"]==BASELINE_T and [p["sha"] for p in c["parents"]]==[BASELINE_C] and len(c["files"])==1 and c["files"][0]["status"]=="added"
 j=gh(f"/actions/runs/{BASELINE_RUN}/attempts/1/jobs?per_page=100")
 assert j["total_count"]==1 and len(j["jobs"])==1
 job=j["jobs"][0];assert (job["id"],job["name"],job["head_sha"],job["status"],job["conclusion"],job["run_attempt"])==(160811607497,"baseline",BASELINE_T,"completed","success",1)
 assert len([s for s in job["steps"] if s["name"]=="One native GET exact project and output only metadata" and s["conclusion"]=="success"])==1
 lines=logs(160811607497);p="HARK_DEMO_OIDC_BASELINE_METADATA "
 d=[json.loads(l[len(p):]) for l in lines if l.startswith(p)];assert len(d)==1
 d=d[0];assert d["method"]=="GET" and d["project_id_verified"] is True and d["team_id_verified"] is True and all(d[k]==0 for k in ("alias_write","deployment_write","production_write","settings_write"))
 assert d["trustedSources"]["present"] is False and d["trustedSources"]["type"]=="absent" and d["trustedSources"]["sha256"] is None
 assert d["ssoProtection"]["effective_enabled"] is True and d["ssoProtection"]["deploymentType"]["value"]=="all_except_custom_domains"
 assert lines.count("HARK_DEMO_OIDC_BASELINE result=pass requests=1 method=GET redirect=0 raw_body_logged=0 artifact=0 settings_write=0 production_write=0")==1
 print("HARK_IMMUTABLE_PREFLIGHT_BASELINE_HISTORY run=52010540179 native_absent=1 sso_exact=1 prior_settings_write=0",flush=True)
def project_trust(require_sso=True):
 p=vc("/v9/projects/"+PROJECT);assert p.get("id")==PROJECT and p.get("name")=="ez1105-hark-demo" and p.get("accountId")==TEAM
 s=p.get("ssoProtection");good=isinstance(s,dict) and s.get("enabled",True) is True and s.get("deploymentType")=="all_except_custom_domains"
 if require_sso:assert good
 return p,good
def dedicated_trust():
 a=vc(TRUST_PATH);assert isinstance(a,dict) and set(a)=={"trustedSources"};t=a["trustedSources"];assert t is None or isinstance(t,dict)
 return t
def blank_trust():
 p,good=project_trust();t=dedicated_trust()
 assert "trustedSources" not in p and t is None
 return True
def sole_rule(run,T):
 assert type(run) is int and run>0 and re.fullmatch("[0-9a-f]{40}",T)
 claims={k:[v] for k,v in {"aud":AUD,"repository":REPO,"repository_id":"1472863925","repository_owner_id":"32259095","ref":REF,"workflow_ref":WR,"workflow_sha":T,"event_name":"push","run_id":str(run),"run_attempt":"1","run_number":"1","runner_environment":"github-hosted","ref_type":"branch","job_workflow_ref":JWR,"job_workflow_sha":T}.items()}
 return {"oidcProviders":{ISSUER:[{"claims":claims,"to":{"slugs":["production"]}}]}}
def exact_active(run,T):
 expected=sole_rule(run,T);p,good=project_trust();t=dedicated_trust()
 assert p.get("trustedSources")==t==expected,"Trusted Sources exact sole rule mismatch; refuse all further product work"
 return DIGEST(expected)
def patch_trusted(value):
 # No other API write is implemented; callers verify exact baseline/current rule.
 url="https://api.vercel.com"+TRUST_PATH+"?"+urllib.parse.urlencode({"teamId":TEAM})
 req=urllib.request.Request(url,data=DUMP({"trustedSources":value}).encode(),method="PATCH",headers={"Authorization":"Bearer "+os.environ["VERCEL_TOKEN"],"Content-Type":"application/json","Accept":"application/json","User-Agent":"hark-approved-single-rule"})
 try:
  with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(req,timeout=25) as r:
   assert r.status==200 and r.geturl()==url
   b=r.read(1048577);assert len(b)<=1048576
   d=json.loads(b);assert isinstance(d,dict) and set(d)=={"trustedSources"}
   return d["trustedSources"]
 except Exception:
  # A failed transport or parse may still have committed the write. Do not retry.
  raise RuntimeError("Dedicated Trusted Sources PATCH outcome unconfirmed; independent exact cleanup required") from None
def proof(run,T,start,end,active):
 return {"run":run,"T":T,"attempt":1,"candidate_id":CAND,"candidate_host":HOST,"source":SOURCE,"dist":DIST,"manifest":WIRE,"index":INDEX,"stage_run":R5,"active_sha":active,"starts_ms":start,"tests_end_ms":start+4500000,"expires_ms":end,"alias_write":0,"recreate":0,"production":0}
def check_scope(min_remaining_ms,install_proof):
 run=int(os.environ["GITHUB_RUN_ID"]);T=os.environ["GITHUB_SHA"];start=install_proof["starts_ms"];end=install_proof["expires_ms"];now=CLOCK()
 assert type(start) is type(end) is int and 0<start<=now<start+4500000<end and end-start==5400000 and start+4500000-now>=min_remaining_ms
 active=exact_active(run,T)
 assert install_proof==proof(run,T,start,end,active)
 print("HARK_IMMUTABLE_PREFLIGHT_OIDC_SCOPE exact_rule=1 run_id_exact=1 sso_unchanged=1 expiry_ms="+str(end)+" alias_write=0",flush=True)
 return end
def install():
 run=int(os.environ["GITHUB_RUN_ID"]);T=os.environ["GITHUB_SHA"]
 assert os.environ["GITHUB_REF"]==REF and os.environ["GITHUB_WORKFLOW_REF"]==WR
 check_stage();check_baseline_history();check_current();blank_trust()
 # Re-read both baseline endpoints immediately before the sole PATCH.
 blank_trust()
 start=CLOCK();end=start+5400000;expected=sole_rule(run,T)
 print("HARK_IMMUTABLE_OIDC_INSTALL_ARMED "+DUMP({"run":run,"T":T,"starts_ms":start,"tests_end_ms":start+4500000,"expires_ms":end,"expected_sha":DIGEST(expected),"baseline_sha":NULL_SHA,"native_absent":1,"dedicated_null":1,"alias_write":0}),flush=True)
 reply=patch_trusted(expected)
 assert reply==expected,"Unexpected dedicated PATCH response, no candidate gate may start"
 active=exact_active(run,T);check_current()
 assert active==DIGEST(expected) and start+4500000-CLOCK()>=2700000
 p=proof(run,T,start,end,active)
 with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("proof="+DUMP(p)+"\n")
 print("HARK_IMMUTABLE_PREFLIGHT_ADMISSION "+DUMP(p),flush=True)
def install_window(run,T,expected):
 a=gh(f"/actions/runs/{run}/attempts/1/jobs?per_page=100")
 assert a["total_count"]<=100 and len(a["jobs"])==a["total_count"]
 jobs=[j for j in a["jobs"] if j["name"]=="admission"];assert len(jobs)==1
 j=jobs[0];assert (j["head_sha"],j["run_id"],j["run_attempt"],j["status"])==(T,run,1,"completed")
 rows=[json.loads(l[len("HARK_IMMUTABLE_OIDC_INSTALL_ARMED "):]) for l in logs(j["id"]) if l.startswith("HARK_IMMUTABLE_OIDC_INSTALL_ARMED ")]
 if not rows:return None
 assert len(rows)==1;q=rows[0];start=q["starts_ms"];end=q["expires_ms"]
 assert type(start) is type(end) is int and 0<start<=CLOCK() and end-start==5400000
 assert q=={"run":run,"T":T,"starts_ms":start,"tests_end_ms":start+4500000,"expires_ms":end,"expected_sha":DIGEST(expected),"baseline_sha":NULL_SHA,"native_absent":1,"dedicated_null":1,"alias_write":0}
 return (start,end)
def owned(value,expected):return value==expected or value=={**expected,"projects":{}}
def cleanup(run,T):
 # Cleanup is correct even if install was cancelled after a request reached Vercel,
 # before its response/output was recorded. Only the unique original run rule may be removed.
 expected=sole_rule(run,T)
 p,good=project_trust(require_sso=False);t=dedicated_trust()
 if t is None and "trustedSources" not in p:
  cleared=0
 else:
  assert p.get("trustedSources")==t and owned(t,expected),"Foreign, unknown normalization, or concurrent Trusted Sources changes: refuse clear"
  p2,good2=project_trust(require_sso=False);t2=dedicated_trust()
  assert p2.get("trustedSources")==t2==t and owned(t2,expected),"Trusted Sources changed before clear"
  try:
   reply=patch_trusted(None)
   assert reply is None
  except (RuntimeError,AssertionError):
   # Only confirm actual postcondition, never repeat a PATCH blindly.
   pass
  p3,good3=project_trust(require_sso=False);t3=dedicated_trust()
  assert t3 is None and "trustedSources" not in p3,"Revocation not confirmed; emergency operator needed"
  cleared=1
 pfinal,final_sso=project_trust(require_sso=False);assert "trustedSources" not in pfinal and dedicated_trust() is None
 print("HARK_IMMUTABLE_OIDC_REVOKED "+DUMP({"run":run,"T":T,"cleared":cleared,"dedicated_null":1,"native_absent":1,"sso_unchanged":int(final_sso),"alias_write":0}),flush=True)
 assert final_sso
 check_current()
 window=install_window(run,T,expected);done=CLOCK();deadline_verified=int(window is not None and done<=window[1]);
 p={"run":run,"T":T,"cleared":cleared,"already_absent":1-cleared,"dedicated_null":1,"native_absent":1,"baseline_sha":NULL_SHA,"sso_unchanged":1,"old_alias_unchanged":1,"alias_write":0,"production":0,"finished_ms":done,"deadline_verified":deadline_verified,"install_window_known":int(window is not None),"no_install_armed":int(window is None)}
 print("HARK_IMMUTABLE_OIDC_CLEANUP "+DUMP(p),flush=True)
 if os.environ.get("GITHUB_OUTPUT"):
  with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("proof="+DUMP(p)+"\n")
 assert deadline_verified or (not cleared and window is None),"Revocation verified but deadline receipt missing or late"
 return p
def main():
 assert os.environ["GITHUB_ACTIONS"]=="true" and os.environ["RUNNER_ENVIRONMENT"]=="github-hosted" and os.environ["GITHUB_RUN_ATTEMPT"]=="1" and os.environ["GITHUB_RUN_NUMBER"]=="1"
 assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REPOSITORY_ID"]=="1472863925"
 import sys
 if sys.argv[1:]==["install"]:install()
 elif sys.argv[1:]==["cleanup"]:
  assert os.environ["GITHUB_REF"]==REF and os.environ["GITHUB_WORKFLOW_REF"]==WR
  cleanup(int(os.environ["GITHUB_RUN_ID"]),os.environ["GITHUB_SHA"])
 else:raise AssertionError("exact install/cleanup mode required")
if __name__=="__main__":main()
