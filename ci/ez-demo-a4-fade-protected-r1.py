import hashlib,json,os,re,shutil,subprocess,sys,time,urllib.error,urllib.parse,urllib.request,tempfile
from pathlib import Path
P=Path(os.environ['RUNNER_TEMP']); W=Path(os.environ['GITHUB_WORKSPACE']); cfg=P/'ez-direct-input.json'; private=P/'ez-direct-private'; wire=P/'ez-direct-wire'
KEYS='source_repository baseline_source candidate_source baseline_css_blob candidate_css_blob baseline_deployment baseline_wire_manifest_sha256 baseline_index_sha1 baseline_index_sha256 approved_control approved_trigger project_name project team alias expected_alias_deployment nonce'.split()
MARKER='ci/ez-demo-a4-fade-protected-20261229-r1.request'
EXCLUDED={'Wxqq123/pass.php','theme/Wxqq123/password.php','theme/metron/img/tutorial.tar.gz','theme/metron/img/tutorial/img.zip'}
CSS='public/css/hark-ios-fade.css'; WIRE_CSS='css/hark-ios-fade.css'; proof=P/'ez-direct-build-proof.json'
def req(v):
 if not v: raise RuntimeError()
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def h(b):return hashlib.sha256(b).hexdigest()
def git(p,*args):return subprocess.check_output(['git','-C',str(p),*args],stderr=subprocess.DEVNULL,text=True).strip()
def mapfiles(root):
 req(root.is_dir() and not root.is_symlink()); paths=list(root.rglob('*')); req(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths)); z={p.relative_to(root).as_posix():p for p in paths if p.is_file()};req(all(not any(ord(c)<32 for c in k) and '..' not in k.split('/') for k in z));return z
def blocked(k):return bool(re.search(r'(?:^|/)(?:\.env(?:\.[^/]*)?|\.git)(?:/|$)|\.(?:php|zip|rar|7z|tar\.gz|map)$',k,re.I))
def unique(pairs):
 d={}
 for k,v in pairs:req(k not in d);d[k]=v
 return d
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-a4-fade-protected-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-a4-fade-protected-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
 req(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo) and run_id>0 and trigger!=control)
 req(e['GITHUB_EVENT_NAME']=='push' and e['GITHUB_RUN_ATTEMPT']=='1' and e['GITHUB_SHA']==trigger and e['GITHUB_REF']==ref and e['GITHUB_WORKFLOW_REF']==repo+'/'+path+'@'+ref)
 req(e['RUNNER_ENVIRONMENT']=='github-hosted' and e['GITHUB_ACTOR'].lower()==owner and e['GITHUB_TRIGGERING_ACTOR'].lower()==owner)
 req(x['source_repository'].split('/')[0].lower()==owner and x['source_repository'].lower()!=repo.lower())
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
     print('EZ_DIRECT_RUN_ADMISSION pass attempt=1 exact_run=1 unique_head=1 owner=1 readonly=1',flush=True);return
  except urllib.error.HTTPError as ex:
   if ex.code not in (404,500,502,503,504):raise RuntimeError()
  except (TimeoutError,urllib.error.URLError):pass
  if tries<5:time.sleep(3*(tries+1))
 raise RuntimeError()
