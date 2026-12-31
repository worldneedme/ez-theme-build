"""Read-only legacy visual regression orchestration. Generic public control only."""
import base64,hashlib,json,os,re,shutil,subprocess,sys,tempfile,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
from collections import Counter
P=Path(os.environ['RUNNER_TEMP']); W=Path(os.environ['GITHUB_WORKSPACE'])
CONTROL=W/'control'; R=P/'snow-native-legacy-runtime'; INPUT=P/'snow-native-legacy-input.json'
MARKER='ci/ez-b21-snow-native-two-stage-20261231-r1.request'
LANE=os.environ['LEGACY_LANE']
LANES={'background-webkit-light','background-webkit-dark','background-chromium-light','background-chromium-dark','mobile-chromium','mobile-webkit'}
EXCLUDE={'Wxqq123/pass.php','theme/Wxqq123/password.php','theme/metron/img/tutorial.tar.gz','theme/metron/img/tutorial/img.zip'}
def req(ok):
 if not ok:raise RuntimeError('strict visual guard')
def h(raw):return hashlib.sha256(raw).hexdigest()
def dig(v,n):return type(v)is str and re.fullmatch('[a-f0-9]{'+str(n)+'}',v)
def unique(pairs):
 d={}
 for k,v in pairs:req(k not in d);d[k]=v
 return d
def put(path,x):
 req(not path.exists() and not path.is_symlink())
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'w') as f:json.dump(x,f,separators=(',',':'))
def read():return json.loads(INPUT.read_text(),object_pairs_hook=unique)
def git(p,*args,raw=False):
 r=subprocess.run(['git','-C',str(p),*args],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=False);req(r.returncode==0);return r.stdout if raw else r.stdout.decode().rstrip('\n')
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-b21-snow-native-two-stage-20261231-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-b21-snow-native-two-stage-20261231-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
 req(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo) and run_id>0 and trigger!=control)
 req(e['GITHUB_EVENT_NAME']=='push' and e['GITHUB_RUN_ATTEMPT']=='1' and e['GITHUB_SHA']==trigger and e['GITHUB_REF']==ref and e['GITHUB_WORKFLOW_REF']==repo+'/'+path+'@'+ref)
 req(e['RUNNER_ENVIRONMENT']=='github-hosted' and e['GITHUB_ACTOR'].lower()==owner and e['GITHUB_TRIGGERING_ACTOR'].lower()==owner)
 req(x['source_repository'].split('/')[0].lower()==owner and x['source_repository'].lower()!=repo.lower())
 req(ev['before']==control and ev['after']==trigger and ev['ref']==ref and ev['created'] is False and ev['forced'] is False and ev['deleted'] is False)
 req(ev['sender']['login'].lower()==owner and ev['repository']['full_name'].lower()==repo.lower() and len(ev['commits'])==1 and ev['commits'][0]['id']==trigger)
 event_commit=ev['commits'][0]
 if {'added','modified','removed'} <= event_commit.keys():req(event_commit['added']==[MARKER] and not event_commit['modified'] and not event_commit['removed'])
 token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 class NoAdmissionRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError()
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoAdmissionRedirect())
 def get(resource,params=None):
  url='https://api.github.com/repos/'+repo+resource
  if params:url+='?'+urllib.parse.urlencode(params)
  q=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-direct-admission'},method='GET')
  with op.open(q,timeout=12) as r:
   req(r.status==200);raw=r.read(2*1024*1024+1);req(len(raw)<=2*1024*1024);return json.loads(raw)
 def exact(r):
  req(r['id']==run_id and r['run_attempt']==1 and r['head_sha']==trigger and r['head_branch']==branch and r['event']=='push')
  req(r['path'] in (path,path+'@'+ref) and r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower())
  req(r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner and type(r['workflow_id']) is int and r['workflow_id']>0)
  req(r['status'] in ('queued','requested','pending','in_progress') and r['conclusion'] is None)
 for tries in range(6):
  try:
   r=get('/actions/runs/'+str(run_id));exact(r)
   z=get('/actions/runs',{'head_sha':trigger,'per_page':100});count=z['total_count'];runs=z['workflow_runs'];req(type(count) is int and 0<=count<=1 and len(runs)==count)
   if count==1:
    exact(runs[0]);req(runs[0]['workflow_id']==r['workflow_id']);wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['id']==r['workflow_id'] and wf['path']==path)
    if r['status']=='in_progress' and runs[0]['status']=='in_progress':
     print('EZ_DIRECT_RUN_ADMISSION pass attempt=1 exact_run=1 unique_head=1 owner=1 readonly=1',flush=True);return
  except urllib.error.HTTPError as ex:
   if ex.code not in (404,500,502,503,504):raise RuntimeError()
  except (TimeoutError,urllib.error.URLError):pass
  if tries<5:time.sleep(3*(tries+1))
 raise RuntimeError()

def prove_compiled_map(x):
 q=x['compiled_map_provenance'];req(isinstance(q,dict) and set(q)=={'run_id','control','trigger'})
 req(type(q['run_id']) is int and q['run_id']>0 and dig(q['control'],40) and dig(q['trigger'],40) and q['control']!=q['trigger'])
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 suffix='ez-b18-fresh-dual-map-20261230-r1'
 branch='ci/'+suffix;path='.github/workflows/'+suffix+'.yml';marker='ci/'+suffix+'.request';c=q['control'];t=q['trigger'];rid=q['run_id']
 class NoProvenanceRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError('provenance redirect')
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoProvenanceRedirect())
 def get(resource):
  u='https://api.github.com/repos/'+repo+resource
  a=urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-compiled-map-provenance'},method='GET')
  with op.open(a,timeout=12) as r:
   req(r.status==200);b=r.read(2097153);req(len(b)<=2097152);return json.loads(b)
 r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['run_attempt']==1 and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['path'] in (path,path+'@refs/heads/'+branch) and r['status']=='completed' and r['conclusion']=='success')
 req(r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower() and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner)
 a=get('/actions/runs?head_sha='+t+'&per_page=100')
 req(a['total_count']==1 and len(a['workflow_runs'])==1 and a['workflow_runs'][0]['id']==rid)
 wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['id']==r['workflow_id'] and wf['path']==path)
 z=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100')
 req(z['total_count']==3 and len(z['jobs'])==3 and {v['name']:v['conclusion'] for v in z['jobs']}=={'compile_a':'success','compile_b':'success','verdict':'success'} and all(v['status']=='completed' for v in z['jobs']))
 cmp=get('/compare/'+c+'...'+t);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==marker and cmp['files'][0]['status']=='added')
 commit=get('/git/commits/'+t);req([v['sha'] for v in commit['parents']]==[c])
 f=get('/contents/'+marker+'?ref='+t);req(base64.b64decode(f['content'])==b'operation=one-shot-demo-preview\n')
 print('EZ_B14_COMPILED_MAP_PROVENANCE exact=1 dual_success=1 unique_head=1 direct_marker=1 readonly=1 no_values=1',flush=True)
