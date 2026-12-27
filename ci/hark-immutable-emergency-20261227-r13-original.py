"""One exact original run; GitHub reads only. Never log identifiers or raw data."""
import datetime,json,os,re,ssl,sys,time,urllib.request,urllib.parse,subprocess
from pathlib import Path
MARKER=Path("ci/hark-immutable-emergency-20261227-r13.request")
MAIN_BRANCH="ci/hark-immutable-preflight-20261227-r13"
MAIN_WORKFLOW="hark-immutable-preflight-20261227-r13.yml"
MAIN_MARKER="ci/hark-immutable-preflight-20261227-r13.request"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def digest_pin(s,n): return type(s) is str and bool(re.fullmatch("[0-9a-f]{"+str(n)+"}",s))
def identity():
    event=json.load(open(os.environ["GITHUB_EVENT_PATH"],encoding="utf-8"))
    r=event["repository"];o=r["owner"]
    repo=os.environ["GITHUB_REPOSITORY"];rid=os.environ["GITHUB_REPOSITORY_ID"];oid=os.environ["GITHUB_REPOSITORY_OWNER_ID"];owner=os.environ["GITHUB_REPOSITORY_OWNER"]
    assert re.fullmatch("[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo)
    assert rid.isdecimal() and oid.isdecimal()
    assert r["full_name"]==repo and str(r["id"])==rid and str(o["id"])==oid and o["login"]==owner==os.environ["GITHUB_ACTOR"]==event["sender"]["login"]
    assert repo.split("/")[0]==owner and r["private"] is False
    return repo,rid,oid,owner
def gh(repo,path):
    token=os.environ.get("GH_READ_TOKEN")
    assert token and len(token)<=16384 and all("!"<=c<="~" and c not in ('"',chr(92)) for c in token)
    url="https://api.github.com/repos/"+repo+path
    req=urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","User-Agent":"hark-emergency-original-run"},method="GET")
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ssl.create_default_context()),NoRedirect())
    with opener.open(req,timeout=25) as r:
        assert r.status==200 and r.geturl()==url
        data=r.read(8*1024*1024+1)
    assert len(data)<=8*1024*1024
    return json.loads(data)
def stamp(s):return datetime.datetime.fromisoformat(s.replace("Z","+00:00")).timestamp()
def main():
    repo,rid,oid,owner=identity()
    lines=MARKER.read_text(encoding="utf-8").splitlines()
    assert len(lines)==4 and lines[0]=="operation=authorized_cleanup_only"
    main_t=lines[2].removeprefix("main_trigger=")
    assert main_t=="0abeb25f3e2e19f9094234aa754b211da3801e50"
    scope_sha=lines[3].removeprefix("scope_sha=")
    assert digest_pin(scope_sha,64)
    expected_main_marker=("operation=one-shot-preflight\nscope_sha256="+scope_sha+"\n").encode()
    assert subprocess.check_output(["git","show",main_t+":"+MAIN_MARKER],stderr=subprocess.DEVNULL)==expected_main_marker
    q=urllib.parse.urlencode({"branch":MAIN_BRANCH,"event":"push","head_sha":main_t,"per_page":"100"})
    response=gh(repo,"/actions/workflows/"+MAIN_WORKFLOW+"/runs?"+q)
    assert response["total_count"]==1 and len(response["workflow_runs"])==1
    one=response["workflow_runs"][0];run=one["id"]
    assert type(run) is int and run>0 and run!=int(os.environ["GITHUB_RUN_ID"])
    item=gh(repo,"/actions/runs/"+str(run))
    for r in (one,item):
        assert r["id"]==run and r["head_sha"]==main_t and r["head_branch"]==MAIN_BRANCH and r["event"]=="push" and r["run_attempt"]==1 and r["run_number"]==1
        for key in ("repository","head_repository"):
            x=r[key]
            assert x["full_name"]==repo and str(x["id"])==rid and str(x["owner"]["id"])==oid
        assert r["actor"]["login"]==r["triggering_actor"]["login"]==owner
    elapsed=time.time()-stamp(item["run_started_at"])
    assert elapsed>=0
    assert item["status"]=="completed" or elapsed>=70*60
    jobs=gh(repo,"/actions/runs/"+str(run)+"/attempts/1/jobs?per_page=100")
    assert jobs["total_count"]==len(jobs["jobs"])
    preflight=[j for j in jobs["jobs"] if j["name"]=="preflight"]
    assert len(preflight)==1 and preflight[0]["status"]=="completed" and preflight[0]["conclusion"]=="success" and preflight[0]["run_attempt"]==1 and preflight[0]["head_sha"]==main_t and preflight[0]["run_id"]==run
    admission=[j for j in jobs["jobs"] if j["name"]=="admission"]
    assert len(admission)==1 and admission[0]["status"]=="completed"
    assert admission[0]["run_attempt"]==1 and admission[0]["head_sha"]==main_t and admission[0]["run_id"]==run
    commit=gh(repo,"/commits/"+main_t)
    main_c=subprocess.check_output(["git","show","-s","--format=%P",main_t],stderr=subprocess.DEVNULL,text=True).strip()
    assert main_c=="8d2cb14019d3604a70f7a81b6ed656baab21294f" and commit["sha"]==main_t and [p["sha"] for p in commit["parents"]]==[main_c] and [(f["filename"],f["status"]) for f in commit["files"]]==[(MAIN_MARKER,"added")]
    with open(os.environ["GITHUB_OUTPUT"],"a",encoding="utf-8") as out:
        out.write("original_run="+str(run)+"\noriginal_t="+main_t+"\n")
    print("HARK_IMMUTABLE_EMERGENCY_ORIGINAL result=pass unique_main=1 exact_run=1 admission_terminal=1 time_gate=1 writes=0",flush=True)
    return 0
if __name__=="__main__":
    try:sys.exit(main())
    except Exception:
        print("HARK_IMMUTABLE_EMERGENCY_ORIGINAL result=fail phase=exact_original_or_eligibility no_raw_error=1",flush=True)
        sys.exit(78)
