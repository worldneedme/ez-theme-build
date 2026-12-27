"""Run a reviewed generic gate without publishing raw output or command files."""
from pathlib import Path
import json,os,re,runpy,signal,stat,subprocess,sys,tempfile
# Stable lane/gate names are generic, no target identity.
GATES={
 "dist_integrity","prior_bytes","historical_bytes","rollback_bytes","old_fixed_entry",
 "node_setup","oci_prepare","native_resolver","historical_wire_stage","sterile_scheduler",
 "browser_bootstrap","evidence_codec","convergence_input","control_auth_removed","target_metadata",
 "access_proof","immutable_convergence","natural_entry_bytes","static_early","cors_preflight",
 "https_smoke_3","loyalty_e2e_3","classic_route","qr_native","classic_matrix",
 "width_matrix","ui_accessibility","notice_shop","snow_motion","snow_evidence"
}
def require(x):
 if not x:raise RuntimeError("Private gate scope rejected")
# Static readiness diagnosis only. Source-specific whitelists; no error text,
# URL, resource path, arbitrary DOM fields or browser markup can be emitted.
def project_static_line(line,result):
 import math
 engines={"chromium","webkit"};themes={"light","dark"};modes={"normal","cold-reduced","live-normal","live-reduced","ordinary"}
 arms={"global","320-light","390-dark","390-light","1440-light","1440-dark","ordinary"}
 profiles={(320,700,"light"),(390,844,"light"),(390,844,"dark"),(1440,900,"light"),(1440,900,"dark")}
 reasons={"route-or-search","foreground-lost","duplicate-active-sleigh","live-toggle-node-changed","missing-original-shadow","art-violated-static-contract-during-entry","art-drift-during-entry","live-toggle-inactive-or-card-unready","deadline","frame-deadline"}
 def enum(v,allowed):require(type(v) is str and v in allowed);return v
 def num(v,limit=100000000):require(type(v) in (int,float) and math.isfinite(v) and -limit<=v<=limit);return v
 def nonneg(v):v=num(v);require(v>=0);return v
 def count(v):require(type(v) is int and 0<=v<=100000000);return v
 def flag(v):require(type(v) is bool);return v
 def append(key,v,cap):
  rows=result.setdefault(key,[]);require(len(rows)<cap);rows.append(v)
 def fields(x,names,fn):
  require(type(x) is dict and set(names)<=x.keys());return {k:fn(x[k]) for k in names}
 def gaps(v):
  require(type(v) is list and len(v)<=1000);a=[nonneg(q) for q in v]
  return {"count":len(a),"max_ms":max(a,default=0),"sum_ms":round(sum(a),3),"over50":sum(q>50 for q in a),"over100":sum(q>100 for q in a)}
 def profile(x,with_height=False):
  require(type(x) is dict);w=count(x["width"]);th=enum(x["theme"],themes);m=enum(x["mode"],modes)
  require((w,th) in {(a,c) for a,b,c in profiles})
  q={"width":w,"theme":th,"mode":m}
  if "engine" in x:q["engine"]=enum(x["engine"],engines)
  if with_height:
   h=count(x["height"]);require((w,h,th) in profiles);q["height"]=h;q["motion"]=enum(x["motion"],{"reduce","no-preference"})
  return q
 def card(x):
  if x is None:return None
  q=fields(x,("loaded","fadeDone","identity","portal","aligned"),flag);q["opacity"]=nonneg(x["opacity"]);return q
 def geometry(x):
  require(type(x) is dict)
  q=fields(x,("cardCount","originCount","paperCount","activeCount","allArt"),count);q.update(fields(x,("documentVisible","focused","routeExact"),flag))
  def rect(v):
   if v is None:return None
   require(type(v) is list and len(v)==4);return [num(y,100000) for y in v]
  c=rect(x["cardRect"]);o=x["origins"];require(type(o) is list and len(o)<=4)
  active=[z for z in o if type(z) is dict and z.get("paper") is True and z.get("active") is True and z.get("art") is True]
  if c is not None and len(active)==1:
   z=active[0];a=rect(z["anchorRect"])
   if a is not None:
    q["parent"]=enum(z["parent"],{"card","board","body","other"});q["image_loaded"]=flag(z["loaded"])
    q["delta_left"]=round(a[0]-c[0],3);q["delta_top"]=round(a[1]-c[1],3);q["delta_width"]=round(a[2]-c[2],3)
  return q
 def atomic(x,failed=False):
  q=profile(x["profile"] if failed else x)
  q.update(fields(x,("frames","zeroFrames","nodeChanges","readyFrames","maxCount","cardUnreadyFrames"),count))
  q["readyMs"]=nonneg(x["readyMs"]);q["initialCount"]=None if x["initialCount"] is None else count(x["initialCount"]);q["lastCard"]=card(x["lastCard"]);q["raf"]=gaps(x["rafGaps"])
  if failed:
   reason=x.get("reason");q["reason"]=reason if type(reason) is str and reason in reasons else "other"
   q["geometry"]=geometry(x["dom"])
   fs=x["frameStates"];require(type(fs) is list and len(fs)<=1000)
   rows=[{"ms":nonneg(z["ms"]),"count":count(z["count"]),"eligible":flag(z["eligible"]),"cardOK":flag(z["cardOK"])} for z in fs]
   q["frame_state"]={"count":len(rows),"eligible":sum(z["eligible"] for z in rows),"card_ok":sum(z["cardOK"] for z in rows),"both":sum(z["eligible"] and z["cardOK"] for z in rows),"last":rows[-6:]}
  else:
   dom=x.get("independentDOM")
   if type(dom) is dict:q["dom"]={**fields(dom,("originCount","paperCount","activeCount","allArt"),count),"visible":flag(dom["documentVisible"])}
  return q
 # Exact shell markers and numeric bounds.
 patterns=[
  (r"HARK_STATIC_SPLIT_ARM_BEGIN engine=(chromium|webkit) order=([0-6]) arm=([a-z0-9-]+) remaining_ms=([0-9]+)", "arm_begin",("remaining_ms",)),
  (r"HARK_STATIC_SPLIT_ARM_END engine=(chromium|webkit) order=([0-6]) arm=([a-z0-9-]+) elapsed_ms=([0-9]+) cumulative_ms=([0-9]+) rc=([0-9]+)", "arm_end",("elapsed_ms","cumulative_ms","rc"))]
 for pat,tag,keys in patterns:
  if line.startswith("HARK_STATIC_SPLIT_"+tag.upper()+" "):
   m=re.fullmatch(pat,line);require(m and m[3] in arms)
   q={"event":tag,"engine":m[1],"order":int(m[2]),"arm":m[3]};q.update({k:count(int(v)) for k,v in zip(keys,m.groups()[3:])})
   if "rc" in q:require(q["rc"]<=255)
   append("split",q,32);return True
 if line.startswith("HARK_STATIC_SPLIT_WATCHDOG "):
  m=re.fullmatch(r"HARK_STATIC_SPLIT_WATCHDOG engine=(chromium|webkit) next=([a-z0-9-]+) elapsed_ms=([0-9]+) cap_ms=75000 result=fail",line);require(m and m[2] in arms)
  append("split",{"event":"watchdog","engine":m[1],"arm":m[2],"elapsed_ms":count(int(m[3])),"cap_ms":75000},32);return True
 if line.startswith("HARK_STATIC_SPLIT_RECEIPT "):
  m=re.fullmatch(r"HARK_STATIC_SPLIT_RECEIPT engine=(chromium|webkit) arms=7 global=1 profiles=5 ordinary=1 elapsed_ms=([0-9]+) watchdog_ms=75000 result=pass",line);require(m)
  append("split",{"event":"complete","engine":m[1],"elapsed_ms":count(int(m[2])),"watchdog_ms":75000},32);return True
 if line.startswith("HARK_STATIC_SPLIT_ARM_RECEIPT "):
  m=re.fullmatch(r"HARK_STATIC_SPLIT_ARM_RECEIPT engine=(chromium|webkit) arm=([a-z0-9-]+) global=([0-9]+) sustained=([0-9]+) atomic=([0-9]+) static=([0-9]+) result=pass",line);require(m and m[2] in arms)
  append("split",{"event":"receipt","engine":m[1],"arm":m[2],**{k:count(int(v)) for k,v in zip(("global","sustained","atomic","static"),m.groups()[2:])}},32);return True
 if line.startswith(("HARK_FIXED_INFRA_PHASE ","HARK_FIXED_INFRA_READY ")):
  m=re.fullmatch(r"HARK_FIXED_INFRA_(PHASE|READY) stage=(early|live) lane=candidate (product_read=0 separate_containers=1|fresh_formal_container=1 product_read=0)",line);require(m and (m[1]=="PHASE")==m[3].startswith("product_read"))
  append("infra",{"event":m[1].lower(),"stage":m[2]},16);return True
 if line.startswith("HARK_INFRA_PREWARM_DONE "):
  m=re.fullmatch(r"HARK_INFRA_PREWARM_DONE mode=(normal|cold-reduced) fresh_formal_container_next=1 product_read=0",line);require(m)
  append("infra",{"event":"blank_done","mode":m[1]},16);return True
 if line=="HARK_INFRA_PREWARM_FAILURE stage=blank_only result=fail":
  append("infra",{"event":"blank_fail"},16);return True
 if line.startswith("HARK_INFRA_PREWARM "):
  x=json.loads(line.split(" ",1)[1]);require(x["engine"]=="webkit" and x["viewport"]==[1440,900] and x["durationTargetMs"]==750 and x["productRead"]==x["selection"]==0)
  require(type(x["stamps"]) is list and len(x["stamps"])<=1000)
  append("infra",{"event":"blank","mode":enum(x["mode"],{"normal","cold-reduced"}),"elapsed_ms":nonneg(x["elapsed"]),"frames":len(x["stamps"]),"gaps":gaps(x["gaps"]),"timeout":flag(x["timeout"])},16);return True
 if line.startswith(("HARK_HOST_READY ","HARK_HOST_READY_SAMPLE ")):
  tag,raw=line.split(" ",1);x=json.loads(raw);require(x["scope"]=="geometry" and x["lane"]=="candidate")
  q={"mode":enum(x["mode"],{"normal","cold-reduced"}),"elapsed_s":nonneg(x["elapsed_s"])}
  if tag=="HARK_HOST_READY_SAMPLE":
   q.update({"event":"sample","ordinal":count(x["ordinal"]),"valid":flag(x["valid"]),"streak":count(x["streak"]),"interval_s":nonneg(x["interval_s"]),"stall_pct":fields(x["stall_pct"],("cpu","io","memory"),nonneg),"avg10":fields(x["avg10"],("cpu","io","memory"),nonneg),"throttle_delta":fields(x["throttle_delta"],("nr_throttled","throttled_usec"),count)})
  else:
   e=enum(x["result"],{"begin","pass","fail"});q["event"]=e
   if e=="begin":
    q.update(fields(x,("fixed_wait_s","interval_s","max_s","consecutive"),nonneg));q["threshold"]=fields(x["threshold"],("cpu","io","memory"),nonneg)
   elif e=="pass":q.update(fields(x,("samples","streak"),count))
   else:q["reason"]=enum(x["reason"],{"deadline","metric_unavailable","metric_nonmonotonic","deadline_no_ready_streak"}) if x["reason"] in {"deadline","metric_unavailable","metric_nonmonotonic","deadline_no_ready_streak"} else "other"
  append("host",q,40);return True
 if line.startswith("HARK_STATIC_OPEN "):
  x=json.loads(line.split(" ",1)[1]);q=profile(x);q["stage"]=enum(x["stage"],{"before-open","after-open","atomic-ready-start"});append("open",q,64);return True
 if line.startswith(("HARK_STATIC_FRAME_ENV ","HARK_STATIC_COLD_FRAME_ENV ")):
  tag,raw=line.split(" ",1);x=json.loads(raw);q={"engine":enum(x["engine"],engines),"where":enum(x["where"],{"same-engine-sterile-before-cold-contexts","same-profile-sterile-before-fresh-context"}),"count":count(x["count"]),"elapsed_ms":nonneg(x["elapsed"]),"first_six_ms":nonneg(x["firstSix"]),"visible":flag(x["visible"]),"focused":flag(x["focused"]),"gaps":gaps(x["gaps"])}
  if tag=="HARK_STATIC_COLD_FRAME_ENV":q.update(profile(x,True))
  append("sterile",q,16);return True
 if line.startswith("HARK_STATIC_FOREGROUND "):
  x=json.loads(line.split(" ",1)[1]);append("foreground",{"before":fields(x["before"],("visible","focused"),flag),"after":fields(x["after"],("visible","focused"),flag)},16);return True
 if line.startswith("HARK_STATIC_RUNNER_LOAD "):
  x=json.loads(line.split(" ",1)[1]);q={"engine":enum(x["engine"],engines),"where":enum(x["where"],{"before-product-open","after-cold-reduced","after-profile","profile-finally"})}
  if "width" in x:q["width"]=count(x["width"])
  if "theme" in x:q["theme"]=enum(x["theme"],themes)
  if "mode" in x:q["mode"]=enum(x["mode"],modes)
  cpu=x.get("cpu");require(type(cpu) is dict)
  q["cpu"]={k:count(cpu[k]) for k in ("nr_throttled","throttled_usec") if k in cpu and type(cpu[k]) is int and 0<=cpu[k]<=100000000}
  append("runner_load",q,32);return True
 if line.startswith("HARK_STATIC_HERO_NETWORK "):
  x=json.loads(line.split(" ",1)[1]);kind=enum(x["kind"],{"request","response","finished","failed"});q=result.setdefault("hero",{"request":0,"response":0,"finished":0,"failed":0});q[kind]+=1
  if kind=="response":
   status=count(x["status"]);require(100<=status<=599);q["last_status"]=status;q["last_cache"]=enum(x["cache"],{"HIT","MISS","STALE","BYPASS","PRERENDER","REVALIDATED","unknown"})
  timing=x.get("timing");require(type(timing) is dict)
  for start,end,key in (("requestStart","responseStart","last_request_to_response_ms"),("responseStart","responseEnd","last_response_to_end_ms")):
   if start in timing and end in timing:
    a,b=num(timing[start]),num(timing[end])
    if a>=0 and b>=a:q[key]=round(b-a,3)
  return True
 if line.startswith("HARK_STATIC_ATOMIC_READY "):
  append("atomic",atomic(json.loads(line.split(" ",1)[1])),24);return True
 if line.startswith("HARK_SLEIGH_STATIC result=fail reason="):
  raw=line.removeprefix("HARK_SLEIGH_STATIC result=fail reason=")
  # Historical native Playwright errors use this exact fixed wrapper prefix.
  # No general stripping, search, or raw error output.
  raw=raw.removeprefix("page.evaluate: Error: ");q={"category":"other"}
  if raw.startswith("static-atomic-ready "):
   q={"category":"atomic","detail":atomic(json.loads(raw.removeprefix("static-atomic-ready ")),True)}
  elif raw.startswith("static-open "):q={"category":"open","profile":profile(json.loads(raw.removeprefix("static-open ")))}
  elif raw.startswith("static sleigh pose failed "):
   x=json.loads(raw.removeprefix("static sleigh pose failed "));q={"category":"pose","profile":profile(x),"detail":fields(x,("frames","ms","settleFrames","settleMs","settleRelative","settleShadow","maxAbsolute","maxRelative","maxShadow","minCenter","maxCenter","wrappers"),nonneg),"static":flag(x["static"])}
  elif raw.startswith("static sleigh entrance "):
   x=json.loads(raw.removeprefix("static sleigh entrance "));q={"category":"entrance","relative":nonneg(x["relative"]),"shadow":nonneg(x["shadow"]),"flags":fields(x["diagnostic"]["flags"],("animation","css","transition","visible","shadow","inert","wrappers","center","connected","active","card"),flag)}
  elif raw in {"static scene settle deadline","static scene frame deadline","sterile foreground native rAF readiness failed","missing original sleigh shadow"}:q={"category":{"static scene settle deadline":"settle_deadline","static scene frame deadline":"frame_deadline","sterile foreground native rAF readiness failed":"sterile","missing original sleigh shadow":"missing_shadow"}[raw]}
  append("failure",q,4);return True
 if line.startswith("HARK_SLEIGH_STATIC engine="):
  m=re.fullmatch(r"HARK_SLEIGH_STATIC engine=(chromium|webkit) mode=ordinary no_christmas_art=1 result=pass",line)
  if m:append("pose",{"engine":m[1],"mode":"ordinary","no_art":1},8);return True
  m=re.fullmatch(r"HARK_SLEIGH_STATIC engine=(chromium|webkit) width=(320|390|1440) theme=(light|dark) settleMs=([0-9.]+) settleFrames=([0-9]+) entranceAbsolute=([0-9.]+) entranceRelative=([0-9.]+) frames=([0-9]+) sampleMs=([0-9.]+) drift=([0-9.]+) relative=([0-9.]+) normal=static reduced=static shadow=static result=pass",line);require(m)
  append("pose",{"engine":m[1],"width":int(m[2]),"theme":m[3],**{k:nonneg(float(v)) for k,v in zip(("settle_ms","settle_frames","entrance_absolute","entrance_relative","frames","sample_ms","drift","relative"),m.groups()[3:])}},8);return True
 return False

