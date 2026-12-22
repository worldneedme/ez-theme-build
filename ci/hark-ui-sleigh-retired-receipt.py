import json
import re
import sys
from pathlib import Path

p=Path(sys.argv[1])
sha='a60ca47b111c219689a022a1a6e720aa01da6c97'
r=json.loads((p/'older-run').read_text())
assert r['id']==51148318445 and r['run_attempt']==1 and r['event']=='push'
assert r['head_sha']==sha and r['status']=='completed' and r['conclusion']=='failure'
assert r['repository']['full_name']=='worldneedme/ez-theme-build' and r['head_branch']=='ci/hark-ui-a11y-fixed-guest-parse-20261223'
assert r['path'].split('@')[0]=='.github/workflows/hark-ui-a11y-fixed-guest-parse-20261223.yml'
j=json.loads((p/'older-jobs').read_text())
assert j['total_count']==len(j['jobs'])==2
x={z['id']:z for z in j['jobs']}
assert set(x)=={157961778471,157962604096} and all(y['head_sha']==sha and y['run_attempt']==1 and y['status']=='completed' for y in x.values())
assert x[157961778471]['name']=='build' and x[157961778471]['conclusion']=='success'
d=x[157962604096]
assert d['name']=='deploy-demo / Deploy Dist & 3-Round Live HTTPS Smoke' and d['conclusion']=='failure'
s={h['name']:h['conclusion'] for h in d['steps']}
assert s['Verify live eight-width composition, calendar and desktop/mobile micro']=='failure'
assert s['Roll back DEMO alias if any deployment acceptance step failed']=='success'
l=(p/'older-deploy-log').read_text()
def exact(line):
    assert len(re.findall(r'^\S+ '+re.escape(line)+r'\r?$',l,re.M))==1
exact('DEMO_CANDIDATE_TRANSACTION release=1e028853d6f55f9fe1c8eb37559712d2acc346efda13329f0dd2c7265e1067fc source=edce17b3f47c90520374f8aff574c27da4b962ac dist=f715b725d70f3e4f18ca651ace2f0ddc8e11b801 manifest=a1238e4c75fdbe7f728e9b12768a3ad34ab85d0c15b3a64b7e0b6c0fd9de8446 files=409')
exact('VERCEL_CANDIDATE_READY deployment=dpl_6Xha49Npv12LZ74z8EB8x8CtdgRB release=1e028853d6f55f9fe1c8eb37559712d2acc346efda13329f0dd2c7265e1067fc')
exact('HARK_WIDTH_ROLLBACK_BYTES result=pass index_and_seam_css=verified')
exact('DEMO_ROLLBACK_ALIAS=ez1105-hark-demo.vercel.app deployment=dpl_6UVGDWTgfiJ8tB73uD2Y8Bto8hsZ previous=dpl_6Xha49Npv12LZ74z8EB8x8CtdgRB')
print('HARK_UI_PREVIOUS_RELEASE result=rolled_back run=51148318445 anchor_bytes=verified')
