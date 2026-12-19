import json
from pathlib import Path
import re
import sys

r,j,l=map(Path,sys.argv[1:])
r=json.loads(r.read_text());j=json.loads(j.read_text())
assert all(r.get(k)==v for k,v in {
    "id":50496690652,"run_attempt":1,"event":"push","status":"completed","conclusion":"failure",
    "head_branch":"ci/hark-demo-micro-v1-recovery-20261219","head_sha":"9fb2fc9af4a69ff9975b3976947911f644dfff30",
    "path":".github/workflows/recover-hark-demo-micro-v1.yml",
}.items()),"prior recovery receipt differs"
assert r["repository"]["full_name"]=="worldneedme/ez-theme-build"
jobs={q["id"]:q for q in j["jobs"]}
assert set(jobs)=={155810847798,155810886691} and j["total_count"]==2
good,bad=jobs[155810847798],jobs[155810886691]
assert good["conclusion"]=="success" and bad["conclusion"]=="failure"
steps={s["number"]:s for s in bad["steps"]}
assert [steps[i]["conclusion"] for i in [10,11,12,13,14,19]]==["success","success","success","success","failure","success"]
assert steps[14]["name"]=="Verify holiday, keyboard, iOS and notice on the live Hark DEMO (3 rounds per browser)"
assert steps[19]["name"]=="Roll back DEMO alias if any deployment acceptance step failed"
candidate="dpl_1KBLLkBhZyyFiTDFhgFUsMhCuuCo"
previous="dpl_5jXDrFpyQ6nnPezREVmrjYpzAGTG"
key="8eba7d83dc006472a1de357792f542786c5c6131942d9f9369cb6b8a6dd578b3"
receipts=[
 f"DEMO_CANDIDATE_TRANSACTION release={key} source=062d741bb4ef1127dfc75df01e55941fd84ea440 dist=469eda8a2d950e64dbe3800263fe65db0eacbe70 manifest=f91c65d5c7d17924cf125788318f6061491d79e6d52b888c770490fe7b9d7f7e files=409",
 f"VERCEL_FILE_TREE_MATCH deployment={candidate} files=409 inlined=0 recovered_bytes_verified=0 sha1=all-match api_src_prefix=normalized",
 f"VERCEL_CANDIDATE_READY deployment={candidate} release={key}",
 f"DEMO_ALIAS_ASSIGNED=ez1105-hark-demo.vercel.app deployment={candidate} previous={previous}",
 "DEMO_ALIAS_CONTENT_READY status=200 index_sha256=59fb90aac992345534256c4521a04f610a6c4b6b3a06c2be5f017e7f088ee2c1 attempt=1",
 f"DEMO_ROLLBACK_ALIAS=ez1105-hark-demo.vercel.app deployment={previous} previous={candidate}",
]
lines=l.read_text().splitlines();hits=[]
for receipt in receipts:
 match=[i for i,line in enumerate(lines) if re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+Z "+re.escape(receipt),line)]
 assert len(match)==1,"missing/duplicate original deployment proof"
 hits.append(match[0])
assert hits==sorted(hits),"prior deployment proof sequence differs"
print("HARK_MICRO_RECOVERY2_PRIOR_RECEIPTS_OK original_run=50496690652 attempt=1 files=409 rollback=verified")
