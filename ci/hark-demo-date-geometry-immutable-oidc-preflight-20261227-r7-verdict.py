import json,os,re,time,runpy
assert __debug__
A=runpy.run_path(str(__import__("pathlib").Path(__file__).resolve().with_name("hark-demo-date-geometry-immutable-oidc-preflight-20261227-r7-admit.py")))
REPO,HOST,CAND,SOURCE,DIST,INDEX,WIRE,R5=(A[k] for k in ("REPO","HOST","CAND","SOURCE","DIST","INDEX","WIRE","R5"))
DUMP=A["DUMP"];now=time.time_ns()//1000000
run=int(os.environ["GITHUB_RUN_ID"]);T=os.environ["GITHUB_SHA"]
assert os.environ["GITHUB_ACTIONS"]=="true" and os.environ["RUNNER_ENVIRONMENT"]=="github-hosted" and os.environ["GITHUB_RUN_ATTEMPT"]=="1" and os.environ["GITHUB_RUN_NUMBER"]=="1"
gates={
 "candidate_early":["static_early"],
 "candidate_access":["candidate_oidc_access","convergence","natural_entry_bytes"],
 "candidate_https":["cors","https_smoke_3"],
 "candidate_e2e":["loyalty_e2e_3"],
 "candidate_classic_route":["latency_route_notice_dual"],
 "candidate_qr":["qr_native_12_6"],
 "candidate_classic_matrix":["eight_width_calendar_micro_dual","static_late"],
 "candidate_width_ui":["width_208_dual","ui_auth_8_4_dual"],
 "candidate_notice_shop":["notice_compare_dual","shop_compare_dual"],
 "candidate_snow":["snow_12_calendar14_natural2","snow_evidence_25"],
}
raw=os.environ["NEEDS_JSON"];assert len(raw.encode())<=32768;needs=json.loads(raw);assert set(needs)==set(gates)|{"preflight","admission"} and all(x["result"]=="success" for x in needs.values())
assert needs["admission"]["outputs"].keys()=={"proof"};admission=json.loads(needs["admission"]["outputs"]["proof"])
active=admission["active_sha"];start,tests_end,expiry=(admission[k] for k in ("starts_ms","tests_end_ms","expires_ms"));assert type(start) is type(tests_end) is type(expiry) is int and 0<start<=now<tests_end<expiry and tests_end-start==4500000 and expiry-start==5400000
base={"run":run,"T":T,"attempt":1,"candidate_id":CAND,"candidate_host":HOST,"source":SOURCE,"dist":DIST,"manifest":WIRE,"index":INDEX,"active_sha":active,"starts_ms":start,"tests_end_ms":tests_end,"expires_ms":expiry,"alias_write":0,"production":0}
assert admission=={**base,"stage_run":R5,"recreate":0}
for lane,expected in gates.items():
 assert set(needs[lane]["outputs"])=={"proof"}
 p=json.loads(needs[lane]["outputs"]["proof"])
 finished=p.pop("finished_ms")
 assert type(finished) is int and start<=finished<=min(now,tests_end)
 counts={"candidate_access":(0,0),"candidate_https":(0,0),"candidate_early":(12,12),"candidate_e2e":(1,1),"candidate_classic_route":(6,6),"candidate_qr":(2,2),"candidate_classic_matrix":(18,18),"candidate_width_ui":(4,4),"candidate_notice_shop":(2,4),"candidate_snow":(1,2)}
 n,m=counts[lane]
 assert p=={**base,"lane":lane,"gates":expected,"auth_scope":"candidate-only","native_wrapper_count":n,"native_context_controls":m}
