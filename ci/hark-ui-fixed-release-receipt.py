import json
import re
import sys
from pathlib import Path

p = Path(sys.argv[1])
sha = '64746056287f7a8a47cedb8262db3802f50f92fa'
r = json.loads((p/'run').read_text())
assert r['id'] == 51312193537 and r['run_attempt'] == 1 and r['event'] == 'push'
assert r['status'] == 'completed' and r['conclusion'] == 'success' and r['head_sha'] == sha
assert r['repository']['full_name'] == 'worldneedme/ez-theme-build' and r['head_branch'] == 'ci/hark-order-max-clean-r7-20261223'
assert r['path'].split('@')[0] == '.github/workflows/validate-hark-order-max-clean-r7.yml'
j = json.loads((p/'jobs').read_text())
assert j['total_count'] == len(j['jobs']) == 8
expected = {
    'admission': 158513978728, 'chromium / arm': 158514046923,
    'webkit_width / arm': 158514046734, 'webkit_ui / arm': 158514046730,
    'webkit / arm': 158514046648, 'chromium_width / arm': 158514046691,
    'chromium_ui / arm': 158514046858, 'verdict': 158524517869,
}
assert {x['name']: x['id'] for x in j['jobs']} == expected
assert all(x['head_sha'] == sha and x['run_attempt'] == 1 and x['status'] == 'completed' and x['conclusion'] == 'success' for x in j['jobs'])
index = '1a56282ac697fe4ae3b75dea18c47f285ae2bfeda0cbc8a37559f74124306c1e'
manifest = 'b2fb3716a39b7bced3f053c5b43d09ad29602236962386b79463b89952e1f841'
v = (p/'verdict').read_text()
assert len(re.findall(r'^\S+ HARK_WIDTH_ARTIFACT manifest='+manifest+r' index='+index+r' outputs=413 arms=6 scope=verified\s*$',v,re.M)) == 1
assert len(re.findall(r'^\S+ HARK_WIDTH result=pass rows_per_engine=208 classic_arms=2 ui_arms=2 fixed_candidate_untested=1 release_approved=0\s*$',v,re.M)) == 1
for e in ('webkit','chromium'):
    xs = re.findall(r'^\S+ HARK_UI_EVIDENCE (\{.+\})\s*$',(p/e).read_text(),re.M)
    assert len(xs) == 1
    a = json.loads(xs[0])
    assert (a['engine'],a['index'],a['registration'],a['otherAuth'],a['screenshots']) == (e,index,8,4,16)
    rows=a['rows']
    assert len(rows)==4 and {(q['w'],q['h'],q['theme']) for q in rows}=={(w,h,k) for w,h in ((1440,900),(390,1000)) for k in ('light','dark')}
    assert all(q['focus']==[3,3] and len(q['hits'])==4 and all(min(x)>=44 for x in q['hits']) and q['shopCycles'][0]>=64 and q['shopCycles'][1]==44 and len(q['ratios'])==4 and min(q['ratios'])>=4.5 for q in rows)

    static_logs=(p/(e+'-classic')).read_text()
    static_rows=re.findall(r'^\S+ HARK_SLEIGH_STATIC engine='+e+r' width=(\d+) theme=(light|dark) settleMs=([\d.]+) settleFrames=(\d+) entranceAbsolute=([\d.]+) entranceRelative=([\d.]+) frames=(\d+) sampleMs=([\d.]+) drift=([\d.]+) relative=([\d.]+) normal=static reduced=static shadow=static result=pass\s*$',static_logs,re.M)
    assert len(static_rows)==5 and {(int(q[0]),q[1]) for q in static_rows}=={(320,'light'),(390,'light'),(390,'dark'),(1440,'light'),(1440,'dark')}
    assert all(float(q[2])<=2500 and int(q[3])>=6 and float(q[5])<.2 and int(q[6])>=3 and float(q[7])>=180 and float(q[8])<.2 and float(q[9])<.2 for q in static_rows)
    assert len(re.findall(r'^\S+ HARK_SLEIGH_STATIC engine='+e+r' mode=ordinary no_christmas_art=1 result=pass\s*$',static_logs,re.M))==1
