import base64,hashlib,json,os,re,shutil,subprocess,sys,time,urllib.error,urllib.parse,urllib.request,tempfile
from pathlib import Path
P=Path(os.environ['RUNNER_TEMP']); W=Path(os.environ['GITHUB_WORKSPACE']); cfg=P/'ez-direct-input.json'; private=P/'ez-direct-private'; wire=P/'ez-direct-wire'
KEYS='source_repository candidate_source candidate_parent first_candidate second_candidate third_candidate fourth_candidate previous_source scene_blob card_blob accumulation_blob prior_accumulation_blob second_accumulation_blob pointer_blob prior_pointer_blob second_pointer_blob bank_css_blob first_numstat_sha256 correction_numstat_sha256 second_union_numstat_sha256 shorttap_numstat_sha256 third_union_numstat_sha256 touch_numstat_sha256 fourth_union_numstat_sha256 monotonic_numstat_sha256 fifth_union_numstat_sha256 deadline_numstat_sha256 diff_numstat_sha256 approved_control approved_trigger project_name project team alias previous_deployment nonce'.split()
MARKER='ci/ez-demo-snowcap-v3-direct-20261229-r6.request'
EXCLUDED={'Wxqq123/pass.php','theme/Wxqq123/password.php','theme/metron/img/tutorial.tar.gz','theme/metron/img/tutorial/img.zip'}
FIRST={'public/seasonal-pointer-20261210-demo-overlap-r7.js':('M','pointer_blob'),'src/components/common/WinterCardSnow.vue':('M','card_blob'),'src/components/common/WinterSnowAccumulation.vue':('A','accumulation_blob'),'src/components/common/winterPaperScene.js':('M','scene_blob')}
CSS='src/assets/styles/components/_winter-snow.scss';CAP='src/components/common/WinterSnowAccumulation.vue'
CHANGES={**FIRST,CSS:('M','bank_css_blob')};CORRECTION={CSS:'M',CAP:'M'};PTR='public/seasonal-pointer-20261210-demo-overlap-r7.js'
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
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-v3-direct-20261229-r6';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-v3-direct-20261229-r6.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
  v=x[k];pat={'source_repository':r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+','project_name':r'[a-z0-9-]+','project':r'prj_[A-Za-z0-9]+','team':r'team_[A-Za-z0-9]+','alias':r'[a-z0-9-]+\.vercel\.app','previous_deployment':r'dpl_[A-Za-z0-9]+','nonce':r'[a-f0-9]{64}','diff_numstat_sha256':r'[a-f0-9]{64}','first_numstat_sha256':r'[a-f0-9]{64}','correction_numstat_sha256':r'[a-f0-9]{64}','second_union_numstat_sha256':r'[a-f0-9]{64}','shorttap_numstat_sha256':r'[a-f0-9]{64}','third_union_numstat_sha256':r'[a-f0-9]{64}','touch_numstat_sha256':r'[a-f0-9]{64}','fourth_union_numstat_sha256':r'[a-f0-9]{64}','monotonic_numstat_sha256':r'[a-f0-9]{64}','fifth_union_numstat_sha256':r'[a-f0-9]{64}','deadline_numstat_sha256':r'[a-f0-9]{64}'}.get(k,r'[a-f0-9]{40}');req(re.fullmatch(pat,v));print('::add-mask::'+v,flush=True)
 req(x['alias']==x['project_name']+'.vercel.app' and 'demo' in x['project_name'])
 e=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text());c=W/'control'
 req(git(c,'rev-parse','HEAD')==x['approved_trigger'] and git(c,'show','-s','--format=%P','HEAD')==x['approved_control'])
 req(git(c,'diff','--name-status',x['approved_control'],'HEAD')=='A\t'+MARKER and (c/MARKER).read_bytes()==b'operation=one-shot-demo-preview\n')
 admit_actual_run(x,e)
 fd=os.open(cfg,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(canon(x))
 print('EZ_DIRECT_ADMIT pass first_attempt=1 alias_write=0',flush=True)
def prove_chain(src,x):
 base,initial,css_fixed,shorttap,touch,monotonic,candidate=(x['previous_source'],x['first_candidate'],x['second_candidate'],x['third_candidate'],x['fourth_candidate'],x['candidate_parent'],x['candidate_source'])
 revisions=(base,initial,css_fixed,shorttap,touch,monotonic,candidate)
 req(len(set(revisions))==7 and git(src,'rev-parse','HEAD')==candidate and not git(src,'status','--porcelain'))
 hops=list(zip(revisions,revisions[1:]))
 for left,right in hops:req(git(src,'show','-s','--format=%P',right)==left)
 req(git(src,'merge-base',base,candidate)==base and git(src,'rev-list','--count',base+'..'+candidate)=='6')
 req(git(src,'diff','--name-status','--no-renames',base,initial).splitlines()==[entry[0]+'\t'+p for p,entry in sorted(FIRST.items())])
 req(git(src,'diff','--name-status','--no-renames',initial,css_fixed).splitlines()==[status+'\t'+p for p,status in sorted(CORRECTION.items())])
 for left,right in ((css_fixed,shorttap),(shorttap,touch)):req(git(src,'diff','--name-status','--no-renames',left,right)=='M\t'+PTR)
 for left,right in ((touch,monotonic),(monotonic,candidate)):req(git(src,'diff','--name-status','--no-renames',left,right)=='M\t'+CAP)
 for right in (css_fixed,shorttap,touch,monotonic,candidate):req(git(src,'diff','--name-status','--no-renames',base,right).splitlines()==[entry[0]+'\t'+p for p,entry in sorted(CHANGES.items())])
 for left,right,key in ((base,initial,'first_numstat_sha256'),(initial,css_fixed,'correction_numstat_sha256'),(base,css_fixed,'second_union_numstat_sha256'),(css_fixed,shorttap,'shorttap_numstat_sha256'),(base,shorttap,'third_union_numstat_sha256'),(shorttap,touch,'touch_numstat_sha256'),(base,touch,'fourth_union_numstat_sha256'),(touch,monotonic,'monotonic_numstat_sha256'),(base,monotonic,'fifth_union_numstat_sha256'),(monotonic,candidate,'deadline_numstat_sha256'),(base,candidate,'diff_numstat_sha256')):
  req(h(git(src,'diff','--numstat','--no-renames',left,right).encode())==x[key])
 req(git(src,'diff','--numstat','--no-renames',css_fixed,shorttap)=='2\t2\t'+PTR and git(src,'diff','--numstat','--no-renames',shorttap,touch)=='31\t10\t'+PTR and git(src,'diff','--numstat','--no-renames',touch,monotonic)=='11\t0\t'+CAP and git(src,'diff','--numstat','--no-renames',monotonic,candidate)=='64\t4\t'+CAP)
 for p,(_,k) in CHANGES.items():req(git(src,'rev-parse',candidate+':'+p)==x[k])
 for p in set(FIRST)-{CAP}:req(git(src,'rev-parse',initial+':'+p)==git(src,'rev-parse',css_fixed+':'+p))
 for p in set(CHANGES)-{PTR}:req(git(src,'rev-parse',css_fixed+':'+p)==git(src,'rev-parse',shorttap+':'+p)==git(src,'rev-parse',touch+':'+p))
 for p in set(CHANGES)-{CAP}:req(git(src,'rev-parse',touch+':'+p)==git(src,'rev-parse',monotonic+':'+p)==git(src,'rev-parse',candidate+':'+p))
 req(git(src,'rev-parse',css_fixed+':'+PTR)==x['second_pointer_blob'] and git(src,'rev-parse',shorttap+':'+PTR)==x['prior_pointer_blob'] and git(src,'rev-parse',touch+':'+PTR)==x['pointer_blob'] and len({x['second_pointer_blob'],x['prior_pointer_blob'],x['pointer_blob']})==3)
 req(git(src,'rev-parse',touch+':'+CAP)==x['second_accumulation_blob'] and git(src,'rev-parse',monotonic+':'+CAP)==x['prior_accumulation_blob'] and len({x['second_accumulation_blob'],x['prior_accumulation_blob'],x['accumulation_blob']})==3)
 for k in ('B-hero.webp','B-tree.webp','B-snowman.webp','B-cabin.webp'):
  p='src/assets/winter-paper/'+k
  req(len({git(src,'rev-parse',rev+':'+p) for rev in revisions})==1)
  req((src/p).read_bytes()==subprocess.check_output(['git','-C',str(src),'show',base+':'+p],stderr=subprocess.DEVNULL))
 with tempfile.TemporaryDirectory(prefix='ez-snowcap-v3-reverse-',dir=P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   result=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(result.returncode==0);return result.stdout
  idx('read-tree',candidate)
  for left,right in reversed(hops):
   patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',left,right);req(bool(patch))
   idx('apply','--cached','--reverse','--check','-',payload=patch)
   idx('apply','--cached','--reverse','-',payload=patch)
   req(not idx('diff','--cached','--no-ext-diff','--exit-code',left))
 req(not git(src,'status','--porcelain'))
 print('EZ_DIRECT_SOURCE_CHAIN pass hops=6 exact_diff=5 correction=2 shorttap=1 touch=1 monotonic=1 deadline=1 reverse_index_all=1 exact_source_blobs=5 numstat_sha256=11 prior_pointer_blobs=2 prior_accumulation_blobs=2 unchanged_sprites=4 no_values=1',flush=True)
def build():
 x=json.loads(cfg.read_text());src=W/'source'
 prove_chain(src,x)
 for a in [('--get','core.sshCommand'),('--get-regexp',r'^http\..*\.extraheader$')]:
  q=subprocess.run(['git','-C',str(src),'config','--local',*a],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 private.mkdir(mode=0o700); (private/'home').mkdir(mode=0o700);wire.mkdir(mode=0o700)
 env={k:v for k,v in os.environ.items() if k in ('PATH','HOME','LANG','LC_ALL','TZ','CI','GITHUB_ACTIONS','RUNNER_ENVIRONMENT','RUNNER_TEMP','NODE_PATH')};env['HOME']=str(private/'home');env['npm_config_cache']=str(private/'cache');out=private/'dist'
 for n,cmd in enumerate([['npm','ci','--ignore-scripts','--no-audit','--no-fund'],['npm','run','build','--','--outDir',str(out)]]):
  with (private/f'log{n}').open('xb') as f:
   os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,cwd=src,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=480).returncode
  print('EZ_DIRECT_BUILD_STEP step='+str(n)+' exit='+str(rc),flush=True);req(rc==0)
 z=mapfiles(out);blocked_count=sum(blocked(k) for k in z)
 print('EZ_DIRECT_MANIFEST canonical='+str(len(z))+' blocked='+str(blocked_count)+' index='+str(int('index.html'in z)),flush=True)
 req(len(z)==413 and {k for k in z if blocked(k)}==EXCLUDED and 'index.html' in z)
 tutorials=[k for k in z if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tutorials)==107)
 for k in tutorials:
  b=z[k].read_bytes();prior=subprocess.check_output(['git','-C',str(src),'show',x['previous_source']+':public/'+k],stderr=subprocess.DEVNULL);req(b[:4]==b'RIFF' and b[8:12]==b'WEBP' and b==(src/'public'/k).read_bytes()==prior)
 for k,p in z.items():
  if k in EXCLUDED:continue
  dest=wire/k;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
 actual=mapfiles(wire);req(len(actual)==409 and not any(blocked(k) for k in actual))
 ptr='seasonal-pointer-20261210-demo-overlap-r7.js';req(ptr in actual)
 b=actual[ptr].read_bytes();req(hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()==x['pointer_blob'])
 print('EZ_DIRECT_POINTER wire_blob_exact=1',flush=True)
 shutil.rmtree(src);shutil.rmtree(private)
 print('EZ_DIRECT_BUILD pass canonical=413 wire=409 tutorials=107 source_cleaned=1',flush=True)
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
  t=dep(x['alias']);req(ident(t)==x['previous_deployment'] and project(t)==x['project'] and t.get('readyState')=='READY')
 anchor();p=call('/v9/projects/'+x['project']);req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and (p.get('ssoProtection')or{}).get('deploymentType')=='all_except_custom_domains')
 z=mapfiles(wire);req(len(z)==409 and not any(blocked(k) for k in z));files=[];manifest=[];uploaded=set();expected={}
 for k,path in sorted(z.items()):
  b=path.read_bytes();digest=hashlib.sha1(b).hexdigest();size=len(b)
  if digest not in uploaded:
   for a in range(4):
    try:call('/v2/files',b,{'Content-Type':'application/octet-stream','x-vercel-digest':digest,'Content-Length':str(size)},True);break
    except urllib.error.HTTPError as e:
     if e.code not in (408,429,500,502,503,504) or a==3:raise
     time.sleep(2**a)
   uploaded.add(digest)
  files.append({'file':k,'sha':digest,'size':size});expected[k]=digest;manifest.append([k,h(b),size])
 anchor();wh=h(json.dumps(manifest,ensure_ascii=True,separators=(',',':')).encode());meta={'ezDirectSource':x['candidate_source'],'ezDirectWire':wh,'ezDirectIndex':h(z['index.html'].read_bytes()),'ezDirectRelease':h((x['nonce']+os.environ['GITHUB_RUN_ID']).encode())}
 # Exactly one create. Never retry a create or write an alias.
 obj=call('/v13/deployments',{'name':x['project_name'],'project':x['project'],'autoAssignCustomDomains':False,'files':files,'projectSettings':{'framework':None,'buildCommand':None,'installCommand':None,'outputDirectory':'.'},'meta':meta})
 did=ident(obj);req(isinstance(did,str) and re.fullmatch(r'dpl_[A-Za-z0-9]+',did) and did!=x['previous_deployment']);print('EZ_DIRECT_STAGE_CREATED id_sha256='+h(did.encode())+' alias_write=0 no_values=1',flush=True)
 for _ in range(30):
  st=dep(did);req(ident(st)==did and project(st)==x['project'] and st.get('target') in (None,'preview') and all((st.get('meta')or{}).get(k)==v for k,v in meta.items()))
  if st.get('readyState')=='READY':break
  req(st.get('readyState') not in ('ERROR','CANCELED','BLOCKED'));time.sleep(5)
 else:raise RuntimeError()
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
 walk(t);req(actual==expected)
 # Official documented v8 GET, raw readback of precisely one content-addressed index file,
 # no content/logs or new mutation. Metadata and actual uploaded bytes must all agree.
 response=call('/v8/deployments/'+did+'/files/'+expected['index.html'])
 req(isinstance(response,dict) and isinstance(response.get('data'),str) and len(response['data'])<=131072)
 raw_index=base64.b64decode(response['data'],validate=True)
 req(raw_index==z['index.html'].read_bytes() and hashlib.sha1(raw_index).hexdigest()==expected['index.html'] and h(raw_index)==meta['ezDirectIndex'])
 anchor();p=call('/v9/projects/'+x['project']);req((p.get('ssoProtection')or{}).get('deploymentType')=='all_except_custom_domains')
 final=dep(did);req(ident(final)==did and project(final)==x['project'] and final.get('readyState')=='READY' and final.get('target') is None and final.get('alias')==[] and all((final.get('meta')or{}).get(k)==v for k,v in meta.items()))
 settings=final.get('projectSettings');req(not isinstance(settings,dict) or 'outputDirectory' not in settings or settings['outputDirectory']=='.')
 print('EZ_DIRECT_STAGE result=pass files=409 source_bound=1 index_raw_exact=1 target_null=1 alias_empty=1 alias_write=0 production=0 no_values=1',flush=True)
 print('EZ_DIRECT_STAGE_DIGEST index_sha1='+expected['index.html']+' index_sha256='+meta['ezDirectIndex']+' wire_sha256='+wh,flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);mode=sys.argv[1];req(mode in ('admit','build','stage'));{'admit':admit,'build':build,'stage':stage}[mode]()
 except Exception as e:
  print('EZ_DIRECT result=fail stage='+(sys.argv[1] if len(sys.argv)>1 and sys.argv[1] in ('admit','build','stage') else 'other')+' class='+('http_'+str(e.code) if isinstance(e,urllib.error.HTTPError) else type(e).__name__)+' alias_write=0 production=0',flush=True);sys.exit(78)