# Diagnostic telemetry is read only after original gate execution and never
# substitutes for, retries, or changes its verdict. All text is re-projected.
def project_diagnostics(gate,raw,t):
 if gate not in ("loyalty_e2e_3","notice_shop","classic_matrix","static_early"):return
 names={"run_hark_loyalty_e2e.mjs","hark-demo-snow-live-notice-release.cjs","hark-demo-snow-live-shop-release.cjs","smoke-hark-winter-composition.cjs","smoke-demo-oldlayout-calendar.cjs","hark-full-micro.cjs","hark-sleigh-live.cjs","hark-sleigh-early.cjs"}
 stages={"scope_valid","runtime_check","shadow_prepare","adapt","syntax","fixture","auth_start","env_check","docker","auth_finish","evidence","complete"}
 netkeys=set("continue_calls continue_candidate continue_historical continue_scope_reject continue_transport_reject fetch_calls fetch_candidate fetch_historical fetch_scope_reject fetch_header_reject fetch_request_header_reject fetch_broker_reject fetch_transport_reject fetch_response_reject request_calls request_candidate request_historical request_reject".split())
 streamkeys=set("bad isolated controls mounts direct_flags proxy_flags formal_flags policies policy_rows policy_pass".split())
 # Exact historical notice/shop harness stage vocabulary; never inspect/output where JSON.
 blocked_stages={"notice":set("init snapshot contrast-check runtime-theme-switch visible-theme-control login stack-open stack-ink stack-close dashboard-open shot theme-flip before-after-manual before-after-theme-flip before-after-theme-return browser pair".split()),"period":set("init login shop-route notice first-geometry layout screenshot keyboard pointer disabled browser compare layout-compare pair".split())}
 blocked_kinds={"timeout","assert","type","other"}
 phases=set("phase_sem phase_peer phase_connect_read phase_connect_target phase_connect_headers phase_connect_host phase_connect_reply phase_tls_hello phase_tls_extension_length phase_tls_sni_missing phase_tls_alpn_missing phase_tls_ech phase_tls_early_data phase_tls_sni_mismatch phase_tls_alpn_h2_or_multi phase_tls_alpn_other phase_dns phase_upstream phase_traffic".split())
 paths=[("primary",raw)]
 if gate=="static_early":paths.extend(("early_"+e,t/("hark-sleigh-early-"+e+".log")) for e in ("webkit","chromium"))
 if gate=="notice_shop":paths.extend((n,t/("hark-fixed-live-"+n+".raw")) for n in ("notice","shop"))
 if gate=="classic_matrix":
  paths.extend((n+"_"+e,t/("v2-"+n+"-"+e+".log")) for n in ("width","calendar","micro") for e in ("chromium","webkit"))
  paths.extend(("static_"+e,t/("hark-sleigh-live-"+e+".log")) for e in ("chromium","webkit"))
 def numbers(x,keys):
  require(type(x) is dict and set(x)==keys and all(type(v) is int and 0<=v<=100000000 for v in x.values()))
  return {k:x[k] for k in sorted(keys)}
 for role,path in paths:
  if not path.exists():continue
  if not path.is_file() or path.is_symlink() or path.stat().st_size>64*1024*1024:
   print("IMMUTABLE_DIAGNOSTIC "+json.dumps({"gate":gate,"role":role,"bounded":False,"raw_export":0},separators=(",",":")),flush=True);continue
  result={"gate":gate,"role":role,"bounded":True,"raw_export":0}
  invalid=0;observations=0
  try:
   with path.open("r",encoding="utf-8",errors="replace") as f:
    for line in f:
     l=line.rstrip("\r\n")
     if len(l)>65536:continue
     try:
      if gate=="static_early" and (role!="primary" or l.startswith(("HARK_FIXED_INFRA_","HARK_INFRA_PREWARM","HARK_HOST_READY"))) and project_static_line(l,result):pass
      elif l.startswith("HARK_IMMUTABLE_WRAPPER_STAGE "):
       m=re.fullmatch(r"HARK_IMMUTABLE_WRAPPER_STAGE file=([a-z0-9_.-]+) stage=([a-z_]+)",l);require(m and m[1] in names and m[2] in stages)
       result["wrapper_file"],result["wrapper_stage"]=m[1],m[2]
      elif l.startswith("HARK_IMMUTABLE_WRAPPER_RC "):
       m=re.fullmatch(r"HARK_IMMUTABLE_WRAPPER_RC file=([a-z0-9_.-]+) stage=(docker|auth_finish) rc=([0-9]{1,3})",l);require(m and m[1] in names and int(m[3])<=255)
       result[m[2]+"_rc"]=int(m[3])
      elif l.startswith("HARK_IMMUTABLE_SUITE_STAGE "):
       m=re.fullmatch(r"HARK_IMMUTABLE_SUITE_STAGE suite=(notice|shop) stage=(wrapper|receipt|complete)",l);require(m)
       result["suite"],result["suite_stage"]=m[1],m[2]
      elif l.startswith("HARK_IMMUTABLE_E2E_PHASE "):
       m=re.fullmatch(r"HARK_IMMUTABLE_E2E_PHASE ([1-3]) (admin|direct|mobile) ([0-9]{1,2})",l);require(m and (1<=int(m[3])<=11 if m[2]=="admin" else int(m[3])==1))
       result["round"],result["flow"],result["phase"]=int(m[1]),m[2],int(m[3])
      elif l.startswith(("HARK_NOTICE_BLOCKED ","HARK_PERIOD_BLOCKED ")):
       suite="notice" if l.startswith("HARK_NOTICE_BLOCKED ") else "period"
       tag="HARK_NOTICE_BLOCKED " if suite=="notice" else "HARK_PERIOD_BLOCKED "
       # Partition only the two source-defined enum fields. Ignore all where text.
       parts=l[len(tag):].split(" ",2)
       stage=parts[0] if len(parts)>=1 and parts[0] in blocked_stages[suite] else "other"
       kind=parts[1] if len(parts)>=2 and parts[1] in blocked_kinds else "other"
       recognized=len(parts)==(3 if suite=="notice" else 2) and stage!="other" and len(parts)>=2 and parts[1] in blocked_kinds
       q=result.setdefault("blocked",{}).setdefault(suite,{"count":0,"other_count":0,"stage":"other","kind":"other"})
       q["count"]+=1;q["other_count"]+=int(not recognized)
       q["stage"],q["kind"]=(stage,kind) if recognized else ("other","other")
      elif l.startswith("HARK_IMMUTABLE_NET_DIAG "):
       result["net"]=numbers(json.loads(l.split(" ",1)[1]),netkeys)
       result["fetch_transport_reject_includes_request_header_broker_response"]=1
      elif l.startswith("HARK_IMMUTABLE_STREAM_DIAG "):
       result["stream"]=numbers(json.loads(l.split(" ",1)[1]),streamkeys)
      elif l.startswith("HARK_CANDIDATE_AUTH_CLEANUP "):
       x=json.loads(l.split(" ",1)[1]);require(type(x) is dict and set(x)=={"mode","formal_rc","broker","relay","engine_relay","window_live"} and x["mode"] in ("browser","http") and type(x["formal_rc"]) is int and 0<=x["formal_rc"]<=255 and type(x["window_live"]) is int and x["window_live"] in (0,1))
       broker=numbers(x["broker"],{"issued","served","denied"});relay=numbers(x["relay"],{"accepted","sni_h1","denied"})
       er=x["engine_relay"];require(type(er) is dict and set(er)<={"chromium","webkit"});detail={}
       for e,z in er.items():
        require(type(z) is dict and {"accepted","sni_h1","denied"}<=z.keys())
        ks=({"accepted","sni_h1","denied"}|phases)&z.keys();detail[e]=numbers({k:z[k] for k in ks},ks)
       result["auth"]={"mode":x["mode"],"formal_rc":x["formal_rc"],"window_live":x["window_live"],"broker":broker,"relay":relay,"engines":detail}
      elif l.startswith("HARK_V2_LIVE "):
       m=re.fullmatch(r"HARK_V2_LIVE phase=(width|calendar|micro) engine=(chromium|webkit) exit=([0-9]{1,3})",l);require(m and int(m[3])<=255);result["matrix_phase"],result["matrix_engine"],result["matrix_rc"]=m[1],m[2],int(m[3])
      else:continue
      observations+=1
     except Exception:invalid+=1
     if observations+invalid>512:result={"gate":gate,"role":role,"bounded":False,"raw_export":0};break
  except Exception:result={"gate":gate,"role":role,"bounded":False,"raw_export":0}
  result["observations"]=min(observations,513);result["invalid"]=min(invalid,513)
  print("IMMUTABLE_DIAGNOSTIC "+json.dumps(result,sort_keys=True,separators=(",",":")),flush=True)
