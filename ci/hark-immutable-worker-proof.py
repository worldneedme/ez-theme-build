import json,os,time,re,sys,tempfile,stat
from pathlib import Path
from collections import Counter
assert __debug__
import runpy
HERE=Path(__file__).resolve().parent
S=runpy.run_path(str(HERE/"hark-immutable-scope.py"))
P=runpy.run_path(str(HERE/"hark-immutable-proof.py"))
lanes={"access":["candidate_oidc_access","convergence","natural_entry_bytes"],"early":["static_early"],"https":["cors","https_smoke_3"],"e2e":["loyalty_e2e_3"],"classic_route":["latency_route_notice_dual"],"qr":["qr_native_12_6"],"classic_matrix":["eight_width_calendar_micro_dual","static_late"],"width_ui":["width_208_dual","ui_auth_8_4_dual"],"notice_shop":["notice_compare_dual","shop_compare_dual"],"snow":["snow_12_calendar14_natural2","snow_evidence_25"]}
assert os.environ["GITHUB_ACTIONS"]=="true" and os.environ["RUNNER_ENVIRONMENT"]=="github-hosted" and os.environ["GITHUB_JOB"]=="arm" and os.environ["GITHUB_RUN_ATTEMPT"]=="1" and os.environ["GITHUB_RUN_NUMBER"]=="1"
lane=os.environ["HARK_CANDIDATE_LANE"];assert lane in lanes
raw=os.environ["HARK_CANDIDATE_ADMISSION"];assert len(raw.encode())<=4096;admission=json.loads(raw)
sd=os.environ["HARK_IMMUTABLE_SCOPE_SHA256"];scope=S["load_runtime"](os.environ["HARK_SCOPE_RUNTIME_FILE"],sd);identity=S["github_identity"]()
ref=os.environ["GITHUB_REF"];wf=os.environ["GITHUB_WORKFLOW_REF"];worker=wf.replace(".yml@","-worker.yml@");run=int(os.environ["GITHUB_RUN_ID"]);T=os.environ["GITHUB_SHA"]
bind=S["binding"](sd,identity,run,T,ref,wf,worker);now=time.time_ns()//1000000
claims={k:[v] for k,v in bind["context"].items() if k!="scope_sha"};claims["aud"]=[bind["audience"]]
expected_rule={"oidcProviders":{"https://token.actions.githubusercontent.com":[{"claims":claims,"to":{"slugs":["production"]}}]}}
assert admission["rule_sha"]==S["SHA"](expected_rule)
p0=P["verify_admission"](admission,run,T,sd,bind["binding_sha"],now)
start,tests_end,end=(p0[k] for k in ("starts_ms","tests_end_ms","expires_ms"))
base={k:v for k,v in p0.items() if k not in ("stage_verified","recreate")}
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
 p=P["lane"](p0,"candidate_"+lane,lanes[lane],len(rows),sum(n*len(engines) for (f,engines),n in actual.items()),now)
 with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("proof="+json.dumps(p,sort_keys=True,separators=(",",":"))+"\n")
 print("HARK_IMMUTABLE_WORKER_RECEIPT "+json.dumps(p,sort_keys=True,separators=(",",":")))
else:raise AssertionError("worker proof mode")
