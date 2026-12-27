"""Execute reviewed gate bodies with captive raw output and digest-only receipts."""
from pathlib import Path
import hashlib,json,os,re,runpy,stat,subprocess,sys,tempfile,signal,time
HERE=Path(__file__).resolve().parent;S=runpy.run_path(str(HERE/"hark-full-scope.py"));req=S["req"]
DIAG=runpy.run_path(str(HERE/"hark-full-diagnostic-r2.py"))["project"]
DIAG3=runpy.run_path(str(HERE/"full-templates/hark-full-targeted-project-r3.py.template"))["project"]

def write_output(k,v):
 req(k in ("diagnostic_receipt","proof"));out=os.environ["GITHUB_OUTPUT"];req(type(v) is str and "\n" not in v and len(v)<=8192)
 with open(out,"a") as f:f.write(k+"="+v+"\n")
def project_proof(raw,x,sd,lane,run,T):
 req(len(raw.encode())<2048);q=json.loads(raw,object_pairs_hook=S["unique"]);req(type(q) is dict)
 z=x["prior_full_expected"];req(q.pop("wire")==z["wire"] and q.pop("index")==z["index"] and q.pop("build_manifest")==z["manifest"])
 engine=os.environ["HARK_PARITY_ENGINE"];suite=os.environ["HARK_WIDTH_SUITE"];req(engine in ("chromium","webkit") and suite in ("classic","route","static","width","ui"))
 if suite=="ui":
  req(q=={"source":x["candidate_source"],"sha":T,"run":run,"attempt":1,"core":4,"engine":engine,"registration":8,"otherAuth":4,"screenshots":16})
  r={k:q[k] for k in ("run","attempt","engine","core","registration","otherAuth","screenshots")}
 else:
  s,t=int(os.environ["GATE_START"]),int(os.environ["GATE_END"]);b,e=q.pop("began"),q.pop("ended");req(t-s==1140 and type(b) is int and type(e) is int and s<=b<=e<=t)
  phases={"width":["fixed_baseline","loopback_candidate","width_geometry","inert_screenshots"],"route":["latency","route"],"static":["static_sleigh_pose"],"classic":(["latency","route","notices","eight_width","calendar","micro","header_seam","static_sleigh_pose"] if engine=="chromium" else ["notices","eight_width","calendar","micro","header_seam"])}[suite]
  if suite=="width":req(type(q.get("rows")) is int and q.pop("rows")==208)
  req(q=={"repo":os.environ["GITHUB_REPOSITORY"],"run":run,"attempt":1,"sha":T,"start":s,"end":t,"input":x["refs"]["proof_ref"],"source":x["candidate_source"],"engine":engine,"mode":"paired_width_no_deploy" if suite=="width" else "compiled_no_deploy","phases":phases})
  r={"run":run,"attempt":1,"engine":engine,"start":s,"end":t,"began":b,"ended":e,"phases":phases}
  if suite=="width":r["rows"]=208
 return {**r,"T":T,"lane":lane,"suite":suite,"scope_sha":sd,"seal":S["seal"](x,sd,run,T)}
