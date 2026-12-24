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
assert r['id']==51639156637 and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='success'
assert r['head_sha']=='d3bff01ae6d66c64cd48a00e4150b3c3ab6c08df' and r['head_branch']=='ci/hark-notice-demo-snow-b-r4-20261225' and r['event']=='push'
assert r['actor']['login']=='worldneedme'
j=read('jobs')
want=[["admission",159617269571],["snow",159617343484],["grid",159617343527],["notice",159617343561],["webkit_width / arm",159617343603],["chromium / arm",159617343646],["chromium_width / arm",159617343680],["chromium_ui / arm",159617343734],["webkit / arm",159617343786],["webkit_ui / arm",159617343797],["verdict",159625909965]]
assert j['total_count']==len(want)==11 and sorted((x['name'],x['id']) for x in j['jobs'])==sorted(map(tuple,want))
assert all(x['status']=='completed' and x['conclusion']=='success' and x['run_id']==51639156637 for x in j['jobs'])
exact('verdict','HARK_DEMO_WIRE files=409 sha=ad2f0a83509d8093aab85326de9eec431c235caa99f9c2571d2606ec2bd628bc')
exact('verdict','HARK_WIDTH_ARTIFACT manifest=94edd658e0f16fa00477f29d40a6e83cbc7f48a8fe91e7ddac7c8dd1f6154b67 index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2 outputs=413 arms=9 scope=verified')
exact('verdict','HARK_WIDTH result=pass rows_per_engine=208 classic_arms=2 ui_arms=2 fixed_candidate_untested=1 release_approved=0')
for name in ('notice','grid','snow'): exact(name,'HARK_NOTICE_DEMO_MANIFEST 94edd658e0f16fa00477f29d40a6e83cbc7f48a8fe91e7ddac7c8dd1f6154b67 915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2 wire=ad2f0a83509d8093aab85326de9eec431c235caa99f9c2571d2606ec2bd628bc')
exact('notice','HARK_NOTICE_ARTIFACT allowlisted_png=24 receipt=1 rows=8 stack_and_manual=1 theme_roundtrip=1 production=0')
exact('grid','HARK_PERIOD_ARTIFACT allowlisted_png=24 receipt=1 rows=20 layout_grid=1 production=0')
exact('snow','HARK_SNOW_B result=pass rows=12 calendar=8 production=0')
exact('snow','HARK_SNOW_B_ARTIFACT png=16 gif=8 frames=13 delay_ms=750 rows=12 calendar=8 production=0')
exact('snow','HARK_ARTIFACT_TRANSPORT first=success second=skipped artifact=17789754812 digest=63e2662a59c6588147ee18fc344e8c393026566feb3150ec3f8d46b8af59ea48 evidence_unchanged=1')
assert len([x for x in lines('snow') if x.startswith('HARK_SNOW_B_ROW ')])==12
assert len([x for x in lines('snow') if x.startswith('HARK_SNOW_GIF ')])==8
exact('chromium-classic','HARK_NOTICE_TOUCH_GATE cases=6 bounded_neutral=6 trusted_native_tap=6 retries=0')
for e in ('chromium','webkit'):
 exact(e+'-classic','HARK_STATIC_ATOMIC_GATE rows=20 exact_identity=1 same_node_live=1')
 assert len([x for x in lines(e+'-classic') if x.startswith('HARK_SLEIGH_STATIC engine='+e+' ') and x.endswith(' result=pass')])==6
old=read('prior-run')
assert old['id']==51606350791 and old['status']=='completed' and old['conclusion']=='success' and old['run_attempt']==1 and old['head_sha']=='2299bd8cbfd146d37f69541ad364b5dc5cd43d06'
assert any(x['id']==159507599952 and x['status']=='completed' and x['conclusion']=='success' for x in read('prior-jobs')['jobs'])
exact('prior-deploy-log','DEMO_CANDIDATE_TRANSACTION release=e4ca6756bcca562302fead5cf89fb89eceeb55f5cc736cfd759f121821e592c0 source=323323c2a62addc12972ace3f5c255cb063d95de dist=5e0ae8b25ae98165fa124f1f77d30e7c11cde5b3 manifest=ed5576d6c983412ca52341160b3f709f4ab93e7160e96380aa9807f5e0e47fb3 files=409')
exact('prior-deploy-log','VERCEL_FILE_TREE_MATCH deployment=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo files=409 inlined=0 recovered_bytes_verified=0 sha1=all-match api_src_prefix=normalized')
exact('prior-deploy-log','DEMO_ALIAS_ASSIGNED=ez1105-hark-demo.vercel.app deployment=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo previous=dpl_6syNsqNq7vwqRF3LNPSqaEHdTmNb')
for n in (1,2,3):
 assert len([x for x in lines('prior-deploy-log') if x.startswith(f'[LIVE DEMO SMOKE PASS] round={n} url=https://ez1105-hark-demo.vercel.app deploy_id=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo source_commit=323323c2a62addc12972ace3f5c255cb063d95de index_sha256=df81d449137c8f278a86cf5146a3dad576707a3aa10839a085bf1215a05dfeda ')])==1