def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=unique);req(set(x)==set(KEYS) and all(type(v)is str for v in x.values()))
 for k in KEYS:
  v=x[k];pat={'source_repository':r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+','project_name':r'[a-z0-9-]+','project':r'prj_[A-Za-z0-9]+','team':r'team_[A-Za-z0-9]+','alias':r'[a-z0-9-]+\.vercel\.app','expected_alias_deployment':r'dpl_[A-Za-z0-9]+','baseline_deployment':r'dpl_[A-Za-z0-9]+','nonce':r'[a-f0-9]{64}','baseline_wire_manifest_sha256':r'[a-f0-9]{64}','baseline_index_sha256':r'[a-f0-9]{64}'}.get(k,r'[a-f0-9]{40}');req(re.fullmatch(pat,v));print('::add-mask::'+v,flush=True)
 req(x['alias']==x['project_name']+'.vercel.app' and 'demo' in x['project_name'])
 e=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text());c=W/'control'
 req(git(c,'rev-parse','HEAD')==x['approved_trigger'] and git(c,'show','-s','--format=%P','HEAD')==x['approved_control'])
 req(git(c,'diff','--name-status',x['approved_control'],'HEAD')=='A\t'+MARKER and (c/MARKER).read_bytes()==b'operation=one-shot-demo-preview\n')
 admit_actual_run(x,e)
 fd=os.open(cfg,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(canon(x))
 print('EZ_DIRECT_ADMIT pass first_attempt=1 alias_write=0',flush=True)
def prove_chain(src,x):
 a,b=x['baseline_source'],x['candidate_source']
 req(a!=b and git(src,'rev-parse','HEAD')==b and not git(src,'status','--porcelain'))
 req(git(src,'show','-s','--format=%P',b)==a and git(src,'merge-base',a,b)==a and git(src,'rev-list','--count',a+'..'+b)=='1')
 req(git(src,'diff','--name-status','--no-renames',a,b)=='M\t'+CSS and git(src,'diff','--numstat','--no-renames',a,b)=='2\t1\t'+CSS)
 req(git(src,'rev-parse',a+':'+CSS)==x['baseline_css_blob'] and git(src,'rev-parse',b+':'+CSS)==x['candidate_css_blob'])
 old=subprocess.check_output(['git','-C',str(src),'show',a+':'+CSS],stderr=subprocess.DEVNULL);new=(src/CSS).read_bytes()
 req(old!=new and b'backdrop-filter: blur(12px) saturate(125%);' in old and b'backdrop-filter: blur(12px) saturate(125%);' in new)
 with tempfile.TemporaryDirectory(prefix='ez-fade-reverse-',dir=P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   q=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(q.returncode==0);return q.stdout
  idx('read-tree',b);patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,b);req(bool(patch))
  idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--no-ext-diff','--exit-code',a))
 req(not git(src,'status','--porcelain'))
 print('EZ_DIRECT_SOURCE_CHAIN pass hops=1 exact_diff=1 reverse_index=1 same_blur=1 no_values=1',flush=True)
 return old,new
def build():
 x=json.loads(cfg.read_text());src=W/'source'
 old,new=prove_chain(src,x)
 for a in [('--get','core.sshCommand'),('--get-regexp',r'^http\..*\.extraheader$')]:
  q=subprocess.run(['git','-C',str(src),'config','--local',*a],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 private.mkdir(mode=0o700); (private/'home').mkdir(mode=0o700);wire.mkdir(mode=0o700)
 env={k:v for k,v in os.environ.items() if k in ('PATH','HOME','LANG','LC_ALL','TZ','CI','GITHUB_ACTIONS','RUNNER_ENVIRONMENT','RUNNER_TEMP','NODE_PATH')};env['HOME']=str(private/'home');env['npm_config_cache']=str(private/'cache');out=private/'dist'
 for n,cmd in enumerate([['npm','ci','--ignore-scripts','--no-audit','--no-fund'],['npm','run','build','--','--outDir',str(out)]]):
  with (private/f'log{n}').open('xb') as f:
   os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,cwd=src,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=480).returncode
  print('EZ_DIRECT_BUILD_STEP step='+str(n)+' exit='+str(rc),flush=True);req(rc==0)
 z=mapfiles(out);req(len(z)==413 and {k for k in z if blocked(k)}==EXCLUDED and 'index.html' in z and WIRE_CSS in z)
 req(z[WIRE_CSS].read_bytes()==new and b'./css/hark-ios-fade.css' in z['index.html'].read_bytes())
 req(hashlib.sha1(z['index.html'].read_bytes()).hexdigest()==x['baseline_index_sha1'] and h(z['index.html'].read_bytes())==x['baseline_index_sha256'])
 tutorials=[k for k in z if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tutorials)==107)
 for k in tutorials:
  b=z[k].read_bytes();prior=subprocess.check_output(['git','-C',str(src),'show',x['baseline_source']+':public/'+k],stderr=subprocess.DEVNULL);req(b[:4]==b'RIFF' and b[8:12]==b'WEBP' and b==(src/'public'/k).read_bytes()==prior)
 for k,p in z.items():
  if k in EXCLUDED:continue
  dest=wire/k;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
 req(len(mapfiles(wire))==409 and not any(blocked(k) for k in mapfiles(wire)))
 local=mapfiles(wire);base_map=[[k,hashlib.sha1(local[k].read_bytes()).hexdigest() if k!=WIRE_CSS else hashlib.sha1(old).hexdigest()] for k in sorted(local)]
 req(h(canon(base_map).encode())==x['baseline_wire_manifest_sha256'])
 fd=os.open(proof,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(canon({'baseline_map':base_map,'old_css_sha1':hashlib.sha1(old).hexdigest(),'new_css_sha1':hashlib.sha1(new).hexdigest(),'index_sha256':h(local['index.html'].read_bytes()),'source':x['candidate_source']}))
 shutil.rmtree(src);shutil.rmtree(private)
 print('EZ_DIRECT_BUILD pass canonical=413 wire=409 tutorials=107 reverse=1 immutable_wire_delta=1 index_same=1 source_cleaned=1',flush=True)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kw):return None
