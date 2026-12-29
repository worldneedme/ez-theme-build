"""Bind proven exact compilation map to unchanged native notification strict ticket."""
import math,subprocess,hashlib,importlib.util,json,os,re,sys,time,shutil,base64,urllib.error,urllib.parse,urllib.request
from pathlib import Path
spec=importlib.util.spec_from_file_location('mapping',Path(__file__).with_name('ez-demo-b12-compiled-map-diagnostic-r1.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
t=m.t;q=m.q;p=m.p;d=m.d;n=m.n;b=m.b;req=b.req
MARKER='ci/ez-demo-b14-toast-animation-object-20261230-r1.request'
b.MARKER=n.MARKER=d.MARKER=p.MARKER=q.MARKER=t.MARKER=m.MARKER=MARKER
scope=b.P/'b12-toast-r2-extra.json';newscope=b.P/'b13-toast-extra.json'
ms=importlib.util.spec_from_file_location('b13map',Path(__file__).with_name('ez-b13-exact-compiled-map-r1.py'));mm=importlib.util.module_from_spec(ms);ms.loader.exec_module(mm)
s14=importlib.util.spec_from_file_location('native14',Path(__file__).with_name('ez-b14-native-binding-r1.py'));h14=importlib.util.module_from_spec(s14);s14.loader.exec_module(h14)
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b14-toast-animation-object-20261230-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b14-toast-animation-object-20261230-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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

def admit_b12():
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

def previous_toast(z):
 req(re.fullmatch('[0-9]{6,20}',z['prior_b13_toast_run']) and all(re.fullmatch('[a-f0-9]{40}',z[k]) for k in ('prior_b13_toast_control','prior_b13_toast_trigger')))
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect());repo=os.environ['GITHUB_REPOSITORY']
 def get(s):
  request=urllib.request.Request('https://api.github.com/repos/'+repo+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-b13-toast-diagnostic-prior'},method='GET')
  with op.open(request,timeout=15) as f:
   raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);return json.loads(raw)
 rid=int(z['prior_b13_toast_run']);tr=z['prior_b13_toast_trigger'];ct=z['prior_b13_toast_control'];suffix='ez-demo-b13-toast-hidden-exit-20261230-r1';r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['head_sha']==tr and r['head_branch']=='ci/'+suffix and r['path'].split('@')[0]=='.github/workflows/'+suffix+'.yml' and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='failure')
 rr=get('/actions/runs?head_sha='+tr+'&per_page=100');req(rr['total_count']==1 and rr['workflow_runs'][0]['id']==rid)
 jj=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100');req(jj['total_count']==3 and {v['name']:v['conclusion'] for v in jj['jobs']}=={'native_ch':'success','native_wk':'failure','verdict':'failure'})
 req([a['sha'] for a in get('/git/commits/'+tr)['parents']]==[ct])
 c=get('/compare/'+ct+'...'+tr);req(c['ahead_by']==1 and c['behind_by']==0 and len(c['files'])==1 and c['files'][0]['filename']=='ci/'+suffix+'.request')
 print('EZ_B13_TOAST_PRIOR_RED exact=1 prior_vote_retained=1 no_values=1',flush=True)

