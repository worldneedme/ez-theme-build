"""Independent ordinary browser real-background witness; exact B6 guards reused."""
import importlib.util,os,json,re,sys,hashlib,subprocess,shutil,time,urllib.error,urllib.request,urllib.parse
from pathlib import Path
spec=importlib.util.spec_from_file_location('native',Path(__file__).with_name('ez-demo-snowcap-native-b6-r1.py'))
n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
b=n.b
MARKER='ci/ez-demo-snowcap-ordinary-background-20261229-r8.request'
b.MARKER=n.MARKER=MARKER
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-ordinary-background-20261229-r8';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r8.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
 b.req(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo) and run_id>0 and trigger!=control)
 b.req(e['GITHUB_EVENT_NAME']=='push' and e['GITHUB_RUN_ATTEMPT']=='1' and e['GITHUB_SHA']==trigger and e['GITHUB_REF']==ref and e['GITHUB_WORKFLOW_REF']==repo+'/'+path+'@'+ref)
 b.req(e['RUNNER_ENVIRONMENT']=='github-hosted' and e['GITHUB_ACTOR'].lower()==owner and e['GITHUB_TRIGGERING_ACTOR'].lower()==owner)
 b.req(x['source_repository'].split('/')[0].lower()==owner and x['source_repository'].lower()!=repo.lower())
 b.req(ev['before']==control and ev['after']==trigger and ev['ref']==ref and ev['created'] is False and ev['forced'] is False and ev['deleted'] is False)
 b.req(ev['sender']['login'].lower()==owner and ev['repository']['full_name'].lower()==repo.lower() and len(ev['commits'])==1 and ev['commits'][0]['id']==trigger)
 event_commit=ev['commits'][0]
 if {'added','modified','removed'} <= event_commit.keys():b.req(event_commit['added']==[MARKER] and not event_commit['modified'] and not event_commit['removed'])
 token=e['GH_ADMISSION_TOKEN'];b.req(bool(token.strip()))
 class NoAdmissionRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError()
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoAdmissionRedirect())
 def get(resource,params=None):
  url='https://api.github.com/repos/'+repo+resource
  if params:url+='?'+urllib.parse.urlencode(params)
  q=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-direct-admission'},method='GET')
  with op.open(q,timeout=12) as r:
   b.req(r.status==200);raw=r.read(2*1024*1024+1);b.req(len(raw)<=2*1024*1024);return json.loads(raw)
 def exact(r):
  b.req(r['id']==run_id and r['run_attempt']==1 and r['head_sha']==trigger and r['head_branch']==branch and r['event']=='push')
  b.req(r['path'] in (path,path+'@'+ref) and r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower())
  b.req(r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner and type(r['workflow_id']) is int and r['workflow_id']>0)
  b.req(r['status'] in ('queued','requested','pending','in_progress') and r['conclusion'] is None)
 for tries in range(6):
  try:
   r=get('/actions/runs/'+str(run_id));exact(r)
   z=get('/actions/runs',{'head_sha':trigger,'per_page':100});count=z['total_count'];runs=z['workflow_runs'];b.req(type(count) is int and 0<=count<=1 and len(runs)==count)
   if count==1:
    exact(runs[0]);b.req(runs[0]['workflow_id']==r['workflow_id']);wf=get('/actions/workflows/'+str(r['workflow_id']));b.req(wf['id']==r['workflow_id'] and wf['path']==path)
    if r['status']=='in_progress' and runs[0]['status']=='in_progress':
     print('EZ_DIRECT_RUN_ADMISSION pass attempt=1 exact_run=1 unique_head=1 owner=1 readonly=1',flush=True);return
  except urllib.error.HTTPError as ex:
   if ex.code not in (404,500,502,503,504):raise RuntimeError()
  except (TimeoutError,urllib.error.URLError):pass
  if tries<5:time.sleep(3*(tries+1))
 raise RuntimeError()

