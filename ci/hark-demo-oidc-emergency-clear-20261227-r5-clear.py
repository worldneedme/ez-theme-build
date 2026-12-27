"""Fallback only. Reuse the immutable original main T cleanup implementation."""
import datetime
import json
import os
from pathlib import Path
import re
import runpy
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

REPO="worldneedme/ez-theme-build"
MAIN_BRANCH="ci/hark-demo-date-geometry-immutable-oidc-preflight-20261227-r9"
MAIN_WORKFLOW="hark-demo-date-geometry-immutable-oidc-preflight-20261227-r9.yml"
MAIN_MARKER="ci/hark-demo-date-geometry-immutable-oidc-preflight-20261227-r9.request"
MAIN_T="24c3e142c1a287e1e5878953fbe8992ee717152c"
MAIN_C="6e28330f75396cd5491b978ecbabc758eead1af8"
MARKER=Path("ci/hark-demo-oidc-emergency-clear-20261227-r5.request")
READER=Path("ci/hark-demo-date-geometry-immutable-oidc-preflight-20261227-r9-admit.py")
GITHUB_API="https://api.github.com/repos/"+REPO
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def gh(path):
    token=os.environ.get("GH_READ_TOKEN")
    # GitHub installation tokens are opaque (stateless tokens may be >520 bytes).
    # Only prevent control/whitespace header injection; do not parse or size-check.
    assert token and all("!" <= c <= "~" for c in token)
    url=GITHUB_API+path
    req=urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","User-Agent":"hark-exact-emergency-cleanup"},method="GET")
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ssl.create_default_context()),NoRedirect())
    with opener.open(req,timeout=25) as r:
        assert r.status==200 and r.geturl()==url
        data=r.read(8*1024*1024+1)
    assert len(data)<=8*1024*1024
    return json.loads(data)

def stamp(s):
    return datetime.datetime.fromisoformat(s.replace("Z","+00:00")).timestamp()

def main():
    lines=MARKER.read_text(encoding="utf-8").splitlines()
    assert len(lines)==4
    main_t=lines[2].removeprefix("main_trigger=")
    assert main_t==MAIN_T
    assert lines[3]=="main_branch="+MAIN_BRANCH
    q=urllib.parse.urlencode({"branch":MAIN_BRANCH,"event":"push","head_sha":main_t,"per_page":"100"})
    response=gh("/actions/workflows/"+MAIN_WORKFLOW+"/runs?"+q)
    assert response["total_count"]==1 and len(response["workflow_runs"])==1
    one=response["workflow_runs"][0]; run=one["id"]
    assert type(run) is int and run>0 and run!=int(os.environ["GITHUB_RUN_ID"])
    assert one["head_sha"]==main_t and one["head_branch"]==MAIN_BRANCH and one["event"]=="push" and one["run_attempt"]==1 and one["run_number"]==1
    assert one["repository"]["full_name"]==one["head_repository"]["full_name"]==REPO
    assert str(one["repository"]["id"])=="1472863925" and str(one["head_repository"]["id"])=="1472863925"
    assert one["actor"]["login"]==one["triggering_actor"]["login"]=="worldneedme"
    item=gh("/actions/runs/"+str(run))
    assert item["id"]==run and item["head_sha"]==main_t and item["head_branch"]==MAIN_BRANCH and item["event"]=="push" and item["run_attempt"]==1 and item["run_number"]==1
    assert item["repository"]["full_name"]==item["head_repository"]["full_name"]==REPO
    assert item["actor"]["login"]==item["triggering_actor"]["login"]=="worldneedme"
    # Complete run permits fallback immediately; otherwise only at 70 min,
    # and never race the installation job. Shared job concurrency serializes
    # admission/normal cleanup/emergency. Late revocation must remain possible.
    elapsed=time.time()-stamp(item["run_started_at"])
    assert elapsed>=0
    assert item["status"]=="completed" or elapsed>=70*60
    jobs=gh("/actions/runs/"+str(run)+"/attempts/1/jobs?per_page=100")
    assert jobs["total_count"]==len(jobs["jobs"])
    admission=[j for j in jobs["jobs"] if j["name"]=="admission"]
    assert len(admission)==1 and admission[0]["status"]=="completed"
    assert admission[0]["run_attempt"]==1 and admission[0]["head_sha"]==main_t
    # Confirm original one-marker trigger rather than accepting any head
    # which might share the branch name.
    commit=gh("/commits/"+main_t)
    assert commit["sha"]==main_t and [p["sha"] for p in commit["parents"]]==[MAIN_C]
    assert [(f["filename"],f["status"]) for f in commit["files"]]==[(MAIN_MARKER,"added")]
    # Reuse the very same cleanup code as the main trigger tree; the shell
    # guard has proved the emergency control added only these three files.
    m=runpy.run_path(str(READER))
    print("HARK_DEMO_OIDC_EMERGENCY_ADMISSION result=pass main_run="+str(run)+" original_trigger="+main_t+" exact_terminal_install=1",flush=True)
    m["cleanup"](run,main_t)
    print("HARK_DEMO_OIDC_EMERGENCY result=pass exact_cleanup_only=1 alias_write=0 production=0",flush=True)
    return 0

if __name__=="__main__":
    try:
        sys.exit(main())
    except Exception:
        print("HARK_DEMO_OIDC_EMERGENCY result=fail phase=original_run_or_exact_cleanup no_raw_error=1",flush=True)
        sys.exit(78)
