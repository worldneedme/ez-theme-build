"""Independent exact B12 date rebind; no fixture result transfer."""
import hashlib,importlib.util,json,os,re,sys,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
spec=importlib.util.spec_from_file_location('compiled_map',Path(__file__).with_name('ez-demo-b12-compiled-map-diagnostic-r1.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);t=m.t
q=t.q;p=t.p;d=t.d;n=t.n;b=t.b;req=b.req
MARKER='ci/ez-demo-b12-date-rebind-20261229-r2.request'
b.MARKER=n.MARKER=d.MARKER=p.MARKER=q.MARKER=t.MARKER=m.MARKER=MARKER
scope=b.P/'b12-date-rebind.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b12-date-rebind-20261229-r2';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b12-date-rebind-20261229-r2.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 fields={'b12_actual_run','b12_actual_trigger','b12_canonical_sha256','b12_wire_sha256','b12_index_sha1','b12_index_sha256'}
 z={k:x.pop(k) for k in fields}
 for k,v in z.items():
  req(type(v)is str and re.fullmatch(r'[0-9]{6,20}' if k.endswith('_run') else r'[a-f0-9]{64}' if k.endswith('sha256') else r'[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(s):
  u='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['b12_actual_run']+s
  with op.open(urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-final-date'},method='GET'),timeout=15) as f:
   r=f.read(2097153);req(f.status==200 and len(r)<=2097152);return json.loads(r)
 r=get('');path='.github/workflows/ez-demo-b12-compiled-map-diagnostic-20261229-r1.yml'
 req(r['head_sha']==z['b12_actual_trigger'] and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='success' and r['path'] in (path,path+'@refs/heads/ci/ez-demo-b12-compiled-map-diagnostic-20261229-r1'))
 j=get('/jobs?filter=latest&per_page=100');req(j['total_count']==len(j['jobs'])==3 and set(v['name'] for v in j['jobs'])=={'native_ch','native_wk','verdict'} and all(v['status']=='completed' and v['conclusion']=='success' and v['run_id']==int(z['b12_actual_run']) for v in j['jobs']))
 req(all(any(s['name']=='Compile corrected exact private source and record local wire commitment' and s['conclusion']=='success' for s in v['steps']) for v in j['jobs'] if v['name']!='verdict'))
 os.environ['INPUT_JSON']=b.canon(x);m.admit();n.put(scope,z)
def exact():
 z=n.read(scope);s=t.wire()
 req((s['canonical'],s['wire'],s['index1'],s['index2'])==(z['b12_canonical_sha256'],z['b12_wire_sha256'],z['b12_index_sha1'],z['b12_index_sha256']))
 return s
def prepare():
 m.prepare();exact()
 print('EZ_FINAL_DATE_BYTES exact_prior4=1 fresh=1 no_votes_transferred=1 production=0',flush=True)
def date_prepare():
 exact();z=n.read(q.scope);z['b11_source']=n.read(t.scope)['b12_source']
 q.scope=b.P/'b12-final-date-adapter.json';n.put(q.scope,z);q.wire=exact;q.date_prepare()
def date(mode):
 q.wire=exact;q.date(mode)
if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','remote','date_prepare','date','rollover'));{'admit':admit,'prepare':prepare,'remote':n.remote,'date_prepare':date_prepare,'date':lambda:date('matrix'),'rollover':lambda:date('rollover')}[sys.argv[1]]()
 except Exception as e:print('EZ_FINAL_DATE_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