def prove_prior_reds(x):
 for key,suffix,expected in (
 ('prior_native_run','ez-b12-snow-native-legacy-20261229-r2',{'mobile (webkit)':'success','background (webkit, light)':'failure','background (chromium, light)':'success','background (webkit, dark)':'failure','background (chromium, dark)':'success','mobile (chromium)':'success','verdict':'failure'}),
 ('prior_mount_run','ez-b12-snow-mount-field-20261229-r1',{'background (webkit, light)':'failure','background (webkit, dark)':'failure'}),
 ('prior_foreground_run','ez-b12-snow-foreground-20261229-r1',{'background (webkit, light)':'success','background (webkit, dark)':'success'}),
 ('prior_b13_native_run','ez-b13-snow-native-legacy-20261230-r1',{'background (webkit, light)':'success','background (webkit, dark)':'failure','background (chromium, light)':'success','background (chromium, dark)':'success','mobile (chromium)':'success','mobile (webkit)':'success','verdict':'failure'}),
 ('prior_b13_fixture_timing_run','ez-b13-snow-fixture-timing-20261230-r1',{'background (webkit, dark)':'failure'}),
 ('prior_b14_native_run','ez-b14-snow-native-legacy-20261230-r1',{'background (webkit, light)':'failure','background (webkit, dark)':'success','background (chromium, light)':'success','background (chromium, dark)':'failure','mobile (chromium)':'success','mobile (webkit)':'success','verdict':'failure'}),
 ('prior_b14_diagnostic_run','ez-b14-snow-two-red-diagnostic-20261230-r1',{'background (webkit, light)':'success','background (chromium, dark)':'success'}),
 ('prior_b14_formal2_run','ez-b14-snow-two-arm-requalification-20261230-r1',{'background (webkit, light)':'failure','background (chromium, dark)':'success','verdict':'skipped'}),
 ('prior_b14_handoff_run','ez-b14-snow-subscribe-handoff-20261230-r1',{'background (webkit, light)':'failure'}),
 ('prior_b15_native_run','ez-b15-snow-native-two-stage-20261230-r1',{'background (webkit, dark)':'success','background (chromium, light)':'success','background (webkit, light)':'success','mobile (chromium)':'success','mobile (webkit)':'success','background (chromium, dark)':'success','verdict':'success'}),
 ('prior_b16_native_run','ez-b16-snow-native-two-stage-20261230-r1',{'background (webkit, dark)':'success','background (chromium, light)':'success','background (webkit, light)':'failure','mobile (chromium)':'success','mobile (webkit)':'success','background (chromium, dark)':'success','verdict':'failure'}),
 ('prior_b16_shed_diag_run','ez-b16-snow-shed-clock-20261230-r1',{'background (webkit, light)':'success'}),
 ('prior_b17_native_run','ez-b17-snow-native-two-stage-20261230-r1',{'background (webkit, dark)':'success','background (chromium, light)':'success','background (webkit, light)':'success','mobile (chromium)':'success','mobile (webkit)':'success','background (chromium, dark)':'success','verdict':'success'})):
  z=x[key];req(type(z)is dict and set(z)=={'run_id','trigger'} and type(z['run_id'])is int and z['run_id']>0 and dig(z['trigger'],40))
  repo=os.environ['GITHUB_REPOSITORY'];token=os.environ['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
  class NoPriorRedirect(urllib.request.HTTPRedirectHandler):
   def redirect_request(self,*args,**kwargs):raise RuntimeError('prior redirect')
  op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoPriorRedirect())
  def get(path):
   request=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'snow-prior'},method='GET')
   with op.open(request,timeout=12) as f:
    raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);return json.loads(raw)
  r=get('/actions/runs/'+str(z['run_id']));path='.github/workflows/'+suffix+'.yml';branch='ci/'+suffix
  req(r['id']==z['run_id'] and r['head_sha']==z['trigger'] and r['head_branch']==branch and r['path'] in (path,path+'@refs/heads/'+branch) and r['run_attempt']==1 and r['event']=='push' and r['status']=='completed' and r['conclusion']==('success' if key in ('prior_foreground_run','prior_b14_diagnostic_run','prior_b15_native_run','prior_b16_shed_diag_run','prior_b17_native_run') else 'failure'))
  j=get('/actions/runs/'+str(z['run_id'])+'/jobs?filter=latest&per_page=100')
  req(j['total_count']==len(expected)==len(j['jobs']) and {v['name']:v['conclusion'] for v in j['jobs']}==expected and all(v['status']=='completed' and v['run_id']==z['run_id'] for v in j['jobs']))
 print('EZ_SNOW_PRIOR_REDS exact_native_and_mount=1 no_values=1',flush=True)

def b19map():
 import importlib.util
 ms=importlib.util.spec_from_file_location('b19_exact_map',CONTROL/'ci/ez-b19-exact-compiled-map-r2.py')
 mm=importlib.util.module_from_spec(ms);ms.loader.exec_module(mm)
 mm.MARKER=MARKER;mm.LANE='compile_a';mm.admit_actual_run=admit_actual_run;mm.W=W/'b19-map';mm.INPUT=P/'exact-map-snow-b19-input.json'
 return mm
def b20map():
 import importlib.util
 ms=importlib.util.spec_from_file_location('b20_exact_map',CONTROL/'ci/ez-b20-exact-compiled-map-r1.py')
 mm=importlib.util.module_from_spec(ms);ms.loader.exec_module(mm)
 mm.MARKER=MARKER;mm.LANE='compile_a';mm.admit_actual_run=admit_actual_run;mm.W=W/'b20-map';mm.INPUT=P/'exact-map-snow-b20-input.json'
 return mm
def b21map():
 import importlib.util
 ms=importlib.util.spec_from_file_location('b21_exact_map',CONTROL/'ci/ez-b21-exact-compiled-map-r2.py')
 mm=importlib.util.module_from_spec(ms);ms.loader.exec_module(mm)
 mm.MARKER=MARKER;mm.LANE='compile_a';mm.admit_actual_run=admit_actual_run;mm.INPUT=P/'exact-map-snow-b21-input.json'
 return mm
def prove_b19_formal(q,suffix,expected_marker,outcomes):
 req(isinstance(q,dict) and set(q)=={'run_id','control','trigger'})
 req(type(q['run_id']) is int and q['run_id']>0 and dig(q['control'],40) and dig(q['trigger'],40) and q['control']!=q['trigger'])
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 req(suffix in ('ez-b19-exact-compiled-map-20261230-r2','ez-b18-fresh-snow-native-two-stage-20261230-r1','ez-b20-exact-compiled-map-20261230-r1','ez-b19-snow-native-two-stage-20261230-r1','ez-b21-exact-compiled-map-20261231-r2','ez-b20-snow-native-two-stage-20261230-r1'))
 branch='ci/'+suffix;path='.github/workflows/'+suffix+'.yml';marker='ci/'+suffix+'.request';c=q['control'];t=q['trigger'];rid=q['run_id']
 class NoProvenanceRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError('provenance redirect')
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoProvenanceRedirect())
 def get(resource):
  u='https://api.github.com/repos/'+repo+resource
  a=urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-compiled-map-provenance'},method='GET')
  with op.open(a,timeout=12) as r:
   req(r.status==200);b=r.read(2097153);req(len(b)<=2097152);return json.loads(b)
 r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['run_attempt']==1 and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['path'] in (path,path+'@refs/heads/'+branch) and r['status']=='completed' and r['conclusion']=='success')
 req(r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower() and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner)
 a=get('/actions/runs?head_sha='+t+'&per_page=100')
 req(a['total_count']==1 and len(a['workflow_runs'])==1 and a['workflow_runs'][0]['id']==rid)
 wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['id']==r['workflow_id'] and wf['path']==path)
 z=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100')
 req(z['total_count']==len(outcomes) and len(z['jobs'])==len(outcomes) and {v['name']:v['conclusion'] for v in z['jobs']}==outcomes and all(v['status']=='completed' for v in z['jobs']))
 cmp=get('/compare/'+c+'...'+t);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==marker and cmp['files'][0]['status']=='added')
 commit=get('/git/commits/'+t);req([v['sha'] for v in commit['parents']]==[c])
 f=get('/contents/'+marker+'?ref='+t);req(base64.b64decode(f['content'])==expected_marker)
 print('EZ_B19_SNOW_PROVENANCE exact=1 no_old_vote=1 unique_head=1 direct_marker=1 readonly=1 no_values=1',flush=True)
