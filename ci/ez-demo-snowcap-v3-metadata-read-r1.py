import base64,hashlib,json,os,re,subprocess,sys,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
P=Path(os.environ['RUNNER_TEMP']); W=Path(os.environ['GITHUB_WORKSPACE']); cfg=P/'ez-stage-metadata-input.json'
KEYS='approved_control approved_trigger stage_deployment stage_id_sha256 project_name project team alias previous_deployment candidate_source index_sha1 release_nonce stage_run_id'.split()
MARKER='ci/ez-demo-snowcap-v3-metadata-read-20261229-r1.request'
def req(v):
 if not v: raise RuntimeError()
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def h(b):return hashlib.sha256(b).hexdigest()
def git(p,*args):return subprocess.check_output(['git','-C',str(p),*args],stderr=subprocess.DEVNULL,text=True).strip()
def unique(pairs):
 d={}
 for k,v in pairs:req(k not in d);d[k]=v
 return d
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-v3-metadata-read-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-v3-metadata-read-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
 req(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo) and run_id>0 and trigger!=control)
 req(e['GITHUB_EVENT_NAME']=='push' and e['GITHUB_RUN_ATTEMPT']=='1' and e['GITHUB_SHA']==trigger and e['GITHUB_REF']==ref and e['GITHUB_WORKFLOW_REF']==repo+'/'+path+'@'+ref)
 req(e['RUNNER_ENVIRONMENT']=='github-hosted' and e['GITHUB_ACTOR'].lower()==owner and e['GITHUB_TRIGGERING_ACTOR'].lower()==owner)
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
   req(r.status==200);b=r.read(2*1024*1024+1);req(len(b)<=2*1024*1024);return json.loads(b)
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
     print('EZ_STAGE_METADATA_RUN_ADMISSION pass attempt=1 exact_run=1 unique_head=1 owner=1 readonly=1',flush=True);return
  except urllib.error.HTTPError as ex:
   if ex.code not in (404,500,502,503,504):raise RuntimeError()
  except (TimeoutError,urllib.error.URLError):pass
  if tries<5:time.sleep(3*(tries+1))
 raise RuntimeError()
