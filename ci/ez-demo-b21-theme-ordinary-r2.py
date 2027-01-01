"""Exact B21 Git admission, fresh compiled bytes and unchanged six native theme arms."""
import ast,importlib.util,os,sys,re,json,shutil,base64,urllib.request,urllib.parse,urllib.error,time,hashlib,subprocess
from pathlib import Path
def module(name,file):
 spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(file));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
w=module('theme17','ez-demo-b17-theme-ordinary-r1.py');s=w.s;t=w.t;n=w.n;b=w.b;engine=w.engine;req=w.req
g21=module('map21','ez-b21-exact-compiled-map-r2.py')
MARKER='ci/ez-demo-b21-theme-ordinary-20270101-r2.request'
scope_path=b.P/'b21-theme-git-input.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b21-theme-ordinary-20270101-r2';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b21-theme-ordinary-20270101-r2.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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



def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 req(set(x)=={'source_repository','approved_control','approved_trigger','candidate_source','candidate_parent','proof_ref','historical_ref','historical_fixture_sha256','ordinary_fixture_harness_sha256','old_cabin_source','current_cabin_source','dual','git_b21','prior_theme_r1_failure'})
 req(all(g21.dig(x[k],40) for k in ('approved_control','approved_trigger','candidate_source','candidate_parent','proof_ref','historical_ref','old_cabin_source','current_cabin_source')))
 req(all(g21.dig(x[k],64) for k in ('historical_fixture_sha256','ordinary_fixture_harness_sha256')))
 admit_actual_run(x,json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text()))
 c=b.W/'control';clean(c,x['approved_trigger']);req(g21.git(c,'rev-parse','HEAD^')==x['approved_control'])
 req(g21.git(c,'diff','--name-status',x['approved_control'],x['approved_trigger'])=='A\t'+MARKER)
 req(g21.git(c,'show',x['approved_trigger']+':'+MARKER,raw=True)==b'operation=one-shot-demo-preview\n')
 s.prior(x['dual'],'ez-b21-exact-compiled-map-20261231-r2',{'compile_a':'success','compile_b':'success','verdict':'success'},b'run\n')
 s.prior(x['prior_theme_r1_failure'],'ez-demo-b21-theme-ordinary-20261231-r1',{'native_ch':'success','native_wk':'failure','verdict':'failure'},b'operation=one-shot-demo-preview\n')
 print('EZ_THEME_PRIOR_R1_FAILURE retained=1 prior_vote=0 no_values=1',flush=True)
 a=x['git_b21']
 req(set(a)=={'kind','candidate','deployment_id','immutable_host','project_id','team_id','source','target','state','branch_alias','raw_index_bytes','raw_index_sha256','tutorial_count','tutorial_bytes','tutorial_mismatches','dual_run_id','dual_jobs_passed','dual_jobs_total','canonical_count','wire_count','canonical_sha256','wire_sha256','index1_sha1','index2_sha256','remote_tree_verified','raw_index_observed_beijing','tutorial_observed_beijing','deployment_readback_beijing','user_admission_approval'})
 req(a['kind']=='git_preview_user_approved_admission' and a['candidate']==x['candidate_source'] and a['source']=='git' and a['target'] is None and a['state']=='READY' and a['remote_tree_verified'] is False)
 req(re.fullmatch(r'dpl_[A-Za-z0-9]+',a['deployment_id']) and re.fullmatch(r'prj_[A-Za-z0-9]+',a['project_id']) and re.fullmatch(r'team_[A-Za-z0-9]+',a['team_id']) and all(re.fullmatch(r'[a-z0-9-]+\.vercel\.app',a[k]) for k in ('immutable_host','branch_alias')))
 req(all(type(a[k]) is str and bool(a[k]) for k in ('raw_index_observed_beijing','tutorial_observed_beijing','deployment_readback_beijing','user_admission_approval')))
 req(a['dual_run_id']==x['dual']['run_id'] and (a['dual_jobs_passed'],a['dual_jobs_total'])==(3,3) and (a['canonical_count'],a['wire_count'])==(413,409))
 req(a['tutorial_count']==107 and a['tutorial_mismatches']==0 and type(a['tutorial_bytes']) is int and a['tutorial_bytes']>0 and type(a['raw_index_bytes']) is int and 0<a['raw_index_bytes']<=131072 and a['raw_index_sha256']==a['index2_sha256'])
 req(all(g21.dig(a[k],40 if k=='index1_sha1' else 64) for k in ('canonical_sha256','wire_sha256','index1_sha1','index2_sha256')))
 def mask(z):
  if isinstance(z,dict):
   for k,v in z.items():mask(v)
  elif isinstance(z,str) and re.fullmatch(r'[A-Za-z0-9_./-]{8,200}',z):print('::add-mask::'+z,flush=True)
 mask(x);n.put(scope_path,x)
 print('EZ_THEME_GIT_ADMISSION external_raw_index_exact=1 external_tutorial107=1 external_dual3=1 remote409_verified=0 user_exception=1 prior_product_measurements_reused=0 no_values=1',flush=True)
def clean(d,ref):
 req(d.is_dir() and not d.is_symlink() and g21.git(d,'rev-parse','HEAD')==ref and not g21.git(d,'status','--porcelain'))
 for args in (('--get','core.sshCommand'),('--get-regexp',r'^http\..*\.extraheader$')):
  q=subprocess.run(['git','-C',str(d),'config','--local',*args],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)
