import json,re,sys
from pathlib import Path
p=Path(sys.argv[1])
def read(name): return json.loads((p/name).read_text())
def lines(name):
 out=[]
 for line in (p/name).read_text().splitlines():
  m=re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z (.*)',line)
  if m and '\x1b' not in m[1]: out.append(m[1])
 return out
def exact(name,line): assert lines(name).count(line)==1,(name,line.split()[0])
r=read('run')
assert r['id']==51583493218 and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='success'
assert r['head_sha']=='91651dc90b34ec639d1687a3c7a5fa6d26d2fdeb' and r['head_branch']=='ci/hark-notice-demo-r4-20261224' and r['event']=='push'
assert r['actor']['login']=='worldneedme'
j=read('jobs')
want=[["admission",159431078310],["notice",159431156642],["grid",159431156721],["chromium / arm",159431156811],["webkit_width / arm",159431156837],["chromium_width / arm",159431156839],["webkit_ui / arm",159431156887],["webkit / arm",159431156907],["chromium_ui / arm",159431156921],["verdict",159439489015]]
assert j['total_count']==len(want)==10 and sorted((x['name'],x['id']) for x in j['jobs'])==sorted(map(tuple,want))
assert all(x['status']=='completed' and x['conclusion']=='success' and x['run_id']==51583493218 for x in j['jobs'])
exact('verdict','HARK_DEMO_WIRE files=409 sha=ed5576d6c983412ca52341160b3f709f4ab93e7160e96380aa9807f5e0e47fb3')
exact('verdict','HARK_WIDTH_ARTIFACT manifest=f074ddcc9a5d2c2117f4251c9a2f24429acdff5f26a8d77080e5f2e7920db0ca index=df81d449137c8f278a86cf5146a3dad576707a3aa10839a085bf1215a05dfeda outputs=413 arms=8 scope=verified')
exact('verdict','HARK_WIDTH result=pass rows_per_engine=208 classic_arms=2 ui_arms=2 fixed_candidate_untested=1 release_approved=0')
for name in ('notice','grid'): exact(name,'HARK_NOTICE_DEMO_MANIFEST f074ddcc9a5d2c2117f4251c9a2f24429acdff5f26a8d77080e5f2e7920db0ca df81d449137c8f278a86cf5146a3dad576707a3aa10839a085bf1215a05dfeda wire=ed5576d6c983412ca52341160b3f709f4ab93e7160e96380aa9807f5e0e47fb3')
exact('notice','HARK_NOTICE_ARTIFACT allowlisted_png=24 receipt=1 rows=8 stack_and_manual=1 theme_roundtrip=1 production=0')
exact('grid','HARK_PERIOD_ARTIFACT allowlisted_png=24 receipt=1 rows=20 layout_grid=1 production=0')
exact('chromium-classic','HARK_NOTICE_TOUCH_GATE cases=6 bounded_neutral=6 trusted_native_tap=6 retries=0')
for e in ('chromium','webkit'):
 exact(e+'-classic','HARK_STATIC_ATOMIC_GATE rows=20 exact_identity=1 same_node_live=1')
 assert len([x for x in lines(e+'-classic') if x.startswith('HARK_SLEIGH_STATIC engine='+e+' ') and x.endswith(' result=pass')])==6
old=read('prior-run')
assert old['id']==51332095348 and old['status']=='completed' and old['conclusion']=='success' and old['run_attempt']==1 and old['head_sha']=='ec9286b8418c51b9e9ca770dbac779233968d0e8'
assert any(x['id']==158582111707 and x['status']=='completed' and x['conclusion']=='success' for x in read('prior-jobs')['jobs'])
exact('prior-deploy-log','DEMO_CANDIDATE_TRANSACTION release=fa48c44fa4b5c3b50f4b2cbec2fb4f9cb93c1c3b9838b28610d8af8d8f05c4e7 source=e576d9ebaa8473ed5166ff199e1a25415aa2b616 dist=d35e8c5a70a16397c5726db8303b3422d98add7a manifest=09dfd7c9a4bcfb95fb2773d6f25efc824cdd86d5ec3d001b5d4b9216b2802d2a files=409')
exact('prior-deploy-log','VERCEL_FILE_TREE_MATCH deployment=dpl_6syNsqNq7vwqRF3LNPSqaEHdTmNb files=409 inlined=0 recovered_bytes_verified=0 sha1=all-match api_src_prefix=normalized')
exact('prior-deploy-log','DEMO_ALIAS_ASSIGNED=ez1105-hark-demo.vercel.app deployment=dpl_6syNsqNq7vwqRF3LNPSqaEHdTmNb previous=dpl_Hg3neKviXyese5pbU5BfiLcYiGRL')
for n in (1,2,3):
 assert len([x for x in lines('prior-deploy-log') if x.startswith(f'[LIVE DEMO SMOKE PASS] round={n} url=https://ez1105-hark-demo.vercel.app deploy_id=dpl_6syNsqNq7vwqRF3LNPSqaEHdTmNb source_commit=e576d9ebaa8473ed5166ff199e1a25415aa2b616 index_sha256=1a56282ac697fe4ae3b75dea18c47f285ae2bfeda0cbc8a37559f74124306c1e ')])==1
print('HARK_RELEASE_RECEIPT eight_arms=8 exact_bytes=413 wire=409 prior_fixed_three_round=3 trusted_touch=6')