def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=unique);req(set(x)==set(KEYS) and all(type(v)is str for v in x.values()))
 for k in KEYS:
  v=x[k];pat={'project_name':r'[a-z0-9-]+','project':r'prj_[A-Za-z0-9]+','team':r'team_[A-Za-z0-9]+','alias':r'[a-z0-9-]+\.vercel\.app','previous_deployment':r'dpl_[A-Za-z0-9]+','stage_deployment':r'dpl_[A-Za-z0-9]+','stage_id_sha256':r'[a-f0-9]{64}','release_nonce':r'[a-f0-9]{64}','stage_run_id':r'[1-9][0-9]*'}.get(k,r'[a-f0-9]{40}');req(re.fullmatch(pat,v));print('::add-mask::'+v,flush=True)
 req(x['alias']==x['project_name']+'.vercel.app' and 'demo' in x['project_name'] and x['stage_deployment']!=x['previous_deployment'] and h(x['stage_deployment'].encode())==x['stage_id_sha256'])
 e=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text());c=W/'control'
 req(git(c,'rev-parse','HEAD')==x['approved_trigger'] and git(c,'show','-s','--format=%P','HEAD')==x['approved_control'])
 req(git(c,'diff','--name-status',x['approved_control'],'HEAD')=='A\t'+MARKER and (c/MARKER).read_bytes()==b'operation=one-shot-stage-metadata-read\n')
 admit_actual_run(x,e)
 fd=os.open(cfg,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(canon(x))
 print('EZ_STAGE_METADATA_ADMIT pass first_attempt=1 alias_write=0',flush=True)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None
def read_stage():
 x=json.loads(cfg.read_text());tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 hd={'Authorization':'Bearer '+tok,'Accept':'application/json','User-Agent':'ez-stage-metadata-read'}
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def get(path,limit=8*1024*1024):
  url='https://api.vercel.com'+path+'?'+urllib.parse.urlencode({'teamId':x['team']})
  q=urllib.request.Request(url,headers=hd,method='GET')
  with op.open(q,timeout=25) as r:
   req(r.status==200);b=r.read(limit+1);req(0<len(b)<=limit);return json.loads(b)
 dep=lambda v:get('/v13/deployments/'+v)
 ident=lambda v:v.get('id') or v.get('uid')
 project=lambda v:v.get('projectId') or (v.get('project')or{}).get('id')
 def fixed_anchor():
  v=dep(x['alias']);req(ident(v)==x['previous_deployment'] and project(v)==x['project'] and v.get('readyState')=='READY')
 fixed_anchor()
 p=get('/v9/projects/'+x['project'])
 req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and (p.get('ssoProtection')or{}).get('deploymentType')=='all_except_custom_domains')
 d=dep(x['stage_deployment'])
 req(ident(d)==x['stage_deployment'] and project(d)==x['project'] and d.get('readyState')=='READY' and d.get('target') is None and d.get('alias')==[])
 m=d.get('meta');req(isinstance(m,dict) and m.get('ezDirectSource')==x['candidate_source'] and m.get('ezDirectRelease')==h((x['release_nonce']+x['stage_run_id']).encode()))
 index_sha=m.get('ezDirectIndex');wire_sha=m.get('ezDirectWire')
 req(isinstance(index_sha,str) and isinstance(wire_sha,str) and re.fullmatch('[a-f0-9]{64}',index_sha) and re.fullmatch('[a-f0-9]{64}',wire_sha))
 t=get('/v6/deployments/'+x['stage_deployment']+'/files')
 if isinstance(t,dict):t=t.get('files',t.get('fileTree'))
 actual={}
 def walk(nodes,prefix=''):
  req(isinstance(nodes,list))
  for n in nodes:
   name=n['name'];req(isinstance(name,str) and name not in ('','.','..') and '/' not in name)
   k=prefix+name
   if n['type']=='directory':walk(n['children'],k+'/')
   else:
    req(n['type']=='file');k=k[4:] if k.startswith('src/') else k;req(k not in actual and re.fullmatch('[a-f0-9]{40}',n.get('uid','')));actual[k]=n['uid']
 walk(t);req(len(actual)==409 and actual.get('index.html')==x['index_sha1'])
 req(not any(re.search(r'(?:^|/)(?:\.env(?:\.[^/]*)?|\.git)(?:/|$)|\.(?:php|zip|rar|7z|tar\.gz|map)$',k,re.I) for k in actual))
 raw=get('/v8/deployments/'+x['stage_deployment']+'/files/'+x['index_sha1'],131072)
 req(isinstance(raw,dict) and isinstance(raw.get('data'),str))
 data=base64.b64decode(raw['data'],validate=True)
 req(0<len(data)<=65536 and hashlib.sha1(data).hexdigest()==x['index_sha1'] and h(data)==index_sha)
 fixed_anchor()
 d2=dep(x['stage_deployment'])
 req(ident(d2)==x['stage_deployment'] and project(d2)==x['project'] and d2.get('readyState')=='READY' and d2.get('target') is None and d2.get('alias')==[] and d2.get('meta')==m)
 print('EZ_STAGE_METADATA pass ready=1 target_null=1 alias_empty=1 source_exact=1 release_exact=1 tree=409 index_sha1_exact=1 fixed_anchor=1 read_only=1 alias_write=0 production=0',flush=True)
 print('EZ_STAGE_METADATA_DIGEST index_sha256='+index_sha+' wire_sha256='+wire_sha,flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);mode=sys.argv[1];req(mode in ('admit','read'));{'admit':admit,'read':read_stage}[mode]()
 except Exception as e:
  print('EZ_STAGE_METADATA result=fail stage='+(sys.argv[1] if len(sys.argv)>1 and sys.argv[1] in ('admit','read') else 'other')+' class='+('http_'+str(e.code) if isinstance(e,urllib.error.HTTPError) else type(e).__name__)+' read_only=1 alias_write=0 production=0',flush=True);sys.exit(78)