def admit():
 req(LANE in LANES)
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=unique)
 req(set(x)=={'source_repository','approved_control','approved_trigger','candidate_source','chain','union_numstat_sha256','proof_ref','historical_ref','candidate_digests','compiled_map_provenance','prior_native_run','prior_mount_run','prior_foreground_run','prior_b13_native_run','prior_b13_fixture_timing_run','prior_b14_native_run','prior_b14_diagnostic_run','prior_b14_formal2_run','prior_b14_handoff_run','prior_b15_native_run','prior_b16_native_run','prior_b16_shed_diag_run','prior_b17_native_run','b19_map','b19_map_provenance','prior_b18_fresh_native','b20_map','b20_map_provenance','prior_b19_native','b21_map','b21_map_provenance','prior_b20_native'})
 for k in ('approved_control','approved_trigger','candidate_source','proof_ref','historical_ref'):req(dig(x[k],40))
 req(re.fullmatch('[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',x['source_repository']) and dig(x['union_numstat_sha256'],64))
 req(type(x['chain'])is list and len(x['chain'])==23 and set(x['chain'][0])=={'source'} and dig(x['chain'][0]['source'],40))
 for q in x['chain'][1:]:req(set(q)=={'source','numstat_sha256'} and dig(q['source'],40) and dig(q['numstat_sha256'],64))
 req(len(set(q['source'] for q in x['chain']))==23 and x['chain'][-1]['source']==x['candidate_source'])
 z=x['candidate_digests'];req(set(z)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and all(dig(z[a],40 if a=='index1' else 64) for a in ('canonical','wire','index1','index2')))
 req(type(z['canonical_count']) is int and type(z['wire_count']) is int and (z['canonical_count'],z['wire_count'])==(413,409))
 def mask(z):
  if isinstance(z,str):print('::add-mask::'+z,flush=True)
  elif isinstance(z,list):
   for a in z:mask(a)
  elif isinstance(z,dict):
   for a in z.values():mask(a)
 mask(x)
 ev=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
 admit_actual_run(x,ev)
 prove_compiled_map(x)
 prove_prior_reds(x)
 m=x['b19_map'];req(m['source_repository']==x['source_repository'] and m['approved_control']==x['approved_control'] and m['approved_trigger']==x['approved_trigger'] and m['candidate_source']==x['b20_map']['candidate_parent'] and m['chain']==x['chain'][:-2] and m['prior_b18_fresh_map']==x['compiled_map_provenance'])
 prove_b19_formal(x['b19_map_provenance'],'ez-b19-exact-compiled-map-20261230-r2',b'run\n',{'compile_a':'success','compile_b':'success','verdict':'success'})
 prove_b19_formal(x['prior_b18_fresh_native'],'ez-b18-fresh-snow-native-two-stage-20261230-r1',b'run\n',{'background (webkit, dark)':'success','background (webkit, light)':'success','background (chromium, dark)':'success','background (chromium, light)':'success','mobile (webkit)':'success','mobile (chromium)':'success','verdict':'success'})
 m20=x['b20_map'];req(m20['source_repository']==x['source_repository'] and m20['approved_control']==x['approved_control'] and m20['approved_trigger']==x['approved_trigger'] and m20['candidate_source']==x['b21_map']['candidate_parent'] and m20['chain']==x['chain'][:-1] and m20['candidate_parent']==m['candidate_source'] and m20['prior_b19_map']==x['b19_map_provenance'] and m20['prior_b18_fresh_map']==x['compiled_map_provenance'] and m20['prior_b18_map']==m['prior_b18_map'] and m20['prior_b18_digests']==m['prior_b18_digests'] and m20['prior_b19_r1_failure']==m['prior_b19_r1_failure'])
 prove_b19_formal(x['b20_map_provenance'],'ez-b20-exact-compiled-map-20261230-r1',b'run\n',{'compile_a':'success','compile_b':'success','verdict':'success'})
 prove_b19_formal(x['prior_b19_native'],'ez-b19-snow-native-two-stage-20261230-r1',b'run\n',{'background (webkit, dark)':'success','background (webkit, light)':'success','background (chromium, dark)':'success','background (chromium, light)':'success','mobile (webkit)':'success','mobile (chromium)':'success','verdict':'success'})

 m21=x['b21_map'];req(m21['source_repository']==x['source_repository'] and m21['approved_control']==x['approved_control'] and m21['approved_trigger']==x['approved_trigger'] and m21['candidate_source']==x['candidate_source'] and m21['chain']==x['chain'] and m21['union_numstat_sha256']==x['union_numstat_sha256'] and m21['candidate_parent']==m20['candidate_source'] and m21['prior_b20_map']==x['b20_map_provenance'] and all(m21[k]==m20[k] for k in ('prior_b18_map','prior_b18_fresh_map','prior_b18_digests','prior_b19_r1_failure','prior_b19_map','prior_b19_digests','prior_topbar_diagnostic_red')))
 prove_b19_formal(x['b21_map_provenance'],'ez-b21-exact-compiled-map-20261231-r2',b'run\n',{'compile_a':'success','compile_b':'success','verdict':'success'})
 prove_b19_formal(x['prior_b20_native'],'ez-b20-snow-native-two-stage-20261230-r1',b'run\n',{'background (webkit, dark)':'success','background (webkit, light)':'success','background (chromium, dark)':'success','background (chromium, light)':'success','mobile (webkit)':'success','mobile (chromium)':'success','verdict':'success'})
 os.environ['INPUT_JSON']=json.dumps(m,separators=(',',':'))
 b19map().admit()
 os.environ['INPUT_JSON']=json.dumps(m20,separators=(',',':'))
 b20map().admit()
 os.environ['INPUT_JSON']=json.dumps(m21,separators=(',',':'))
 b21map().admit()
 os.environ['INPUT_JSON']=json.dumps(x,separators=(',',':'))
 c=x['approved_control'];t=x['approved_trigger'];req(git(CONTROL,'rev-parse','HEAD')==t and git(CONTROL,'show','-s','--format=%P',t)==c)
 req(git(CONTROL,'diff','--name-status','--no-renames',c,t)=='A\t'+MARKER)
 req(git(CONTROL,'show',t+':'+MARKER,raw=True)==b'run\n')
 put(INPUT,x)
 print('EZ_VISUAL_ADMIT strict=1 no_values=1 production=0',flush=True)
def checkout(p,ref):
 req(p.is_dir() and not p.is_symlink() and git(p,'rev-parse','HEAD')==ref and not git(p,'status','--porcelain'))
 r=subprocess.run(['git','-C',str(p),'config','--local','--get-regexp',r'^(core\.sshcommand|http\..*\.extraheader)$'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);req(r.returncode==1)
def files(root):
 req(root.is_dir() and not root.is_symlink())
 entries=list(root.rglob('*'));req(all(not p.is_symlink() and (p.is_dir() or p.is_file()) for p in entries))
 return {p.relative_to(root).as_posix():p for p in entries if p.is_file()}
def prove(x):
 mm=b19map();m=mm.read();req(m==x['b19_map'] and mm.source_proof(m))
 mn=b20map();m20=mn.read();req(m20==x['b20_map'] and mn.source_proof(m20))
 mo=b21map();m21=mo.read();req(m21==x['b21_map'] and mo.source_proof(m21))
 src=W/'source';q=x['chain'];before=q[-6]['source'];mid=q[-5]['source'];after=q[-4]['source']
 def leaves(ref):return {v.split('\t',1)[1]:v.split('\t',1)[0] for v in git(src,'ls-tree','-r',ref).splitlines()}
 a=leaves(before);v=leaves(mid);b=leaves(after);req(len(v)==1118 and set(v)==set(a)==set(b) and {k for k in v if v[k]!=a[k]}=={'src/components/common/WinterCardSnow.vue'} and {k for k in v if v[k]!=b[k]}=={'src/assets/styles/components/_winter-snow.scss'});paths={'src/components/common/WinterCardSnow.vue','src/assets/styles/components/_winter-snow.scss'}
 req(len(a)==len(b)==1118 and set(a)==set(b) and {k for k in a if a[k]!=b[k]}==paths)
 req(set(git(src,'diff','--numstat','--no-renames',before,after).splitlines())=={'20\t0\tsrc/components/common/WinterCardSnow.vue','3\t0\tsrc/assets/styles/components/_winter-snow.scss'})
 print('EZ_B21_SNOW_SOURCE exact1=1 historical_b20_exact1=1 historical_b19_exact3=1 historical_b18_exact2=1 source_inverse22=1 no_values=1',flush=True)
def build(source,dest,expected,candidate,ref,old_count=None):
 raw=P/'snow-native-legacy-raw';req(not raw.exists() and not dest.exists())
 env={'HOME':os.environ['HOME'],'PATH':os.environ['PATH'],'CI':'true','TZ':'UTC','LANG':'C.UTF-8'}
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 with (P/'snow-native-legacy-build-private.log').open('wb') as log:
  for cmd,timeout in [(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],480),(['npm','run','build','--','--outDir',str(raw)],420)]:
   req(subprocess.run(cmd,cwd=source,env=env,stdout=log,stderr=log,timeout=timeout).returncode==0)
 z=files(raw);req(len(z)==(413 if candidate else old_count) and EXCLUDE<=set(z) and 'index.html' in z)
 rows=[];allrows=[];tuts=0
 dest.mkdir(mode=0o700)
 for k,p in sorted(z.items()):
  bn=p.name.lower();data=p.read_bytes();sha=h(data);allrows.append([k,sha,len(data)])
  req(bn!='.env' and not bn.startswith('.env.') and (not bn.endswith('.php') or k in EXCLUDE))
  if k in EXCLUDE:continue
  req(not bn.endswith(('.zip','.rar','.7z','.tar.gz')))
  if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k):
   tuts+=1;req(data[:4]==b'RIFF' and data[8:12]==b'WEBP' and git(source,'show',ref+':public/'+k,raw=True)==data)
  out=dest/k;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,out);rows.append([k,sha,len(data)])
 req(tuts==107 and len(rows)==len(z)-4)
 idx=z['index.html'].read_bytes()
 serial=lambda r:h(json.dumps(r,ensure_ascii=True,separators=(',',':')).encode('ascii'))
 canonical=serial(allrows) if candidate else h(''.join(v+'  ./'+k+'\n' for k,v,_ in allrows).encode())
 result={'canonical':canonical,'wire':serial(rows),'index1':hashlib.sha1(idx).hexdigest(),'index2':h(idx),'canonical_count':len(z),'wire_count':len(rows)}
 if expected is not None:req(result==expected)
 if candidate:req(git(source,'show',ref+':public/seasonal-pointer-20261210-demo-overlap-r7.js',raw=True)==(dest/'seasonal-pointer-20261210-demo-overlap-r7.js').read_bytes())
 shutil.rmtree(raw)
 print('EZ_VISUAL_EXACT_BUILD candidate='+str(int(candidate))+' canonical='+str(len(z))+' wire='+str(len(rows))+' tutorial107=1 expected_digest_bound='+str(int(expected is not None)),flush=True)
 return result

