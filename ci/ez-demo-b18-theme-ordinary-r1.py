"""Fresh B18 original six native theme arms and unchanged reserve lifecycle witness."""
import importlib.util,os,sys,re,json,shutil,base64,urllib.request,urllib.parse,urllib.error,time,hashlib,subprocess
from pathlib import Path
def module(name,file):
 spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(file))
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
w=module('theme17','ez-demo-b17-theme-ordinary-r1.py');v=w.v;p=w.p;s=w.s;r=w.r;u=w.u;t=w.t;b=w.b;n=w.n;old=w.old;engine=w.engine;req=w.req;proof=s.proof;kind=s.kind;theme=s.theme
g=module('map18','ez-b18-theme-map-r1.py')
MARKER='ci/ez-demo-b18-theme-ordinary-20261230-r1.request'
w.MARKER=w.g.MARKER=v.MARKER=v.g.MARKER=p.MARKER=p.g.MARKER=s.MARKER=s.g.MARKER=r.MARKER=u.MARKER=u.g.MARKER=t.MARKER=t.g.MARKER=t.z.MARKER=t.z.q.MARKER=t.z.p.MARKER=t.z.d.MARKER=n.MARKER=b.MARKER=g.MARKER=MARKER
extra=b.P/'b18-theme-extra.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b18-theme-ordinary-20261230-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b18-theme-ordinary-20261230-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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



b.admit_actual_run=u.g.admit_actual_run=s.g.admit_actual_run=p.g.admit_actual_run=v.g.admit_actual_run=w.g.admit_actual_run=g.admit_actual_run=admit_actual_run
def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique);m=x.pop('b18_map');expected=x.pop('b18_expected');prov=x.pop('b18_map_provenance');prev=x.pop('b17_theme_provenance');diag=x.pop('b17_transition_provenance')
 req(set(expected)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and (expected['canonical_count'],expected['wire_count'])==(413,409) and all(g.dig(expected[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')))
 req(m['approved_control']==x['approved_control'] and m['approved_trigger']==x['approved_trigger'] and m['source_repository']==x['source_repository'] and m['candidate_parent']==x['b17_map']['candidate_source'] and m['prior_b17_digests']==x['b17_expected'] and m['prior_b17_map']==x['b17_map_provenance'] and m['chain'][:-2]==x['b17_map']['chain'])
 s.prior(prov,'ez-b18-exact-compiled-map-20261230-r1',{'compile_a':'success','compile_b':'success','verdict':'success'},b'run\n')
 s.prior(prev,'ez-demo-b17-theme-ordinary-20261230-r1',{'native_ch':'success','native_wk':'failure','verdict':'failure'},b'operation=one-shot-demo-preview\n')
 s.prior(diag,'ez-demo-b17-theme-transition-diagnostic-20261230-r1',{'native_wk':'failure','verdict':'failure'},b'operation=one-shot-demo-preview\n')
 for k in ('canonical','wire','index1','index2'):print('::add-mask::'+expected[k],flush=True)
 os.environ['INPUT_JSON']=b.canon(x);w.admit()
 os.environ['INPUT_JSON']=b.canon(m);g.LANE='compile_a' if engine=='chromium' else 'compile_b';g.admit();n.put(extra,expected)
def prepare():
 # Original fixture/B12 baseline only; fresh B18 exact map/source proof.
 t.prepare();x=g.read();expected=n.read(extra);g.source_proof(x)
 dest=b.P/'exact-map-b18-after-wire';actual,excluded=g.build(b.W/'b18-source',dest,x['candidate_source'],'candidate')
 req(actual==expected and {row[0] for row in excluded}==g.EXCLUDE and len(excluded)==4)
 for k,digest,size in excluded:
  raw=g.git(b.W/'b18-before','show',x['candidate_parent']+':public/'+k,raw=True);req(len(raw)==size and g.h(raw)==digest)
 previous=b.P/'theme-b18-old-b12-wire';req(not previous.exists());b.wire.rename(previous);dest.rename(b.wire)
 verify()
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('b18_theme_exact=1\n')
 print('EZ_B18_THEME_BYTES exact_expected4=1 canonical413=1 wire409=1 tutorials107=1 source_inverse=1 prior_map_closed=1 no_values=1 production=0',flush=True)
def verify():
 x=n.read(extra);files=g.files(b.wire);rows=[[k,g.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(files.items())];req(len(rows)==409 and g.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==x['wire'])
 raw=files['index.html'].read_bytes();req(hashlib.sha1(raw).hexdigest()==x['index1'] and g.h(raw)==x['index2'])
def witness():s.witness()
def run():
 w.verify=verify
 w.run()
if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'remote':n.remote,'prepare':prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_B18_THEME_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
