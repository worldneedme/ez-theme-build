"""Three isolated B12 fresh-wire legacy regression groups; no deploy, no old pass transfer."""
import base64,importlib.util,json,hashlib,os,re,runpy,sys,urllib.error,urllib.parse,urllib.request,time
from pathlib import Path
spec=importlib.util.spec_from_file_location('base',Path(__file__).with_name('ez-demo-b12-compiled-map-diagnostic-r1.py'))
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
t=g.t;q=g.q;p=g.p;d=g.d;n=g.n;b=g.b;req=b.req;engine=n.engine
MARKER='ci/ez-demo-b18-regression-grouped-20261230-r2.request'
b.MARKER=n.MARKER=d.MARKER=p.MARKER=q.MARKER=t.MARKER=g.MARKER=MARKER
group=os.environ.get('LEGACY_GROUP')
spec13=importlib.util.spec_from_file_location('map13',Path(__file__).with_name('ez-b13-exact-compiled-map-r1.py'))
m=importlib.util.module_from_spec(spec13);spec13.loader.exec_module(m);m.W=b.W/'b13-input'
newscope=b.P/'legacy-b13-map.json';newsummary=b.P/'legacy-b13-summary.json'
s14=importlib.util.spec_from_file_location('native14',Path(__file__).with_name('ez-b14-native-binding-r1.py'));h14=importlib.util.module_from_spec(s14);s14.loader.exec_module(h14)
s15=importlib.util.spec_from_file_location('native15',Path(__file__).with_name('ez-b15-native-binding-r1.py'));h15=importlib.util.module_from_spec(s15);s15.loader.exec_module(h15)
s16=importlib.util.spec_from_file_location('native16',Path(__file__).with_name('ez-b16-native-binding-r1.py'));h16=importlib.util.module_from_spec(s16);s16.loader.exec_module(h16)
s17=importlib.util.spec_from_file_location('native17',Path(__file__).with_name('ez-b17-native-binding-r1.py'));h17=importlib.util.module_from_spec(s17);s17.loader.exec_module(h17)
s18=importlib.util.spec_from_file_location('native18',Path(__file__).with_name('ez-b18-native-binding-r2.py'));h18=importlib.util.module_from_spec(s18);s18.loader.exec_module(h18)
def admit13(x):
 z=x.pop('b13_map_scope'); prov=x.pop('b13_map_provenance'); expected=x.pop('b13_expected_digests')
 req(set(z)=={'source_repository','approved_control','approved_trigger','candidate_source','chain','union_numstat_sha256','candidate_parent','candidate_tree','parent_tree','upgrade_delta','prior_b12_map','prior_b12_digests'})
 req(z['source_repository']==x['source_repository'] and z['approved_control']==x['approved_control'] and z['approved_trigger']==x['approved_trigger'] and z['candidate_parent']==x['b12_source'])
 req(set(expected)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and (expected['canonical_count'],expected['wire_count'])==(413,409) and all(m.dig(expected[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')))
 req(z['prior_b12_digests']==dict(canonical=x['b12_expected_canonical_sha256'],wire=x['b12_expected_wire_sha256'],index1=x['b12_expected_index_sha1'],index2=x['b12_expected_index_sha256'],canonical_count=413,wire_count=409))
 req(set(prov)=={'run_id','control','trigger'} and type(prov['run_id']) is int and m.dig(prov['control'],40) and m.dig(prov['trigger'],40))
 def mask(v):
  if type(v)is str:print('::add-mask::'+v,flush=True)
  elif type(v)is dict:
   for a in v.values():mask(a)
  elif type(v)is list:
   for a in v:mask(a)
 mask(z);mask(prov);mask(expected)
 token=os.environ['GH_ADMISSION_TOKEN'];req(bool(token.strip()));repo=os.environ['GITHUB_REPOSITORY'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(path):
  u='https://api.github.com/repos/'+repo+path
  q=urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-b13-legacy'},method='GET')
  with op.open(q,timeout=15) as f:raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);return json.loads(raw)
 r=get('/actions/runs/'+str(prov['run_id']));suffix='ez-b13-exact-compiled-map-20261229-r1';marker='ci/'+suffix+'.request'
 req(r['head_sha']==prov['trigger'] and r['head_branch']=='ci/'+suffix and r['path'].split('@')[0]=='.github/workflows/'+suffix+'.yml' and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='success')
 a=get('/actions/runs?head_sha='+prov['trigger']+'&per_page=100');req(a['total_count']==len(a['workflow_runs'])==1 and a['workflow_runs'][0]['id']==prov['run_id'])
 j=get('/actions/runs/'+str(prov['run_id'])+'/jobs?filter=latest&per_page=100');req(j['total_count']==len(j['jobs'])==3 and {v['name']:v['conclusion'] for v in j['jobs']}=={'compile_a':'success','compile_b':'success','verdict':'success'})
 req(all(any(v['name']=='Exact B12 pinned predecessor and fresh B13 compiled reverse proof' and v['conclusion']=='success' for v in job['steps']) for job in j['jobs'] if job['name']!='verdict'))
 c=get('/compare/'+prov['control']+'...'+prov['trigger']);req(c['ahead_by']==1 and c['behind_by']==0 and len(c['files'])==1 and c['files'][0]['filename']==marker and c['files'][0]['status']=='added')
 req([v['sha'] for v in get('/git/commits/'+prov['trigger'])['parents']]==[prov['control']])
 req(base64.b64decode(get('/contents/'+marker+'?ref='+prov['trigger'])['content'])==b'run\n')
 m.prove_compiled_map({'compiled_map_provenance':z['prior_b12_map']})
 n.put(newscope,{'map':z,'expected':expected})
 print('EZ_B18_LEGACY_MAP_ADMITTED exact_dual=1 native_vote=0 no_values=1',flush=True)

fresh=b.P/'legacy-b12-fresh.json'
SHOP={'shop_baseline_source','shop_baseline_blob','shop_fixture_ref','shop_fixture_sha256'}
STOCK={'stock_baseline_source','stock_baseline_blob','stock_hide_source','stock_hide_blob','stock_fixture_ref','stock_fixture_sha256'}
WIDTH={'width_old_ref','width_old_tree','width_old_archive_blob','width_old_archive_sha256','width_old_index_blob','width_old_index_sha256','width_old_manifest_sha256','width_old_wire_sha256','width_old_source','width_old_build_run','width_old_full_run','width_old_smoke_sha256','width_old_proof_sha256','width_old_info_blob','width_old_sums_blob'}
FRESH={'b12_actual_run','b12_actual_trigger','b12_expected_canonical_sha256','b12_expected_wire_sha256','b12_expected_index_sha1','b12_expected_index_sha256'}
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b18-regression-grouped-20261230-r2';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b18-regression-grouped-20261230-r2.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 req(group in ('commerce','native') and engine in ('chromium','webkit') and (group!='commerce' or engine=='chromium'))
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 h18.admit(x,x['b17_map_scope']['candidate_source'],x['b17_expected_digests']);h17.admit(x,x['b16_map_scope']['candidate_source'],x['b16_expected_digests']);h16.admit(x,x['b15_map_scope']['candidate_source'],x['b15_expected_digests']);h15.admit(x,x['b14_map_scope']['candidate_source'],x['b14_expected_digests']);h14.admit(x,x['b13_map_scope']['candidate_source'],x['b13_expected_digests']);admit13(x)
 z={k:x.pop(k) for k in SHOP|STOCK|WIDTH|FRESH}
 for k,v in z.items():
  req(type(v)is str and re.fullmatch('[0-9]{6,20}' if k.endswith('_run') else '[a-f0-9]{64}' if k.endswith('sha256') else '[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 req(z['shop_fixture_ref']==z['stock_fixture_ref']==x['historical_ref'] and z['shop_fixture_sha256']==z['stock_fixture_sha256']==x['historical_fixture_sha256'])
 # Prior B12 only establishes exact expected byte commitments, never a native vote here.
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get12(s):
  u='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['b12_actual_run']+s
  r=urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-b12-legacy-proof'},method='GET')
  with op.open(r,timeout=15) as f:raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);return json.loads(raw)
 old=get12('');path='.github/workflows/ez-demo-b12-compiled-map-diagnostic-20261229-r1.yml'
 req(old['id']==int(z['b12_actual_run']) and old['head_sha']==z['b12_actual_trigger'] and old['event']=='push' and old['status']=='completed' and old['run_attempt']==1 and old['conclusion']=='success' and old['path'] in (path,path+'@refs/heads/ci/ez-demo-b12-compiled-map-diagnostic-20261229-r1'))
 jobs=get12('/jobs?filter=latest&per_page=100');req(jobs['total_count']==len(jobs['jobs'])==3 and {j['name'] for j in jobs['jobs']}=={'native_ch','native_wk','verdict'} and all(j['run_id']==int(z['b12_actual_run']) and j['status']=='completed' and j['conclusion']=='success' for j in jobs['jobs']))
 req(all(any(s['name']=='Compile corrected exact private source and record local wire commitment' and s['conclusion']=='success' for s in j['steps']) and any(s['name']=='Verify same authorized B6 fixed alias and protected map after compile-only diagnostic' and s['conclusion']=='success' for s in j['steps']) and not any(s['name']=='Setup pinned native environment' or s['name']=='Exact B12 candidate full native status lifecycle progress and eight embedded exit witnesses' for s in j['steps']) for j in jobs['jobs'] if j['name']!='verdict'))
 token=os.environ['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(run,suffix=''):
  req(run.isdigit());repo=os.environ['GITHUB_REPOSITORY'];req(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo))
  q=urllib.request.Request('https://api.github.com/repos/'+repo+'/actions/runs/'+run+suffix,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-width-old-proof'},method='GET')
  with op.open(q,timeout=15) as r:raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 for run,head,path,expect in ((z['width_old_build_run'],'b78747aa1547f0618574177256402d177044a029','hark-snow-b-fixed-release-20261225','failure'),(z['width_old_full_run'],'d3bff01ae6d66c64cd48a00e4150b3c3ab6c08df','validate-hark-notice-demo-snow-b-r4','success')):
  r=get(run);req(r['id']==int(run) and r['head_sha']==head and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']==expect and r['path'].split('@')[0]=='.github/workflows/'+path+'.yml')
  jobs=get(run,'/jobs?filter=latest&per_page=100');req(jobs['total_count']==len(jobs['jobs']) and all(j['run_id']==int(run) and j['status']=='completed' for j in jobs['jobs']))
  outcomes={j['name']:j['conclusion'] for j in jobs['jobs']}
  if expect=='failure':req(outcomes['build']=='success' and outcomes['deploy-demo / Deploy Dist & 3-Round Live HTTPS Smoke']=='failure')
  else:req(outcomes['chromium_width / arm']=='success' and outcomes['webkit_width / arm']=='success' and outcomes['verdict']=='success')
 os.environ['INPUT_JSON']=b.canon(x);g.admit()
 for path,keys in ((fresh,FRESH),(b.P/'legacy-shop-extra.json',SHOP),(b.P/'legacy-stock-extra.json',STOCK),(b.P/'width-extra.json',WIDTH)):
  n.put(path,{k:z[k] for k in keys})
 print('EZ_B18_LEGACY_ADMITTED base159_plus31=1 prior_b12_exact_dual_compile=1 prior_native_vote0=1 historical_archive_bound=1 old_votes_not_transferred=1 no_values=1 production=0',flush=True)
def wire():return h18.wire(b.wire)
def helper(name):
 req(name in ('shop','stock','tilt','ui','width'))
 path=Path(__file__).with_name('ez-b12-legacy-'+name+'.py');req(path.is_file() and not path.is_symlink())
 return runpy.run_path(str(path),init_globals={'b':b,'n':n,'req':req,'engine':engine,'wire':wire})
def prepare():
 # Width must prove the immutable old archive before common prepare removes exact original proof checkout.
 # The old commerce source checks also precede the one common B12 build; all isolated private runner-only.
 items=('shop','stock') if group=='commerce' else ('tilt','ui','width')
 for name in items:helper(name)['prepare']()
 stock=n.read(b.P/'legacy-stock-extra.json')['stock_hide_blob'] if group=='commerce' else None
 h18.compile(b.wire,stock)
 with Path(os.environ['GITHUB_OUTPUT']).open('a') as f:f.write('fresh_exact=1\n')
 print('EZ_B18_LEGACY_FRESH group='+group+' engine='+engine+' expected_four=1 canonical413=1 wire409=1 tutorials107=1 exclusions4=1 separate_native_gates=1 no_values=1 production=0',flush=True)
def run(name):
 req(name in (('shop','stock') if group=='commerce' else ('tilt','ui','width')))
 wire();helper(name)['run']();wire()
 print('EZ_B18_LEGACY_GATE gate='+name+' engine='+engine+' fresh_wire=1 result=pass no_upload=1 production=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','remote','shop','stock','tilt','ui','width'))
  key=sys.argv[1]
  if key in ('admit','prepare','remote'):{'admit':admit,'prepare':prepare,'remote':n.remote}[key]()
  else:run(key)
 except Exception as e:print('EZ_B18_LEGACY_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