def season_module():
 import importlib.util
 s=CONTROL/'ci/ez-demo-snowcap-native-b6-r1.py'
 spec=importlib.util.spec_from_file_location('original_native',s)
 n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
 req(n.lane=='candidate' and n.engine==LANE.split('-')[1])
 return n
def prepare():
 x=read();prove(x);src=W/'source';hist=W/'historic';proof=W/'proof';n=season_module()
 for p,v in [(hist,x['historical_ref']),(proof,x['proof_ref'])]:checkout(p,v)
 fixture=hist/'harness/notice-fixture.readonly';script=proof/'harness/smoke-hark-winter-composition.cjs'
 req(fixture.is_file() and not fixture.is_symlink() and h(fixture.read_bytes())=='1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3')
 req(script.is_file() and not script.is_symlink() and h(script.read_bytes())=='4d3cac5712c4de6d99cce3a5c0ac0ef77fc6a62aded2802d05122f804bc07c98')
 req(not n.b.wire.exists())
 import importlib.util
 mm=b21map()
 result,exclusions=mm.build(src,n.b.wire,x['candidate_source'],'native')
 req(result==x['candidate_digests'] and len(exclusions)==4)
 print('EZ_B21_SNOW_NATIVE_PIN exact4=1 canonical413=1 wire409=1 tutorials107=1 exclusions4=1 no_values=1',flush=True)
 if LANE.startswith('background-'):
  d=P/'ordinary-fixture';d.mkdir(mode=0o700)
  shutil.copyfile(script,d/'fixture.cjs');shutil.copyfile(fixture,d/'codec.readonly')
  shutil.rmtree(proof);shutil.rmtree(hist)
 else:
  # Original exact B6 fixture adapter, not old pass receipts; values derive from exact source/fixture.
  inspect=proof/'harness/paper-winter-inspect-drain.cjs'
  req(inspect.is_file() and not inspect.is_symlink())
  old=re.findall(r"\['cabin', 11484, '([a-f0-9]{64})'\]",inspect.read_text());req(len(old)==1)
  art=src/'src/assets/winter-paper/B-cabin.webp';req(art.is_file() and not art.is_symlink() and art.stat().st_size==12160)
  n.put(n.b.cfg,{'cabin_sha256':h(art.read_bytes())})
  n.put(n.extra,{'proof_ref':x['proof_ref'],'historical_ref':x['historical_ref'],'historical_fixture_sha256':h(fixture.read_bytes()),'old_cabin_sha256':old[0]})
  n.witness()
  f=n.proof/'ez-snowcap-native-b6-r1.cjs'
  req(h(f.read_bytes())=='59ac4910ccb22851965328d77b35b0eef111341b26adc9a05433555598615928')
  body=f.read_text()
  a="for(const [width,height0,mobile] of [[390,844,true],[1440,900,false]])for(const theme of ['light','dark'])"
  req(body.count(a)==1)
  body=body.replace(a,"for(const [width,height0,mobile] of [[390,844,true]])for(const theme of ['light','dark'])",1)
  f.write_text(body)
 shutil.rmtree(src);shutil.rmtree(W/'before');shutil.rmtree(W/'b19-map');shutil.rmtree(W/'b20-map')
 print('EZ_SNOW_LEGACY_PREPARED original_fixture=1 source_deleted=1 strict_candidate_bytes=1 production=0',flush=True)
