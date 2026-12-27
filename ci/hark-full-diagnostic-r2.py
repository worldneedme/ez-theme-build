"""Fixed-schema diagnostic projection only; never supplies a gate vote."""
import json,math,re
ENG={"chromium","webkit"};MODES={"normal","cold-reduced"};ROLES={"old","candidate"}
STAGES={"admission","launch","sterile-global","sterile-profile","open","cold","controlled","diagnostic-cold-failed","route-reentry","listener-lifecycle"}
EVENTS={"transitionrun","transitionstart","transitionend","transitioncancel"}
REASONS={"route-or-search","foreground-lost","duplicate-active-sleigh","live-toggle-node-changed","missing-original-shadow","art-violated-static-contract-during-entry","art-drift-during-entry","live-toggle-inactive-or-card-unready","deadline","frame-deadline","parse","other"}
RESULTS={"old_defect_not_reproduced","old_transient_stale_recovered","aligned","observed_stale_recovered","observed_stale_deadline","deadline","setup_deadline","bad_transition_start","identity_or_art","missing_real_cancel","missing_real_end"}
PHASES={"latency","route","notices","eight_width","calendar","micro","header_seam","static_sleigh_pose"}
def req(x):
 if not x:raise ValueError("projection")
def enum(x,allowed):req(type(x) is str and x in allowed);return x
def num(x):req(type(x) in (int,float) and math.isfinite(x) and abs(x)<=10**12);return x
def count(x):req(type(x) is int and 0<=x<=10**8);return x
def rc(x):x=count(x);req(x<=255);return x
def flag(x):req(type(x) is bool);return x
def bit(x):req(type(x) is int and x in (0,1));return x
def optional(x,f):return None if x is None else f(x)
def arr(x,n,f=num):req(type(x) is list and len(x)==n);return [f(v) for v in x]
def fields(x,n,f):req(type(x) is dict and set(n)<=x.keys());return {k:f(x[k]) for k in n}
def append(q,k,v,cap=32):
 r=q.setdefault(k,[]);req(len(r)<cap);r.append(v)
def payload(line):
 d=json.loads(line.split(" ",1)[1]);req(type(d) is dict);return d
def expected_geometry(lane):
 m=re.fullmatch(r"geometry_(chromium|webkit)_(old|candidate)_(normal|reduced)",lane);req(m)
 return (m[1],m[2],"cold-reduced" if m[3]=="reduced" else "normal")