def project_static_line(line,result):
 import math
 engines={"chromium","webkit"};themes={"light","dark"};modes={"normal","cold-reduced","live-normal","live-reduced","ordinary"}
 arms={"global","320-light","390-dark","390-light","1440-light","1440-dark","ordinary"}
 profiles={(320,700,"light"),(390,844,"light"),(390,844,"dark"),(1440,900,"light"),(1440,900,"dark")}
 reasons={"route-or-search","foreground-lost","duplicate-active-sleigh","live-toggle-node-changed","missing-original-shadow","art-violated-static-contract-during-entry","art-drift-during-entry","live-toggle-inactive-or-card-unready","deadline","frame-deadline"}
 def enum(v,allowed):req(type(v) is str and v in allowed);return v
 def num(v,limit=100000000):req(type(v) in (int,float) and math.isfinite(v) and -limit<=v<=limit);return v
 def nonneg(v):v=num(v);req(v>=0);return v
 def count(v):req(type(v) is int and 0<=v<=100000000);return v
 def flag(v):req(type(v) is bool);return v
 def append(key,v,cap):
  rows=result.setdefault(key,[]);req(len(rows)<cap);rows.append(v)
 def fields(x,names,fn):
  req(type(x) is dict and set(names)<=x.keys());return {k:fn(x[k]) for k in names}
 def gaps(v):
  req(type(v) is list and len(v)<=1000);a=[nonneg(q) for q in v]
  return {"count":len(a),"max_ms":max(a,default=0),"sum_ms":round(sum(a),3),"over50":sum(q>50 for q in a),"over100":sum(q>100 for q in a)}
 def profile(x,with_height=False):
  req(type(x) is dict);w=count(x["width"]);th=enum(x["theme"],themes);m=enum(x["mode"],modes)
  req((w,th) in {(a,c) for a,b,c in profiles})
  q={"width":w,"theme":th,"mode":m}
  if "engine" in x:q["engine"]=enum(x["engine"],engines)
  if with_height:
   h=count(x["height"]);req((w,h,th) in profiles);q["height"]=h;q["motion"]=enum(x["motion"],{"reduce","no-preference"})
  return q
 def card(x):
  if x is None:return None
  q=fields(x,("loaded","fadeDone","identity","portal","aligned"),flag);q["opacity"]=nonneg(x["opacity"]);return q
 def geometry(x):
  req(type(x) is dict)
  q=fields(x,("cardCount","originCount","paperCount","activeCount","allArt"),count);q.update(fields(x,("documentVisible","focused","routeExact"),flag))
  def rect(v):
   if v is None:return None
   req(type(v) is list and len(v)==4);return [num(y,100000) for y in v]
  c=rect(x["cardRect"]);o=x["origins"];req(type(o) is list and len(o)<=4)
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
   fs=x["frameStates"];req(type(fs) is list and len(fs)<=1000)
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
   m=re.fullmatch(pat,line);req(m and m[3] in arms)
   q={"event":tag,"engine":m[1],"order":int(m[2]),"arm":m[3]};q.update({k:count(int(v)) for k,v in zip(keys,m.groups()[3:])})
   if "rc" in q:req(q["rc"]<=255)
   append("split",q,32);return True
 if line.startswith("HARK_STATIC_SPLIT_WATCHDOG "):
  m=re.fullmatch(r"HARK_STATIC_SPLIT_WATCHDOG engine=(chromium|webkit) next=([a-z0-9-]+) elapsed_ms=([0-9]+) cap_ms=75000 result=fail",line);req(m and m[2] in arms)
  append("split",{"event":"watchdog","engine":m[1],"arm":m[2],"elapsed_ms":count(int(m[3])),"cap_ms":75000},32);return True
 if line.startswith("HARK_STATIC_SPLIT_RECEIPT "):
  m=re.fullmatch(r"HARK_STATIC_SPLIT_RECEIPT engine=(chromium|webkit) arms=7 global=1 profiles=5 ordinary=1 elapsed_ms=([0-9]+) watchdog_ms=75000 result=pass",line);req(m)
  append("split",{"event":"complete","engine":m[1],"elapsed_ms":count(int(m[2])),"watchdog_ms":75000},32);return True
 if line.startswith("HARK_STATIC_SPLIT_ARM_RECEIPT "):
  m=re.fullmatch(r"HARK_STATIC_SPLIT_ARM_RECEIPT engine=(chromium|webkit) arm=([a-z0-9-]+) global=([0-9]+) sustained=([0-9]+) atomic=([0-9]+) static=([0-9]+) result=pass",line);req(m and m[2] in arms)
  append("split",{"event":"receipt","engine":m[1],"arm":m[2],**{k:count(int(v)) for k,v in zip(("global","sustained","atomic","static"),m.groups()[2:])}},32);return True
 if line.startswith(("HARK_FIXED_INFRA_PHASE ","HARK_FIXED_INFRA_READY ")):
  m=re.fullmatch(r"HARK_FIXED_INFRA_(PHASE|READY) stage=(early|live) lane=candidate (product_read=0 separate_containers=1|fresh_formal_container=1 product_read=0)",line);req(m and (m[1]=="PHASE")==m[3].startswith("product_read"))
  append("infra",{"event":m[1].lower(),"stage":m[2]},16);return True
 if line.startswith("HARK_INFRA_PREWARM_DONE "):
  m=re.fullmatch(r"HARK_INFRA_PREWARM_DONE mode=(normal|cold-reduced) fresh_formal_container_next=1 product_read=0",line);req(m)
  append("infra",{"event":"blank_done","mode":m[1]},16);return True
 if line=="HARK_INFRA_PREWARM_FAILURE stage=blank_only result=fail":
  append("infra",{"event":"blank_fail"},16);return True
 if line.startswith("HARK_INFRA_PREWARM "):
  x=json.loads(line.split(" ",1)[1]);req(x["engine"]=="webkit" and x["viewport"]==[1440,900] and x["durationTargetMs"]==750 and x["productRead"]==x["selection"]==0)
  req(type(x["stamps"]) is list and len(x["stamps"])<=1000)
  append("infra",{"event":"blank","mode":enum(x["mode"],{"normal","cold-reduced"}),"elapsed_ms":nonneg(x["elapsed"]),"frames":len(x["stamps"]),"gaps":gaps(x["gaps"]),"timeout":flag(x["timeout"])},16);return True
 if line.startswith(("HARK_HOST_READY ","HARK_HOST_READY_SAMPLE ")):
  tag,raw=line.split(" ",1);x=json.loads(raw);scope=enum(x["scope"],{"geometry","date-only-static"});role=enum(x["lane"],{"old","candidate"});mode=enum(x["mode"],{"normal","cold-reduced","static-sleigh"});req((scope=="geometry" and mode in {"normal","cold-reduced"}) or (scope=="date-only-static" and role=="candidate" and mode=="static-sleigh"))
  q={"scope":scope,"lane":role,"mode":mode,"elapsed_s":nonneg(x["elapsed_s"])}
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
  cpu=x.get("cpu");req(type(cpu) is dict)
  q["cpu"]={k:count(cpu[k]) for k in ("nr_throttled","throttled_usec") if k in cpu and type(cpu[k]) is int and 0<=cpu[k]<=100000000}
  append("runner_load",q,32);return True
 if line.startswith("HARK_STATIC_HERO_NETWORK "):
  x=json.loads(line.split(" ",1)[1]);kind=enum(x["kind"],{"request","response","finished","failed"});q=result.setdefault("hero",{"request":0,"response":0,"finished":0,"failed":0});q[kind]+=1
  if kind=="response":
   status=count(x["status"]);req(100<=status<=599);q["last_status"]=status;q["last_cache"]=enum(x["cache"],{"HIT","MISS","STALE","BYPASS","PRERENDER","REVALIDATED","unknown"})
  timing=x.get("timing");req(type(timing) is dict)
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
  m=re.fullmatch(r"HARK_SLEIGH_STATIC engine=(chromium|webkit) width=(320|390|1440) theme=(light|dark) settleMs=([0-9.]+) settleFrames=([0-9]+) entranceAbsolute=([0-9.]+) entranceRelative=([0-9.]+) frames=([0-9]+) sampleMs=([0-9.]+) drift=([0-9.]+) relative=([0-9.]+) normal=static reduced=static shadow=static result=pass",line);req(m)
  append("pose",{"engine":m[1],"width":int(m[2]),"theme":m[3],**{k:nonneg(float(v)) for k,v in zip(("settle_ms","settle_frames","entrance_absolute","entrance_relative","frames","sample_ms","drift","relative"),m.groups()[3:])}},8);return True
 return False