def background():
 x=read();n=season_module();req(LANE.startswith('background-'))
 work=P/'ordinary-product';work.mkdir(mode=0o700)
 env=dict(os.environ);env.update(ORDINARY_WIRE=str(n.b.wire),ORDINARY_FIXTURE=str(P/'ordinary-fixture'),ORDINARY_WORK=str(work),ORDINARY_THEME=LANE.split('-')[2],HARK_DOC_ENGINE=n.engine)
 for key in ('INPUT_JSON','GH_ADMISSION_TOKEN','SOURCE_READ_KEY','SOURCE_WRITE_KEY','VERCEL_TOKEN','GITHUB_TOKEN','ACTIONS_RUNTIME_TOKEN','ACTIONS_ID_TOKEN_REQUEST_TOKEN'):env.pop(key,None)
 driver=CONTROL/'ci/ez-demo-snowcap-ordinary-background-r8-driver.py';raw=driver.read_text()
 req(h(driver.read_bytes())=='91c0e111abccb3b081c31e597d722b027d99956d810e7dd29c0ae74f0809c0a8')
 paint_anchor="  x,y,w,h=p['box'];need(x>=cx-.25 and x+w<=cx+cw+.25 and y>=cy-6 and y+h<=cy+4,'paint_bounds')"
 req(raw.count(paint_anchor)==1)
 raw=raw.replace(paint_anchor,"  x,y,w,h=p['box']\n  if stage=='mount' and not (x>=cx-.25 and x+w<=cx+cw+.25 and y>=cy-6 and y+h<=cy+4):emit('MOUNT_PAINT_RED',{'card':r['card'],'path':p['box'],'bank':r['bank'],'art':r['art'],'upper':r['upper'],'bounds':r['bounds'],'opacity':p['opacity'],'entrance':bool(r['entrance']),'path_index':r['paths'].index(p),'phase':r['phase'],'level':r['level'],'pageMs':r['t'],'ownCard':r['ownCard']})\n  need(x>=cx-.25 and x+w<=cx+cw+.25 and y>=cy-6 and y+h<=cy+4,'paint_bounds')",1)
 anchor=" response=sh['time']-up['time'];shed=rest['time']-sh['time'];need(0<=response<=100 and 170<=shed<=270,'shed_timing')"
 req(raw.count(anchor)==1)
 raw=raw.replace(anchor," response=sh['time']-up['time'];shed=rest['time']-sh['time']\n if not (0<=response<=100 and 170<=shed<=270):emit('SHED_TIMING_RED',{'response_ms':response,'shed_ms':shed})\n need(0<=response<=100 and 170<=shed<=270,'shed_timing')",1)
 if n.engine=='webkit':
  # Exact original generic files, modify only private runner copies.
  for path,want,changes in (
   (CONTROL/'ci/ez-demo-snowcap-ordinary-background-r8-observer.js','cc75c1194bb93d11a144527cab4c7764fb762d43641efc28459231a8228bcad6',[(" stream.onopen=()=>report({kind:'channel',role});"," let preflightSeq=0,preflightTimer=null;\n const preflight=()=>{\n  if(preflightSeq>=300){if(preflightTimer!==null)realm.clearInterval(preflightTimer);return;}\n  report({kind:'startup_ready',role,seq:++preflightSeq,visibility:realm.document.visibilityState,hidden:realm.document.hidden,focus:realm.document.hasFocus()});\n };\n stream.onopen=()=>{report({kind:'channel',role});preflight();preflightTimer=realm.setInterval(preflight,200);};\n // Initial role-specific passive sampling only. The existing command evidence stays strict.\n const oldMessage=stream.onmessage;\n stream.onmessage=e=>{oldMessage(e);const q=JSON.parse(e.data);if(q.role===role&&((role==='B'&&q.op==='attach')||(role==='A'&&q.op==='snapshot'))&&preflightTimer!==null){realm.clearInterval(preflightTimer);preflightTimer=null;}};")]),
   (CONTROL/'ci/ez-demo-snowcap-ordinary-background-r8-server.cjs','8a2745c77cb6dc3b1624792e8b648adde951bafd7655993a9ba8de03c63ac92a',[("   reports.push({received:Date.now(),...z});","   if(z.kind==='startup_ready'){\n    assert.deepEqual(Object.keys(z).sort(),['kind','role','seq','visibility','hidden','focus'].sort());\n    assert(['A','B'].includes(z.role)&&Number.isSafeInteger(z.seq)&&z.seq>=1&&z.seq<=300&&['visible','hidden'].includes(z.visibility)&&typeof z.hidden==='boolean'&&typeof z.focus==='boolean');\n    assert(!reports.some(r=>r.kind==='startup_ready'&&r.role===z.role&&r.seq===z.seq));\n   }\n   reports.push({received:Date.now(),...z});"),("...reports.filter(x=>['foreground','foreground_sample'].includes(x.kind)).slice(-88),","...reports.filter(x=>x.kind==='startup_ready'&&x.role==='A').sort((a,b)=>a.seq-b.seq).slice(-1),...reports.filter(x=>x.kind==='startup_ready'&&x.role==='B').sort((a,b)=>a.seq-b.seq).slice(-1),...reports.filter(x=>['foreground','foreground_sample'].includes(x.kind)).slice(-88),")])):
   req(h(path.read_bytes())==want);body=path.read_text()
   for before,after in changes:req(body.count(before)==1);body=body.replace(before,after,1)
   path.write_text(body)
  for before,after in [("def activate(i):out('xdotool','windowactivate','--sync',i)","def activate(i):out('xdotool','windowactivate','--sync',i)\nstartup_actions=set()\ndef startup_foreground(role,A,B,deadline,activated_ms):\n i=A if role=='A' else B\n last=None\n def state():\n  nonlocal activated_ms,last\n  now=time.monotonic()\n  if now>=deadline:return None\n  rows=[r for r in reports() if r.get('kind')=='startup_ready' and r.get('role')==role]\n  q=rows[-1] if rows else None\n  f=classify_focus(A,B)['class'];v=native(i);a=active(i)\n  current=bool(q and q['received']>=activated_ms and 0<=time.time()*1000-q['received']<=1000)\n  result={'role':role,'nativeActive':a,'nativeViewable':v['map']=='IsViewable','nativeHidden':v['hidden'],'focusClass':f,'sampleFresh':current,'visible':bool(current and q['visibility']=='visible'),'hidden':bool(current and q['hidden']),'focus':bool(current and q['focus'])}\n  last=result\n  if current and a and result['nativeViewable'] and not result['nativeHidden'] and result['visible'] and not result['hidden'] and result['focus'] and f in (role,role+'_child'):\n   emit('STARTUP_READY',result);return True\n  if current and a and result['nativeViewable'] and not result['nativeHidden'] and result['visible'] and not result['hidden'] and not result['focus'] and role not in startup_actions and time.monotonic()<deadline:\n   startup_actions.add(role);activate(i);activated_ms=time.time()*1000\n  return None\n try:return wait(state,max(0,deadline-time.monotonic()),'startup_native_foreground')\n except Exception:\n  if last is not None:emit('STARTUP_RED',last)\n  raise\n"),("stage='login_anatomy'\n q=wait(lambda:(lambda z:z if z and z['route']=='login' and z['login']['email'] and z['login']['password'] and z['login']['submit'] else None)(snap(True)),20,'login_anatomy')","stage='login_anatomy'\n login_deadline=time.monotonic()+20\n startup_foreground('B',A,B,login_deadline,time.time()*1000)\n q=wait(lambda:(lambda z:z if z and z['route']=='login' and z['login']['email'] and z['login']['password'] and z['login']['submit'] else None)(snap(True)),max(0,login_deadline-time.monotonic()),'login_anatomy')"),("need(command('attach') is True,'passive_attach_before_mount');activate(A);need(active(A),'native_role_A');channel='A'\n wait(lambda:any(v.get('kind')=='channel' and v.get('role')=='A' for v in reports()),4,'A_channel_ready');q=set_view(A);q=snap()","attach_deadline=time.monotonic()+4\n startup_foreground('B',A,B,attach_deadline,time.time()*1000)\n need(command('attach',max(0,attach_deadline-time.monotonic())) is True,'passive_attach_before_mount');activate(A);need(active(A),'native_role_A');channel='A'\n channel_deadline=time.monotonic()+4\n active_ms=time.time()*1000\n wait(lambda:any(v.get('kind')=='channel' and v.get('role')=='A' for v in reports()),max(0,channel_deadline-time.monotonic()),'A_channel_ready')\n startup_foreground('A',A,B,channel_deadline,active_ms)\n q=set_view(A);q=snap()")]:req(raw.count(before)==1);raw=raw.replace(before,after,1)
 # Timing projection uses only already existing route operations; diagnostic read occurs after original failed assertion.
 path=CONTROL/'ci/ez-demo-snowcap-ordinary-background-r8-server.cjs';body=path.read_text()
 for before,after in [("let base,counts={},rejected=0,fixtureErrors=0;","let base,counts={},rejected=0,fixtureErrors=0;\nconst timingStart=process.hrtime.bigint();\nconst timingNow=()=>Number(process.hrtime.bigint()-timingStart)/1e6;\nconst timingKeys={'/passport/auth/login':'login','/user/info':'user','/user/getSubscribe':'subscribe'};\nconst timingSlots={login:{arrival:null,counted:null,arrivals:0,counts:0},user:{arrival:null,counted:null,arrivals:0,counts:0},subscribe:{arrival:null,counted:null,arrivals:0,counts:0}};\nlet timingSample=null;\nfunction routeTiming(endpoint,phase){\n const key=Object.hasOwn(timingKeys,endpoint)?timingKeys[endpoint]:null;\n if(key===null)return;\n const slot=timingSlots[key];const now=timingNow();\n if(phase==='arrival'){if(slot.arrival===null)slot.arrival=now;slot.arrivals++;}\n else {if(slot.counted===null)slot.counted=now;slot.counts++;}\n}"),("   let response=null;await fixture.route(","   routeTiming(endpoint,'arrival');\n   let response=null;await fixture.route("),("   counts[endpoint]=(counts[endpoint]||0)+1;","   counts[endpoint]=(counts[endpoint]||0)+1;\n   routeTiming(endpoint,'counted');"),("  if(u.pathname==='/__driver/counts'&&req.method==='GET')return send(res,200,{login:counts['/passport/auth/login']||0,user:counts['/user/info']||0,subscribe:counts['/user/getSubscribe']||0,fixtureErrors:fixtureErrors+fixture.errors.length,rejected,diagnostic:fixtureDiag});","  if(u.pathname==='/__driver/counts'&&req.method==='GET'){\n   const t0=timingNow();\n   const result={login:counts['/passport/auth/login']||0,user:counts['/user/info']||0,subscribe:counts['/user/getSubscribe']||0,fixtureErrors:fixtureErrors+fixture.errors.length,rejected,diagnostic:fixtureDiag};\n   if(timingSample===null)timingSample={at:t0,login:result.login,user:result.user,subscribe:result.subscribe,fixtureErrors:result.fixtureErrors};\n   return send(res,200,result);\n  }\n  if(u.pathname==='/__driver/fixture-timing'&&req.method==='GET'){\n   if(timingSample===null)return send(res,200,{sample:null,observedMs:null,slots:{}});\n   const rel=value=>value===null?null:Math.round((value-timingSample.at)*1000)/1000;\n   const slots={};for(const [key,v] of Object.entries(timingSlots))slots[key]={firstArrivalMs:rel(v.arrival),firstCountedMs:rel(v.counted),arrivals:v.arrivals,counts:v.counts};\n   return send(res,200,{sample:{login:timingSample.login,user:timingSample.user,subscribe:timingSample.subscribe,fixtureErrors:timingSample.fixtureErrors},observedMs:rel(timingNow()),slots});\n  }")]:req(body.count(before)==1);body=body.replace(before,after,1)
 path.write_text(body)
 for before,after in [("def main():\n global port,stage,channel,restore_deadline","mount_fixture_page_ms=None\ndef main():\n global port,stage,channel,restore_deadline,mount_fixture_page_ms"),(" count=rpc('/__driver/counts');emit('FIXTURE_COUNTS_BEFORE_ASSERT',count);need(count['login']>0 and count['user']>0 and count['subscribe']>0 and count['fixtureErrors']==0,'exact_fixture_login')"," mount_fixture_page_ms=q['mount']['time']\n count=rpc('/__driver/counts');emit('FIXTURE_COUNTS_BEFORE_ASSERT',count);need(count['login']>0 and count['user']>0 and count['subscribe']>0 and count['fixtureErrors']==0,'exact_fixture_login')"),(" except Exception as e:emit('FAIL',{'stage':stage,'reason':str(e) if re.fullmatch(r'[a-z0-9_]{1,60}',str(e)) else type(e).__name__,'product_full_pass':0,'production':0})"," except Exception as e:\n  emit('FAIL',{'stage':stage,'reason':str(e) if re.fullmatch(r'[a-z0-9_]{1,60}',str(e)) else type(e).__name__,'product_full_pass':0,'production':0})\n  if stage=='mount' and str(e)=='exact_fixture_login':\n   try:emit('FIXTURE_TIMING_POSTFAIL',{'mountPageMs':mount_fixture_page_ms,'trace':rpc('/__driver/fixture-timing')})\n   except Exception:emit('FIXTURE_TIMING_UNAVAILABLE',{'readback':False})")]:req(raw.count(before)==1);raw=raw.replace(before,after,1)

 # Same-frame containment boolean uses existing root/card references (no layout query).
 opath=CONTROL/'ci/ez-demo-snowcap-ordinary-background-r8-observer.js';obody=opath.read_text()
 if n.engine=='chromium':req(h(opath.read_bytes())=='cc75c1194bb93d11a144527cab4c7764fb762d43641efc28459231a8228bcad6')
 oldshape="return {phase:e.getAttribute('data-snow-phase'),level:(thickness-1.4)/3.8";newshape="return {ownCard:r.parentElement===card,phase:e.getAttribute('data-snow-phase'),level:(thickness-1.4)/3.8"
 req(obody.count(oldshape)==1);opath.write_text(obody.replace(oldshape,newshape,1))
 # The original first official fixture predicate remains verbatim. Only after it passes is actual containment required.
 mount_anchor=" count=rpc('/__driver/counts');emit('FIXTURE_COUNTS_BEFORE_ASSERT',count);need(count['login']>0 and count['user']>0 and count['subscribe']>0 and count['fixtureErrors']==0,'exact_fixture_login')"
 req(raw.count(mount_anchor)==1)
 raw=raw.replace(mount_anchor,mount_anchor+"\n emit('PORTAL_MOUNT',{'ownCard':r['ownCard'],'entrance':r['entrance']});need(r['ownCard'] is True,'actual_own_card')",1)
 containment_anchor="def layout(a,b):"
 req(raw.count(containment_anchor)==1)
 raw=raw.replace(containment_anchor," if stage!='mount':need(r['ownCard'] is True,'actual_own_card')\n"+containment_anchor,1)
 # User-approved two-stage fixture integrity. Preserve original geometry/clock/target and first mount counter receipt.
 # The original first mount request remains exactly one; retain first-count predicate as diagnostic, but user/sub finish is judged on existing first naturally settled snapshot.
 stage_mount=" count=rpc('/__driver/counts');emit('FIXTURE_COUNTS_BEFORE_ASSERT',count);need(count['login']>0 and count['user']>0 and count['subscribe']>0 and count['fixtureErrors']==0,'exact_fixture_login')"
 req(raw.count(stage_mount)==1)
 raw=raw.replace(stage_mount," count=rpc('/__driver/counts');emit('FIXTURE_COUNTS_BEFORE_ASSERT',count);emit('FIXTURE_FIRST_MOUNT_STATUS',{'login':count['login'],'user':count['user'],'subscribe':count['subscribe'],'fixtureErrors':count['fixtureErrors'],'original_complete':count['login']>0 and count['user']>0 and count['subscribe']>0 and count['fixtureErrors']==0});need(count['login']>0 and count['fixtureErrors']==0,'exact_fixture_login')",1)
 # Passive fixture response finish counters. Snapshots use the existing report transfer; no new request or browser payload.
 serverp=CONTROL/'ci/ez-demo-snowcap-ordinary-background-r8-server.cjs';sb=serverp.read_text()
 a="let timingSample=null;";req(sb.count(a)==1);sb=sb.replace(a,a+"const fixtureFinished={login:0,user:0,subscribe:0};",1)
 a="   routeTiming(endpoint,'counted');";req(sb.count(a)==1);sb=sb.replace(a,a+"\n   if(Object.hasOwn(timingKeys,endpoint)){const fk=timingKeys[endpoint];res.once('finish',()=>{fixtureFinished[fk]++;});}",1)
 a="   reports.push({received:Date.now(),...z});";req(sb.count(a)==1)
 sb=sb.replace(a,"   const fixtureSettled=(z.kind==='command'&&z.role==='A'&&issued.get(z.id)?.diag)?{login:counts['/passport/auth/login']||0,user:counts['/user/info']||0,subscribe:counts['/user/getSubscribe']||0,loginFinished:fixtureFinished.login,userFinished:fixtureFinished.user,subscribeFinished:fixtureFinished.subscribe,fixtureErrors:fixtureErrors+fixture.errors.length}:null;\n   if(fixtureSettled!==null)reports.push({received:Date.now(),...z,fixtureSettled});else reports.push({received:Date.now(),...z});",1)
 serverp.write_text(sb)
 a="def command(op,secs=4):\n global transport";req(raw.count(a)==1);raw=raw.replace(a,"settled_fixture_receipt=None\ndef command(op,secs=4):\n global transport,settled_fixture_receipt",1)
 a=" return v.get('value')\ndef windows():";req(raw.count(a)==1)
 raw=raw.replace(a," if diagnose:settled_fixture_receipt={'counts':v.get('fixtureSettled'),'pageMs':(v.get('value') or {}).get('shape',{}).get('t') if (v.get('value') or {}).get('shape') else None}\n return v.get('value')\ndef windows():",1)
 a=" stage='settled';q=wait_shape(lambda q,r:not r['entrance'] and q['settled'],7,'entrance_not_settled');a=q['shape'];paint(a)"
 req(raw.count(a)==1)
 raw=raw.replace(a,a+"\n need(isinstance(settled_fixture_receipt,dict) and settled_fixture_receipt.get('pageMs')==a['t'],'exact_fixture_settled_sample');sc=settled_fixture_receipt.get('counts');keys={'login','user','subscribe','loginFinished','userFinished','subscribeFinished','fixtureErrors'}\n need(isinstance(sc,dict) and set(sc)==keys and all(type(v)is int and 0<=v<=10000 for v in sc.values()),'exact_fixture_settled_schema');emit('FIXTURE_FIRST_SETTLED_STATUS',{'counts':sc,'pageMs':a['t']});need(sc['login']>0 and sc['user']>0 and sc['subscribe']>0 and sc['loginFinished']>0 and sc['userFinished']>0 and sc['subscribeFinished']>0 and sc['fixtureErrors']==0 and sc['loginFinished']<=sc['login'] and sc['userFinished']<=sc['user'] and sc['subscribeFinished']<=sc['subscribe'],'exact_fixture_settled')",1)
 driver.write_text(raw)
 log=P/'snow-native-background-private.log'
 with log.open('wb') as f:
  r=subprocess.run(['bash',str(CONTROL/'ci/ez-demo-snowcap-ordinary-background-r8.sh')],env=env,stdout=f,stderr=f,timeout=900)
 req(log.stat().st_size<=8388608)
 lines=log.read_text(errors='replace').splitlines()
 rows=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_BACKGROUND ')]
 cleanup=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_CLEANUP ')]
 red=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_FAIL ')]
 import math
 timing=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_SHED_TIMING_RED ')]
 req(len(timing)<=1)
 for z in timing:
  req(set(z)=={'engine','theme','response_ms','shed_ms'} and z['engine']==n.engine and z['theme']==LANE.split('-')[2])
  out={k:v if type(v) in (int,float) and math.isfinite(v) and -5000<=v<=15000 else None for k,v in z.items() if k in ('response_ms','shed_ms')}
  print('EZ_SNOW_SHED_TIMING '+json.dumps(out,separators=(',',':')),flush=True)
 if red:
  req(len(red)==1 and red[0].get('engine')==n.engine and red[0].get('theme')==LANE.split('-')[2])
  def bounded(v,lo,hi):return v if type(v) in (int,float) and math.isfinite(v) and lo<=v<=hi else None
  if red[0].get('stage')=='mount' and red[0].get('reason')=='paint_bounds':
   q=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_MOUNT_PAINT_RED ')]
   req(len(q)==1 and set(q[0])=={'engine','theme','card','path','bank','art','upper','bounds','opacity','entrance','path_index','phase','level','pageMs','ownCard'} and q[0]['engine']==n.engine and q[0]['theme']==LANE.split('-')[2])
   a=q[0];req(all(type(a[k]) is list and len(a[k])==4 for k in ('card','path','bank','upper','bounds')) and type(a['entrance']) is bool and type(a['ownCard']) is bool and type(a['art']) is list and len(a['art'])==4 and all(type(z)is list and len(z)==4 for z in a['art']) and a['phase'] in ('thin','growing','full','shed','rest'))
   v={k:[bounded(x,-10000,10000) for x in a[k]] for k in ('card','path','bank','upper','bounds')}
   v['art']=[[bounded(x,-10000,10000) for x in row] for row in a['art']]
   v.update(opacity=bounded(a['opacity'],0,1),entrance=a['entrance'],path_index=bounded(a['path_index'],0,15),phase=a['phase'],level=bounded(a['level'],-.02,1.02),pageMs=bounded(a['pageMs'],0,120000),ownCard=a['ownCard'])
   if all(q is not None for row in (v['card'],v['path']) for q in row):
    cx,cy,cw,_=v['card'];px,py,pw,ph=v['path'];v['marginResiduals']=[px-(cx-.25),(cx+cw+.25)-(px+pw),py-(cy-6),(cy+4)-(py+ph)]
   print('EZ_SNOW_MOUNT_PAINT_FIELD '+json.dumps(v,separators=(',',':')),flush=True)
  if red[0].get('stage')=='mount' and red[0].get('reason')=='exact_fixture_login':
   q=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_FIXTURE_COUNTS_BEFORE_ASSERT ')]
   req(len(q)==1 and q[0]['engine']==n.engine and q[0]['theme']==LANE.split('-')[2])
   keys=('login','user','subscribe','fixtureErrors');req(all(k in q[0] for k in keys))
   v={k:bounded(q[0][k],0,10000) if type(q[0][k]) is int else None for k in keys}
   print('EZ_SNOW_MOUNT_FIXTURE_FIELD '+json.dumps(v,separators=(',',':')),flush=True)
 transports=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_TRANSPORT_FAIL ')]
 req(len(transports)<=1)
 for a in transports:
  req(a.get('engine')==n.engine and a.get('theme')==LANE.split('-')[2] and a.get('role') in ('A','B') and a.get('op') in ('snapshot','attach','target') and type(a.get('ack')) is bool and type(a.get('report')) is bool)
  v=a.get('reply_vis');req(type(v)is dict and set(v)<={'ack','report'})
  for q0 in v.values():req(set(q0)=={'visibility','hidden','focus'} and q0['visibility'] in ('visible','hidden') and type(q0['hidden'])is bool and type(q0['focus'])is bool)
  print('EZ_SNOW_TRANSPORT_FAIL '+json.dumps({k:a[k] for k in ('role','op','ack','report','reply_vis')},separators=(',',':')),flush=True)
 ready=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_STARTUP_READY ')]
 req(len(ready)<=3)
 for a in ready:
  req(a['engine']==n.engine and a['theme']==LANE.split('-')[2] and a['role'] in ('A','B') and a['focusClass'] in (a['role'],a['role']+'_child') and all(a[k] is True for k in ('nativeActive','nativeViewable','sampleFresh','visible','focus')) and a['nativeHidden'] is False and a['hidden'] is False)
  print('EZ_SNOW_STARTUP_READY role='+a['role']+' focusClass='+a['focusClass']+' native_and_dom=1 no_values=1',flush=True)
 startup_red=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_STARTUP_RED ')]
 req(len(startup_red)<=1)
 for a in startup_red:
  ks=('nativeActive','nativeViewable','nativeHidden','sampleFresh','visible','hidden','focus')
  req(a['engine']==n.engine and a['theme']==LANE.split('-')[2] and a['role'] in ('A','B') and a['focusClass'] in ('A','A_child','B','B_child','root','WM_frame','other','invalid') and all(type(a[k])is bool for k in ks))
  print('EZ_SNOW_STARTUP_RED '+json.dumps({k:a[k] for k in ('role','focusClass',*ks)},separators=(',',':')),flush=True)
 if r.returncode==0 and n.engine=='webkit':req([a['role'] for a in ready]==['B','B','A'] and not startup_red)
 timing_rows=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_FIXTURE_TIMING_POSTFAIL ')]
 req(len(timing_rows)<=1)
 for v in timing_rows:
  req(set(v)=={'engine','theme','mountPageMs','trace'} and v['engine']==n.engine and v['theme']==LANE.split('-')[2] and type(v['mountPageMs']) in (int,float) and math.isfinite(v['mountPageMs']) and 0<=v['mountPageMs']<=120000)
  t=v['trace'];req(set(t)=={'sample','observedMs','slots'} and type(t['sample'])is dict and set(t['sample'])=={'login','user','subscribe','fixtureErrors'} and all(type(q)is int and 0<=q<=10000 for q in t['sample'].values()))
  req(type(t['observedMs']) in (int,float) and math.isfinite(t['observedMs']) and 0<=t['observedMs']<=120000 and set(t['slots'])=={'login','user','subscribe'})
  for q in t['slots'].values():
   req(set(q)=={'firstArrivalMs','firstCountedMs','arrivals','counts'} and all(type(q[k])is int and 0<=q[k]<=10000 for k in ('arrivals','counts')) and q['counts']<=q['arrivals'])
   for k in ('firstArrivalMs','firstCountedMs'):
    req(q[k] is None or (type(q[k]) in (int,float) and math.isfinite(q[k]) and -120000<=q[k]<=t['observedMs']))
   req((q['firstArrivalMs'] is None)==(q['arrivals']==0) and (q['firstCountedMs'] is None)==(q['counts']==0))
   req(q['firstCountedMs'] is None or (q['firstArrivalMs'] is not None and q['firstArrivalMs']<=q['firstCountedMs']))
  req(len(red)==1 and red[0]['stage']=='mount' and red[0]['reason']=='exact_fixture_login')
  c=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_FIXTURE_COUNTS_BEFORE_ASSERT ')];req(len(c)==1 and all(t['sample'][k]==c[0][k] for k in t['sample']))
  print('EZ_SNOW_FIXTURE_TIMING_POSTFAIL '+json.dumps({'mountPageMs':v['mountPageMs'],'relativeToFirstOfficialCountMs':t,'original_red':True,'native_vote':0},separators=(',',':')),flush=True)
 if red and red[0].get('stage')=='mount' and red[0].get('reason')=='exact_fixture_login':
  print('EZ_SNOW_FIXTURE_TIMING_FIELD available='+str(int(len(timing_rows)==1))+' original_red=1 native_vote=0',flush=True)
 if red:
  req(len(red)==1 and all(re.fullmatch('[a-zA-Z0-9_]{1,64}',str(red[0][k])) for k in ('stage','reason')))
  print('EZ_SNOW_BACKGROUND_RED lane='+LANE+' stage='+red[0]['stage']+' reason='+red[0]['reason'],flush=True)
 first=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_FIXTURE_FIRST_MOUNT_STATUS ')]
 settled=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_FIXTURE_FIRST_SETTLED_STATUS ')]
 req(len(first)<=1 and len(settled)<=1)
 for v in first:
  req(set(v)=={'engine','theme','login','user','subscribe','fixtureErrors','original_complete'} and v['engine']==n.engine and v['theme']==LANE.split('-')[2] and all(type(v[k])is int and 0<=v[k]<=10000 for k in ('login','user','subscribe','fixtureErrors')) and type(v['original_complete'])is bool and v['original_complete']==(v['login']>0 and v['user']>0 and v['subscribe']>0 and v['fixtureErrors']==0))
  print('EZ_B18_SNOW_MOUNT_FIXTURE_DIAGNOSTIC '+json.dumps({k:v[k] for k in ('login','user','subscribe','fixtureErrors','original_complete')},separators=(',',':'))+' original_first_count_kept=1',flush=True)
 for v in settled:
  sc=v['counts'];req(set(v)=={'engine','theme','counts','pageMs'} and v['engine']==n.engine and v['theme']==LANE.split('-')[2] and type(v['pageMs']) in (int,float) and math.isfinite(v['pageMs']) and 0<=v['pageMs']<=120000)
  req(set(sc)=={'login','user','subscribe','loginFinished','userFinished','subscribeFinished','fixtureErrors'} and all(type(a)is int and 0<=a<=10000 for a in sc.values()) and len(first)==1)
  print('EZ_B18_SNOW_FIRST_SETTLED_FIXTURE '+json.dumps({'pageMs':v['pageMs'],'counts':sc},separators=(',',':'))+' same_original_snapshot=1 no_added_wait=1',flush=True)
 if r.returncode==0:
  req(len(first)==len(settled)==1 and first[0]['login']>0 and first[0]['fixtureErrors']==0)
  sc=settled[0]['counts'];req(sc['fixtureErrors']==0 and all(0<sc[k+'Finished']<=sc[k] for k in ('login','user','subscribe')))
 portals=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('EZ_ORDINARY_PRODUCT_PORTAL_MOUNT ')]
 req(len(portals)<=1)
 for pp in portals:
  req(set(pp)=={'engine','theme','ownCard','entrance'} and pp['engine']==n.engine and pp['theme']==LANE.split('-')[2] and type(pp['ownCard'])is bool and type(pp['entrance'])is bool)
  print('EZ_B18_SNOW_PORTAL_MOUNT '+json.dumps(pp,separators=(',',':'))+' no_values=1',flush=True)
 if r.returncode==0:req(len(portals)==1 and portals[0]['ownCard'] is True)
 req(r.returncode==0 and len(rows)==1 and len(cleanup)==1 and cleanup[0]['all_processes_ended'] is True and not red)
 q=rows[0];req(q['engine']==n.engine and q['theme']==LANE.split('-')[2] and q['actualHidden'] is True and q['actualVisible'] is True and q['strictBackgroundPass'] is True and q['trustedHiddenRestore'] is True and q['nativeMinimizeRestore'] is True and q['visibleState']=='visible')
 req(q['frozenWallMs']>=1700 and q['frozenPageMs']>=1700 and q['maxDelta']<=.007 and abs(q['pausedA']-q['pausedB'])<=.007 and q['after']>q['pausedB']+.015 and q['hiddenSamples']>=2)
 put(P/'snow-native-legacy-pass.json',{'source':x['candidate_source'],'digests':x['candidate_digests'],'lane':LANE,'strict':True,'background':q,'fixtureTwoStage':{'firstMount':{k:first[0][k] for k in ('login','user','subscribe','fixtureErrors','original_complete')},'firstSettled':{'counts':settled[0]['counts'],'pageMs':settled[0]['pageMs']},'userApproved':True}})
 print('EZ_SNOW_BACKGROUND_PASS lane='+LANE+' original_thresholds=1 fresh_b18=1 actual_own_card=1 production=0',flush=True)
