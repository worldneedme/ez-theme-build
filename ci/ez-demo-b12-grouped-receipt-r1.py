"""Verify immutable same-run worker evidence, never transport masked values."""
import os,json,subprocess,re,tempfile,base64, pathlib,sys,time
BRANCH='ci/ez-demo-b12-regression-grouped-receipt-20261229-r1'
MARKER=BRANCH+'.request'
WORKFLOW='.github/workflows/'+BRANCH.split('/')[-1]+'.yml'
PRIOR='ci/ez-demo-b12-regression-grouped-20261229-r2'
PRIOR_WORKFLOW='.github/workflows/'+PRIOR.split('/')[-1]+'.yml'
PRIOR_FILES={'old_workflow_blob':PRIOR_WORKFLOW,
'old_controller_blob':'ci/ez-demo-b12-regression-grouped-r2.py',
**{'old_'+s+'_blob':'ci/ez-b12-legacy-'+s+'.py' for s in ('shop','stock','tilt','ui','width')}}
KEYS={'approved_control','approved_trigger','prior_control','prior_trigger','prior_run','prior_commerce_job','prior_native_ch_job','prior_native_wk_job','prior_verdict_job'}|set(PRIOR_FILES)
def unique(p):
 d=dict(p)
 assert len(d)==len(p)
 return d
def main():
 x=json.loads(os.environ.pop('INPUT_JSON'),object_pairs_hook=unique)
 assert set(x)==KEYS
 for k,v in x.items():
  assert type(v)is str and re.fullmatch(r'[0-9]{6,20}' if k.endswith(('_run','_job')) else r'[0-9a-f]{40}',v)
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower()
 assert re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo)
 assert e['RUNNER_ENVIRONMENT']=='github-hosted' and e['GITHUB_ACTOR'].lower()==owner and e['GITHUB_TRIGGERING_ACTOR'].lower()==owner
 assert e['GITHUB_EVENT_NAME']=='push' and e['GITHUB_RUN_ATTEMPT']=='1' and e['GITHUB_SHA']==x['approved_trigger'] and e['GITHUB_REF']=='refs/heads/'+BRANCH and e['GITHUB_WORKFLOW_REF']==repo+'/'+WORKFLOW+'@refs/heads/'+BRANCH
 ev=json.loads(pathlib.Path(e['GITHUB_EVENT_PATH']).read_text())
 assert ev['before']==x['approved_control'] and ev['after']==x['approved_trigger'] and ev['ref']==e['GITHUB_REF'] and ev['created'] is False and ev['forced'] is False and ev['deleted'] is False
 assert ev['sender']['login'].lower()==owner and len(ev['commits'])==1 and ev['commits'][0]['id']==x['approved_trigger']
 # No raw logs on disk outside isolated runner-private cache. No INPUT_JSON passed to gh child.
 with tempfile.TemporaryDirectory(prefix='grouped-receipt-',dir=e['RUNNER_TEMP']) as cache:
  os.chmod(cache,0o700)
  verify(x,repo,owner,cache)