def safe_diagnostics(raw,gate,lane):
 q={};invalid=0
 if not raw.is_file() or raw.is_symlink() or raw.stat().st_size>64*1024*1024:return
 try:
  with raw.open("r",encoding="utf-8",errors="replace") as f:
   for line in f:
    line=line.rstrip("\r\n")
    if len(line)>65536:continue
    try:
     if line=="HARK_COLD_REFERENCE_SEAL exact=1 stamped=416 canonical=413 wire=409 release_eligible=0 production=0":q["reference_seal"]={"exact":1,"stamped":416,"canonical":413,"wire":409,"release_eligible":0};continue
     if line=="HARK_COLD_CLOCK_UNAVAILABLE diagnostic_only=1 release_eligible=0":q["cold_clock_unavailable"]=True;continue
     if line.startswith("HARK_COLD_CLOCK_SUMMARY "):
      x=json.loads(line.split(" ",1)[1]);req(set(x)=={"clock_domain","work","callback_wait","deadline_wait","lost","cold_passed","ready_ms","ready_frames","observed_frames","diagnostic_only","release_eligible"} and x["clock_domain"]=="page_performance_now" and x["diagnostic_only"] is True and x["release_eligible"] is False and type(x["cold_passed"]) is bool)
      import math
      def n(v):req(type(v) in (int,float) and math.isfinite(v) and 0<=v<=30000);return v
      def c(v):req(type(v) is int and 0<=v<=100000);return v
      def stats(v):
       req(set(v)=={"count","max_ms","p50_ms","p90_ms"} and c(v["count"])<=512)
       for k in ("max_ms","p50_ms","p90_ms"):
        if v["count"]==0:req(v[k] is None)
        else:n(v[k])
       return v
      req("cold_clock" not in q);q["cold_clock"]={"clock_domain":x["clock_domain"],"work":stats(x["work"]),"callback_wait":stats(x["callback_wait"]),"deadline_wait":stats(x["deadline_wait"]),"lost":c(x["lost"]),"cold_passed":x["cold_passed"],"ready_ms":n(x["ready_ms"]),"ready_frames":c(x["ready_frames"]),"observed_frames":None if x["observed_frames"] is None else c(x["observed_frames"]),"diagnostic_only":True,"release_eligible":False};continue
     if project_static_line(line,q):continue
     if DIAG(line,q,lane):continue
     if DIAG3(line,q,lane):continue
     mm=re.fullmatch(r"HARK_TARGETED_DIAGNOSTIC_COUNTS records=([0-9]+) invalid=([0-9]+) release_eligible=0",line)
     if mm:
      counts=q.setdefault("targeted_diagnostic_counts",[]);req(len(counts)<8 and 0<=int(mm[1])<=24 and 0<=int(mm[2])<=100000);counts.append({"records":int(mm[1]),"invalid":int(mm[2]),"release_eligible":0});continue
     if line=="HARK_TARGETED_DIAGNOSTIC_PROJECTION_REJECTED release_eligible=0":q["targeted_diagnostic_rejected"]=1;continue
     mm=re.fullmatch(r"HARK_OLD_IO_DRAIN action=syncfs device_count=([1-4]) result=pass retries=0",line)
     if mm and lane=="geometry_webkit_old_normal":q["old_io_drain"]={"device_count":int(mm[1]),"retries":0};continue
     m=re.fullmatch(r"HARK_DOC_ARTIFACT allowlisted_png=([0-9]+) receipt=1 rows=4 real_webp=18 production=0",line)
     if m:req(60<=int(m[1])<=1000);q["doc"]={"png":int(m[1]),"profiles":4,"real_webp":18,"production":0};continue
     m=re.fullmatch(r"HARK_TOPBAR_ARTIFACT allowlisted_png=160 receipt=1 rows=40 oldStripeCases=8 forced_ios=24 production=0",line)
     if m:q["topbar"]={"png":160,"rows":40,"old_stripe_cases":8,"forced_ios":24,"production":0};continue
     m=re.fullmatch(r"HARK_ARTIFACT_EVIDENCE mode=(snapshot|verify) count=([0-9]+) tree_sha256=[a-f0-9]{64}",line)
     if m:req(0<int(m[2])<=1000);q["local_evidence"]={"mode":m[1],"count":int(m[2]),"public_upload":0}
    except Exception:invalid+=1
   if q or invalid:print("HARK_FULL_SAFE_DIAGNOSTIC "+S["DUMP"]({"gate":gate,"lane":lane,"comparison_role":os.environ["HARK_DEDUP_ROLE"],"data":q,"invalid":min(invalid,100000),"raw_export":0}),flush=True)
 except Exception:print("HARK_FULL_SAFE_DIAGNOSTIC_REJECTED raw_export=0",flush=True)
