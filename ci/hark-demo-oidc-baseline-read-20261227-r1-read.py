"""Single explicit Vercel project GET. Never serialize the project or rule values."""
import hashlib
import json
import os
import ssl
import sys
import urllib.error
import urllib.request

PROJECT = "prj_6IlDneXRlnw1PhhUpFJ9JHzgq0YS"
TEAM = "team_roW16jzAbMJ9OtqETdQUYhKH"
URL = "https://api.vercel.com/v9/projects/" + PROJECT + "?teamId=" + TEAM
MISSING = object()
DEPLOYMENT_TYPES = {
    "all", "preview", "production", "prod_deployment_urls_and_all_previews",
    "all_except_custom_domains", "none"
}
MAX_BODY = 16 * 1024 * 1024

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def kind(v):
    if v is MISSING: return "absent"
    if v is None: return "null"
    if type(v) is bool: return "boolean"
    if type(v) is dict: return "object"
    if type(v) is list: return "array"
    if type(v) is str: return "string"
    if type(v) in (int,float): return "number"
    raise ValueError("shape")

def info(v):
    return {"present":v is not MISSING,"type":kind(v)}

def member(v,key):
    return v.get(key,MISSING) if type(v) is dict else MISSING

def canonical_hash(v):
    if v is MISSING: return None
    return hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")).hexdigest()

def count(v):
    return {**info(v),"count":len(v) if type(v) in (dict,list) else None}

def bool_info(v):
    return {**info(v),"value":v if type(v) is bool else None}

def explicit_rules(v):
    # Count only collections explicitly named rules and retain shape ambiguity.
    total=0
    collections=0
    unsupported=0
    if type(v) is dict:
        for k,val in v.items():
            if k=="rules":
                if type(val) in (dict,list):
                    total += len(val)
                    collections += 1
                elif val is not None:
                    unsupported += 1
            else:
                a,b,c=explicit_rules(val)
                total+=a; collections+=b; unsupported+=c
    elif type(v) is list:
        for val in v:
            a,b,c=explicit_rules(val)
            total+=a; collections+=b; unsupported+=c
    return total,collections,unsupported

def map_rules(v):
    # Known record containers may store an entry's rules as a direct array
    # or as its explicit rules collection. Do not treat arbitrary keys/claims
    # as rules; unsupported shapes are counted, never silently called zero.
    direct=0
    explicit=0
    unknown=0
    if type(v) is dict:
        for val in v.values():
            if type(val) is list: direct += len(val)
            elif type(val) is dict and type(val.get("rules")) in (list,dict):
                explicit += len(val["rules"])
            else: unknown += 1
    elif type(v) is list:
        for val in v:
            if type(val) is dict and type(val.get("rules")) in (list,dict):
                explicit += len(val["rules"])
            else: unknown += 1
    return {"direct_array_rules":direct,"explicit_rules":explicit,"unknown_entry_shapes":unknown,
            "rule_count":direct+explicit if type(v) in (dict,list) and unknown==0 else None}

def project_metadata(obj):
    if type(obj) is not dict or obj.get("id") != PROJECT or obj.get("accountId") != TEAM:
        raise ValueError("project_scope")
    trusted=member(obj,"trustedSources")
    projects=member(trusted,"projects")
    providers=member(trusted,"oidcProviders")
    same_repo=member(trusted,"enableVercelCiSameRepository")
    sso=member(obj,"ssoProtection")
    typ=member(sso,"deploymentType")
    enabled=member(sso,"enabled")
    if typ is not MISSING and typ is not None and (type(typ) is not str or typ not in DEPLOYMENT_TYPES):
        raise ValueError("sso_deployment_type_unknown")
    rules,collections,unsupported=explicit_rules(trusted)
    pr=map_rules(projects); po=map_rules(providers)
    # SSO in the documented project shape is enabled by a non-null object
    # with deploymentType; preserve explicit enabled presence separately.
    inferred_sso = (typ not in ("none",None,MISSING)) if type(sso) is dict and type(typ) is str else (False if sso is None else None)
    return {
        "project_id_verified":True,"team_id_verified":True,"method":"GET",
        "trustedSources":{**info(trusted),"sha256":canonical_hash(trusted),
            "projects":{**count(projects),**pr},
            "oidcProviders":{**count(providers),**po},
            "explicit_rule_collection_count":collections if trusted is not MISSING and trusted is not None else None,
            "explicit_rule_count":rules if trusted is not MISSING and trusted is not None else None,
            "unsupported_rule_collections":unsupported if trusted is not MISSING and trusted is not None else None,
            "enableVercelCiSameRepository":bool_info(same_repo)},
        "ssoProtection":{**info(sso),"enabled":bool_info(enabled),
            "effective_enabled":enabled if type(enabled) is bool else inferred_sso,
            "deploymentType":{**info(typ),"value":typ if type(typ) is str else None}},
        "settings_write":0,"deployment_write":0,"alias_write":0,"production_write":0
    }

def unique_object(pairs):
    obj={}
    for k,v in pairs:
        if k in obj: raise ValueError("duplicate_json_key")
        obj[k]=v
    return obj

def reject_constant(_):
    raise ValueError("invalid_json_constant")

def main():
    try:
        token=os.environ.get("VERCEL_TOKEN")
        if not token or "\r" in token or "\n" in token:
            print("HARK_DEMO_OIDC_BASELINE result=fail phase=credential_presence")
            return 78
        req=urllib.request.Request(URL,headers={"Authorization":"Bearer "+token,
            "Accept":"application/json","User-Agent":"hark-demo-native-metadata-read-r1"},method="GET")
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),
            urllib.request.HTTPSHandler(context=ssl.create_default_context()),NoRedirect())
        with opener.open(req,timeout=25) as response:
            if response.status != 200 or response.geturl()!=URL:
                print("HARK_DEMO_OIDC_BASELINE result=fail phase=status_or_url")
                return 78
            data=response.read(MAX_BODY+1)
        if len(data)>MAX_BODY:
            print("HARK_DEMO_OIDC_BASELINE result=fail phase=body_limit")
            return 78
        obj=json.loads(data.decode("utf-8"),object_pairs_hook=unique_object,parse_constant=reject_constant)
        meta=project_metadata(obj)
        print("HARK_DEMO_OIDC_BASELINE_METADATA "+json.dumps(meta,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False))
        print("HARK_DEMO_OIDC_BASELINE result=pass requests=1 method=GET redirect=0 raw_body_logged=0 artifact=0 settings_write=0 production_write=0")
        return 0
    except urllib.error.HTTPError as exc:
        print("HARK_DEMO_OIDC_BASELINE result=fail phase=http status="+str(int(exc.code)))
    except Exception:
        # Error messages, URLs, arbitrary values and response bodies may leak
        # credentials. Never print exception text or traceback.
        print("HARK_DEMO_OIDC_BASELINE result=fail phase=transport_or_projection")
    return 78

if __name__=="__main__":
    sys.exit(main())
