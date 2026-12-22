import json
import re
import sys
from pathlib import Path

p = Path(sys.argv[1])
sha = '7a57b545c216bab8c6d354d91b4205fe36b6f3fc'
r = json.loads((p/'run').read_text())
assert r['id'] == 51126422005 and r['run_attempt'] == 1 and r['event'] == 'push'
assert r['status'] == 'completed' and r['conclusion'] == 'success' and r['head_sha'] == sha
assert r['repository']['full_name'] == 'worldneedme/ez-theme-build' and r['head_branch'] == 'ci/hark-ui-accessibility-shop-settled-20261222'
assert r['path'].split('@')[0] == '.github/workflows/validate-hark-ui-accessibility-shop-settled.yml'
j = json.loads((p/'jobs').read_text())
assert j['total_count'] == len(j['jobs']) == 8
expected = {
    'admission': 157885313452, 'chromium / arm': 157885422609,
    'webkit_width / arm': 157885422742, 'webkit_ui / arm': 157885422791,
    'webkit / arm': 157885422943, 'chromium_width / arm': 157885422997,
    'chromium_ui / arm': 157885423131, 'verdict': 157896952164,
}
assert {x['name']: x['id'] for x in j['jobs']} == expected
assert all(x['head_sha'] == sha and x['run_attempt'] == 1 and x['status'] == 'completed' and x['conclusion'] == 'success' for x in j['jobs'])
index = '8dc3f9976c3eb38a2ecbfd3a886a7bda0895a11443070d15c5cb6a9725141034'
manifest = '3b308910b7e4423a649576287e17beb17ba649d3b45484f3dee41404ce744be4'
v = (p/'verdict').read_text()
assert len(re.findall(r'^\S+ HARK_WIDTH_ARTIFACT manifest='+manifest+r' index='+index+r' outputs=413 arms=6 scope=verified\s*$',v,re.M)) == 1
assert len(re.findall(r'^\S+ HARK_WIDTH result=pass rows_per_engine=208 classic_arms=2 ui_arms=2 fixed_candidate_untested=1 release_approved=0\s*$',v,re.M)) == 1
for e in ('webkit','chromium'):
    xs = re.findall(r'^\S+ HARK_UI_EVIDENCE (\{.+\})\s*$',(p/e).read_text(),re.M)
    assert len(xs) == 1
    a = json.loads(xs[0])
    assert (a['engine'],a['index'],a['registration'],a['otherAuth'],a['screenshots']) == (e,index,8,4,8)
    rows=a['rows']
    assert len(rows)==4 and {(q['w'],q['h'],q['theme']) for q in rows}=={(w,h,k) for w,h in ((1440,900),(390,1000)) for k in ('light','dark')}
    assert all(q['focus']==[3,3] and len(q['hits'])==4 and all(min(x)>=44 for x in q['hits']) and q['shopCycles'][0]>=64 and q['shopCycles'][1]==44 and len(q['ratios'])==4 and min(q['ratios'])>=4.5 for q in rows)
