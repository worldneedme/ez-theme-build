"""Read-only metadata for the exact authorized R8 temporary Trusted Sources rule.
No project/body values or token are logged; no other endpoint or write exists.
"""
import hashlib,json,os,re,ssl,sys,time,urllib.error,urllib.request
P="prj_6IlDneXRlnw1PhhUpFJ9JHzgq0YS"
TEAM="team_roW16jzAbMJ9OtqETdQUYhKH"
BASE="https://api.vercel.com"
NATIVE="/v9/projects/"+P
DEDICATED="/v1/projects/"+P+"/trusted-sources"
REPO="worldneedme/ez-theme-build"
STEM="hark-demo-date-geometry-immutable-oidc-preflight-20261227-r8"
REF="refs/heads/ci/"+STEM
RUN=52014596190
T="b91d7ffef5ac770411611b3b3194044f9d3827cb"
ISSUER="https://token.actions.githubusercontent.com"
AUD="urn:worldneedme:ez-hark:dpl_4C4B6MqFG5nG5nJ6y9cbY4DdJR2j:r8"
EXPECT_SHA="35c7b72b7aa75960b31e7a0fedb9588badefd6f272d4b74777ebc2f3047bcbf9"
MISSING=object()
ALLOWED={"projects","oidcProviders","enableVercelCiSameRepository"}
DUMP=lambda o:json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
DIGEST=lambda o:hashlib.sha256(DUMP(o).encode("utf-8")).hexdigest()
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kw):return None
def unique(pairs):
    o={}
    for k,v in pairs:
        if k in o:raise ValueError("duplicate")
        o[k]=v
    return o
def reject_constant(_):raise ValueError("invalid")
def get(path):
    assert path in (NATIVE,DEDICATED)
    token=os.environ.get("VERCEL_TOKEN")
    assert token and all("!"<=c<="~" for c in token)
    url=BASE+path+"?teamId="+TEAM
    req=urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/json",
      "Cache-Control":"no-cache","Pragma":"no-cache","User-Agent":"hark-revocation-readback-only"},method="GET")
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ssl.create_default_context()),NoRedirect())
    with opener.open(req,timeout=25) as res:
        assert res.status==200 and res.geturl()==url
        cache=res.headers.get("x-vercel-cache","").upper()
        age=res.headers.get("age","")
        h={"cache":cache if cache in ("HIT","MISS","STALE","BYPASS","REVALIDATED","PRERENDER") else None,
            "age":int(age) if re.fullmatch(r"[0-9]{1,12}",age) else None}
        data=res.read(16*1024*1024+1)
    assert len(data)<=16*1024*1024
    return json.loads(data.decode("utf-8"),object_pairs_hook=unique,parse_constant=reject_constant),h
def kind(x):
    if x is MISSING:return "absent"
    if x is None:return "null"
    if type(x) is dict:return "object"
    if type(x) is list:return "array"
    if type(x) is bool:return "boolean"
    if type(x) is str:return "string"
    return "number"
def member(x,k):return x.get(k,MISSING) if type(x) is dict else MISSING
def counts(x):
    return {"type":kind(x),"count":len(x) if type(x) in (list,dict) else None}
def count_rules(v):
    if type(v) not in (list,dict):return None
    entries=v.values() if type(v) is dict else v
    count=unknown=0
    for e in entries:
        if type(e) is list:count+=len(e)
        elif type(e) is dict and type(e.get("rules")) in (list,dict):count+=len(e["rules"])
        else:unknown+=1
    return {"count":count if unknown==0 else None,"unknown_shapes":unknown}
def expected():
    claims={k:[v] for k,v in {"aud":AUD,"repository":REPO,"repository_id":"1472863925",
        "repository_owner_id":"32259095","ref":REF,"workflow_ref":REPO+"/.github/workflows/"+STEM+".yml@"+REF,
        "workflow_sha":T,"event_name":"push","run_id":str(RUN),"run_attempt":"1","run_number":"1",
        "runner_environment":"github-hosted","ref_type":"branch",
        "job_workflow_ref":REPO+"/.github/workflows/"+STEM+"-worker.yml@"+REF,"job_workflow_sha":T}.items()}
    return {"oidcProviders":{ISSUER:[{"claims":claims,"to":{"slugs":["production"]}}]}}
def meta(t,wanted):
    p=member(t,"projects");o=member(t,"oidcProviders");e=member(t,"enableVercelCiSameRepository")
    normalized_empty=type(t) is dict and set(t)<=ALLOWED and all(k not in t or t[k]=={} for k in ("projects","oidcProviders")) and ("enableVercelCiSameRepository" not in t or e is False)
    return {"type":kind(t),"present":t is not MISSING,"sha256":DIGEST(t) if t is not MISSING else None,
        "known_key_presence":{k:member(t,k) is not MISSING for k in sorted(ALLOWED)},
        "unknown_key_count":len(set(t)-ALLOWED) if type(t) is dict else None,
        "projects":{**counts(p),"rules":count_rules(p)},
        "oidcProviders":{**counts(o),"rules":count_rules(o)},
        "enableVercelCiSameRepository":{"type":kind(e),"value":e if type(e) is bool else None},
        "exact_own":t==wanted,"normalized_own_empty_projects":t=={**wanted,"projects":{}},
        "normalized_empty":normalized_empty}
def main():
    wanted=expected();assert DIGEST(wanted)==EXPECT_SHA
    for i,delay in enumerate((0,2,5),1):
        if delay:time.sleep(delay)
        p,h1=get(NATIVE);ts1=time.time_ns()//1000000
        assert type(p) is dict and p.get("id")==P and p.get("accountId")==TEAM and p.get("name")=="ez1105-hark-demo"
        d,h2=get(DEDICATED);ts2=time.time_ns()//1000000
        assert type(d) is dict
        n=member(p,"trustedSources");a=member(d,"trustedSources");s=member(p,"ssoProtection")
        sso_good=type(s) is dict and s.get("enabled",True) is True and s.get("deploymentType")=="all_except_custom_domains"
        print("HARK_OIDC_REVOKE_READBACK "+DUMP({"sample":i,"native_at_ms":ts1,"dedicated_at_ms":ts2,
            "main_run":RUN,"main_T":T,"expected_sha":EXPECT_SHA,"native":meta(n,wanted),"dedicated":meta(a,wanted),
            "dedicated_wrapper_exact":set(d)=={"trustedSources"},"same_shape":n is not MISSING and a is not MISSING and n==a,
            "exact_baseline":n is MISSING and a is None and set(d)=={"trustedSources"},
            "sso_unchanged":sso_good,"native_headers":h1,"dedicated_headers":h2,"settings_write":0,"alias_write":0}),flush=True)
    print("HARK_OIDC_REVOKE_READBACK result=pass samples=3 method=GET requests=6 raw_body_logged=0 settings_write=0 alias_write=0 production=0",flush=True)
    return 0
if __name__=="__main__":
    try:sys.exit(main())
    except urllib.error.HTTPError as exc:
        print("HARK_OIDC_REVOKE_READBACK result=fail phase=http status="+str(int(exc.code)),flush=True)
        sys.exit(78)
    except Exception:
        print("HARK_OIDC_REVOKE_READBACK result=fail phase=transport_or_projection no_raw_error=1",flush=True)
        sys.exit(78)