def stage():
 x=json.loads(cfg.read_text());tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 headers={'Authorization':'Bearer '+tok,'Accept':'application/json','User-Agent':'ez-demo-ci'}
 def call(path,body=None,extra=None,raw=False):
  url='https://api.vercel.com'+path+'?'+urllib.parse.urlencode({'teamId':x['team']});hd=dict(headers);hd.update(extra or {})
  if body is not None and not raw:hd['Content-Type']='application/json';body=canon(body).encode()
  q=urllib.request.Request(url,data=body,headers=hd,method='POST' if body is not None else 'GET')
  with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(q,timeout=30) as r:
   b=r.read(8*1024*1024+1);req(len(b)<=8*1024*1024);return {} if raw or not b else json.loads(b)
 def dep(id):return call('/v13/deployments/'+id)
 def ident(obj):return obj.get('id') or obj.get('uid')
 def project(obj):return obj.get('projectId') or (obj.get('project') or {}).get('id')
 def anchor():
  t=dep(x['alias']);req(ident(t)==x['expected_alias_deployment'] and project(t)==x['project'] and t.get('readyState')=='READY')
 def files_of(did):
  t=call('/v6/deployments/'+did+'/files')
  if isinstance(t,dict):t=t.get('files',t.get('fileTree'))
  actual={}
  def walk(nodes,prefix=''):
   req(isinstance(nodes,list))
   for n in nodes:
    name=n['name'];req(isinstance(name,str) and name not in ('','.','..') and '/' not in name);k=prefix+name
    if n['type']=='directory':walk(n['children'],k+'/')
    else:
     req(n['type']=='file');k=k[4:] if k.startswith('src/') else k;req(k not in actual);actual[k]=n.get('uid')
  walk(t);return actual
 def protection(p):
  return {k:p.get(k) for k in ('ssoProtection','passwordProtection','trustedSources','trustedIps','protectionBypass')}
 anchor();p=call('/v9/projects/'+x['project']);req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and (p.get('ssoProtection')or{}).get('deploymentType')=='all_except_custom_domains');original_protection=protection(p)
 # Immutable old A4 protected stage, separate from whatever fixed DEMO is live.
 baseline=dep(x['baseline_deployment']);req(ident(baseline)==x['baseline_deployment'] and project(baseline)==x['project'] and baseline.get('readyState')=='READY' and baseline.get('target') in (None,'preview'))
 bm=baseline.get('meta')or{};req(bm.get('ezDirectSource')==x['baseline_source'] and bm.get('ezDirectIndex')==x['baseline_index_sha256'])
 zproof=json.loads(proof.read_text());req(zproof['source']==x['candidate_source'] and zproof['index_sha256']==x['baseline_index_sha256'])
 base_files=files_of(x['baseline_deployment']);req(base_files==dict(zproof['baseline_map']) and len(base_files)==409 and h(canon([[k,base_files[k]] for k in sorted(base_files)]).encode())==x['baseline_wire_manifest_sha256'])
 req(base_files.get('index.html')==x['baseline_index_sha1'] and base_files.get(WIRE_CSS)==zproof['old_css_sha1'])
 print('EZ_DIRECT_IMMUTABLE_BASE pass files=409 index_same=1 source_bound=1 no_values=1',flush=True)
 z=mapfiles(wire);req(len(z)==409 and not any(blocked(k) for k in z));files=[];manifest=[];expected={}
 for k,path in sorted(z.items()):
  b=path.read_bytes();digest=hashlib.sha1(b).hexdigest();size=len(b)
  files.append({'file':k,'sha':digest,'size':size});expected[k]=digest;manifest.append([k,h(b),size])
 req(expected=={**base_files,WIRE_CSS:zproof['new_css_sha1']});anchor()
 # The exact 408 unchanged SHA1s are already present in immutable baseline deployment.
 # Upload only the changed public static CSS bytes, after all path and byte assertions.
 data=z[WIRE_CSS].read_bytes();digest=hashlib.sha1(data).hexdigest();req(digest==zproof['new_css_sha1'])
 for attempt in range(4):
  try:call('/v2/files',data,{'Content-Type':'application/octet-stream','x-vercel-digest':digest,'Content-Length':str(len(data))},True);break
  except urllib.error.HTTPError as e:
   if e.code not in (408,429,500,502,503,504) or attempt==3:raise
   time.sleep(2**attempt)
 anchor();wh=h(json.dumps(manifest,ensure_ascii=True,separators=(',',':')).encode());meta={'ezDirectSource':x['candidate_source'],'ezDirectWire':wh,'ezDirectIndex':h(z['index.html'].read_bytes()),'ezDirectRelease':h((x['nonce']+os.environ['GITHUB_RUN_ID']).encode())}
 # Exactly one create. Never retry a create or write an alias.
 obj=call('/v13/deployments',{'name':x['project_name'],'project':x['project'],'autoAssignCustomDomains':False,'files':files,'projectSettings':{'framework':None,'buildCommand':None,'installCommand':None,'outputDirectory':'.'},'meta':meta})
 did=ident(obj);req(isinstance(did,str) and re.fullmatch(r'dpl_[A-Za-z0-9]+',did) and did!=x['expected_alias_deployment'] and did!=x['baseline_deployment']);print('EZ_DIRECT_STAGE_CREATED id_sha256='+h(did.encode())+' alias_write=0 no_values=1',flush=True)
 for _ in range(30):
  st=dep(did);req(ident(st)==did and project(st)==x['project'] and st.get('target') in (None,'preview') and all((st.get('meta')or{}).get(k)==v for k,v in meta.items()))
  if st.get('readyState')=='READY':break
  req(st.get('readyState') not in ('ERROR','CANCELED','BLOCKED'));time.sleep(5)
 else:raise RuntimeError()
 actual=files_of(did);req(actual==expected);req(len(actual)==409 and [k for k in sorted(actual) if actual[k]!=base_files[k]]==[WIRE_CSS] and actual[WIRE_CSS]==zproof['new_css_sha1'])
 req(actual.get('index.html')==x['baseline_index_sha1']);anchor();p=call('/v9/projects/'+x['project']);req(protection(p)==original_protection)
 settings=st.get('projectSettings');req(not isinstance(settings,dict) or 'outputDirectory' not in settings or settings['outputDirectory']=='.')
 req(x['alias'] not in (st.get('alias') or []) and did!=x['baseline_deployment'])
 # No authenticated bypass or share link is created; verify ordinary access is protected.
 host=st.get('url');req(isinstance(host,str) and re.fullmatch(r'[a-z0-9-]+\.vercel\.app',host) and host!=x['alias'])
 status=0
 try:
  with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(urllib.request.Request('https://'+host+'/',headers={'User-Agent':'ez-preview-protection-check'},method='GET'),timeout=20) as r:status=r.status
 except urllib.error.HTTPError as e:
  status=e.code
  if status in (301,302,303,307,308):
   dest=urllib.parse.urlparse(e.headers.get('Location',''));req(dest.scheme=='https' and (dest.hostname=='vercel.com' or (dest.hostname or '').endswith('.vercel.com')))
 req(status in (401,403,301,302,303,307,308));anchor()
 print('EZ_DIRECT_STAGE result=pass files=409 source_bound=1 immutable_baseline_delta=1 protected=1 protection_unchanged=1 alias_write=0 production=0 no_values=1',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);mode=sys.argv[1];req(mode in ('admit','build','stage'));{'admit':admit,'build':build,'stage':stage}[mode]()
 except Exception as e:
  print('EZ_DIRECT result=fail stage='+(sys.argv[1] if len(sys.argv)>1 and sys.argv[1] in ('admit','build','stage') else 'other')+' class='+('http_'+str(e.code) if isinstance(e,urllib.error.HTTPError) else type(e).__name__)+' alias_write=0 production=0',flush=True);sys.exit(78)
