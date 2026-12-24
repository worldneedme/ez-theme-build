import json,sys,re,subprocess
from pathlib import Path
P=Path(sys.argv[1]);out=Path(sys.argv[2])
head='a8421b1d954c573f0877c7276bfdab045a7d5e0b';source='54f55ad9146dbf16a9d2552875ab79fd7452670a'
runid=51525371797;manifest='23064e88283ba73dd576324d008de01c45a196a66e5f9cd15cb1ab287c286a5f';index='000ff4c7c70220e87338210c6c6c58e37086a8f02fe7afe1300ee7d2248f0231'
def must(ok,stage):
 if not ok:raise SystemExit('HARK_SG_INHERITED result=fail stage='+stage)
def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
run=json.loads((P/'run.json').read_text())
must(run['id']==runid and run['workflow_id']==466467776 and run['head_sha']==head and run['run_attempt']==1 and run['status']=='completed' and run['conclusion']=='failure' and run['event']=='push' and run['head_branch']=='ci/sg-production-shop-grid-20261224','run_identity')
jobs=json.loads((P/'jobs.json').read_text())
expected={'admission':159238727551,'webkit / arm':159238867037,'chromium / arm':159238867059,'webkit_ui / arm':159238867105,'webkit_width / arm':159238867114,'chromium_width / arm':159238867149,'chromium_ui / arm':159238867231,'verdict':159245906113,'seal':159245993534}
must(jobs['total_count']==len(expected) and len(jobs['jobs'])==len(expected),'jobs_count')
for job in jobs['jobs']:
 n=job['name'];must(n in expected and job['id']==expected[n] and job['run_id']==runid and job['status']=='completed' and job['conclusion']==('failure' if n=='seal' else 'success'),'job_'+str(job['id']))
 must(job.get('head_sha')==head,'job_head')
 if n=='seal':
  steps={x['number']:x for x in job['steps']}
  names={12:'Compile exactly accepted source and revalidate all 412 mapped files with original manifest',14:'Retain every previously passed SG-specific browser regression on the same bytes',15:'Verify same-build 20-row shop period grid on both engines before packaging',16:'Verify predecessor asset bytes and triple entry compatibility on two roots',18:'Encrypt only exact allowlisted static package for pinned SG recipient and remove plaintext transport'}
  for k,nm in names.items():must(steps[k]['name']==nm and steps[k]['conclusion']==('failure' if k==16 else 'skipped' if k==18 else 'success'),'seal_step_'+str(k))
must(git('rev-parse',head)==head,'prior_commit_available')
# The entire previous tree remains unchanged except the new R2 admission/diagnostics
# and the exact compatibility-driver instrumentation, not the inherited worker/gates.
allowed={'ci/sg-production-shop-grid-r2.request','ci/sg-grid-sync-admit-r2.sh','ci/sg-grid-r1-proof.py','ci/sg-grid-r1-proof.sh','ci/sg-grid-compat-entry.cjs','ci/sg-grid-compat-diagnose.py','.github/workflows/sg-production-shop-grid-20261224-r2.yml'}
changed=set(git('diff','--name-only',head,'HEAD').splitlines())
must(changed<=allowed and {'ci/sg-production-shop-grid-r2.request','ci/sg-grid-r1-proof.py','.github/workflows/sg-production-shop-grid-20261224-r2.yml'}<=changed,'unchanged_inherited_tree')
def actual(id):
 lines=(P/f'{id}.log').read_text(errors='strict').splitlines()
 return [re.sub(r'\x1b\[[0-9;]*m','',l).split(' ',1)[1] for l in lines if re.match(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+Z ',l)]
def one(ls,line,stage):must(ls.count(line)==1,stage)
arms=[i for n,i in expected.items() if n.endswith(' / arm')]
for i in arms:
 ls=actual(i);one(ls,'HARK_FULL_BUILD result=pass source='+source+' exact_files=412 scoped_width_only=pass manifest='+manifest,'arm_'+str(i))
v=actual(expected['verdict'])
one(v,'HARK_WIDTH_ARTIFACT manifest='+manifest+' index='+index+' outputs=412 demo_base=413 arms=6 scope=verified','verdict_manifest')
one(v,'HARK_WIDTH result=pass rows_per_engine=208 classic_arms=2 ui_arms=2 fixed_candidate_untested=1 release_approved=0','verdict_gates')
s=actual(expected['seal'])
one(s,'HARK_SG_SEAL_EXACT_BYTES result=pass files=412 manifest='+manifest+' index='+index,'seal_manifest')
stages=['sg-notices','faq','particles','calendar','notices-chromium','notices-webkit','winter-composition']
for stage in stages:one(s,'HARK_SG_LEGACY stage='+stage+' result=pass','legacy_'+stage)
for r in (1,2,3):one(s,f'[SMOKE PASS] round={r} checks=11 assets=4','smoke_'+str(r))
one(s,'HARK_PERIOD_ARTIFACT allowlisted_png=24 receipt=1 rows=20 layout_grid=1 production=0','grid_prior')
receipt={'prior_run':runid,'prior_head':head,'source':source,'manifest':manifest,'index':index,'compiled_files':412,'jobs':expected,'inherited_arms':6,'width_rows_per_engine':208,'inherited_legacy':stages,'prior_smoke_rounds':3,'prior_grid_rows':20,'prior_compatibility_pass':False,'same_gate_tree':True,'production':0}
out.write_text(json.dumps(receipt,sort_keys=True)+'\n')
print('HARK_SG_INHERITED result=pass run='+str(runid)+' same_tree=1 arms=6 widths=208 legacy=7 prior_smoke=3 prior_grid=20 prior_compat=0 manifest='+manifest+' index='+index+' production=0')