def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 opacity={k:x.pop(k) for k in ('prior_b14_toast_opacity_run','prior_b14_toast_opacity_control','prior_b14_toast_opacity_trigger')}
 h14.provenance({'run_id':int(opacity['prior_b14_toast_opacity_run']),'control':opacity['prior_b14_toast_opacity_control'],'trigger':opacity['prior_b14_toast_opacity_trigger']},'ez-demo-b14-toast-opacity-diagnostic-20261230-r1',{'native_wk':'success','verdict':'success'},b'operation=one-shot-demo-preview\n')
 full={k:x.pop(k) for k in ('prior_b14_toast_full_run','prior_b14_toast_full_control','prior_b14_toast_full_trigger')}
 h14.provenance({'run_id':int(full['prior_b14_toast_full_run']),'control':full['prior_b14_toast_full_control'],'trigger':full['prior_b14_toast_full_trigger']},'ez-demo-b14-toast-full-strict-20261230-r1',{'native_ch':'success','native_wk':'failure','verdict':'failure'},b'operation=one-shot-demo-preview\n')
 prior={k:x.pop(k) for k in ('prior_b13_toast_run','prior_b13_toast_control','prior_b13_toast_trigger')}
 previous_toast(prior)
 diag={k:x.pop(k) for k in ('prior_b13_toast_diag_run','prior_b13_toast_diag_control','prior_b13_toast_diag_trigger')}
 h14.provenance({'run_id':int(diag['prior_b13_toast_diag_run']),'control':diag['prior_b13_toast_diag_control'],'trigger':diag['prior_b13_toast_diag_trigger']},'ez-demo-b13-toast-two-arm-diagnostic-20261230-r1',{'native_wk':'success','verdict':'success'},b'operation=one-shot-demo-preview\n')
 prior13={k:x['b13_'+q] for k,q in (('canonical','canonical_sha256'),('wire','wire_sha256'),('index1','index_sha1'),('index2','index_sha256'))};prior13.update(canonical_count=413,wire_count=409)
 h14.admit(x,x['b13_source'],prior13)
 fields={'b13_source','b13_hop_numstat_sha256','b13_union_numstat_sha256','prior_b13_map_run','prior_b13_map_control','prior_b13_map_trigger','b13_canonical_sha256','b13_wire_sha256','b13_index_sha1','b13_index_sha256'}
 z={k:x.pop(k) for k in fields};z['anchor']=x['previous_source']
 for k,v in z.items():
  pattern=r'[0-9]{6,20}' if k.endswith('_run') else r'[a-f0-9]{64}' if k.endswith('_sha256') else r'[a-f0-9]{40}'
  req(type(v)is str and re.fullmatch(pattern,v));print('::add-mask::'+v,flush=True)
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 repo=os.environ['GITHUB_REPOSITORY'];suffix='ez-b13-exact-compiled-map-20261229-r1';path='.github/workflows/'+suffix+'.yml';branch='ci/'+suffix;marker='ci/'+suffix+'.request'
 def get(s):
  request=urllib.request.Request('https://api.github.com/repos/'+repo+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-b13-toast-provenance'},method='GET')
  with op.open(request,timeout=15) as f:
   raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);return json.loads(raw)
 rid=int(z['prior_b13_map_run']);tr=z['prior_b13_map_trigger'];c=z['prior_b13_map_control'];r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['head_sha']==tr and r['head_branch']==branch and r['path'] in (path,path+'@refs/heads/'+branch) and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='success')
 rr=get('/actions/runs?head_sha='+tr+'&per_page=100');req(rr['total_count']==1 and len(rr['workflow_runs'])==1 and rr['workflow_runs'][0]['id']==rid)
 j=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {v['name']:v['conclusion'] for v in j['jobs']}=={'compile_a':'success','compile_b':'success','verdict':'success'} and all(v['status']=='completed' and v['run_id']==rid for v in j['jobs']))
 f=get('/contents/'+marker+'?ref='+tr);req(base64.b64decode(f['content'])==b'run\n')
 ct=get('/compare/'+c+'...'+tr);req(ct['ahead_by']==1 and ct['behind_by']==0 and len(ct['files'])==1 and ct['files'][0]['filename']==marker)
 req([a['sha'] for a in get('/git/commits/'+tr)['parents']]==[c])
 os.environ['INPUT_JSON']=b.canon(x);admit_b12();n.put(newscope,z)
 print('EZ_B13_TOAST_PRIOR exact_dual_map=1 native_vote=0 no_values=1',flush=True)

def b13wire():
 z=n.read(newscope);expected={'canonical':z['b13_canonical_sha256'],'wire':z['b13_wire_sha256'],'index1':z['b13_index_sha1'],'index2':z['b13_index_sha256']}
 req(t.wire()==expected);return expected

def b13prepare():
 m.prepare();wire()
 z=n.read(newscope);x=n.read(t.scope);old=x['b12_source'];new=z['b13_source'];src=b.W/'b13-source';mm.checkout(src,new)
 req(mm.git(src,'show','-s','--format=%P',new)==old and mm.git(src,'merge-base',old,new)==old)
 delta=mm.git(src,'diff','--numstat','--no-renames',old,new);req(delta=='1\t1\tsrc/views/layout/MainBoard.vue' and mm.h(delta.encode())==z['b13_hop_numstat_sha256'])
 union=mm.git(src,'diff','--numstat','--no-renames',z['anchor'],new);req(len(union.splitlines())==12 and mm.h(union.encode())==z['b13_union_numstat_sha256'] and mm.git(src,'rev-list','--count',z['anchor']+'..'+new)=='13')
 a,c=mm.tree(src,old),mm.tree(src,new);req(set(a)==set(c) and [k for k in a if a[k]!=c[k]]==['src/views/layout/MainBoard.vue'])
 expected={'canonical':z['b13_canonical_sha256'],'wire':z['b13_wire_sha256'],'index1':z['b13_index_sha1'],'index2':z['b13_index_sha256'],'canonical_count':413,'wire_count':409}
 dest=b.P/'b13-toast-wire';result,excluded=mm.build(src,dest,new,'toast-native');req(result==expected and len(excluded)==4)
 shutil.rmtree(src);shutil.rmtree(b.wire);dest.rename(b.wire)
 req(t.summary.is_file() and not t.summary.is_symlink());t.summary.unlink();n.put(t.summary,{k:result[k] for k in ('canonical','wire','index1','index2')});b13wire()
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('prior_b13_exact=1\n')
 print('EZ_B13_TOAST_PIN exact_expected=1 fresh4=1 canonical413=1 wire409=1 tutorial107=1 exclusions4=1 native_vote=0 production=0',flush=True)