def main():
 gate=sys.argv[1];require(gate in GATES and len(sys.argv)==3)
 ctl=Path(os.environ["GITHUB_WORKSPACE"])/"v2-control";t=Path(os.environ["RUNNER_TEMP"])
 script=Path(sys.argv[2]);require(script.parent==t/"immutable-rendered-gates" and script.name==gate+".sh" and script.is_file() and not script.is_symlink() and stat.S_IMODE(script.stat().st_mode)==0o600)
 require(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("RUNNER_DEBUG","0")!="1")
 # No source key, general platform token or scope Secret in subprocess gate env.
 env=dict(os.environ)
 for k in ("SOURCE_READ_KEY","VERCEL_TOKEN","HARK_IMMUTABLE_SCOPE_JSON","GH_READ_TOKEN","GITHUB_TOKEN","GH_TOKEN","ACTIONS_RUNTIME_TOKEN","ACTIONS_RUNTIME_URL","ACTIONS_CACHE_URL","ACTIONS_RESULTS_URL","ACTIONS_CACHE_SERVICE_V2"):env.pop(k,None)
 if gate in {"dist_integrity","prior_bytes","historical_bytes","rollback_bytes","old_fixed_entry","node_setup","oci_prepare","native_resolver","historical_wire_stage","sterile_scheduler","browser_bootstrap","evidence_codec","convergence_input","control_auth_removed","target_metadata","snow_evidence"}:
  for k in ("ACTIONS_ID_TOKEN_REQUEST_URL","ACTIONS_ID_TOKEN_REQUEST_TOKEN"):env.pop(k,None)
 # Candidate browser wrapper is responsible for excluding host-only issuer capability.
 # Original gate may read exact pinned host scope but cannot use actual Actions command files.
 require(env.get("HARK_SCOPE_RUNTIME_FILE") and env.get("HARK_IMMUTABLE_SCOPE_SHA256"))
 with tempfile.TemporaryDirectory(prefix="immutable-private-gate.",dir=t) as d:
  p=Path(d);p.chmod(0o700);raw=p/"raw"
  for k in ("GITHUB_OUTPUT","GITHUB_ENV","GITHUB_STEP_SUMMARY","GITHUB_PATH","GITHUB_STATE"):
   f=p/k;f.touch(mode=0o600);f.chmod(0o600);env[k]=str(f)
  rc=78
  with open(raw,"xb") as out:
   raw.chmod(0o600)
   # No xtrace or error output through public stdout. Original source tests
   # still inspect their own raw output and return exact failure status.
   child=subprocess.Popen(["bash",str(script)],cwd=os.environ["GITHUB_WORKSPACE"],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,start_new_session=True)
   def stop(signum,frame):
    try:os.killpg(child.pid,signal.SIGTERM)
    except ProcessLookupError:pass
    try:child.wait(timeout=5)
    except subprocess.TimeoutExpired:
     try:os.killpg(child.pid,signal.SIGKILL)
     except ProcessLookupError:pass
     child.wait()
    raise SystemExit(78)
   old=signal.signal(signal.SIGTERM,stop)
   overflow=False;total=0
   try:
    while True:
     chunk=child.stdout.read(65536)
     if not chunk:break
     total+=len(chunk)
     if total>64*1024*1024:
      overflow=True
      try:os.killpg(child.pid,signal.SIGTERM)
      except ProcessLookupError:pass
      try:child.wait(timeout=5)
      except subprocess.TimeoutExpired:
       try:os.killpg(child.pid,signal.SIGKILL)
       except ProcessLookupError:pass
       child.wait()
      break
     out.write(chunk)
    rc=child.wait()
   finally:signal.signal(signal.SIGTERM,old)
  commands_clean=all((p/k).is_file() and not (p/k).is_symlink() and (p/k).stat().st_size==0 for k in ("GITHUB_OUTPUT","GITHUB_ENV","GITHUB_STEP_SUMMARY","GITHUB_PATH","GITHUB_STATE"))
  bounded=not overflow and raw.is_file() and not raw.is_symlink() and raw.stat().st_size<=64*1024*1024
  ok=rc==0 and commands_clean and bounded
  if ok and gate=="access_proof":
   S=runpy.run_path(str(ctl/"ci/hark-immutable-scope.py"))
   scope=S["load_runtime"](env["HARK_SCOPE_RUNTIME_FILE"],env["HARK_IMMUTABLE_SCOPE_SHA256"])
   r=re.compile(r"HARK_CANDIDATE_OIDC_ACCESS anonymous_status=(401|403|302|303|307|308) wrong_aud_status=(401|403|302|303|307|308) correct_aud_status=200 index="+re.escape(scope["candidate"]["index_sha256"])+r" actual_signed_wrong_aud=1 exact_host=1 no_redirect=1 native_h1=1 alias_write=0 production=0")
   matches=[m for l in raw.read_text(errors="replace").splitlines() if (m:=r.fullmatch(l))]
   if len(matches)!=1:ok=False
   else:
    a,b=map(int,matches[0].groups())
    print("HARK_IMMUTABLE_ACCESS_GATE anonymous_status="+str(a)+" wrong_aud_status="+str(b)+" correct_aud_status=200 index_exact=1 actual_signed_wrong_aud=1 exact_host=1 no_redirect=1 native_h1=1 alias_write=0 production=0",flush=True)
  # Only diagnostic enums and bounded numeric projection, never raw text.
  try:project_diagnostics(gate,raw,t)
  except Exception:print('IMMUTABLE_DIAGNOSTIC_REJECTED raw_export=0',flush=True)
  # Don't hash or print raw contents; exact original validators already ran.
  print("IMMUTABLE_PRIVATE_GATE "+json.dumps({"gate":gate,"rc":rc if type(rc) is int and -255<=rc<=255 else 78,"commands_clean":bool(commands_clean),"bounded":bool(bounded),"original_validators_pass":bool(ok),"raw_export":0},separators=(",",":")),flush=True)
  return 0 if ok else 78
if __name__=="__main__":
 try:raise SystemExit(main())
 except Exception:print("IMMUTABLE_PRIVATE_GATE_REJECTED raw_export=0",flush=True);raise SystemExit(78)