b.admit_actual_run=admit_actual_run
theme=os.environ.get('ORDINARY_THEME')
def req(v):b.req(v)
def admit():
 req(theme in ('light','dark'))
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 ordinary_run=x.pop('prior_ordinary_run');ordinary_trigger=x.pop('prior_ordinary_trigger')
 ordinary2=x.pop('prior_ordinary_r2_run');ordinary2_trigger=x.pop('prior_ordinary_r2_trigger')
 ordinary3=x.pop('prior_ordinary_r3_run');ordinary3_trigger=x.pop('prior_ordinary_r3_trigger')
 ordinary4=x.pop('prior_ordinary_r4_run');ordinary4_trigger=x.pop('prior_ordinary_r4_trigger')
 ordinary5=x.pop('prior_ordinary_r5_run');ordinary5_trigger=x.pop('prior_ordinary_r5_trigger')
 ordinary6=x.pop('prior_ordinary_r6_run');ordinary6_trigger=x.pop('prior_ordinary_r6_trigger')
 ordinary7=x.pop('prior_ordinary_r7_run');ordinary7_trigger=x.pop('prior_ordinary_r7_trigger')
 capability=x.pop('ordinary_popup_capability_run');capability_trigger=x.pop('ordinary_popup_capability_trigger')
 req(all(type(v)is str and re.fullmatch('[0-9]{6,20}',v) for v in (ordinary7,capability)) and all(type(v)is str and re.fullmatch('[a-f0-9]{40}',v) for v in (ordinary7_trigger,capability_trigger)))
 req(type(ordinary6)is str and re.fullmatch('[0-9]{6,20}',ordinary6) and type(ordinary6_trigger)is str and re.fullmatch('[a-f0-9]{40}',ordinary6_trigger))
 req(type(ordinary5)is str and re.fullmatch('[0-9]{6,20}',ordinary5) and type(ordinary5_trigger)is str and re.fullmatch('[a-f0-9]{40}',ordinary5_trigger))
 req(type(ordinary4)is str and re.fullmatch('[0-9]{6,20}',ordinary4) and type(ordinary4_trigger)is str and re.fullmatch('[a-f0-9]{40}',ordinary4_trigger))
 req(type(ordinary3)is str and re.fullmatch('[0-9]{6,20}',ordinary3) and type(ordinary3_trigger)is str and re.fullmatch('[a-f0-9]{40}',ordinary3_trigger))
 req(type(ordinary2)is str and re.fullmatch('[0-9]{6,20}',ordinary2) and type(ordinary2_trigger)is str and re.fullmatch('[a-f0-9]{40}',ordinary2_trigger))
 req(type(ordinary_run)is str and re.fullmatch('[0-9]{6,20}',ordinary_run) and type(ordinary_trigger)is str and re.fullmatch('[a-f0-9]{40}',ordinary_trigger))
 req((n.engine,theme) in (('chromium','light'),('chromium','dark')))
 prior=x.pop('prior_native_run');trigger=x.pop('prior_native_trigger');fixture=x.pop('ordinary_fixture_harness_sha256')
 req(type(prior)is str and re.fullmatch('[0-9]{6,20}',prior) and type(trigger)is str and re.fullmatch('[a-f0-9]{40}',trigger) and type(fixture)is str and re.fullmatch('[a-f0-9]{64}',fixture))
 # Prior native run is immutable evidence association only, never a vote here.
 token=os.environ['GH_ADMISSION_TOKEN']
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 url='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+prior
 q=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-ordinary-proof'})
 with op.open(q,timeout=15) as res:
  data=json.loads(res.read(2097153));req(res.status==200 and data['head_sha']==trigger and data['event']=='push' and data['run_attempt']==1 and data['status']=='completed' and data['conclusion']=='failure' and data['path'] in ('.github/workflows/ez-demo-snowcap-native-20261229-b6-r1.yml','.github/workflows/ez-demo-snowcap-native-20261229-b6-r1.yml@refs/heads/ci/ez-demo-snowcap-native-20261229-b6-r1'))
 # Earlier actual ordinary background result: bind sole WK light success, no full-product vote.
 def get_prior(suffix,run=ordinary_run):
  u='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+run+suffix
  q=urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-ordinary-proof'})
  with op.open(q,timeout=15) as res:
   raw=res.read(2097153);req(res.status==200 and len(raw)<=2097152);return json.loads(raw)
 old=get_prior('');old_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r1.yml'
 req(old['head_sha']==ordinary_trigger and old['event']=='push' and old['run_attempt']==1 and old['status']=='completed' and old['conclusion']=='failure' and old['path'] in (old_path,old_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r1'))
 jobs=get_prior('/jobs?filter=latest&per_page=100');expected={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','native (candidate, webkit, dark)':'failure','native (candidate, webkit, light)':'success','verdict':'failure'}
 req(jobs['total_count']==5 and len(jobs['jobs'])==5 and {j['name']:j['conclusion'] for j in jobs['jobs']}==expected and all(j['status']=='completed' and j['run_id']==int(ordinary_run) for j in jobs['jobs']))
 old2=get_prior('',ordinary2);old2_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r2.yml'
 req(old2['head_sha']==ordinary2_trigger and old2['event']=='push' and old2['run_attempt']==1 and old2['status']=='completed' and old2['conclusion']=='failure' and old2['path'] in (old2_path,old2_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r2'))
 jobs2=get_prior('/jobs?filter=latest&per_page=100',ordinary2);expected2={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','native (candidate, webkit, dark)':'success','verdict':'failure'}
 req(jobs2['total_count']==4 and len(jobs2['jobs'])==4 and {j['name']:j['conclusion'] for j in jobs2['jobs']}==expected2 and all(j['status']=='completed' and j['run_id']==int(ordinary2) for j in jobs2['jobs']))
 old3=get_prior('',ordinary3);old3_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r3.yml'
 req(old3['head_sha']==ordinary3_trigger and old3['event']=='push' and old3['run_attempt']==1 and old3['status']=='completed' and old3['conclusion']=='failure' and old3['path'] in (old3_path,old3_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r3'))
 jobs3=get_prior('/jobs?filter=latest&per_page=100',ordinary3);expected3={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','verdict':'failure'}
 req(jobs3['total_count']==3 and len(jobs3['jobs'])==3 and {j['name']:j['conclusion'] for j in jobs3['jobs']}==expected3 and all(j['status']=='completed' and j['run_id']==int(ordinary3) for j in jobs3['jobs']))
 old4=get_prior('',ordinary4);old4_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r4.yml'
 req(old4['head_sha']==ordinary4_trigger and old4['event']=='push' and old4['run_attempt']==1 and old4['status']=='completed' and old4['conclusion']=='failure' and old4['path'] in (old4_path,old4_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r4'))
 jobs4=get_prior('/jobs?filter=latest&per_page=100',ordinary4);expected4={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','verdict':'failure'}
 req(jobs4['total_count']==3 and len(jobs4['jobs'])==3 and {j['name']:j['conclusion'] for j in jobs4['jobs']}==expected4 and all(j['status']=='completed' and j['run_id']==int(ordinary4) for j in jobs4['jobs']))
 old5=get_prior('',ordinary5);old5_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r5.yml'
 req(old5['head_sha']==ordinary5_trigger and old5['event']=='push' and old5['run_attempt']==1 and old5['status']=='completed' and old5['conclusion']=='failure' and old5['path'] in (old5_path,old5_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r5'))
 jobs5=get_prior('/jobs?filter=latest&per_page=100',ordinary5);expected5={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','verdict':'failure'}
 req(jobs5['total_count']==3 and len(jobs5['jobs'])==3 and {j['name']:j['conclusion'] for j in jobs5['jobs']}==expected5 and all(j['status']=='completed' and j['run_id']==int(ordinary5) for j in jobs5['jobs']))
 old6=get_prior('',ordinary6);old6_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r6.yml'
 req(old6['head_sha']==ordinary6_trigger and old6['event']=='push' and old6['run_attempt']==1 and old6['status']=='completed' and old6['conclusion']=='failure' and old6['path'] in (old6_path,old6_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r6'))
 jobs6=get_prior('/jobs?filter=latest&per_page=100',ordinary6);expected6={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','verdict':'failure'}
 req(jobs6['total_count']==3 and len(jobs6['jobs'])==3 and {j['name']:j['conclusion'] for j in jobs6['jobs']}==expected6 and all(j['status']=='completed' and j['run_id']==int(ordinary6) for j in jobs6['jobs']))
 old7=get_prior('',ordinary7);old7_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r7.yml'
 req(old7['head_sha']==ordinary7_trigger and old7['event']=='push' and old7['run_attempt']==1 and old7['status']=='completed' and old7['conclusion']=='failure' and old7['path'] in (old7_path,old7_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r7'))
 jobs7=get_prior('/jobs?filter=latest&per_page=100',ordinary7);expected7={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','verdict':'failure'}
 req(jobs7['total_count']==3 and len(jobs7['jobs'])==3 and {j['name']:j['conclusion'] for j in jobs7['jobs']}==expected7 and all(j['status']=='completed' and j['run_id']==int(ordinary7) for j in jobs7['jobs']))
 cap=get_prior('',capability);cap_path='.github/workflows/ez-native-wm-ch-popup-20261229-r1.yml'
 req(cap['head_sha']==capability_trigger and cap['event']=='push' and cap['run_attempt']==1 and cap['status']=='completed' and cap['conclusion']=='failure' and cap['path'] in (cap_path,cap_path+'@refs/heads/ci/ez-native-wm-ch-popup-20261229-r1'))
 cj=get_prior('/jobs?filter=latest&per_page=100',capability);ce={'probe (independent)':'success','probe (popup)':'failure','probe (normal_opener)':'success','verdict':'failure'}
 req(cj['total_count']==4 and len(cj['jobs'])==4 and {j['name']:j['conclusion'] for j in cj['jobs']}==ce and all(j['status']=='completed' and j['run_id']==int(capability) for j in cj['jobs']))
 print('EZ_ORDINARY_PRIOR_BACKGROUND wk_light_success=1 wk_dark_success=1 remaining_exact=2 prior_ch_diagnostic_red=1 prior_ch_restore_red=1 prior_ch_focus_events_red=1 prior_ch_focus_samples_red=1 prior_native_focus_red=1 capability_popup_red_normal_opener_green=1 no_full_product_vote=1',flush=True)
 os.environ['INPUT_JSON']=b.canon(x);n.admit()
 n.put(b.P/'ordinary-extra.json',{'prior_native_run':prior,'prior_native_trigger':trigger,'ordinary_fixture_harness_sha256':fixture})
def prepare():
 n.prepare()
 z=n.read(n.extra);v=n.read(b.P/'ordinary-extra.json')
 for d,key in ((b.W/'proof','proof_ref'),(b.W/'historic','historical_ref')):
  req(b.git(d,'rev-parse','HEAD')==z[key] and not b.git(d,'status','--porcelain'))
  for a in [('--get','core.sshCommand'),('--get-regexp',r'^http\\..*\\.extraheader$')]:
   q=subprocess.run(['git','-C',str(d),'config','--local',*a],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)
 adapter=b.W/'control'/'ci/hark-adapt-classic-snow-b-r4.py'
 req(b.h(adapter.read_bytes())=='37e3f15fd153dfef27af156818204d902c9b17603a8e297451656d0679e57dcc')
 # Bind exact prior accepted private input, never print it.
 import ast
 tree=ast.parse(adapter.read_text());nodes=[t for t in tree.body if isinstance(t,ast.Assign) and any(isinstance(k,ast.Name) and k.id=='spec' for k in t.targets)]
 req(len(nodes)==1);spec=json.loads(ast.literal_eval(nodes[0].value.args[0]));selected=[row for row in spec if row[0]=='smoke-hark-winter-composition.cjs'];req(len(selected)==1 and len(selected[0][2])==5)
 d=b.P/'ordinary-fixture';d.mkdir(mode=0o700)
 for source,target,want in [(b.W/'proof'/'harness'/'smoke-hark-winter-composition.cjs',d/'fixture.cjs',v['ordinary_fixture_harness_sha256']),(b.W/'historic'/'harness'/'notice-fixture.readonly',d/'codec.readonly',z['historical_fixture_sha256'])]:
  req(source.is_file() and not source.is_symlink() and b.h(source.read_bytes())==want)
  shutil.copyfile(source,target)
 req(v['ordinary_fixture_harness_sha256']==selected[0][1])
 print('EZ_ORDINARY_PRODUCT_FIXTURE exact_prior_harness=1 exact_codec=1 candidate_bytes_unchanged=1 no_values=1',flush=True)
def run():
 # Build exact same proven disposable layer and use only local isolated fixture.
 req(theme in ('light','dark') and n.engine in ('chromium','webkit'))
 work=b.P/'ordinary-product';work.mkdir(mode=0o700)
 # Shell receives only paths to private read-only bytes and generic control; no secret env.
 env=dict(os.environ);env.update(ORDINARY_WIRE=str(b.wire),ORDINARY_FIXTURE=str(b.P/'ordinary-fixture'),ORDINARY_WORK=str(work))
 control=b.W/'control'/'ci'/'ez-demo-snowcap-ordinary-background-r8.sh'
 subprocess.run(['bash',str(control)],env=env,check=True,timeout=900)
if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'remote':n.remote,'prepare':prepare,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_ORDINARY_PRODUCT_FAIL class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 product_pass=0 production=0',flush=True);sys.exit(78)