def wire():
 z=n.read(scope);expected={'canonical':z['b12_canonical_sha256'],'wire':z['b12_wire_sha256'],'index1':z['b12_index_sha1'],'index2':z['b12_index_sha256']}
 req(t.wire()==expected);return expected

def prepare():
 m.prepare();wire()
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('exact_expected=1\n')
 print('EZ_B12_TOAST_R2_PIN exact_expected=1 canonical413=1 wire409=1 index_dual=1 tutorials107=1 exclusions4=1 no_values=1 production=0',flush=True)

def b14prepare():
 b13prepare();b13wire();shutil.rmtree(b.wire);h14.compile(b.wire)
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('exact_expected=1\n')
 print('EZ_B14_TOAST_PIN exact_expected=1 fresh4=1 prior_vote0=1 no_values=1 production=0',flush=True)

def project_motion(m,retained):
 req(set(m)=={'cacheState','accessors','events','samples','overflow'} and m['cacheState'] in ('no_run','exact','missing','multiple','accessor_error') and type(m['accessors'])is int and m['accessors'] in (0,1) and type(m['overflow'])is bool)
 req((m['cacheState']=='no_run')==(m['accessors']==0))
 events=m['events'];samples=m['samples'];req(type(events)is list and len(events)<=64 and type(samples)is list and len(samples)<=260)
 if not m['overflow']:req(len(samples)==retained)
 def num(v):return v is None or type(v)in (int,float) and math.isfinite(v) and -10000<=v<=120000
 for q in events:
  req(set(q)=={'kind','property','trusted','stamp','elapsed','lastSampleAuth'} and q['kind'] in ('transitionrun','transitionstart','transitionend','transitioncancel') and q['property']=='opacity' and type(q['trusted'])is bool and (q['lastSampleAuth'] is None or type(q['lastSampleAuth'])is bool) and num(q['stamp']) and num(q['elapsed']))
 if m['accessors']==1 and not m['overflow']:req(any(v['kind']=='transitionrun' and v['trusted'] for v in events))
 for q in samples:
  req(set(q)=={'t','auth','show','visible','id','current','start','state'} and num(q['t']) and q['t'] is not None and all(type(q[k])is bool for k in ('auth','show','visible')) and type(q['id'])is int and q['id'] in (0,1) and num(q['current']) and num(q['start']) and q['state'] in ('none','running','paused','idle','finished','other'))
  if q['id']==0:req(q['current'] is None and q['start'] is None and q['state']=='none')
  else:req(m['cacheState']=='exact' and q['state']!='none')
 groups={}
 for name,pred in [('preHidden',lambda v:not v['auth'] and v['show'] and not v['visible']),('preVisible',lambda v:not v['auth'] and v['show'] and v['visible']),('authHidden',lambda v:v['auth'] and v['show'] and not v['visible']),('authVisible',lambda v:v['auth'] and v['show'] and v['visible'])]:
  rows=[v for v in samples if pred(v)]
  currents=[v['current'] for v in rows if v['current'] is not None];starts=[v['start'] for v in rows if v['start'] is not None]
  groups[name]=dict(count=len(rows),cached=sum(v['id']==1 for v in rows),firstT=rows[0]['t'] if rows else None,lastT=rows[-1]['t'] if rows else None,firstCurrent=rows[0]['current'] if rows else None,lastCurrent=rows[-1]['current'] if rows else None,currentMin=min(currents) if currents else None,currentMax=max(currents) if currents else None,startMin=min(starts) if starts else None,startMax=max(starts) if starts else None,states={k:sum(v['state']==k for v in rows) for k in ('none','running','paused','idle','finished','other')})
 return dict(cacheState=m['cacheState'],accessors=m['accessors'],overflow=m['overflow'],events=events,retainedSamples=len(samples),groups=groups)

