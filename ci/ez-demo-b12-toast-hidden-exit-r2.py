"""Bind proven exact compilation map to unchanged native notification strict ticket."""
import hashlib,importlib.util,json,os,re,sys,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
spec=importlib.util.spec_from_file_location('mapping',Path(__file__).with_name('ez-demo-b12-compiled-map-diagnostic-r1.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
t=m.t;q=m.q;p=m.p;d=m.d;n=m.n;b=m.b;req=b.req
MARKER='ci/ez-demo-snowcap-toast-hidden-exit-20261229-r2.request'
b.MARKER=n.MARKER=d.MARKER=p.MARKER=q.MARKER=t.MARKER=m.MARKER=MARKER
scope=b.P/'b12-toast-r2-extra.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-toast-hidden-exit-20261229-r2';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-toast-hidden-exit-20261229-r2.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 fields={'prior_b12_map_success_run','prior_b12_map_success_trigger','b12_canonical_sha256','b12_wire_sha256','b12_index_sha1','b12_index_sha256'}
 z={k:x.pop(k) for k in fields}
 for k,v in z.items():
  pattern=r'[0-9]{6,20}' if k.endswith('_run') else r'[a-f0-9]{40}' if k.endswith(('_trigger','_sha1')) else r'[a-f0-9]{64}'
  req(type(v)is str and re.fullmatch(pattern,v));print('::add-mask::'+v,flush=True)
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(s):
  url='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['prior_b12_map_success_run']+s
  request=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-b12-toast-r2'},method='GET')
  with op.open(request,timeout=15) as f:
   raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);return json.loads(raw)
 r=get('');path='.github/workflows/ez-demo-b12-compiled-map-diagnostic-20261229-r1.yml';ref='refs/heads/ci/ez-demo-b12-compiled-map-diagnostic-20261229-r1'
 req(r['id']==int(z['prior_b12_map_success_run']) and r['head_sha']==z['prior_b12_map_success_trigger'] and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='success' and r['path'] in (path,path+'@'+ref) and r['head_branch']==ref[len('refs/heads/'):])
 j=get('/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {v['name']:v['conclusion'] for v in j['jobs']}=={'native_ch':'success','native_wk':'success','verdict':'success'})
 req(all(v['status']=='completed' and v['run_id']==int(z['prior_b12_map_success_run']) and any(s['name']=='Compile corrected exact private source and record local wire commitment' and s['conclusion']=='success' for s in v['steps']) for v in j['jobs'] if v['name']!='verdict'))
 os.environ['INPUT_JSON']=b.canon(x);m.admit();n.put(scope,z)
 print('EZ_B12_TOAST_R2_PRIOR exact_map_compile2=1 verdict=1 native_vote=0 no_values=1',flush=True)

def wire():
 z=n.read(scope);expected={'canonical':z['b12_canonical_sha256'],'wire':z['b12_wire_sha256'],'index1':z['b12_index_sha1'],'index2':z['b12_index_sha256']}
 req(t.wire()==expected);return expected

def prepare():
 m.prepare();wire()
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('exact_expected=1\n')
 print('EZ_B12_TOAST_R2_PIN exact_expected=1 canonical413=1 wire409=1 index_dual=1 tutorials107=1 exclusions4=1 no_values=1 production=0',flush=True)

def run():
 wire();t.run();wire()

if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','witness','remote','run'));{'admit':admit,'prepare':prepare,'remote':n.remote,'witness':t.witness,'run':run}[sys.argv[1]]()
 except Exception as e:
  print('EZ_B12_TOAST_R2_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
