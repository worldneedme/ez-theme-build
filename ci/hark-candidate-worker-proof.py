import json,os,time,re,sys,tempfile,stat
from pathlib import Path
from collections import Counter
assert __debug__
A={"candidate_id":"dpl_4C4B6MqFG5nG5nJ6y9cbY4DdJR2j","candidate_host":"ez1105-hark-demo-oplh2rowy-tw02.vercel.app","source":"de8a5faba80e11a6c713b44f7e5b1cfab2129603","dist":"332022b3858d8c9b37f6ff85443a95e5d227ca7a","manifest":"b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05","index":"a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47"}
lanes={"access":["candidate_oidc_access","convergence","natural_entry_bytes"],"early":["static_early"],"https":["cors","https_smoke_3"],"e2e":["loyalty_e2e_3"],"classic_route":["latency_route_notice_dual"],"qr":["qr_native_12_6"],"classic_matrix":["eight_width_calendar_micro_dual","static_late"],"width_ui":["width_208_dual","ui_auth_8_4_dual"],"notice_shop":["notice_compare_dual","shop_compare_dual"],"snow":["snow_12_calendar14_natural2","snow_evidence_25"]}
assert os.environ["GITHUB_ACTIONS"]=="true" and os.environ["RUNNER_ENVIRONMENT"]=="github-hosted" and os.environ["GITHUB_JOB"]=="arm" and os.environ["GITHUB_RUN_ATTEMPT"]=="1" and os.environ["GITHUB_RUN_NUMBER"]=="1"
lane=os.environ["HARK_CANDIDATE_LANE"];assert lane in lanes
raw=os.environ["HARK_CANDIDATE_ADMISSION"];assert len(raw.encode())<=4096;admission=json.loads(raw)
active=admission["active_sha"];assert re.fullmatch("[0-9a-f]{64}",active)
start,tests_end,end=[admission[k] for k in ("starts_ms","tests_end_ms","expires_ms")];now=time.time_ns()//1000000;assert type(start) is type(tests_end) is type(end) is int and 0<start<=now<tests_end<end and tests_end-start==4500000 and end-start==5400000
base={**A,"run":int(os.environ["GITHUB_RUN_ID"]),"T":os.environ["GITHUB_SHA"],"attempt":1,"active_sha":active,"starts_ms":start,"tests_end_ms":tests_end,"expires_ms":end,"alias_write":0,"production":0}
assert admission=={**base,"stage_run":52006454433,"recreate":0}
if sys.argv[1:]==["authorize"]:
 assert tests_end-now>=120000
 directory=tempfile.mkdtemp(prefix="hark-candidate-proofs.",dir=os.environ["RUNNER_TEMP"]);os.chmod(directory,0o700)
 with open(os.environ["GITHUB_ENV"],"a") as f:f.write("HARK_OIDC_EXPIRES_UTC_MS="+str(tests_end)+"\nHARK_CANDIDATE_PROOF_DIR="+directory+"\n")
 print("HARK_IMMUTABLE_WORKER_SCOPE lane="+lane+" exact_admission=1 test_expiry_ms="+str(tests_end))
elif sys.argv[1:]==["emit"]:
 expected=Counter()
 def same(file,engines,count=1):expected[(file,tuple(sorted(engines)))]+=count
 def dual_separate(file,count=1):
  for e in ('chromium','webkit'):same(file,[e],count)
 if lane=='early':dual_separate('hark-sleigh-early.cjs',6)
 elif lane=='classic_route':dual_separate('smoke-hark-notice-route.cjs',2);dual_separate('smoke-hark-real-announcement-recovery4.cjs')
 elif lane=='classic_matrix':
  for f in ('smoke-hark-winter-composition.cjs','smoke-demo-oldlayout-calendar.cjs','hark-full-micro.cjs'):dual_separate(f)
  dual_separate('hark-sleigh-live.cjs',6)
 elif lane=='width_ui':dual_separate('hark-demo-width-matrix-snow-b-r4.cjs',2)
 elif lane=='qr':same('smoke-hark-qr-focus-pressure.cjs',['webkit'],2)
 elif lane=='notice_shop':
  for f in ('hark-demo-snow-live-notice-release.cjs','hark-demo-snow-live-shop-release.cjs'):same(f,['chromium','webkit'])
 elif lane=='snow':same('hark-snow-b-live-run.cjs',['chromium','webkit'])
 elif lane=='e2e':same('run_hark_loyalty_e2e.mjs',['chromium'])
 else:assert lane in ('access','https')
 root=Path(os.environ['RUNNER_TEMP']);directory=Path(os.environ['HARK_CANDIDATE_PROOF_DIR'])
 assert directory.parent==root and directory.name.startswith('hark-candidate-proofs.') and directory.is_dir() and not directory.is_symlink() and stat.S_IMODE(directory.stat().st_mode)==0o700
 rows=list(directory.iterdir());assert len(rows)==sum(expected.values())
 actual=Counter()
 for f in rows:
  assert f.is_file() and not f.is_symlink() and f.name.startswith('oci.') and f.suffix=='.json' and f.stat().st_size<=1024
  q=json.loads(f.read_text());assert set(q)=={'file','engines','network_none','oidc_cleanup','context_proxy_control'} and all(type(q[k]) is int and q[k]==1 for k in ('network_none','oidc_cleanup','context_proxy_control'))
  assert q['engines']==sorted(set(q['engines'])) and all(e in ('chromium','webkit') for e in q['engines'])
  actual[(q['file'],tuple(q['engines']))]+=1
 assert actual==expected
 p={**base,"lane":"candidate_"+lane,"gates":lanes[lane],"auth_scope":"candidate-only","finished_ms":now,"native_wrapper_count":len(rows),"native_context_controls":sum(n*len(engines) for (f,engines),n in actual.items())}
 with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("proof="+json.dumps(p,sort_keys=True,separators=(",",":"))+"\n")
 print("HARK_IMMUTABLE_WORKER_RECEIPT "+json.dumps(p,sort_keys=True,separators=(",",":")))
else:raise AssertionError("worker proof mode")