ALIASES={"grid_03":"notice_03","grid_08":"notice_08","snow_03":"notice_03","doc_chromium_03":"notice_03","doc_webkit_03":"notice_03","doc_webkit_08":"doc_chromium_08","doc_webkit_10":"doc_chromium_10","doc_webkit_11":"doc_chromium_11","doc_webkit_12":"doc_chromium_12","doc_webkit_14":"doc_chromium_14","topbar_03":"notice_03","topbar_08":"doc_chromium_08","geometry_webkit_old_normal_03":"notice_03","geometry_webkit_old_normal_11":"doc_chromium_10","geometry_webkit_old_normal_13":"geometry_chromium_14","geometry_webkit_old_reduced_03":"notice_03","geometry_webkit_old_reduced_07":"geometry_webkit_old_normal_07","geometry_webkit_old_reduced_08":"geometry_webkit_old_normal_08","geometry_webkit_old_reduced_09":"geometry_webkit_old_normal_09","geometry_webkit_old_reduced_11":"doc_chromium_10","geometry_webkit_old_reduced_12":"geometry_webkit_old_normal_12","geometry_webkit_old_reduced_13":"geometry_chromium_14","geometry_chromium_candidate_normal_03":"notice_03","geometry_chromium_candidate_normal_09":"geometry_webkit_old_normal_07","geometry_chromium_candidate_normal_11":"geometry_webkit_old_normal_09","geometry_chromium_candidate_normal_13":"doc_chromium_10","geometry_chromium_candidate_normal_15":"geometry_chromium_14","geometry_chromium_candidate_reduced_03":"notice_03","geometry_chromium_candidate_reduced_09":"geometry_webkit_old_normal_07","geometry_chromium_candidate_reduced_10":"geometry_chromium_candidate_normal_10","geometry_chromium_candidate_reduced_11":"geometry_webkit_old_normal_09","geometry_chromium_candidate_reduced_13":"doc_chromium_10","geometry_chromium_candidate_reduced_14":"geometry_chromium_candidate_normal_14","geometry_chromium_candidate_reduced_15":"geometry_chromium_14","geometry_webkit_candidate_normal_03":"notice_03","geometry_webkit_candidate_normal_09":"geometry_webkit_old_normal_07","geometry_webkit_candidate_normal_10":"geometry_chromium_candidate_normal_10","geometry_webkit_candidate_normal_11":"geometry_webkit_old_normal_09","geometry_webkit_candidate_normal_13":"doc_chromium_10","geometry_webkit_candidate_normal_14":"geometry_chromium_candidate_normal_14","geometry_webkit_candidate_normal_15":"geometry_chromium_14","geometry_webkit_candidate_reduced_03":"notice_03","geometry_webkit_candidate_reduced_09":"geometry_webkit_old_normal_07","geometry_webkit_candidate_reduced_10":"geometry_chromium_candidate_normal_10","geometry_webkit_candidate_reduced_11":"geometry_webkit_old_normal_09","geometry_webkit_candidate_reduced_13":"doc_chromium_10","geometry_webkit_candidate_reduced_14":"geometry_chromium_candidate_normal_14","geometry_webkit_candidate_reduced_15":"geometry_chromium_14"}
def measured_binding(x,sd,run,T):
 role=x["_comparison_role"];req(role=="baseline" and os.environ["GITHUB_JOB"]=="product" and os.environ["GITHUB_RUN_ATTEMPT"]=="1")
 return {"scope_sha":sd,"run":run,"T":T,"attempt":1,"role":role,"source":x["candidate_source"],"winter_blob":x["blobs"]["geometry_calendar"],"build_count":1,"node":"20.20.2","npm":"10.8.2","canonical_files":413,"wire_files":409,"diagnostic_only":1,"release_eligible":0}