def verify(x,repo,owner,cache):
 child=dict(os.environ,XDG_CACHE_HOME=cache,GH_PROMPT_DISABLED='1',NO_COLOR='1',GH_NO_UPDATE_NOTIFIER='1')
 def gh(*a):return subprocess.check_output(['gh',*a],text=True,stderr=subprocess.DEVNULL,timeout=120,env=child)
 def api(p):return json.loads(gh('api','--method','GET','repos/'+repo+p))
 def pin(c,t,m):
  diff=api('/compare/'+c+'...'+t)
  assert diff['ahead_by']==1 and diff['behind_by']==0 and len(diff['commits'])==1 and diff['commits'][0]['sha']==t
  assert diff['commits'][0]['parents'][0]['sha']==c and len(diff['commits'][0]['parents'])==1
  assert len(diff['files'])==1 and diff['files'][0]['filename']==m and diff['files'][0]['status']=='added' and diff['files'][0]['additions']==1 and diff['files'][0]['deletions']==0
  z=api('/contents/'+m+'?ref='+t)
  assert base64.b64decode(z['content'])==b'operation=one-shot-demo-preview\n'
 pin(x['approved_control'],x['approved_trigger'],MARKER)
 pin(x['prior_control'],x['prior_trigger'],PRIOR+'.request')
 assert api('/git/ref/heads/'+PRIOR)['object']['sha']==x['prior_trigger']
 for k,path in PRIOR_FILES.items():
  for ref in (x['prior_control'],x['prior_trigger']):
   assert api('/contents/'+path+'?ref='+ref)['sha']==x[k]
 def exact_run(r,num,head,branch,path,terminal):
  assert r['id']==num and r['head_sha']==head and r['head_branch']==branch and r['event']=='push' and r['run_attempt']==1
  assert r['path'].split('@')[0]==path and r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower()
  assert r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner
  if terminal:assert r['status']=='completed' and r['conclusion']=='failure'
  else:assert r['status']=='in_progress' and r['conclusion'] is None
 def unique_run(num,head,branch,path,terminal):
  r=api('/actions/runs/'+str(num));exact_run(r,num,head,branch,path,terminal)
  z=api('/actions/runs?head_sha='+head+'&per_page=100')
  assert z['total_count']==len(z['workflow_runs'])==1
  exact_run(z['workflow_runs'][0],num,head,branch,path,terminal)
  assert api('/actions/workflows/'+str(r['workflow_id']))['path']==path
  return r
 for i in range(5):
  try:
   unique_run(int(os.environ['GITHUB_RUN_ID']),x['approved_trigger'],BRANCH,WORKFLOW,False)
   break
  except (AssertionError,subprocess.SubprocessError):
   if i==4:raise
   time.sleep(3)
 run=int(x['prior_run'])
 unique_run(run,x['prior_trigger'],PRIOR,PRIOR_WORKFLOW,True)
 js=api('/actions/runs/'+str(run)+'/jobs?filter=latest&per_page=100');jobs={x['name']:x for x in js['jobs']};assert js['total_count']==len(jobs)==4 and set(jobs)=={'commerce','native_ch','native_wk','verdict'}
 assert all(j['run_id']==run and j['status']=='completed' and j['id']==int(x['prior_'+k+'_job']) for k,j in jobs.items())
 assert {k:v['conclusion'] for k,v in jobs.items()}=={'commerce':'success','native_ch':'success','native_wk':'success','verdict':'failure'}
 gates={'commerce':{'shop':'Original strict paired Shop 20 rows both native engines','stock':'Original strict paired Stock 20 rows both native engines'},'native_ch':{'tilt':'Original strict native tactile and reduced motion','ui':'Original strict native UI Max auth and contrast','width':'Original exact archived/current width pair'},'native_wk':{'tilt':'Original strict native tactile and reduced motion','ui':'Original strict native UI Max auth and contrast','width':'Original exact archived/current width pair'}}
 total=warnings=0
 def parse(j):
  text=gh('run','view','-R',repo,'--job',str(j['id']),'--log')
  rows=[]
  for line in text.splitlines():
   p=line.split('\t',2)
   if len(p)!=3:continue
   a=re.sub(r'\x1b\[[0-9;]*m','',p[2]).split(' ',1)
   if len(a)==2:rows.append((p[1],a[1].strip()))
  return rows
 for key,gs in gates.items():
  j=jobs[key];st={s['name']:s['conclusion'] for s in j['steps']}
  for step in ['Admit exact unique first run','Read exact protected candidate, immutable old baseline and authorized fixed map','Compile corrected exact private source and record local wire commitment','Require every original independent native gate','Verify same authorized B6 fixed alias and protected map after native gate','Cleanup private input and logs',*gs.values()]:assert st.get(step)=='success'
  rows=parse(j);engine='webkit' if key=='native_wk' else 'chromium';group='commerce' if key=='commerce' else 'native'
  f='EZ_B12_LEGACY_FRESH group='+group+' engine='+engine+' expected_four=1 canonical413=1 wire409=1 tutorials107=1 exclusions4=1 separate_native_gates=1 no_values=1 production=0'
  assert rows.count(('Compile corrected exact private source and record local wire commitment',f))==1
  for gate,step in gs.items():
   msg='EZ_B12_LEGACY_GATE gate='+gate+' engine='+engine+' fresh_wire=1 result=pass no_upload=1 production=0'
   assert rows.count((step,msg))==1;total+=1
  agg='EZ_B12_LEGACY_GROUP '+('shop=success stock=success' if key=='commerce' else 'tilt=success ui=success width=success')
  assert rows.count(('Require every original independent native gate',agg))==1
  expected={f"##[warning]Skip output '{k}' since it may contain secret." for k in ('canonical','wire','index1','index2')}
  actual=[m for st,m in rows if st=='Complete job' and m.startswith('##[warning]Skip output ')]
  assert set(actual)==expected and len(actual)==4;warnings+=len(actual)
  if key!='commerce':assert rows.count(('Compile corrected exact private source and record local wire commitment','EZ_WIDTH_ARCHIVE verified_archive=1 manifest413=1 wire409=1 stamp3=1 tar_equal416=1 exact_old_index=1 two_local_origins=1 original_comparator=1 no_values=1 production=0'))==1
  print('PRIOR_WORKER_PROOF',key,'fresh_exact_four=1 gates='+str(len(gs)),'group=pass transport_masked4=1')
 v=jobs['verdict'];rows=parse(v)
 assert [s['conclusion'] for s in v['steps'] if s['name']=='Run set -euo pipefail']==['failure']
 assert_not=[m for _,m in rows if m.startswith('EZ_B12_LEGACY_ALL_EXACT ') or m.startswith('EZ_B12_LEGACY_STRICT ')]
 assert not assert_not and sum(m=='##[error]Process completed with exit code 1.' for _,m in rows)==1
 assert total==8 and warnings==12
 print('PRIOR_GROUPED_READONLY_RECEIPT workers3=1 actual_native8=1 fresh_three_expected4=1 masked_outputs12=1 original_verdict_failure_retained=1 same_run_attempt1=1 old_controls_exact=1 no_masked_values_transmitted=1 no_values=1 production=0')
 
if __name__=='__main__':
 try:main()
 except Exception:
  print('GROUPED_RECEIPT_REJECTED no_values=1 production=0',flush=True)
  sys.exit(1)