def geometry(line,q,lane):
 e,r,m=expected_geometry(lane)
 if line.startswith("HARK_GEOMETRY_REGRESSION "):
  d=payload(line);req((d["engine"],d["lane"],d["mode"])==(e,r,m))
  p=enum(d["phase"],{"stage","cold","seed","transition-frame","transition-result","diagnostic-only","route-reentry","cleanup-reentry","listener-lifecycle","lifecycle-reentry-1","lifecycle-reentry-2","arm-pass"});a={"phase":p,"engine":e,"lane":r,"mode":m}
  if p=="stage":a.update(step=enum(d["step"],STAGES),state=enum(d["state"],{"begin","pass"}))
  elif p in {"cold","route-reentry","lifecycle-reentry-1","lifecycle-reentry-2"}:
   passed=bit(d["passed"]);a["passed"]=passed
   if passed:
    a.update(fields(d,("ready","frames","settleFrames","settleMs","settleRelative","settleShadow","maxAbsolute","maxRelative","maxShadow","minCenter","maxCenter","wrappers"),num));a["static"]=flag(d["static"])
   else:
    a["reason"]=d["reason"] if type(d["reason"]) is str and d["reason"] in REASONS else "other"
    for k in ("readyMs","frames","readyFrames"):
     if k in d:a[k]=num(d[k])
    if type(d.get("card")) is dict:
     c=d["card"];a["card"]={**fields(c,("loaded","fadeDone","identity","portal","aligned"),flag),"opacity":num(c["opacity"])}
    if type(d.get("dom")) is dict:
     dom=d["dom"];a["dom"]=fields(dom,("cardCount","originCount","activeCount","paperCount","allArt"),count)
     c=dom.get("cardRect");z=dom.get("origins");req(type(z) is list and len(z)<=16)
     if type(c) is list and len(c)==4 and len(z)==1 and type(z[0]) is dict and type(z[0].get("anchorRect")) is list:
      c=arr(c,4);b=arr(z[0]["anchorRect"],4);a["dom"]["parent"]=enum(z[0]["parent"],{"board","card","body","other"});a["dom"]["delta"]=[round(b[i]-c[i],3) for i in range(3)]
    fs=d.get("frameStates")
    if type(fs) is list:
     req(len(fs)<=2000);v=[{**fields(z,("eligible","cardOK"),flag),"ms":num(z["ms"]),"count":count(z["count"])} for z in fs]
     a["frame_states"]={"count":len(v),"eligible":sum(z["eligible"] for z in v),"card_ok":sum(z["cardOK"] for z in v),"last":v[-6:]}
     for dst,src in zip(a["frame_states"]["last"],fs[-6:]):
      c=src.get("card");art=src.get("art")
      if type(c) is dict:
       dst["card"]={**fields(c,("loaded","fadeDone","identity","portal","aligned"),flag),"opacity":num(c["opacity"])}
       if type(c.get("delta")) is list:dst["card"]["delta"]=arr(c["delta"],3)
      if type(art) is dict:dst["art"]={"complete":flag(art["complete"]),"connected":flag(art["connected"]),"natural":arr(art["natural"],2,count)}
    rs=d.get("resourceSummary")
    if type(rs) is dict:
     gs=rs["groups"];req(type(gs) is dict);a["resource_summary"]={"now":num(rs["now"]),"groups":{k:fields(gs[k],("count","lastEnd","maxDuration"),num) for k in ("script","css","img","fetch","xmlhttprequest","link","other") if k in gs}}
    gs=d.get("rafGaps")
    if type(gs) is list:
     req(len(gs)<=2000);v=[num(j) for j in gs];a["raf"]={"count":len(v),"max_ms":max(v,default=0),"over100":sum(x>100 for x in v)}
  elif p=="seed":
   a["stable"]=count(d["stable"]);rows=d["rows"];req(type(rows) is list and len(rows)<=6)
   a["rows"]=[{**fields(z,("aligned","translated"),flag),**fields(z,("ms","y"),num)} for z in rows]
  elif p=="transition-frame":
   cancel=flag(d["cancel"]);v={"ordinal":count(d["ordinal"]),"ms":num(d["ms"]),"y":num(d["y"]),"delta":arr(d["delta"],3),**fields(d,("same","loaded","foreground","transforms"),flag)}
   if "postEnd" in d:v["postEnd"]=flag(d["postEnd"])
   k="cancel" if cancel else "normal";f=q.setdefault("geometry_frames",{}).setdefault(k,{"count":0,"ordinal_exact":True,"same":0,"loaded":0,"foreground":0,"post_end":0,"stale_max":0,"stale_run":0,"last":[]})
   req(f["count"]<2000);f["ordinal_exact"]=f["ordinal_exact"] and v["ordinal"]==f["count"];f["count"]+=1
   for j in ("same","loaded","foreground"):f[j]+=int(v[j])
   end=v.get("postEnd",False);f["post_end"]+=int(end)
   dx,dy,dw=v["delta"];stale=end and abs(v["y"])<=.02 and abs(dx)<=.2 and abs(dy-3)<=.2 and abs(dw)<=.2
   f["stale_run"]=f["stale_run"]+1 if stale else 0;f["stale_max"]=max(f["stale_max"],f["stale_run"]);f["last"]=(f["last"]+[v])[-6:]
   return True
  elif p=="transition-result":
   a.update(cancel=flag(d["cancel"]),kind=enum(d["kind"],RESULTS),frames=count(d["frames"]))
   for k in ("sawIntermediate","reverse","release","originalDeadlinePassed"):
    if k in d:a[k]=flag(d[k])
   for k in ("stable","stale","maxStale"):
    if k in d:a[k]=count(d[k])
   if "firstReady" in d:a["firstReady"]=optional(d["firstReady"],num)
   ev=d["events"];req(type(ev) is list and len(ev)<=128)
   a["events"]=[{"kind":enum(z["kind"],EVENTS),"ms":num(z["ms"]),"elapsed":num(z["elapsed"]),**({"trusted":flag(z["trusted"])} if "trusted" in z else {})} for z in ev]
  elif p=="diagnostic-only":a.update(coldPassed=flag(d["coldPassed"]),controlled=bit(d["controlled"]),releaseEligible=flag(d["releaseEligible"]))
  elif p=="cleanup-reentry":a.update(fields(d,("oldDetached","newCard"),flag))
  elif p=="listener-lifecycle":
   a.update(fields(d,("passed","restored"),flag));a["errors"]=count(d["errors"])
   rows=d["rows"];pairs=d["pairs"];req(type(rows) is list and len(rows)<=2000 and type(pairs) is list and len(pairs)<=4)
   a["listeners"]={k:sum(z["kind"]==k for z in rows) for k in ("add","remove")}
   a["pairs"]=[{"active":flag(z["active"]),"delta":arr(z["delta"],3)} for z in pairs]
  elif p=="arm-pass":
   a.update(fields(d,("negative","routeReentry","coldPassed","oldKnownNegativeCold"),flag));a.update(fields(d,("controlled","gateMs","consecutive","tolerance"),num))
   if r=="old":a.update(oldOutcome=enum(d["oldOutcome"],{"reproduced","not_reproduced","transient_stale_recovered"}),oldColdOutcome=enum(d["oldColdOutcome"],{"strict_pass","known_stale","deadline_failed"}),oldControlledKind=enum(d["oldControlledKind"],RESULTS))
  append(q,"geometry",a,40);return True
 if line.startswith("HARK_GEOMETRY_CONTROL result=fail"):
  x=re.fullmatch(r"HARK_GEOMETRY_CONTROL result=fail stage=([a-z-]+) kind=(cold|assertion|other)",line);req(x)
  append(q,"geometry_control",{"stage":enum(x[1],STAGES|{"other"}),"kind":x[2]},4);return True
 if line.startswith("HARK_GEOMETRY_ARM_RECEIPT "):
  x=re.fullmatch(r"HARK_GEOMETRY_ARM_RECEIPT engine=(chromium|webkit) lane=(old|candidate) mode=(normal|cold-reduced) rc=([0-9]+) rows=([0-9]+) deployment=0 production=0",line);req(x and x.groups()[:3]==(e,r,m))
  append(q,"geometry_receipt",{"rc":rc(int(x[4])),"rows":count(int(x[5]))},4);return True
 if line.startswith("HARK_GEOMETRY_RECEIPT_FAILURE "):
  x=re.fullmatch(r"HARK_GEOMETRY_RECEIPT_FAILURE engine=(chromium|webkit) lane=(old|candidate) mode=(normal|cold-reduced) rc=79",line);req(x and x.groups()==(e,r,m))
  append(q,"geometry_receipt",{"rc":79,"validation_failure":True},4);return True
 if line.startswith("HARK_GEOMETRY_HOST_SNAPSHOT "):
  d=payload(line);req((d["engine"],d["lane"],d["mode"])==(e,r,m));a={"phase":enum(d["phase"],{"before-prepare","after-prepare","before-container","after-container"}),"cpu_count":count(d["cpu_count"]),"load":arr(d["load"],3),"process_count":count(d["process_count"])}
  for k in ("cpu_pressure","memory_pressure","io_pressure"):
   z=d[k];req(type(z) is dict);a[k]={n:num(z[n]) for n in ("avg10","avg60","avg300") if n in z}
  append(q,"geometry_host_snapshot",a,8);return True
 return False