def measured_path(t,role):
 req(role in ("baseline","optimized"));return t/("hark-dedup-measured."+role+".json")
def read_measurement(t,x,sd,run,T,expected_receipt=None):
 p=measured_path(t,x["_comparison_role"]);req(p.is_file() and not p.is_symlink() and stat.S_IMODE(p.stat().st_mode)==0o600 and 0<p.stat().st_size<=4096)
 raw=p.read_text();q=json.loads(raw,object_pairs_hook=S["unique"]);req(S["DUMP"](q)==raw)
 b=measured_binding(x,sd,run,T);req(set(q)==set(b)|{"measured"} and all(q[k]==v for k,v in b.items()))
 z=q["measured"];req(set(z)=={"manifest","index","wire"});[S["sha"](v) for v in z.values()]
 req(z not in (x["geometry_old_expected"],x["prior_full_expected"]))
 if expected_receipt is not None:req(S["SHA"](q)==S["sha"](expected_receipt))
 return z
def store_measurement(t,x,sd,run,T,vals):
 req(set(vals)=={"manifest","index","wire"});[S["sha"](v) for v in vals.values()]
 req(vals not in (x["geometry_old_expected"],x["prior_full_expected"]))
 q={**measured_binding(x,sd,run,T),"measured":vals}
 p=measured_path(t,x["_comparison_role"]);req(not p.exists() and not p.is_symlink())
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"w") as f:f.write(S["DUMP"](q))
 req(read_measurement(t,x,sd,run,T)==vals)
 digest=S["SHA"](q);write_output("diagnostic_receipt",digest)
 print("HARK_DEDUP_BUILD_RECEIPT "+S["DUMP"]({"role":x["_comparison_role"],"run":run,"T":T,"attempt":1,"scope_sha":sd,"digest":digest,"builds":1,"canonical_files":413,"wire_files":409,"raw_hash_export":0,"diagnostic_only":1,"release_eligible":0}),flush=True)
