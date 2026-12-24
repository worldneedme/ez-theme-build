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
f=read('failed-run')
assert f['id']==51589450251 and f['run_attempt']==1 and f['status']=='completed' and f['conclusion']=='failure'
assert f['head_sha']=='28318af8467d25f0185b148dddb0617887f9d848' and f['head_branch']=='ci/hark-notice-shop-fixed-release-20261224'
j=read('failed-jobs')
assert j['total_count']==2
assert any(x['name']=='build' and x['status']=='completed' and x['conclusion']=='success' for x in j['jobs'])
assert any(x['id']==159451621147 and x['status']=='completed' and x['conclusion']=='failure' for x in j['jobs'])
exact('failed-deploy-log','DEMO_CANDIDATE_TRANSACTION release=e4ca6756bcca562302fead5cf89fb89eceeb55f5cc736cfd759f121821e592c0 source=323323c2a62addc12972ace3f5c255cb063d95de dist=5e0ae8b25ae98165fa124f1f77d30e7c11cde5b3 manifest=ed5576d6c983412ca52341160b3f709f4ab93e7160e96380aa9807f5e0e47fb3 files=409')
exact('failed-deploy-log','VERCEL_FILE_TREE_MATCH deployment=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo files=409 inlined=0 recovered_bytes_verified=0 sha1=all-match api_src_prefix=normalized')
exact('failed-deploy-log','VERCEL_CANDIDATE_READY deployment=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo release=e4ca6756bcca562302fead5cf89fb89eceeb55f5cc736cfd759f121821e592c0')
exact('failed-deploy-log','DEMO_ALIAS_ASSIGNED=ez1105-hark-demo.vercel.app deployment=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo previous=dpl_6syNsqNq7vwqRF3LNPSqaEHdTmNb')
exact('failed-deploy-log','HARK_WIDTH_ROLLBACK_BYTES result=pass index_and_seam_css=verified')
exact('failed-deploy-log','DEMO_ROLLBACK_ALIAS=ez1105-hark-demo.vercel.app deployment=dpl_6syNsqNq7vwqRF3LNPSqaEHdTmNb previous=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo')
print('HARK_FIXED_RECOVERY previous_candidate_ready=1 exact_409=1 rollback_bytes=1 no_new_candidate=1')
rr=read('recovery-run')
assert rr['id']==51593376816 and rr['run_attempt']==1 and rr['status']=='completed' and rr['conclusion']=='failure'
assert rr['head_sha']=='aa801d9f5aa23e9724a9445281859ebd5f254633' and rr['head_branch']=='ci/hark-notice-shop-fixed-release-r2-20261224'
rj=read('recovery-jobs')
assert rj['total_count']==2
assert any(x['id']==159463976555 and x['status']=='completed' and x['conclusion']=='success' for x in rj['jobs'])
assert any(x['id']==159464357341 and x['status']=='completed' and x['conclusion']=='failure' for x in rj['jobs'])
exact('recovery-deploy-log','DEMO_CANDIDATE_TRANSACTION release=e4ca6756bcca562302fead5cf89fb89eceeb55f5cc736cfd759f121821e592c0 source=323323c2a62addc12972ace3f5c255cb063d95de dist=5e0ae8b25ae98165fa124f1f77d30e7c11cde5b3 manifest=ed5576d6c983412ca52341160b3f709f4ab93e7160e96380aa9807f5e0e47fb3 files=409')
exact('recovery-deploy-log','VERCEL_FILE_TREE_MATCH deployment=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo files=409 inlined=0 recovered_bytes_verified=0 sha1=all-match api_src_prefix=normalized')
exact('recovery-deploy-log','VERCEL_IMMUTABLE_ENTRY result=pass direct=0 protected_api=6 total=6 no_share=1')
exact('recovery-deploy-log','HARK_DEMO_CONVERGENCE_GATE result=pass consecutive=2 normal_bust=456 index_paths=2 js=74 css=37 seam=1')
exact('recovery-deploy-log','HARK_WIDTH_ROLLBACK_BYTES result=pass index_and_seam_css=verified')
exact('recovery-deploy-log','DEMO_ROLLBACK_ALIAS=ez1105-hark-demo.vercel.app deployment=dpl_6syNsqNq7vwqRF3LNPSqaEHdTmNb previous=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo')
assert len([s for s in lines('recovery-deploy-log') if s.startswith('HARK_SLEIGH_STATIC result=fail reason=page.evaluate: Error: static-atomic-ready ') and '"engine":"webkit","width":320,"theme":"light","mode":"cold-reduced"' in s and '"reason":"frame-deadline"' in s and '"frames":5' in s and '"maxCount":0' in s])==1
print('HARK_FIXED_RECOVERY prior_convergence=1 prior_rollback=1 previous_failure_frame_deadline=1 no_new_candidate=1')
r3=read('recovery3-run')
assert r3['id']==51597718366 and r3['run_attempt']==1 and r3['status']=='completed' and r3['conclusion']=='failure'
assert r3['head_sha']=='83f29dab5005889cd75a5cc3c4ae79d14e324a45' and r3['head_branch']=='ci/hark-notice-shop-fixed-release-r3-20261224'
j3=read('recovery3-jobs')
assert j3['total_count']==2
assert any(x['id']==159478495885 and x['status']=='completed' and x['conclusion']=='success' for x in j3['jobs'])
assert any(x['id']==159478738085 and x['status']=='completed' and x['conclusion']=='failure' for x in j3['jobs'])
log3=lines('recovery3-deploy-log')
frames=[json.loads(x[len('HARK_STATIC_FRAME_ENV '):]) for x in log3 if x.startswith('HARK_STATIC_FRAME_ENV ')]
assert len(frames)==2 and {x['engine'] for x in frames}=={'chromium','webkit'} and all(x['where']=='prealias' and x['count']==6 and x['elapsed']<=1000 and x['visible'] is True for x in frames)
exact('recovery3-deploy-log','VERCEL_FILE_TREE_MATCH deployment=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo files=409 inlined=0 recovered_bytes_verified=0 sha1=all-match api_src_prefix=normalized')
assert len([x for x in log3 if 'line 410, in verify_immutable_entry' in x])==1
assert not any(x.startswith('DEMO_ALIAS_ASSIGNED=') for x in log3)
exact('recovery3-deploy-log','HARK_WIDTH_ROLLBACK_BYTES result=pass index_and_seam_css=verified')
exact('recovery3-deploy-log','DEMO_ROLLBACK_NOT_NEEDED active=dpl_6syNsqNq7vwqRF3LNPSqaEHdTmNb')
print('HARK_FIXED_RECOVERY previous_prealias_frame_env=2 prior_alias_unchanged=1 exact_409=1 no_new_candidate=1')
r4=read('recovery4-run')
assert r4['id']==51602127075 and r4['run_attempt']==1 and r4['status']=='completed' and r4['conclusion']=='failure'
assert r4['head_sha']=='4beaf988474d1402293bb06f84f94ba33ea4b87b' and r4['head_branch']=='ci/hark-notice-shop-fixed-release-r4-20261224'
j4=read('recovery4-jobs')
assert j4['total_count']==2
assert any(x['id']==159493212264 and x['status']=='completed' and x['conclusion']=='success' for x in j4['jobs'])
assert any(x['id']==159493446475 and x['status']=='completed' and x['conclusion']=='failure' for x in j4['jobs'])
log4=lines('recovery4-deploy-log')
frames4=[json.loads(x[len('HARK_STATIC_FRAME_ENV '):]) for x in log4 if x.startswith('HARK_STATIC_FRAME_ENV ')]
assert len(frames4)==2 and {x['engine'] for x in frames4}=={'chromium','webkit'} and all(x['where']=='prealias' and x['count']==6 and x['elapsed']<=1000 and x['visible'] is True for x in frames4)
exact('recovery4-deploy-log','VERCEL_FILE_TREE_MATCH deployment=dpl_8Y5A2c6r4bcrKfzRD5GFg5hYiQDo files=409 inlined=0 recovered_bytes_verified=0 sha1=all-match api_src_prefix=normalized')
exact('recovery4-deploy-log','AssertionError: Expected known Vercel SSO protection absent; no bypass')
assert not any(x.startswith('DEMO_ALIAS_ASSIGNED=') for x in log4)
exact('recovery4-deploy-log','HARK_WIDTH_ROLLBACK_BYTES result=pass index_and_seam_css=verified')
exact('recovery4-deploy-log','DEMO_ROLLBACK_NOT_NEEDED active=dpl_6syNsqNq7vwqRF3LNPSqaEHdTmNb')
print('HARK_FIXED_RECOVERY prior_schema_assertion=1 prior_alias_unchanged=1 exact_409=1')