print('HARK_RELEASE_RECEIPT nine_arms=9 exact_bytes=413 wire=409 prior_fixed_three_round=3 trusted_touch=6')

r1=read('r1-run')
assert r1['id']==51644738880 and r1['run_attempt']==1 and r1['status']=='completed' and r1['conclusion']=='failure' and r1['head_sha']=='b78747aa1547f0618574177256402d177044a029' and r1['head_branch']=='ci/hark-snow-b-fixed-release-20261225' and r1['event']=='push'
rj=read('r1-jobs')
assert rj['total_count']==2 and {x['id']:x['conclusion'] for x in rj['jobs']}=={159635792536:'success',159636528076:'failure'}
exact('r1-build-log','HARK_SCREEN_EDGE_DIST result=pass sha=8fd68e2ed752ba9744f5d6f216b2040e9cef9a40 index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2 wire=ad2f0a83509d8093aab85326de9eec431c235caa99f9c2571d2606ec2bd628bc')
exact('r1-deploy-log','DEMO_CANDIDATE_TRANSACTION release=b589ac416bfb0d99e1678b9d975646bebc2f87032608e918b65e2ee0e14610ae source=7b7318f5debc84ae59ad3f319092f1d4b35aea87 dist=8fd68e2ed752ba9744f5d6f216b2040e9cef9a40 manifest=ad2f0a83509d8093aab85326de9eec431c235caa99f9c2571d2606ec2bd628bc files=409')
exact('r1-deploy-log','VERCEL_FILE_TREE_MATCH deployment=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk files=409 inlined=0 recovered_bytes_verified=0 sha1=all-match api_src_prefix=normalized')
exact('r1-deploy-log','VERCEL_IMMUTABLE_ENTRY result=pass direct=0 protected_api=6 total=6 no_share=1')
exact('r1-deploy-log','VERCEL_CANDIDATE_READY deployment=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk release=b589ac416bfb0d99e1678b9d975646bebc2f87032608e918b65e2ee0e14610ae')
exact('r1-deploy-log','DEMO_ALIAS_ASSIGNED=ez1105-hark-demo.vercel.app deployment=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk previous=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo')
exact('r1-deploy-log','HARK_WIDTH_ROLLBACK_BYTES result=pass index_and_seam_css=verified')
exact('r1-deploy-log','DEMO_ROLLBACK_ALIAS=ez1105-hark-demo.vercel.app deployment=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo previous=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk')
print('HARK_SNOW_R1_RECOVERY_RECEIPT same_dist=1 same_deployment=1 exact_409=1 rollback=1')

r2=read('r2-run')
assert r2['id']==51648658800 and r2['run_attempt']==1 and r2['status']=='completed' and r2['conclusion']=='failure' and r2['head_sha']=='2b04d3684aa6b4c1c2f7e846577f74692e31ff2e' and r2['head_branch']=='ci/hark-snow-b-fixed-release-r2-20261225' and r2['event']=='push'
r2j=read('r2-jobs')
assert r2j['total_count']==2 and {x['id']:x['conclusion'] for x in r2j['jobs']}=={159648894697:'success',159649121215:'failure'}
exact('r2-build-log','HARK_FIXED_RECOVERY_BYTES result=pass same_dist=8fd68e2ed752ba9744f5d6f216b2040e9cef9a40 index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2 wire=ad2f0a83509d8093aab85326de9eec431c235caa99f9c2571d2606ec2bd628bc no_compile=1 no_new_deployment=1')
exact('r2-deploy-log','VERCEL_REUSE_EXACT deployment=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk no_create=1 no_upload=1')
exact('r2-deploy-log','HARK_DEMO_CONVERGENCE_GATE result=pass consecutive=2 normal_bust=456 index_paths=2 js=74 css=37 seam=1')
exact('r2-deploy-log','HARK_WIDTH_ROLLBACK_BYTES result=pass index_and_seam_css=verified')
exact('r2-deploy-log','DEMO_ROLLBACK_ALIAS=ez1105-hark-demo.vercel.app deployment=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo previous=dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk')
r2_failure=[x for x in lines('r2-deploy-log') if x.startswith('HARK_SLEIGH_STATIC result=fail reason=page.evaluate: Error: static-atomic-ready ')]
assert len(r2_failure)==1
x=json.loads(r2_failure[0].split('static-atomic-ready ',1)[1]); assert x['profile']=={'engine':'webkit','width':320,'theme':'light','mode':'cold-reduced'} and x['reason']=='frame-deadline' and x['frames']==7 and x['zeroFrames']==6 and x['readyFrames']==1 and x['readyMs']==2501 and x['dom']['activeCount']==1 and x['lastCard']['aligned'] is True
print('HARK_SNOW_R2_RECOVERY_RECEIPT same_dist=1 same_deployment=1 convergence456=1 actual_webkit_frame_deadline=1 rollback=1')