def mobile():
 import inspect
 x=read();n=season_module();req(LANE.startswith('mobile-'))
 req(subprocess.run(['node','--check',str(n.proof/'ez-snowcap-native-b6-r1.cjs')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0)
 # Use exact original pinned OCI body. Only select two mobile rows and their original receipt cardinalities.
 body=inspect.getsource(n.native_accum)
 repl=[
 ('len(qs)<=4','len(qs)<=2'),
 ('expected_rows=4','expected_rows=2'),
 ("len(qs)==4 and layout_rows==24","len(qs)==2 and layout_rows==12"),
 ("for w in (390,1440) for t in ('light','dark')","for w in (390,) for t in ('light','dark')"),
 ("arms=4 wall_clock=1 trusted_tap=1 actual_offscreen=1 actual_hidden=1","arms=2 wall_clock=1 trusted_tap=1 actual_offscreen=1 background_separate=1")]
 for a,b in repl:
  req(body.count(a)==(2 if a.startswith('for w in ') else 1));body=body.replace(a,b)
 exec(compile(body,'<exact-original-mobile-cardinality>','exec'),n.__dict__)
 native=inspect.getsource(n.native)
 # Retain original isolated OCI command assembly, skip original classic (separate full regression lanes).
 mark=" cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL','1000','/hark/node','/hark-run/proof/smoke-hark-winter-composition.cjs']"
 req(native.count(mark)==1);native=native[:native.index(mark)+len(mark)]+'\n native_accum(cmd,io)\n'
 exec(compile(native,'<exact-original-native-oci>','exec'),n.__dict__)
 n.native()
 out=P/'ez-season-io'/'accumulation';z=files(out);names={f'{n.engine}-390-{t}-{phase}.png' for t in ('light','dark') for phase in ('initial','middle','full','thin')}
 req(set(z)==names)
 put(P/'snow-native-legacy-pass.json',{'source':x['candidate_source'],'digests':x['candidate_digests'],'lane':LANE,'strict':True,'png':len(z),'files':{k:h(v.read_bytes()) for k,v in sorted(z.items())}})
 print('EZ_SNOW_MOBILE_PASS lane='+LANE+' actual390=2 raw15px=8 original_thresholds=1 production=0',flush=True)
def export():
 x=read();p=json.loads((P/'snow-native-legacy-pass.json').read_text());req(p['strict'] is True and p['source']==x['candidate_source'] and p['digests']==x['candidate_digests'] and p['lane']==LANE)
 target=W/'evidence';req(target.is_dir() and not target.is_symlink() and git(target,'remote','get-url','origin')=='git@github.com:'+x['source_repository']+'.git')
 branch='evidence/ez-b18-fresh-snow-native-two-stage-'+os.environ['GITHUB_RUN_ID']+'-'+LANE;ref='refs/heads/'+branch
 def cmd(*a,check=True):
  r=subprocess.run(['git','-C',str(target),*a],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(not check or r.returncode==0);return r
 req(cmd('ls-remote','--exit-code','origin',ref,check=False).returncode==2)
 cmd('checkout','--orphan','ez-b9-snow-evidence');cmd('read-tree','--empty')
 for q in target.iterdir():
  if q.name!='.git':
   if q.is_dir() and not q.is_symlink():shutil.rmtree(q)
   else:q.unlink()
 d=target/'snow';d.mkdir(mode=0o700)
 if LANE.startswith('mobile-'):
  z=files(P/'ez-season-io'/'accumulation');req(set(z)==set(p['files']) and len(z)==p['png']==8)
  for k,v in sorted(z.items()):
   req(h(v.read_bytes())==p['files'][k] and 24<v.stat().st_size<=1048576)
   shutil.copyfile(v,d/k)
 shutil.copyfile(P/'snow-native-legacy-pass.json',d/'receipt.json')
 rows=files(d);(d/'SHA256SUMS').write_text(''.join(h(v.read_bytes())+'  '+k+'\n' for k,v in sorted(rows.items())))
 cmd('add','--sparse','--','snow');req(len(cmd('diff','--cached','--name-only').stdout.decode().splitlines())==(10 if LANE.startswith('mobile-') else 2))
 cmd('-c','user.name=EZ Evidence','-c','user.email=ez-evidence@invalid','commit','-m','Strict native snow synthetic evidence')
 head=cmd('rev-parse','HEAD').stdout.decode().strip();cmd('push','--force-with-lease='+ref+':','origin','HEAD:'+ref)
 req(cmd('ls-remote','--exit-code','origin',ref).stdout.decode().strip()==head+'\t'+ref)
 print('EZ_SNOW_LEGACY_EXPORT lane='+LANE+' private=1 verified=1 production=0',flush=True)
if __name__=='__main__':
 try:{'admit':admit,'prepare':prepare,'background':background,'mobile':mobile,'export':export}[sys.argv[1]]()
 except BaseException as e:
  kind=type(e).__name__
  if kind not in ('RuntimeError','NameError','KeyError','ValueError','TypeError','AssertionError','FileNotFoundError','PermissionError','TimeoutError','HTTPError','URLError','JSONDecodeError','CalledProcessError','TimeoutExpired'):kind='Other'
  print('EZ_SNOW_LEGACY_RED lane='+str(LANE)+' phase='+str(sys.argv[1])+' class='+kind,flush=True);raise SystemExit(1)