a=A["gh"](f"/actions/runs/{run}")
assert (a["id"],a["head_sha"],a["run_attempt"],a["event"])==(run,T,1,"push") and a["repository"]["full_name"]==REPO and a["head_repository"]["full_name"]==REPO and a["actor"]["login"]==a["triggering_actor"]["login"]=="worldneedme"
q=A["gh"](f"/actions/runs/{run}/attempts/1/jobs?per_page=100")
assert q["total_count"] in (13,14) and len(q["jobs"])==q["total_count"]
by={j["name"]:j for j in q["jobs"]};wanted={k+" / arm" for k in gates}|{"preflight","admission","verdict"}
assert len(by)==q["total_count"] and set(by) in (wanted,wanted|{"cleanup"})
assert len({j["id"] for j in by.values()})==len(by)
if "cleanup" in by:assert by["cleanup"]["status"] in ("queued","waiting","pending","requested")
assert all((j["head_sha"],j["run_attempt"],j["run_id"])==(T,1,run) for j in by.values())
assert all((j["status"],j["conclusion"])==("completed","success") for key,j in by.items() if key not in ("verdict","cleanup"))
primary={
 "candidate_early":["Verify exact online static readiness first, fail closed before expensive regressions"],
 "candidate_access":["Verify exact OIDC candidate anonymous denial and authenticated bytes","Verify bounded immutable candidate exact-byte convergence before any browser","Verify both natural online entrypoints and cache-safe seasonal pointer bytes"],
 "candidate_https":["Check documented middleware CORS preflights","Run 3-round live HTTPS smoke tests"],
 "candidate_e2e":["Run 3-round real-browser Playwright E2E on immutable candidate (demo-admin admin)"],
 "candidate_classic_route":["Verify live notices and complete route with trusted input"],
 "candidate_qr":["Repeat native live WebKit QR keyboard open, Escape and return with both motion modes"],
 "candidate_classic_matrix":["Verify live eight-width composition, calendar and desktop/mobile micro"],
 "candidate_width_ui":["Verify fixed online width matrix and capture sanitized images","Verify fixed DEMO accessibility and capture hosted images"],
 "candidate_notice_shop":["Verify and capture live fixed DEMO notice and shop comparisons"],
 "candidate_snow":["Verify actual fixed DEMO Snow B performance, motion and screenshots","Pin exact live Snow B evidence before transfer"],
}
for lane,wanted in primary.items():
 s=by[lane+" / arm"]["steps"];xs=[x["name"] for x in s if x["name"] in wanted]
 assert xs==wanted and all(x["conclusion"]=="success" for x in s if x["name"] in wanted)

for lane in gates:
 s=by[lane+" / arm"]["steps"];assert len([z for z in s if z["name"]=="Emit exact successful immutable lane receipt" and z["conclusion"]=="success"])==1
 assert len([z for z in s if z["name"]=="Remove runner-only candidate material and verify no auth sockets remain" and z["conclusion"]=="success"])==1
 access=A["logs"](by["candidate_access / arm"]["id"]) if lane=="candidate_access" else None
 if access is not None:
  rx=r'HARK_CANDIDATE_OIDC_ACCESS anonymous_status=(401|403|302|303|307|308) wrong_aud_status=(401|403|302|303|307|308) correct_aud_status=200 index='+INDEX+r' actual_signed_wrong_aud=1 exact_host=1 no_redirect=1 native_h1=1 alias_write=0 production=0'
  assert sum(bool(re.fullmatch(rx,l)) for l in access)==1
A["check_current"]();A["check_scope"](0,admission)
p={**base,"stage_run":R5,"lanes":len(gates),"gates":sum(len(v) for v in gates.values()),"native_wrappers":sum(n for n,m in counts.values()),"native_context_controls":sum(m for n,m in counts.values()),"transport":"native-https-h1-candidate-only","candidate_preflight_verified":1,"fixed_alias_verified":0,"release_eligible":0,"recreate":0,"oidc_cleanup_verified":0}
with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("proof="+DUMP(p)+"\n")
print("HARK_IMMUTABLE_PREFLIGHT_VERDICT "+DUMP(p),flush=True)
