import json
import re
import sys
from pathlib import Path

p=Path(sys.argv[1])
sha='8538764433a0c412e2ea023b3d12e591bb59a980'
r=json.loads((p/'old-run').read_text())
assert r['id']==51132377193 and r['run_attempt']==1 and r['event']=='push'
assert r['head_sha']==sha and r['status']=='completed' and r['conclusion']=='failure'
assert r['repository']['full_name']=='worldneedme/ez-theme-build' and r['head_branch']=='ci/hark-ui-a11y-fixed-release-20261223'
assert r['path'].split('@')[0]=='.github/workflows/hark-ui-a11y-fixed-release-20261223.yml'
j=json.loads((p/'old-jobs').read_text())
assert j['total_count']==len(j['jobs'])==2
x={z['id']:z for z in j['jobs']}
assert set(x)=={157906209787,157907387291} and all(y['head_sha']==sha and y['run_attempt']==1 and y['status']=='completed' for y in x.values())
assert x[157906209787]['name']=='build' and x[157906209787]['conclusion']=='success'
d=x[157907387291]
assert d['name']=='deploy-demo / Deploy Dist & 3-Round Live HTTPS Smoke' and d['conclusion']=='failure'
s={h['name']:h['conclusion'] for h in d['steps']}
assert s['Verify fixed DEMO accessibility and capture hosted images']=='failure'
assert s['Roll back DEMO alias if any deployment acceptance step failed']=='success'
l=(p/'old-deploy-log').read_text()
def exact(line):
    assert len(re.findall(r'^\S+ '+re.escape(line)+r'\r?$',l,re.M))==1
exact('DEMO_CANDIDATE_TRANSACTION release=57844987a351d09f14c1c15f5e4e9810da0dbe4664a789cc2b9007d42d462e5f source=edce17b3f47c90520374f8aff574c27da4b962ac dist=5a5bd2f343f99b96413532869d425d1c84f032cc manifest=a1238e4c75fdbe7f728e9b12768a3ad34ab85d0c15b3a64b7e0b6c0fd9de8446 files=409')
exact('VERCEL_CANDIDATE_READY deployment=dpl_BWwBNvnPrKSUGSK4piYgruAeMu9t release=57844987a351d09f14c1c15f5e4e9810da0dbe4664a789cc2b9007d42d462e5f')
exact('HARK_WIDTH_ROLLBACK_BYTES result=pass index_and_seam_css=verified')
exact('DEMO_ROLLBACK_ALIAS=ez1105-hark-demo.vercel.app deployment=dpl_6UVGDWTgfiJ8tB73uD2Y8Bto8hsZ previous=dpl_BWwBNvnPrKSUGSK4piYgruAeMu9t')
print('HARK_UI_PREVIOUS_RELEASE result=rolled_back run=51132377193 anchor_bytes=verified')
