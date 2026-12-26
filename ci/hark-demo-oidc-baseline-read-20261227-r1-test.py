"""Offline synthetic-only metadata projection unit assertions."""
import hashlib,json,runpy
from pathlib import Path
m=runpy.run_path(str(Path(__file__).with_name("hark-demo-oidc-baseline-read-20261227-r1-read.py")))
project=m["PROJECT"]; team=m["TEAM"]; read=m["project_metadata"]
base={"id":project,"accountId":team}
x=read(base)
assert x["trustedSources"]["type"]=="absent" and x["trustedSources"]["sha256"] is None
assert x["ssoProtection"]["type"]=="absent"
x=read({**base,"trustedSources":None,"ssoProtection":None})
assert x["trustedSources"]["type"]=="null"
assert x["trustedSources"]["sha256"]==hashlib.sha256(b"null").hexdigest()
assert x["ssoProtection"]["effective_enabled"] is False
sentinel="never-print-secret-rule-sentinel"
v={"enableVercelCiSameRepository":False,"projects":{"project-x":[{"to":"preview","from":sentinel}]},"oidcProviders":{"provider-x":{"rules":[{"secret":sentinel},{"claims":{"secret":sentinel}}]}},"unknownKey":{"future":[sentinel,"雪"]}}
x=read({**base,"trustedSources":v,"ssoProtection":{"deploymentType":"preview"}})
t=x["trustedSources"]
assert t["sha256"]==hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")).hexdigest()
assert t["projects"]["count"]==1 and t["projects"]["rule_count"]==1
assert t["oidcProviders"]["count"]==1 and t["oidcProviders"]["rule_count"]==2
assert t["explicit_rule_count"]==2
assert t["enableVercelCiSameRepository"]=={"present":True,"type":"boolean","value":False}
assert x["ssoProtection"]["effective_enabled"] is True and x["ssoProtection"]["deploymentType"]["value"]=="preview"
assert sentinel not in json.dumps(x) and "project-x" not in json.dumps(x) and "provider-x" not in json.dumps(x)
x=read({**base,"trustedSources":{"projects":{"unexpected":{"claims":{}}},"oidcProviders":None}})
assert x["trustedSources"]["projects"]["rule_count"] is None and x["trustedSources"]["oidcProviders"]["type"]=="null"
try: read({**base,"id":"wrong"})
except ValueError: pass
else: raise AssertionError("wrong project accepted")
try: read({**base,"ssoProtection":{"deploymentType":sentinel}})
except ValueError: pass
else: raise AssertionError("unknown deployment type accepted")
print("HARK_DEMO_OIDC_BASELINE_SELFTEST result=pass synthetic_only=1 network=0 secret_access=0")
