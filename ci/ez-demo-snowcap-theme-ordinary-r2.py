"""Exact same-byte six native theme arms including genuine ordinary WebKit."""
import importlib.util,ast,os,sys,re,json,hashlib,subprocess,shutil,urllib.request,urllib.parse,urllib.error,time
from pathlib import Path
def module(name,file):
 spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(file))
 mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
g=module('mapdiag','ez-demo-b12-compiled-map-diagnostic-r1.py')
z=g.t
old=module('themes','ez-demo-snowcap-theme-toast-continuity-r1.py')
b=z.b;n=z.n;req=b.req;engine=z.engine
MARKER='ci/ez-demo-snowcap-theme-ordinary-20261229-r2.request'
g.MARKER=z.MARKER=z.q.MARKER=z.p.MARKER=z.d.MARKER=n.MARKER=b.MARKER=MARKER
extra=b.P/'b12-theme-ordinary-extra.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-theme-ordinary-20261229-r2';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-theme-ordinary-20261229-r2.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique);fields={'b12_actual_run','b12_actual_trigger','b12_canonical_sha256','b12_wire_sha256','b12_index_sha1','b12_index_sha256','prior_b10_six_run','prior_b10_six_trigger'}
 a={k:x.pop(k) for k in fields}
 for k,v in a.items():
  req(type(v)is str and re.fullmatch('[0-9]{6,20}' if k.endswith('_run') else '[a-f0-9]{64}' if k.endswith('sha256') else '[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(run,s):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+run+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-theme-ordinary'})
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 def prior(f,h,name):
  r=get(a[f],'');path='.github/workflows/'+name+'.yml'
  req(r['head_sha']==a[h] and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion'] in ('success','failure') and r['path'] in (path,path+'@refs/heads/ci/'+name))
  j=get(a[f],'/jobs?filter=latest&per_page=100');req(j['total_count']==len(j['jobs'])==3 and set(v['name'] for v in j['jobs'])=={'native_ch','native_wk','verdict'} and all(v['status']=='completed' and v['run_id']==int(a[f]) for v in j['jobs']))
  req(all(any(s['name']=='Compile corrected exact private source and record local wire commitment' and s['conclusion']=='success' for s in v['steps']) for v in j['jobs'] if v['name']!='verdict'))
  return r,j
 r,j=prior('b12_actual_run','b12_actual_trigger','ez-demo-b12-compiled-map-diagnostic-20261229-r1');req(r['conclusion']=='success' and all(v['conclusion']=='success' for v in j['jobs']))
 r,j=prior('prior_b10_six_run','prior_b10_six_trigger','ez-demo-snowcap-theme-continuity-20261229-r3');req(r['conclusion']=='failure' and {v['name']:v['conclusion'] for v in j['jobs']}=={'native_ch':'success','native_wk':'failure','verdict':'failure'})
 os.environ['INPUT_JSON']=b.canon(x);g.admit();n.put(extra,a)
def prepare():
 g.prepare();a=n.read(extra);expected={'canonical':a['b12_canonical_sha256'],'wire':a['b12_wire_sha256'],'index1':a['b12_index_sha1'],'index2':a['b12_index_sha256']};req(z.wire()==expected)
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('b12_theme_exact=1\n')
 print('EZ_B12_THEME_EXACT fresh_dual_expected4=1 canonical413=1 wire409=1 tutorials107=1 no_values=1 production=0',flush=True)
 if engine!='webkit':return
 x=n.read(n.extra);v=n.read(b.P/'ordinary-extra.json')
 for d,key in ((b.W/'proof','proof_ref'),(b.W/'historic','historical_ref')):
  req(b.git(d,'rev-parse','HEAD')==x[key] and not b.git(d,'status','--porcelain'))
  for a0 in [('--get','core.sshCommand'),('--get-regexp',r'^http\..*\.extraheader$')]:
   q=subprocess.run(['git','-C',str(d),'config','--local',*a0],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)
 adapter=b.W/'control'/'ci/hark-adapt-classic-snow-b-r4.py';req(b.h(adapter.read_bytes())=='37e3f15fd153dfef27af156818204d902c9b17603a8e297451656d0679e57dcc')
 tree=ast.parse(adapter.read_text());nodes=[t for t in tree.body if isinstance(t,ast.Assign) and any(isinstance(k,ast.Name) and k.id=='spec' for k in t.targets)]
 req(len(nodes)==1);spec=json.loads(ast.literal_eval(nodes[0].value.args[0]));selected=[row for row in spec if row[0]=='smoke-hark-winter-composition.cjs'];req(len(selected)==1 and len(selected[0][2])==5)
 d=b.P/'ordinary-fixture';d.mkdir(mode=0o700)
 for source,target,want in [(b.W/'proof'/'harness'/'smoke-hark-winter-composition.cjs',d/'fixture.cjs',v['ordinary_fixture_harness_sha256']),(b.W/'historic'/'harness'/'notice-fixture.readonly',d/'codec.readonly',x['historical_fixture_sha256'])]:
  req(source.is_file() and not source.is_symlink() and b.h(source.read_bytes())==want);shutil.copyfile(source,target)
 req(v['ordinary_fixture_harness_sha256']==selected[0][1]);print('EZ_B12_ORDINARY_FIXTURE exact_prior_harness=1 exact_codec=1 candidate_unchanged=1 no_values=1',flush=True)
def witness():
 old.witness()
def run():
 if engine!='webkit' or os.environ.get('TEST_KIND')!='early':old.run();return
 a=n.read(extra);req(z.wire()=={'canonical':a['b12_canonical_sha256'],'wire':a['b12_wire_sha256'],'index1':a['b12_index_sha1'],'index2':a['b12_index_sha256']})
 work=b.P/'ordinary-product';work.mkdir(mode=0o700)
 env=dict(os.environ);env.update(ORDINARY_WIRE=str(b.wire),ORDINARY_FIXTURE=str(b.P/'ordinary-fixture'),ORDINARY_WORK=str(work),ORDINARY_THEME='light')
 control=b.W/'control'/'ci'/'ez-demo-snowcap-early-native-r1.sh'
 subprocess.run(['bash',str(control)],env=env,check=True,timeout=900)
if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'remote':n.remote,'prepare':prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_B12_THEME_FAIL class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
