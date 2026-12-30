"""Independent exact B12 date rebind; no fixture result transfer."""
import base64,hashlib,importlib.util,json,os,re,sys,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
spec=importlib.util.spec_from_file_location('compiled_map',Path(__file__).with_name('ez-demo-b12-compiled-map-diagnostic-r1.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);t=m.t
q=t.q;p=t.p;d=t.d;n=t.n;b=t.b;req=b.req
MARKER='ci/ez-demo-b20-date-foreground-20261230-r1.request'
b.MARKER=n.MARKER=d.MARKER=p.MARKER=q.MARKER=t.MARKER=m.MARKER=MARKER
ispec=importlib.util.spec_from_file_location('b18_date_map',Path(__file__).with_name('ez-b20-date-map-common-r1.py'))
bm=importlib.util.module_from_spec(ispec);ispec.loader.exec_module(bm)
scope=b.P/'b12-date-rebind.json';current_receipt=b.P/'b20-date-current-receipt.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b20-date-foreground-20261230-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b20-date-foreground-20261230-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 x=bm.admit_scope(json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique))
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
 return bm.exact(b.wire)
def verify_current_local():
 exact();req({k:hashlib.sha1(f.read_bytes()).hexdigest() for k,f in bm.m.files(b.wire).items()}==n.read(current_receipt)['files'])
def prepare():
 bm.prepare(b.wire);verify_current_local()
def date_prepare():
 exact();z=n.read(q.scope);z['b11_source']=bm.data()['map']['candidate_source']
 q.scope=b.P/'b12-final-date-adapter.json';n.put(q.scope,z);q.wire=exact;q.date_prepare()
def date(mode):
 q.wire=exact;q.date(mode)
def remote(post=False):
 x=n.read(b.cfg);z=n.read(n.extra);current=bm.data();anchor=current['anchor'];d=current['digests'];tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def call(path):
  url='https://api.vercel.com'+path+'?'+urllib.parse.urlencode({'teamId':x['team']})
  q=urllib.request.Request(url,headers={'Authorization':'Bearer '+tok,'Accept':'application/json','User-Agent':'ez-season-proof'},method='GET')
  with op.open(q,timeout=30) as r:
   raw=r.read(8388609);req(len(raw)<=8388608);return json.loads(raw,object_pairs_hook=b.unique)
 def ident(p):return p.get('id') or p.get('uid')
 def project(p):return p.get('projectId') or (p.get('project') or {}).get('id')
 def dep(n,id):
  p=call('/v13/deployments/'+n);req(ident(p)==id and project(p)==x['project'] and p.get('readyState')=='READY');return p
 def files(id,index_sha1):
  tree=call('/v6/deployments/'+id+'/files')
  if isinstance(tree,dict):tree=tree.get('files',tree.get('fileTree'))
  actual={}
  def walk(nodes,prefix=''):
   req(isinstance(nodes,list))
   for n in nodes:
    name=n['name'];req(isinstance(name,str) and name not in ('','.','..') and '/' not in name and not any(ord(c)<32 for c in name));k=prefix+name
    if n['type']=='directory':walk(n['children'],k+'/')
    else:
     req(n['type']=='file');k=k[4:] if k.startswith('src/') else k;v=n.get('uid')
     req(k not in actual and re.fullmatch('[a-f0-9]{40}',v) and not b.blocked(k));actual[k]=v
  walk(tree);req(len(actual)==409 and actual.get('index.html')==index_sha1 and len([k for k in actual if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)])==107);return actual
 p=call('/v9/projects/'+x['project']);req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and (p.get('ssoProtection')or{}).get('deploymentType')=='all_except_custom_domains')
 stage=dep(z['previous_stage_deployment'],z['previous_stage_deployment']);req(stage.get('target') in (None,'preview'))
 meta=stage.get('meta')or{};req(meta.get('ezDirectSource')==x['previous_source'] and meta.get('ezDirectIndex')==z['previous_index_sha256'] and re.fullmatch('[a-f0-9]{64}',meta.get('ezDirectWire','')))
 dep(x['previous_deployment'],x['previous_deployment'])
 actual=files(z['previous_stage_deployment'],z['previous_index_sha1']);req(actual==files(x['previous_deployment'],z['previous_index_sha1']))
 candidate=dep(z['candidate_stage_deployment'],z['candidate_stage_deployment']);req(candidate.get('target') in (None,'preview') and not candidate.get('alias'))
 cm=candidate.get('meta')or{};req(cm.get('ezDirectSource')==x['candidate_source'] and cm.get('ezDirectIndex')==z['candidate_index_sha256'] and cm.get('ezDirectWire')==z['candidate_wire_sha256'])
 candidate_files=files(z['candidate_stage_deployment'],z['candidate_index_sha1'])
 # Historical B6 stage/fixed pair kept immutable; current B18 fixed is exact protected deployment.
 dep(z['candidate_fixed_deployment'],z['candidate_fixed_deployment'])
 req(candidate_files==files(z['candidate_fixed_deployment'],z['candidate_index_sha1']))
 old_index=call('/v8/deployments/'+z['candidate_fixed_deployment']+'/files/'+z['candidate_index_sha1']);req(type(old_index)is dict and type(old_index.get('data'))is str)
 raw_old=base64.b64decode(old_index['data'],validate=True);req(len(raw_old)<=1048576 and hashlib.sha1(raw_old).hexdigest()==z['candidate_index_sha1'] and b.h(raw_old)==z['candidate_index_sha256'])
 old=current['map']['prior_b18_digests'];prior=dep(anchor['deployment'],anchor['deployment']);req(prior.get('target') is None and prior.get('url')==anchor['hostname'])
 pm=prior.get('meta')or{};req(pm.get('ezDirectSource')==current['map']['chain'][-3]['source'] and pm.get('ezDirectIndex')==old['index2'] and pm.get('ezDirectWire')==old['wire'] and pm.get('ezDirectRelease')==anchor['release'])
 dep(anchor['hostname'],anchor['deployment']);oldfiles=files(anchor['deployment'],old['index1'])
 def read_index(id,ex):
  ri=call('/v8/deployments/'+id+'/files/'+ex['index1']);req(type(ri)is dict and type(ri.get('data'))is str and len(ri['data'])<=131072)
  raw=base64.b64decode(ri['data'],validate=True);req(hashlib.sha1(raw).hexdigest()==ex['index1'] and b.h(raw)==ex['index2'])
 read_index(anchor['deployment'],old)
 old19=current['map']['prior_b19_digests'];pa=current['prior_candidate'];prior19=dep(pa['deployment'],pa['deployment']);req(prior19.get('target') is None and prior19.get('url')==pa['hostname'] and ('alias' not in prior19 or prior19['alias']==[]))
 dep(pa['hostname'],pa['deployment']);pm19=prior19.get('meta')or{};req(pm19.get('ezDirectSource')==current['map']['candidate_parent'] and pm19.get('ezDirectIndex')==old19['index2'] and pm19.get('ezDirectWire')==old19['wire'] and pm19.get('ezDirectRelease')==pa['release'])
 pf19=files(pa['deployment'],old19['index1']);read_index(pa['deployment'],old19)
 alias19=call('/v2/deployments/'+pa['deployment']+'/aliases');req(type(alias19)is dict and type(alias19.get('aliases'))is list and alias19['aliases']==[])
 ca=current['candidate'];stage_now=dep(ca['deployment'],ca['deployment']);req(stage_now.get('target') is None and stage_now.get('url')==ca['hostname'])
 dep(ca['hostname'],ca['deployment'])
 meta_now=stage_now.get('meta')or{};req(meta_now.get('ezDirectSource')==current['map']['candidate_source'] and meta_now.get('ezDirectIndex')==d['index2'] and meta_now.get('ezDirectWire')==d['wire'] and meta_now.get('ezDirectRelease')==ca['release'])
 af=files(ca['deployment'],d['index1']);read_index(ca['deployment'],d)
 aliases=call('/v2/deployments/'+ca['deployment']+'/aliases');req(type(aliases)is dict and type(aliases.get('aliases'))is list)
 req([v.get('alias') for v in aliases['aliases']]==([x['alias']] if current['fixed_candidate'] else []))
 if current['fixed_candidate']:live=ca['deployment'];live_digest=d
 else:live=anchor['deployment'];live_digest=old
 def alias_exact():
  dep(x['alias'],live);a=call('/v4/aliases/'+x['alias']);req(a.get('alias')==x['alias'] and a.get('deploymentId')==live and a.get('projectId')==x['project'] and a.get('deletedAt') is None and a.get('redirect') is None)
  if a.get('deployment') is not None:req(a['deployment'].get('id')==live)
 alias_exact()
 for suffix in ('/','/?clearance_native='+str(time.time_ns())):
  r=urllib.request.Request('https://'+x['alias']+suffix,headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'ez-season-proof'},method='GET')
  with op.open(r,timeout=30) as a:
   data=a.read(1048577);req(a.status==200 and len(data)<=1048576 and b.h(data)==live_digest['index2'] and hashlib.sha1(data).hexdigest()==live_digest['index1'])
 alias_exact()
 v={'wire':meta['ezDirectWire'],'index':meta['ezDirectIndex'],'files':actual,'candidate_files':candidate_files,'candidate_fixed_verified':True}
 if n.receipt.exists():req(n.read(n.receipt)==v)
 else:n.put(n.receipt,v)
 cv={'wire':d['wire'],'index':d['index2'],'files':af,'b18_previous_files':oldfiles,'b19_previous_files':pf19,'fixed_deployment':live,'fixed_candidate':current['fixed_candidate'],'current_fixed_verified':True}
 if current_receipt.exists():req(n.read(current_receipt)==cv)
 else:n.put(current_receipt,cv)
 if post:verify_current_local()
 print('EZ_A2_DESKTOP_REMOTE pass readonly=1 original_immutable_equal409=1 tutorials107=1 historical_B6_pair_equal409=1 old_B6_raw_index_exact=1 historical_B18_raw_index_exact=1 candidate_B20_raw_index_exact=1 protected_B19_raw_index_exact=1 current_fixed_index_exact=1 alias_readonly=1 no_values=1 production=0',flush=True)

if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','remote','remote_after','date_prepare','date','rollover'));{'admit':admit,'prepare':prepare,'remote':remote,'remote_after':lambda:remote(True),'date_prepare':date_prepare,'date':lambda:date('matrix'),'rollover':lambda:date('rollover')}[sys.argv[1]]()
 except Exception as e:print('EZ_FINAL_DATE_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
