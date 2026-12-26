import copy,hashlib,json,os,re,subprocess,time,urllib.error,urllib.parse,urllib.request
assert __debug__
REPO="worldneedme/ez-theme-build"; PROJECT="prj_6IlDneXRlnw1PhhUpFJ9JHzgq0YS"; TEAM="team_roW16jzAbMJ9OtqETdQUYhKH"
CAND="dpl_4C4B6MqFG5nG5nJ6y9cbY4DdJR2j"; HOST="ez1105-hark-demo-oplh2rowy-tw02.vercel.app"; OLD="dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk"
SOURCE="de8a5faba80e11a6c713b44f7e5b1cfab2129603"; DIST="332022b3858d8c9b37f6ff85443a95e5d227ca7a"; INDEX="a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47"; WIRE="b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05"; RELEASE="75aaa1c6ad640fd351a48f2dacf9b8bb4e5cda37477d772f7bae5996f541af65"
R5=52006454433; R5T="1c52e00040367d7ddd62b1feab950746fac1c420"; R5C="1aadd5f9711abd90bd0c4b816680776dc8100759"
R5_BRANCH="ci/hark-demo-date-geometry-immutable-stage-20261227-r5"
ISSUER="https://token.actions.githubusercontent.com"; AUD="urn:worldneedme:ez-hark:dpl_4C4B6MqFG5nG5nJ6y9cbY4DdJR2j:r6"
CLOCK=lambda:time.time_ns()//1000000
DUMP=lambda v:json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
DIGEST=lambda v:hashlib.sha256(DUMP(v).encode("utf-8")).hexdigest()
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kw):return None
def get(base,path,header):
 url=base+path
 req=urllib.request.Request(url,headers={"Authorization":"Bearer "+os.environ[header],"Accept":"application/json","User-Agent":"hark-readonly-preflight"})
 try:
  with urllib.request.build_opener(NoRedirect()).open(req,timeout=25) as r:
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
 t=os.environ["GH_READ_TOKEN"];assert re.fullmatch(r"[A-Za-z0-9_.-]{16,256}",t)
 c=subprocess.run(["curl","--silent","--fail","--location","--proto","=https","--proto-redir","=https","--max-redirs","2","--max-time","40","--max-filesize","16777216","--config","-",f"https://api.github.com/repos/{REPO}/actions/jobs/{job}/logs"],input='header = "Authorization: Bearer '+t+'"\nheader = "Accept: application/vnd.github+json"\n',text=True,capture_output=True)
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
def check_scope(min_remaining_ms):
 start=int(os.environ["OIDC_WINDOW_START_MS"]);end=int(os.environ["OIDC_WINDOW_END_MS"]);now=CLOCK()
 assert 0<start<=now<end and end-start<=5400000 and end-now>=min_remaining_ms
 old=os.environ["OIDC_BASELINE_SHA256"];new=os.environ["OIDC_ACTIVE_SHA256"]
 assert re.fullmatch("[0-9a-f]{64}",old) and re.fullmatch("[0-9a-f]{64}",new) and old!=new
 p=vc("/v9/projects/"+PROJECT);assert p.get("id")==PROJECT and p.get("name")=="ez1105-hark-demo"
 s=p.get("ssoProtection");assert isinstance(s,dict) and s.get("enabled",True) is True and s.get("deploymentType")=="all_except_custom_domains"
 a=p.get("trustedSources");assert isinstance(a,dict) and DIGEST(a)==new
 # A full-state hash and reversible single rule delta protect original maps.
 providers=a.get("oidcProviders");assert isinstance(providers,dict)
 rules=providers.get(ISSUER);assert isinstance(rules,list)
 wanted={k:[v] for k,v in {"aud":AUD,"repository":REPO,"repository_id":"1472863925","repository_owner_id":"32259095","ref":os.environ["GITHUB_REF"],"workflow_ref":os.environ["GITHUB_WORKFLOW_REF"],"workflow_sha":os.environ["GITHUB_SHA"],"event_name":"push","run_attempt":"1","run_number":"1","runner_environment":"github-hosted","ref_type":"branch","job_workflow_ref":REPO+"/.github/workflows/hark-demo-date-geometry-immutable-oidc-preflight-20261227-r6-worker.yml@"+os.environ["GITHUB_REF"],"job_workflow_sha":os.environ["GITHUB_SHA"]}.items()}
 m=[i for i,r in enumerate(rules) if isinstance(r,dict) and r.get("claims")==wanted and r.get("to")=={"slugs":["production"]}]
 assert len(m)==1,"No exact one-shot OIDC scope"
 b=copy.deepcopy(a);del b["oidcProviders"][ISSUER][m[0]]
 opts=[b]
 if not b["oidcProviders"][ISSUER]:
  c=copy.deepcopy(b);del c["oidcProviders"][ISSUER];opts.append(c)
 assert sum(DIGEST(x)==old for x in opts)==1,"Existing Trusted Sources map mismatch, no action"
 print("HARK_IMMUTABLE_PREFLIGHT_OIDC_SCOPE exact_rule=1 existing_maps_preserved=1 sso_unchanged=1 expiry_ms="+str(end)+" alias_write=0",flush=True)
 return end
def main():
 assert os.environ["GITHUB_ACTIONS"]=="true" and os.environ["RUNNER_ENVIRONMENT"]=="github-hosted" and os.environ["GITHUB_RUN_ATTEMPT"]=="1" and os.environ["GITHUB_RUN_NUMBER"]=="1"
 assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REPOSITORY_ID"]=="1472863925"
 check_stage();check_current();end=check_scope(2700000)
 p={"run":int(os.environ["GITHUB_RUN_ID"]),"T":os.environ["GITHUB_SHA"],"attempt":1,"candidate_id":CAND,"candidate_host":HOST,"source":SOURCE,"dist":DIST,"manifest":WIRE,"index":INDEX,"stage_run":R5,"active_sha":os.environ["OIDC_ACTIVE_SHA256"],"expires_ms":end,"alias_write":0,"recreate":0,"production":0}
 with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("proof="+DUMP(p)+"\n")
 print("HARK_IMMUTABLE_PREFLIGHT_ADMISSION "+DUMP(p),flush=True)
if __name__=="__main__":main()
