"""Fresh exact B13 six original native theme arms."""
import importlib.util,os,sys,re,json,shutil,base64,urllib.request,urllib.parse,urllib.error,time,hashlib
from pathlib import Path
def module(name,file):
 spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(file))
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
t=module('theme','ez-demo-snowcap-theme-ordinary-r2.py')
g=module('map','ez-b13-theme-map-r1.py')
b=t.b;n=t.n;req=b.req;engine=t.engine
MARKER='ci/ez-demo-b13-theme-ordinary-20261229-r1.request'
t.MARKER=t.g.MARKER=t.z.MARKER=t.z.q.MARKER=t.z.p.MARKER=t.z.d.MARKER=n.MARKER=b.MARKER=g.MARKER=MARKER
extra=b.P/'b13-theme-extra.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b13-theme-ordinary-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b13-theme-ordinary-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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

b.admit_actual_run=g.admit_actual_run=admit_actual_run
def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique);m=x.pop('b13_map');expected=x.pop('b13_expected');p=x.pop('b13_map_provenance')
 req(set(expected)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and (expected['canonical_count'],expected['wire_count'])==(413,409) and all(g.dig(expected[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')))
 req(m['approved_control']==x['approved_control'] and m['approved_trigger']==x['approved_trigger'] and m['source_repository']==x['source_repository'] and m['candidate_parent']==x['b12_source'])
 req(m['prior_b12_digests']=={'canonical':x['b12_canonical_sha256'],'wire':x['b12_wire_sha256'],'index1':x['b12_index_sha1'],'index2':x['b12_index_sha256'],'canonical_count':413,'wire_count':409})
 req(set(p)=={'run_id','control','trigger'} and type(p['run_id']) is int and p['run_id']>0 and g.dig(p['control'],40) and g.dig(p['trigger'],40))
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(s):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-theme-b13'})
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 rid=str(p['run_id']);r=get('/actions/runs/'+rid);path='.github/workflows/ez-b13-exact-compiled-map-20261229-r1.yml'
 req(r['head_sha']==p['trigger'] and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='success' and r['path'] in (path,path+'@refs/heads/ci/ez-b13-exact-compiled-map-20261229-r1'))
 j=get('/actions/runs/'+rid+'/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {v['name']:v['conclusion'] for v in j['jobs']}=={'compile_a':'success','compile_b':'success','verdict':'success'})
 cmp=get('/compare/'+p['control']+'...'+p['trigger']);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']=='ci/ez-b13-exact-compiled-map-20261229-r1.request')
 marker=get('/contents/ci/ez-b13-exact-compiled-map-20261229-r1.request?ref='+p['trigger']);req(base64.b64decode(marker['content'])==b'run\n')
 for k in ('canonical','wire','index1','index2'):print('::add-mask::'+expected[k],flush=True)
 os.environ['INPUT_JSON']=b.canon(x);t.admit()
 os.environ['INPUT_JSON']=b.canon(m);g.LANE='compile_a' if engine=='chromium' else 'compile_b';g.admit();n.put(extra,expected)
def prepare():
 t.prepare();req(not (b.W/'source').exists() and not (b.W/'before').exists())
 (b.W/'b13-source').rename(b.W/'source');(b.W/'b13-before').rename(b.W/'before')
 x=g.read();expected=n.read(extra)
 variants,keys,old_token,new_token=g.source_proof(x)
 # The predecessor native fixture preparation already independently built and
 # hard-matched all four exact B12 digests. Use those same local wire bytes.
 req(t.z.wire()=={k:x['prior_b12_digests'][k] for k in ('canonical','wire','index1','index2')})
 dest=b.P/'exact-map-after-wire';actual,excluded=g.build(b.W/'source',dest,x['candidate_source'],'candidate')
 req(actual==expected)
 req({row[0] for row in excluded}==g.EXCLUDE and len(excluded)==4)
 for k,digest,size in excluded:
  raw=g.git(b.W/'before','show',x['candidate_parent']+':public/'+k,raw=True)
  req(len(raw)==size and g.h(raw)==digest)
 req(g.compiled_reverse(g.files(b.wire),g.files(dest),variants,keys,old_token,new_token))
 prior=b.P/'theme-b13-old-b12-wire';req(not prior.exists());b.wire.rename(prior);dest.rename(b.wire)
 verify()
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('b13_theme_exact=1\n')
 print('EZ_B13_THEME_BYTES exact_expected4=1 canonical413=1 wire409=1 tutorials107=1 prior_exact_B12_reused=1 reverse409=1 no_values=1 production=0',flush=True)
def verify():
 x=n.read(extra);files=g.files(b.wire);rows=[[k,g.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(files.items())];req(len(rows)==409 and g.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==x['wire'])
 raw=files['index.html'].read_bytes();req(hashlib.sha1(raw).hexdigest()==x['index1'] and g.h(raw)==x['index2'])
def witness():t.witness()
def run():
 verify()
 if engine!='webkit' or os.environ.get('TEST_KIND')!='early':t.old.run();return
 work=b.P/'ordinary-product';work.mkdir(mode=0o700);env=dict(os.environ);env.update(ORDINARY_WIRE=str(b.wire),ORDINARY_FIXTURE=str(b.P/'ordinary-fixture'),ORDINARY_WORK=str(work),ORDINARY_THEME='light')
 import subprocess
 subprocess.run(['bash',str(b.W/'control'/'ci'/'ez-demo-snowcap-early-native-r1.sh')],env=env,check=True,timeout=900)
if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'remote':n.remote,'prepare':prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_B13_THEME_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