def project_route(q):
 times={'attach','seenPre','seenAuth','firstComplete','lastComplete','firstVisiblePre','firstVisibleAuth','show'}
 counts={'preComplete','authComplete','preHidden','authHidden','preSkip','authSkip','total','skipped'}
 masks={'preMissingMask','authMissingMask'};reasonmasks={'preShownReasonMask','authShownReasonMask'};reasoncounts={'preShownReasonCounts','authShownReasonCounts'}
 flags={'overflow','groupOverflow'}
 req(set(q)==times|counts|masks|reasonmasks|reasoncounts|flags|{'retained','opacityTiming'})
 req(all(v is None or type(v) in (int,float) and math.isfinite(v) and 0<=v<=120000 for v in (q[k] for k in times)))
 req(all(type(q[k]) is int and 0<=q[k]<=4096 for k in counts) and all(type(q[k]) is int and 0<=q[k]<=15 for k in masks))
 req(all(type(q[k]) is bool for k in flags) and type(q['retained'])is int and 0<=q['retained']<=260)
 req(q['preHidden']<=q['preComplete'] and q['authHidden']<=q['authComplete'])
 for k in ('pre','auth'):
  rows=q[k+'ShownReasonCounts'];mask=q[k+'ShownReasonMask'];req(type(mask)is int and 0<=mask<=31 and type(rows)is list and len(rows)<=32)
  req(all(set(v)=={'mask','count'} and type(v['mask'])is int and 0<=v['mask']<=31 and type(v['count'])is int and 1<=v['count']<=4096 for v in rows) and len({v['mask'] for v in rows})==len(rows))
  merged=0
  for v in rows:merged|=v['mask']
  req(merged==mask and sum(v['count'] for v in rows)<=q[k+'Hidden'])
 rows=q['opacityTiming'];req(type(rows)is list and len(rows)<=4 and len({r['key'] for r in rows})==len(rows))
 for v in rows:
  req(set(v)=={'key','count','first','last','opacityMin','opacityMax','durations','delays','missingOpacity'} and v['key'] in ('preVisible','preHidden','authVisible','authHidden'))
  req(type(v['count'])is int and 1<=v['count']<=4096 and type(v['missingOpacity'])is int and 0<=v['missingOpacity']<=v['count'])
  req(all(type(a)in (int,float) and math.isfinite(a) and 0<=a<=120000 for a in (v['first'],v['last'])) and v['first']<=v['last'])
  if v['missingOpacity']==v['count']:req(v['opacityMin'] is None and v['opacityMax'] is None)
  else:req(all(type(a)in (int,float) and math.isfinite(a) and 0<=a<=1 for a in (v['opacityMin'],v['opacityMax'])) and v['opacityMin']<=v['opacityMax'])
  for k in ('durations','delays'):
   req(type(v[k])is list and 1<=len(v[k])<=8 and len({json.dumps(a) for a in v[k]})==len(v[k]))
   for a in v[k]:req(a is None or type(a)is list and 1<=len(a)<=4 and all(type(z)in (int,float) and math.isfinite(z) and -10000<=z<=10000 for z in a))
 return q
def project_language(q):
 req(set(q)=={'stage','errorClass','readAvailable','armed','languageClicks','mount','show','hide','removed'})
 req(q['stage'] in ('fixtureOpenReturn','firstEligibleAuthHit','firstClick','openVisible','secondHit','secondClick','closeHidden','removed','evidence') and q['errorClass'] in ('none','timeout','assertion','type','other'))
 req(all(type(q[k])is bool for k in ('readAvailable','armed','mount','show','hide','removed')) and type(q['languageClicks']) is int and 0<=q['languageClicks']<=40)
 if not q['readAvailable']:req(q['languageClicks']==0 and not any(q[k] for k in ('mount','show','hide','removed')))
 return q
def witness():
 t.witness();dest=t.proof/'ez-snowcap-native-b6-r1.cjs';src=b.W/'control'/'ci'/'ez-toast-b14-animation-object-r1.cjs'
 req(b.h(dest.read_bytes())=='0f7deaaf5504707da3522190d0a02c2da4911f67f2c4efe2897966d863bc6cd9')
 req(src.is_file() and not src.is_symlink() and b.h(src.read_bytes())=='827caf692b4427e5428876d7e6a9fa8db8ebf7ccd51cd3c64958ba4e623a0e64')
 dest.write_bytes(src.read_bytes())
 print('EZ_B14_TOAST_ANIMATION_OBSERVER original_prearm_exact=1 accessor_once_on_trusted_run=1 diag_only=1 no_values=1',flush=True)

