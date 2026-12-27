"""Aggregate current full source-only execution, never a deployment receipt."""
from pathlib import Path
import json,os,re,runpy,sys,urllib.request
S=runpy.run_path(str(Path(__file__).resolve().parent/"hark-full-scope.py"));req=S["req"]
LANES=["chromium","webkit","webkit_static","chromium_width","webkit_width","chromium_ui","webkit_ui","webkit_route","notice","grid","snow","doc_chromium","doc_webkit","topbar","guide","geometry_chromium_old_normal","geometry_chromium_old_reduced","geometry_webkit_old_normal","geometry_webkit_old_reduced","geometry_chromium_candidate_normal","geometry_chromium_candidate_reduced","geometry_webkit_candidate_normal","geometry_webkit_candidate_reduced"]
WORKERS={"chromium":("chromium","classic"),"webkit":("webkit","classic"),"webkit_route":("webkit","route"),"webkit_static":("webkit","static"),"chromium_width":("chromium","width"),"webkit_width":("webkit","width"),"chromium_ui":("chromium","ui"),"webkit_ui":("webkit","ui")}
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
def get(path):
 repo=os.environ["GITHUB_REPOSITORY"];req(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo));token=os.environ["GH_READ_TOKEN"];req(type(token) is str and 1<=len(token)<=16384 and all(33<=ord(c)<127 for c in token))
 u="https://api.github.com/repos/"+repo+path;q=urllib.request.Request(u,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"})
 with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(q,timeout=20) as r:
  req(r.status==200 and r.geturl()==u);raw=r.read(8*1024*1024+1);req(len(raw)<=8*1024*1024);return json.loads(raw)
def main():
 x,sd=S["read_secret"]();raw=os.environ["HARK_FULL_NEEDS"];req(0<len(raw.encode())<=65536);n=json.loads(raw,object_pairs_hook=S["unique"]);req(set(n)=={"admission"}|set(LANES) and all(q["result"]=="success" for q in n.values()))
 run=int(os.environ["GITHUB_RUN_ID"]);T=os.environ["GITHUB_SHA"];req(run>0 and re.fullmatch("[a-f0-9]{40}",T) and os.environ["GITHUB_RUN_ATTEMPT"]=="1")
 a=n["admission"]["outputs"];req(set(a)=={"start","end"});s,t=int(a["start"]),int(a["end"]);req(t-s==1140)
 elapsed={};old_aux=[]
 for lane in LANES:
  o=n[lane]["outputs"];old=lane.startswith("geometry_") and "_old_" in lane
  seal=S["seal"](x,sd,run,T,old)
  if lane=="guide":
   req(set(o)=={"seal","guide_proof"} and o["seal"]==seal and len(o["guide_proof"])<4096)
   req(json.loads(o["guide_proof"],object_pairs_hook=S["unique"])=={"lane":"guide","scope_sha":sd,"run":run,"T":T,"attempt":1,"seal":seal,"rows":8,"png":32,"stack_manual":1,"theme_roundtrip":1,"production":0});continue
  if lane not in WORKERS:
   if not old:req(o=={"seal":seal});continue
   req(set(o)=={"seal","geometry_aux"} and o["seal"]==seal and len(o["geometry_aux"])<4096)
   a=json.loads(o["geometry_aux"],object_pairs_hook=S["unique"])
   req(set(a)=={"engine","mode","outcome","cold","controlled_kind","max_stale","stable","first_ready","cold_passed","scope_sha","run","T","lane","auxiliary_only"})
   engine,mode=lane.split("_")[1],("cold-reduced" if lane.endswith("_reduced") else "normal")
   req((a["scope_sha"],a["run"],a["T"],a["lane"],a["auxiliary_only"],a["engine"],a["mode"])==(sd,run,T,lane,1,engine,mode))
   req(a["outcome"] in ("reproduced","not_reproduced","transient_stale_recovered") and a["cold"] in ("strict_pass","known_stale","deadline_failed"))
   req(type(a["max_stale"]) is int and 0<=a["max_stale"]<=2000 and type(a["stable"]) is int and 0<=a["stable"]<=2000 and type(a["cold_passed"]) is bool)
   import math
   req(a["first_ready"] is None or type(a["first_ready"]) in (int,float) and math.isfinite(a["first_ready"]) and 0<=a["first_ready"]<=2500)
   if a["outcome"]=="not_reproduced":req(engine=="chromium" and mode=="normal" and a["controlled_kind"]=="old_defect_not_reproduced" and a["max_stale"]==0 and a["stable"]>=6 and a["first_ready"] is not None and a["cold"]=="strict_pass" and a["cold_passed"])
   elif a["outcome"]=="transient_stale_recovered":req(engine=="chromium" and mode=="normal" and a["controlled_kind"]=="old_transient_stale_recovered" and 1<=a["max_stale"]<=5 and a["stable"]>=6 and a["first_ready"] is not None and a["cold"]=="strict_pass" and a["cold_passed"])
   else:req(a["controlled_kind"] in ("observed_stale_recovered","observed_stale_deadline") and a["max_stale"]>=6 and (a["first_ready"] is None)==(a["controlled_kind"]=="observed_stale_deadline"))
   if a["cold"]=="deadline_failed":req(engine=="webkit" and mode=="normal" and a["outcome"]=="reproduced" and not a["cold_passed"])
   else:req(a["cold_passed"]==(a["cold"]=="strict_pass"))
   old_aux.append(a);continue
  req(set(o)=={"proof"} and len(o["proof"])<4096);p=json.loads(o["proof"],object_pairs_hook=S["unique"]);engine,suite=WORKERS[lane]
  base={"run":run,"attempt":1,"T":T,"lane":lane,"engine":engine,"suite":suite,"scope_sha":sd,"seal":seal}
  if suite=="ui":req(p=={**base,"core":4,"registration":8,"otherAuth":4,"screenshots":16});continue
  b,e=p.get("began"),p.get("ended");req(type(b) is int and type(e) is int and s<=b<=e<=t);elapsed[lane]=e-b
  phases={"width":["fixed_baseline","loopback_candidate","width_geometry","inert_screenshots"],"route":["latency","route"],"static":["static_sleigh_pose"],"classic":(["latency","route","notices","eight_width","calendar","micro","header_seam","static_sleigh_pose"] if engine=="chromium" else ["notices","eight_width","calendar","micro","header_seam"])}[suite]
  expected={**base,"start":s,"end":t,"began":b,"ended":e,"phases":phases}
  if suite=="width":expected["rows"]=208
  req(p==expected)
 req(len(old_aux)==4 and sum(a["outcome"]=="reproduced" for a in old_aux)>=1)
 total=sum(elapsed[k] for k in ("webkit","webkit_route","webkit_static"));req(total<=1140)
 r=get("/actions/runs/"+str(run));repo=os.environ["GITHUB_REPOSITORY"];actor=os.environ["GITHUB_REPOSITORY_OWNER"]
 req((r["id"],r["head_sha"],r["run_attempt"],r["run_number"],r["event"],r["head_branch"])==(run,T,1,1,"push",os.environ["GITHUB_REF"].removeprefix("refs/heads/")) and r["repository"]["full_name"]==r["head_repository"]["full_name"]==repo and r["actor"]["login"]==r["triggering_actor"]["login"]==actor)
 j=get("/actions/runs/"+str(run)+"/attempts/1/jobs?per_page=100");req(j["total_count"]==len(j["jobs"])==len(LANES)+2)
 req(len({a["id"] for a in j["jobs"]})==25)
 by={a["name"]:a for a in j["jobs"]};names={"admission","verdict"}|{k+" / arm" if k in WORKERS else k for k in LANES};req(set(by)==names)
 for k,q in by.items():
  req(type(q["id"]) is int and q["id"]>0 and q["head_sha"]==T and q["run_id"]==run and q["run_attempt"]==1)
  req((q["status"],q["conclusion"])==(("in_progress",None) if k=="verdict" else ("completed","success")))
 print("HARK_FULL_SOURCE_VERDICT "+S["DUMP"]({"run":run,"T":T,"attempt":1,"scope_sha":sd,"lanes":len(LANES),"exact_files":413,"wire_files":409,"all_source_bytes_exact":1,"webkit_sum_s":total,"original_cap_s":1140,"width_rows_per_engine":208,"guide_rows":8,"guide_png":32,"jobs_exact":25,"old_auxiliary_controls":len(old_aux),"old_defect_reproduced":sum(a["outcome"]=="reproduced" for a in old_aux),"old_defect_not_reproduced":sum(a["outcome"]=="not_reproduced" for a in old_aux),"old_transient_stale_recovered":sum(a["outcome"]=="transient_stale_recovered" for a in old_aux),"old_strict_cold_pass":sum(a["cold"]=="strict_pass" for a in old_aux),"old_known_stale_cold":sum(a["cold"]=="known_stale" for a in old_aux),"old_deadline_cold_failed":sum(a["cold"]=="deadline_failed" for a in old_aux),"live_verified":0,"release_eligible":0,"production":0}),flush=True)
if __name__=="__main__":
 try:main()
 except Exception:print("HARK_FULL_SOURCE_VERDICT_REJECTED no_values=1",flush=True);raise SystemExit(78)