def expected(x):
 a=x['git_b21'];return dict(canonical=a['canonical_sha256'],wire=a['wire_sha256'],index1=a['index1_sha1'],index2=a['index2_sha256'],canonical_count=413,wire_count=409)
def prepare():
 x=n.read(scope_path);src=b.W/'source';old=b.W/'old-cabin-source'
 clean(src,x['candidate_source']);clean(old,x['old_cabin_source'])
 req(g21.git(src,'rev-parse','HEAD^')==x['candidate_parent'])
 # The two original exact cabin source identities are reused unchanged;
 # derive their SHA in Hosted from pinned Git objects, never display their bytes.
 cabin='src/assets/winter-paper/B-cabin.webp'
 oldc=g21.git(old,'show',x['old_cabin_source']+':'+cabin,raw=True)
 cab=g21.git(src,'show',x['current_cabin_source']+':'+cabin,raw=True)
 req(len(oldc)==11484 and len(cab)==12160 and cab==g21.git(src,'show',x['candidate_source']+':'+cabin,raw=True))
 n.put(b.cfg,dict(cabin_sha256=g21.h(cab)))
 n.put(n.extra,{**{k:x[k] for k in ('proof_ref','historical_ref','historical_fixture_sha256')},'old_cabin_sha256':g21.h(oldc)})
 actual,excluded=g21.build(src,b.wire,x['candidate_source'],'theme-b21')
 req(actual==expected(x) and {row[0] for row in excluded}==g21.EXCLUDE and len(excluded)==4)
 for k,digest,size in excluded:
  raw=g21.git(src,'show',x['candidate_parent']+':public/'+k,raw=True);req(len(raw)==size and g21.h(raw)==digest)
 verify()
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('b21_theme_exact=1\n')
 print('EZ_B21_THEME_BYTES exact_expected4=1 canonical413=1 wire409=1 tutorials107=1 excluded_parent4=1 candidate_checkout_exact=1 remote409_verified=0 no_values=1 production=0',flush=True)
def verify():
 x=n.read(scope_path);a=x['git_b21'];e=expected(x);files=g21.files(b.wire)
 rows=[[k,g21.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(files.items())]
 req(len(rows)==409 and g21.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==e['wire'])
 raw=files['index.html'].read_bytes();req(len(raw)==a['raw_index_bytes'] and hashlib.sha1(raw).hexdigest()==e['index1'] and g21.h(raw)==e['index2'])
 req(sum(bool(re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)) for k in files)==107)
def witness():
 x=n.read(scope_path)
 # The original native witness consumes and deletes both private checkouts.
 # Stage the original ordinary WebKit fixture first, as the approved legacy prepare() did.
 if engine=='webkit':
  phase='wk_proof_checkout'
  try:
   clean(b.W/'proof',x['proof_ref'])
   phase='wk_historical_checkout'
   clean(b.W/'historic',x['historical_ref'])
   phase='wk_adapter_digest'
   adapter=b.W/'control'/'ci/hark-adapt-classic-snow-b-r4.py';req(b.h(adapter.read_bytes())=='37e3f15fd153dfef27af156818204d902c9b17603a8e297451656d0679e57dcc')
   phase='wk_adapter_ast'
   tree=ast.parse(adapter.read_text());nodes=[v for v in tree.body if isinstance(v,ast.Assign) and any(isinstance(k,ast.Name) and k.id=='spec' for k in v.targets)]
   req(len(nodes)==1);spec=json.loads(ast.literal_eval(nodes[0].value.args[0]));selected=[row for row in spec if row[0]=='smoke-hark-winter-composition.cjs'];req(len(selected)==1 and len(selected[0][2])==5 and x['ordinary_fixture_harness_sha256']==selected[0][1])
   phase='wk_fixture_directory'
   d=b.P/'ordinary-fixture';d.mkdir(mode=0o700)
   for label,source,target,want in [('wk_original_harness',b.W/'proof'/'harness'/'smoke-hark-winter-composition.cjs',d/'fixture.cjs',x['ordinary_fixture_harness_sha256']),('wk_original_codec',b.W/'historic'/'harness'/'notice-fixture.readonly',d/'codec.readonly',x['historical_fixture_sha256'])]:
    phase=label
    req(source.is_file() and not source.is_symlink() and b.h(source.read_bytes())==want);shutil.copyfile(source,target)
  except Exception:
   print('EZ_THEME_WK_FIXTURE_BLOCK subcheck='+phase+' no_values=1 production=0',flush=True)
   raise
  print('EZ_B12_ORDINARY_FIXTURE exact_prior_harness=1 exact_codec=1 candidate_unchanged=1 no_values=1',flush=True)
 # The existing original native witness logic is unchanged.
 s.witness()
 print('EZ_THEME_ORIGINAL_WITNESS_DONE unchanged=1 ordinary_fixture_prepared_first='+str(int(engine=='webkit'))+' no_values=1 production=0',flush=True)
def run():
 w.verify=verify
 w.run()
if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'prepare':prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except urllib.error.HTTPError as e:
  print('EZ_THEME_HTTP_BLOCK stage='+sys.argv[1]+' status='+str(int(e.code))+' no_values=1 production=0',flush=True);sys.exit(78)
 except Exception as e:print('EZ_B21_THEME_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