def run():
 lane=os.environ['TOAST_LANE'];req(lane=='candidate' and n.engine=='webkit');h14.wire(b.wire);engine=n.engine;proof=t.proof
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 candidate_wire=b.wire
 for p in (candidate_wire,proof,b.P/'ez-faq-playwright'):req(p.is_dir() and not p.is_symlink() and ',' not in str(p))
 io=b.P/('ez-toast-io-'+lane);io.mkdir(mode=0o700)
 for p in ('dist','proof','ez-faq-playwright','captures','diagnostic','accumulation'):(io/p).mkdir()
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 env={'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','CI':'true','GITHUB_ACTIONS':'true','RUNNER_TEMP':'/hark-run','NOTICE_ONLINE':'0','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','HARK_PARITY_ENGINE':engine,'NOTICE_DEPLOY_WORKFLOW':'/hark-run/proof/notice-fixture.readonly','WINTER_MATRIX_VERSION':'candidate','HARK_ACCUM_ONLY':'1','HARK_TOAST_LANE':lane,'HARK_ACCUM_CAPTURE':'/hark-run/accumulation','HARK_WINTER_DIAGNOSTIC_FILE':'/hark-run/diagnostic/toast.txt'}
 for k,v in env.items():cmd+=['--env',k+'='+v]
 for src,dst,ro in [(io,'/hark-run',True),(io/'captures','/hark-run/captures',False),(io/'diagnostic','/hark-run/diagnostic',False),(io/'accumulation','/hark-run/accumulation',False),(candidate_wire,'/hark-run/dist',True),(proof,'/hark-run/proof',True),(b.P/'ez-faq-playwright','/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)]:
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if ro else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL','1500','/hark/node','/hark-run/proof/smoke-hark-winter-composition.cjs']
 log=b.P/('ez-toast-'+lane+'.log')
 with log.open('xb') as f:
  os.fchmod(f.fileno(),0o600)
  try:rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=1530).returncode
  except subprocess.TimeoutExpired:rc=124
 req(log.stat().st_size<=8388608);lines=log.read_text(errors='replace').splitlines()
 def rows(label):return [json.loads(v.split(' ',1)[1]) for v in lines if v.startswith(label+' ')]
 route=rows('HARK_TOAST_ROUTE_WITNESS');end=rows('HARK_TOAST_SINGLE_DIAG_COMPLETE');nat=rows('HARK_TOAST_NATIVE')+rows('HARK_TOAST_NATIVE_FAIL')
 req(rc==0 and len(route)==len(end)==len(nat)==1)
 raw=route[0];motion=project_motion(raw.pop('motion'),raw['retained']);v=project_route(raw);end=end[0];a=nat[0]
 req(set(end)=={'naturalPass','nativeVote'} and type(end['naturalPass'])is bool and end['nativeVote'] is False and (a.get('pass') is True)==end['naturalPass'])
 req((a['engine'],a['width'],a['theme'])==('webkit',320,'light'))
 codes={'toast_samples','toast_route_samples','toast_login_behavior','toast_status','toast_candidate_top','toolbar_safe_missing','safe_double_padding','toast_breakpoint_width','toast_targets_not_observed','progress_observer_complete','progress_commit_observed','progress_duration_identity','progress_animation_attached','progress_same_animation','progress_actual_shrink','toast_lifecycle','toast_auth_occlusion','toast_wall_time','deadline_or_other'}
 result='pass' if end['naturalPass'] else a.get('code') if a.get('code') in codes else 'other'
 print('EZ_B14_TOAST_OPACITY_DIAG '+b.canon(v)+' original_result='+result+' no_values=1',flush=True)
 print('EZ_B14_TOAST_ANIMATION_DIAG '+b.canon(motion)+' original_result='+result+' no_values=1',flush=True)
 h14.wire(b.wire);print('EZ_B14_TOAST_ANIMATION_COMPLETE arms=1 original_pass='+str(int(end['naturalPass']))+' prior_red_retained=1 native_vote=0 full_product_vote=0 no_values=1 production=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','witness','remote','run'));{'admit':admit,'prepare':b14prepare,'remote':n.remote,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:
  print('EZ_B12_TOAST_R2_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
