import os,json,sys
e=os.environ
old=('1c422f0114524765e31baae47a585d662b00dbf7c12407bac908b88599fe46cd','b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb','eaf0cb4d1b7e5297e7bc80dcef561add204d67f20a9f1eb8ef166c2ee31fec70')
candidate=('696ccdf78a2cc28398542849b2a48e73c5a604401538851fdff811897a1f4d70','d59a43116a09ce8e09cca7b953e9525c52545281fba40c5ee174f817997a96b7','cdad3fc8d3d8da659c529ead47d786170ec61ac4781d413fdf7f00fe0793012f')
jobs=('GEOMETRY_WEBKIT_OLD_NORMAL','GEOMETRY_WEBKIT_CANDIDATE_NORMAL','GEOMETRY_WEBKIT_OLD_REDUCED','GEOMETRY_WEBKIT_CANDIDATE_REDUCED','THEME_ROUTE_OLD','THEME_ROUTE_CANDIDATE')
ok=e.get('ADMIT_RESULT')=='success' and e.get('GITHUB_RUN_ATTEMPT')=='1'
for job in jobs:
 expected=old if '_OLD' in job else candidate
 result=e.get(job+'_RESULT','missing');result=result if result in ('success','failure','cancelled','skipped') else 'missing'
 exact=tuple(e.get(job+'_'+k) for k in ('MANIFEST','INDEX','WIRE'))==expected
 print('HARK_WEBKIT_DIAGNOSTIC_JOB '+json.dumps({'job':job,'result':result,'exact_bytes':exact,'diagnostic_only':1,'deployment':0,'production':0},separators=(',',':')))
 ok=ok and result=='success' and exact
print('HARK_WEBKIT_DIAGNOSTIC_RESULT result='+('pass' if ok else 'fail')+' fixed_jobs=6 geometry_ready_jobs=4 independent_theme_jobs=2 release_eligible=0 full_precheck=0 deployment=0 production=0')
sys.exit(0 if ok else 1)