def main():
 gate,kind=sys.argv[1:];req(re.fullmatch("[a-z0-9_-]{1,100}",gate) and kind in ("none","seal","proof","fingerprint"))
 w=Path(os.environ["GITHUB_WORKSPACE"]);runtime=w/"v2-runtime";t=Path(os.environ["RUNNER_TEMP"]);script=t/"hark-full-rendered"/(ALIASES.get(gate,gate)+".sh")
 req(script.is_file() and not script.is_symlink() and stat.S_IMODE(script.stat().st_mode)==0o600)
 sd=os.environ["HARK_FULL_SCOPE_SHA256"];x=S["load"](os.environ["HARK_FULL_SCOPE_FILE"],sd);run=int(os.environ["GITHUB_RUN_ID"]);T=os.environ["GITHUB_SHA"];lane=os.environ["HARK_FULL_LANE"];role=os.environ["HARK_DEDUP_ROLE"];req(role=="baseline" and x["_comparison_role"]==role)
 req(re.fullmatch("[a-z0-9_]{1,64}",lane) and run>0 and re.fullmatch("[a-f0-9]{40}",T))
 old=lane.startswith("geometry_") and "_old_" in lane
 # Independent exact six-file source check, before every actual candidate build.
 if kind=="seal" and not old or gate.endswith("_candidate_build"):
  candidates=[runtime/z for z in (".ez-full-source",".ez-demo-candidate",".ez-period-candidate") if (runtime/z).is_dir()]
  req(len(candidates)==1);S["verify_candidate"](candidates[0],x)
 env=dict(os.environ);env["GITHUB_WORKSPACE"]=str(runtime)
 for key in ("HARK_FULL_SCOPE_JSON","SOURCE_WRITE_KEY","VERCEL_TOKEN","GITHUB_TOKEN","GH_TOKEN","GH_READ_TOKEN","ACTIONS_RUNTIME_TOKEN","ACTIONS_RUNTIME_URL","ACTIONS_CACHE_URL","ACTIONS_RESULTS_URL","ACTIONS_ID_TOKEN_REQUEST_URL","ACTIONS_ID_TOKEN_REQUEST_TOKEN"):env.pop(key,None)
 if kind!="fingerprint":env.pop("SOURCE_READ_KEY",None)
 if lane.startswith("geometry_"):
  z=read_measurement(t,x,sd,run,T,os.environ["HARK_DEDUP_EXPECTED_RECEIPT"]) if gate=="geometry_webkit_candidate_normal_14" else x["geometry_old_expected" if old else "prior_full_expected"]
  for key in ("index","manifest","wire"):env["HARK_GEOMETRY_CANDIDATE_"+key.upper()]=z[key]
 with tempfile.TemporaryDirectory(prefix="hark-full-private.",dir=t) as dd:
  p=Path(dd);p.chmod(0o700)
  for key in ("GITHUB_OUTPUT","GITHUB_ENV","GITHUB_STEP_SUMMARY","GITHUB_PATH","GITHUB_STATE"):
   q=p/key;q.touch(mode=0o600);env[key]=str(q)
  raw=p/"raw"
  with raw.open("xb") as out:
   raw.chmod(0o600);ch=subprocess.Popen(["bash",str(script)],cwd=runtime,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,start_new_session=True)
   def stop(*_):
    try:os.killpg(ch.pid,signal.SIGTERM)
    except ProcessLookupError:pass
    try:ch.wait(timeout=5)
    except subprocess.TimeoutExpired:
     try:os.killpg(ch.pid,signal.SIGKILL)
     except ProcessLookupError:pass
     ch.wait()
   old_handler=signal.signal(signal.SIGTERM,lambda *_:(stop(),sys.exit(78)))
   total=0;overflow=False
   try:
    while True:
     b=ch.stdout.read(65536)
     if not b:break
     total+=len(b)
     if total>64*1024*1024:overflow=True;stop();break
     out.write(b)
    rc=ch.wait()
   finally:signal.signal(signal.SIGTERM,old_handler)
  clean=all((p/k).is_file() and not (p/k).is_symlink() and (p/k).stat().st_size==0 for k in ("GITHUB_ENV","GITHUB_STEP_SUMMARY","GITHUB_PATH","GITHUB_STATE"))
  ok=rc==0 and not overflow and clean
  output=(p/"GITHUB_OUTPUT").read_text();req(len(output.encode())<=8192)
  if ok:
   if gate.endswith("_candidate_build"):
    p0=t/"ez-micro-v2-parity";z=x["prior_full_expected"]
    req((p0/"candidate-manifest.sha").read_text().strip()==z["manifest"] and (p0/"candidate-wire.sha").read_text().strip()==z["wire"] and hashlib.sha256((p0/"dist/index.html").read_bytes()).hexdigest()==z["index"])
   if kind=="seal":
    rows=output.splitlines();req(len(rows)==3)
    vals={}
    for row in rows:
     k,v=row.split("=",1);req(k not in vals and k in ("manifest","index","wire"));vals[k]=v
    req(not old and gate=="geometry_webkit_candidate_normal_10")
    store_measurement(t,x,sd,run,T,vals)
   elif kind=="proof":
    req(output.startswith("proof=") and len(output.splitlines())==1)
    write_output("proof",S["DUMP"](project_proof(output[len("proof="):].strip(),x,sd,lane,run,T)))
   else:req(not output)
  safe_diagnostics(raw,gate,lane)
  # Numeric diagnostic and approved local evidence counts above, even on inconclusive classification.
  # No arbitrary stdout; preserve only actual gate return code and fixed gate role.
  print("HARK_FULL_PRIVATE_GATE "+S["DUMP"]({"gate":gate,"lane":lane,"rc":rc if -255<=rc<=255 else 78,"clean":bool(clean),"bounded":not overflow,"result":"pass" if ok else "fail","raw_export":0,"diagnostic_only":1,"release_eligible":0,"comparison_role":role}),flush=True)
  return 0 if ok else 78
if __name__=="__main__":
 try:raise SystemExit(main())
 except Exception:print("HARK_FULL_PRIVATE_GATE_REJECTED raw_export=0",flush=True);raise SystemExit(78)