def profile(d):
 req(type(d["round"]) is int and 1<=d["round"]<=3 and d["originLine"]==1075)
 return {"round":d["round"],**fields(d,("mobile","reduce","osDark","measuredDark"),flag)}
def route(line,q,lane):
 if line.startswith("HARK_PARITY_PHASE "):
  x=re.fullmatch(r"HARK_PARITY_PHASE engine=(chromium|webkit) phase=([a-z_]+) (?:seconds=([0-9]+) exit=([0-9]+) receipt=([0-9]+)|status=(deadline-not-run))",line);req(x)
  a={"engine":x[1],"phase":enum(x[2],PHASES)}
  if x[6]:a["status"]=x[6]
  else:a.update(seconds=count(int(x[3])),exit=rc(int(x[4])),receipt=rc(int(x[5])))
  append(q,"parity_phase",a,16);return True
 if line.startswith("HARK_CLASSIC_STATUS "):
  x=re.fullmatch(r"HARK_CLASSIC_STATUS engine=(chromium|webkit) suite=(classic|route|static) product_gate=([01]) theme_diagnostic_gate=([01])",line);req(x)
  append(q,"classic_status",{"engine":x[1],"suite":x[2],"product_gate":int(x[3]),"theme_diagnostic_gate":int(x[4])},4);return True
 if line.startswith("HARK_THEME_ROUTE_RECEIPT "):
  x=re.fullmatch(r"HARK_THEME_ROUTE_RECEIPT original_exit=([0-9]+) original_projector=([0-9]+) supplemental_diagnostic=([0-9]+)",line);req(x)
  append(q,"theme_receipt",dict(zip(("original_exit","original_projector","supplemental_diagnostic"),[rc(int(z)) for z in x.groups()])),4);return True
 if line.startswith("HARK_THEME_DIAG_RECEIPT "):
  x=re.fullmatch(r"HARK_THEME_DIAG_RECEIPT lane=candidate stage=(route|latency) original_rc=([0-9]+) traces=([0-6]) deployment=0 production=0",line);req(x)
  append(q,"theme_receipt",{"stage":x[1],"rc":rc(int(x[2])),"traces":int(x[3])},4);return True
 if line.startswith("HARK_THEME_ROUTE_DIAG_SUMMARY "):
  d=payload(line);req(d["lane"]=="candidate");a={"profile":profile(d["profile"]),"outcome":enum(d["outcome"],{"passed","timeout","other"}),**fields(d,("setup","clickReturned"),flag)}
  errors=d["pageErrors"];req(type(errors) is list and len(errors)<=16);ee={"TypeError","ReferenceError","RangeError","SyntaxError","Error","other"};a["page_error_counts"]={k:sum(z==k for z in errors) for k in sorted(ee)};a["page_error_counts"]["unknown"]=sum(type(z) is not str or z not in ee for z in errors)
  t=d["trace"];a["trace"]=None if t is None else {"lost":count(t["lost"]),"restored":flag(t["restored"])}
  append(q,"theme_summary",a,8);return True
 if line.startswith("HARK_THEME_ROUTE_DIAG_CLOCK "):
  d=payload(line);req(d["lane"]=="candidate")
  append(q,"theme_clock",{"profile":profile(d["profile"]),**fields(d,("ordinalExact","complete"),flag),**fields(d,("startBackward","intervalInvalid","maxDepth"),count)},8);return True
 if line.startswith("HARK_THEME_LOGICAL_ORDER "):
  d=payload(line);req(d["lane"]=="candidate");a={"profile":profile(d["profile"]),**fields(d,("logicalExact","browserClockAnomalyObserved"),flag),**fields(d,("rawStartBackward","rawEndToNextReversals","rawIntervalInvalid"),count),"rawMaxBackwardMs":num(d["rawMaxBackwardMs"])}
  append(q,"theme_logical_order",a,8);return True
 if line.startswith("HARK_THEME_ROUTE_DIAG_ROW "):
  d=payload(line);req(d["lane"]=="candidate");p=profile(d["profile"]);key=str(p["round"])+("-mobile" if p["mobile"] else "-desktop");k=enum(d["kind"],{"before","input","input-microtask","mutation","final"})
  a={"ordinal":count(d["ordinal"]),"depth":count(d["depth"]),"kind":k,"complete":flag(d["complete"]),"ms":optional(d["ms"],num),"msAfter":optional(d["msAfter"],num)}
  if k=="input":
   a.update(event=enum(d["event"],{"pointerdown","pointerup","click"}),target=enum(d["target"],{"toggle","topbar-overlay","winter-overlay","dialog-overlay","none","other"}),**fields(d,("trusted","pathToggle","sameInitial"),flag))
  st=d.get("state")
  if type(st) is dict:
   a["state"]={**fields(st,("htmlDark","bodyDark","switching","snowDark","visible","focused"),flag),"storage":enum(st["storage"],{"light","dark","absent","other","unavailable"}),"pressed":optional(st["button"]["pressed"],flag),"hit":enum(st["button"]["hit"],{"toggle","topbar-overlay","winter-overlay","dialog-overlay","none","other"})}
  f=q.setdefault("theme_rows",{}).setdefault(key,{"count":0,"input_counts":{j:0 for j in ("pointerdown","pointerup","click")},"trusted_toggle_click":0,"last":[]});req(f["count"]<128);f["count"]+=1
  if k=="input":f["input_counts"][a["event"]]+=1;f["trusted_toggle_click"]+=int(a["event"]=="click" and a["trusted"] and a["pathToggle"])
  f["last"]=(f["last"]+[a])[-4:]
  return True
 if line.startswith("HARK_PAPER_ART_RECEIPT "):
  x=re.fullmatch(r"HARK_PAPER_ART_RECEIPT original_rc=([0-9]+) failure_records=([0-6]) no_retry=1",line);req(x)
  append(q,"paper_receipt",{"rc":rc(int(x[1])),"failure_records":int(x[2])},4);return True
 if line.startswith("HARK_PAPER_ART_FAILURE "):
  d=payload(line);req(d["engine"]=="webkit" and type(d["round"]) is int and 1<=d["round"]<=3 and (d["phase"],d["originLine"]) in (("before",1070),("after",1082)))
  a={"round":d["round"],"phase":d["phase"],**fields(d,("mobile","reduce","osDark"),flag),"name":enum(d["name"],{"Error","TimeoutError","TypeError","ReferenceError","RangeError","SyntaxError","DOMException","InvalidStateError","IndexSizeError","EncodingError","TargetClosedError","other"}),"category":enum(d["category"],{"responsive_count","banks_missing","asset_missing","asset_invisible","decode_error","canvas_or_image_state","svg_geometry","locator_timeout","locator_or_evaluate"}),"reason":enum(d["reason"],{"captured","unavailable","capture_error"})}
  st=d["state"]
  if st is not None:
   a["state"]={**fields(st,("activeCount","sceneCount","artCount","rearCount","frontCount"),count),**fields(st,("rear","front","wrap","visible","rootDark"),flag),"viewport":arr(st["viewport"],2,count)}
   arts=st["arts"];req(type(arts) is list and [z["kind"] for z in arts]==["cabin","tree","sleigh","snowman"])
   a["state"]["arts"]=[{"kind":z["kind"],"count":count(z["count"]),"complete":optional(z["complete"],flag),"naturalWidth":optional(z["naturalWidth"],count),"naturalHeight":optional(z["naturalHeight"],count),"opacity":optional(z["opacity"],num),"display":optional(z["display"],lambda v:enum(v,{"none","other"})),"visibility":optional(z["visibility"],lambda v:enum(v,{"visible","other"}))} for z in arts]
  append(q,"paper_failure",a,8);return True
 return False
def project(line,q,lane):
 if line.startswith("HARK_GEOMETRY_"):return geometry(line,q,lane)
 if line.startswith(("HARK_PARITY_PHASE ","HARK_CLASSIC_STATUS ","HARK_THEME_","HARK_PAPER_")):return route(line,q,lane)
 return False
