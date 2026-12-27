"""Public-safe admission/worker/verdict schemas. No deployment metadata."""
import re
def req(v):
 if not v:raise RuntimeError("Immutable proof rejected")
def digest(v):req(type(v) is str and re.fullmatch("[a-f0-9]{64}",v));return v
def base(run,T,scope_sha,binding_sha,rule_sha,start,expiry):
 req(type(run) is int and run>0 and type(T) is str and re.fullmatch("[a-f0-9]{40}",T))
 for d in (scope_sha,binding_sha,rule_sha):digest(d)
 req(type(start) is int and type(expiry) is int and start>0 and expiry-start==5400000)
 return {"run":run,"T":T,"attempt":1,"scope_sha":scope_sha,"binding_sha":binding_sha,"rule_sha":rule_sha,"starts_ms":start,"tests_end_ms":start+4500000,"expires_ms":expiry,"alias_write":0,"production":0}
def admission(run,T,scope_sha,binding_sha,rule_sha,start,expiry):
 return {**base(run,T,scope_sha,binding_sha,rule_sha,start,expiry),"stage_verified":1,"recreate":0}
def verify_admission(p,run,T,scope_sha,binding_sha,now):
 req(type(p) is dict)
 q=admission(run,T,scope_sha,binding_sha,p.get("rule_sha"),p.get("starts_ms"),p.get("expires_ms"))
 req(p==q and type(now) is int and q["starts_ms"]<=now<q["tests_end_ms"])
 return q
def lane(p,lane,gates,wrappers,controls,finished):
 req(type(p) is dict and p.get("stage_verified")==1 and p.get("recreate")==0)
 q={k:v for k,v in p.items() if k not in ("stage_verified","recreate")}
 req(type(lane) is str and isinstance(gates,list) and all(type(k) is str for k in gates))
 req(type(wrappers) is int and type(controls) is int and wrappers>=0 and controls>=0 and type(finished) is int and q["starts_ms"]<=finished<=q["tests_end_ms"])
 return {**q,"lane":lane,"gates":gates,"auth_scope":"candidate-only","native_wrapper_count":wrappers,"native_context_controls":controls,"finished_ms":finished}
def verdict(p,lanes,gates,wrappers,controls):
 req(p.get("stage_verified")==1 and p.get("recreate")==0)
 req((lanes,gates,wrappers,controls)==(10,17,46,49))
 return {**p,"lanes":lanes,"gates":gates,"native_wrappers":wrappers,"native_context_controls":controls,"transport":"native-https-h1-candidate-only","candidate_preflight_verified":1,"fixed_alias_verified":0,"release_eligible":0,"oidc_cleanup_verified":0}
