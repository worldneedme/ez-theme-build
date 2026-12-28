import hashlib,json,os,re,shutil,subprocess,sys,time,urllib.error,urllib.parse,urllib.request,tempfile
from collections import Counter
from pathlib import Path
P=Path(os.environ['RUNNER_TEMP']); W=Path(os.environ['GITHUB_WORKSPACE']); cfg=P/'ez-direct-input.json'; private=P/'ez-direct-private'; wire=P/'ez-direct-wire'; baseline_file=P/'ez-direct-baseline.json'
KEYS='source_repository candidate_source candidate_parent previous_source scene_blob card_blob accumulation_blob pointer_blob diff_numstat_sha256 approved_control approved_trigger project_name project team alias previous_deployment nonce'.split()
MARKER='ci/ez-demo-snowcap-v3-manifest-diag-20261229-r1.request'
EXCLUDED={'Wxqq123/pass.php','theme/Wxqq123/password.php','theme/metron/img/tutorial.tar.gz','theme/metron/img/tutorial/img.zip'}
CHANGES={'public/seasonal-pointer-20261210-demo-overlap-r7.js':('M','pointer_blob'),'src/components/common/WinterCardSnow.vue':('M','card_blob'),'src/components/common/WinterSnowAccumulation.vue':('A','accumulation_blob'),'src/components/common/winterPaperScene.js':('M','scene_blob')}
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
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-v3-manifest-diag-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-v3-manifest-diag-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
  v=x[k];pat={'source_repository':r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+','project_name':r'[a-z0-9-]+','project':r'prj_[A-Za-z0-9]+','team':r'team_[A-Za-z0-9]+','alias':r'[a-z0-9-]+\.vercel\.app','previous_deployment':r'dpl_[A-Za-z0-9]+','nonce':r'[a-f0-9]{64}','diff_numstat_sha256':r'[a-f0-9]{64}'}.get(k,r'[a-f0-9]{40}');req(re.fullmatch(pat,v));print('::add-mask::'+v,flush=True)
 req(x['alias']==x['project_name']+'.vercel.app' and 'demo' in x['project_name'])
 e=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text());c=W/'control'
 req(git(c,'rev-parse','HEAD')==x['approved_trigger'] and git(c,'show','-s','--format=%P','HEAD')==x['approved_control'])
 req(git(c,'diff','--name-status',x['approved_control'],'HEAD')=='A\t'+MARKER and (c/MARKER).read_bytes()==b'operation=one-shot-demo-preview\n')
 admit_actual_run(x,e)
 fd=os.open(cfg,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(canon(x))
 print('EZ_DIRECT_ADMIT pass first_attempt=1 alias_write=0',flush=True)
def prove_chain(src,x):
 a,c=x['previous_source'],x['candidate_source']
 req(x['candidate_parent']==a and a!=c and git(src,'rev-parse','HEAD')==c and not git(src,'status','--porcelain'))
 req(git(src,'show','-s','--format=%P',c)==a and git(src,'merge-base',a,c)==a and git(src,'rev-list','--count',a+'..'+c)=='1')
 req(git(src,'diff','--name-status','--no-renames',a,c).splitlines()==[v[0]+'\t'+p for p,v in sorted(CHANGES.items())])
 ns=git(src,'diff','--numstat','--no-renames',a,c)
 req(h(ns.encode())==x['diff_numstat_sha256'])
 for p,(_,k) in CHANGES.items():req(git(src,'rev-parse',c+':'+p)==x[k])
 for k in ('B-hero.webp','B-tree.webp','B-snowman.webp','B-cabin.webp'):
  p='src/assets/winter-paper/'+k
  req(git(src,'rev-parse',a+':'+p)==git(src,'rev-parse',c+':'+p))
  req((src/p).read_bytes()==subprocess.check_output(['git','-C',str(src),'show',a+':'+p],stderr=subprocess.DEVNULL))
 with tempfile.TemporaryDirectory(prefix='ez-snowcap-v3-reverse-',dir=P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   q=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(q.returncode==0);return q.stdout
  idx('read-tree',c)
  patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,c);req(bool(patch))
  idx('apply','--cached','--reverse','--check','-',payload=patch)
  idx('apply','--cached','--reverse','-',payload=patch)
  req(not idx('diff','--cached','--no-ext-diff','--exit-code',a))
 req(not git(src,'status','--porcelain'))
 print('EZ_DIRECT_SOURCE_CHAIN pass hops=1 exact_diff=4 reverse_index=1 exact_source_blobs=4 numstat_sha256=1 unchanged_sprites=4 no_values=1',flush=True)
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
 try:
  z=mapfiles(out)
 except Exception:
  print('EZ_MANIFEST_DIAG legal_tree=0 canonical=-1 wire=-1 tutorials=-1 deployment=0',flush=True);raise
 print('EZ_MANIFEST_DIAG legal_tree=1 canonical='+str(len(z))+' index='+str(int('index.html'in z)),flush=True)
 blocked_set={k for k in z if blocked(k)}
 tutorials=[k for k in z if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)]
 print('EZ_MANIFEST_DIAG blocked='+str(len(blocked_set))+' blocked_exact='+str(int(blocked_set==EXCLUDED))+' tutorials='+str(len(tutorials)),flush=True)
 tutorial_matches=0;summary=[]
 for k in sorted(tutorials):
  try:
   b=z[k].read_bytes();prior=subprocess.check_output(['git','-C',str(src),'show',x['previous_source']+':public/'+k],stderr=subprocess.DEVNULL)
   valid=b[:4]==b'RIFF' and b[8:12]==b'WEBP' and b==(src/'public'/k).read_bytes()==prior
   tutorial_matches+=int(valid);summary.append([h(k.encode()),h(b),len(b)])
  except Exception:pass
 print('EZ_MANIFEST_DIAG tutorial_byte_matches='+str(tutorial_matches)+' tutorial_summary_sha256='+h(canon(summary).encode()),flush=True)
 for k,p in z.items():
  if k in EXCLUDED:continue
  dest=wire/k;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
 actual=mapfiles(wire);wire_blocked=sum(blocked(k) for k in actual)
 old=json.loads(baseline_file.read_text());req(isinstance(old,dict) and len(old)==409)
 def shape(k):
  m=re.fullmatch(r'(static/(?:js|css|img|fonts|media)/.+)\.([A-Za-z0-9_-]{8})(\.[^/.]+)',k)
  return (m[1]+'.HASH'+m[3]) if m else k
 prev=Counter(shape(k) for k in old);now=Counter(shape(k) for k in actual)
 added=now-prev;removed=prev-now
 def classes(rows):
  return {k:sum(v for n,v in rows.items() if ((n.startswith('static/css/') and n.endswith('.css')) if k=='css' else (n.startswith('static/js/') and n.endswith('.js')) if k=='js' else not (n.startswith('static/css/') and n.endswith('.css') or n.startswith('static/js/') and n.endswith('.js')))) for k in ('css','js','other')}
 a,r=classes(added),classes(removed)
 print('EZ_MANIFEST_DIAG wire='+str(len(actual))+' wire_blocked='+str(wire_blocked)+' normalized_added_css='+str(a['css'])+' normalized_missing_css='+str(r['css'])+' normalized_added_js='+str(a['js'])+' normalized_missing_js='+str(r['js'])+' normalized_added_other='+str(a['other'])+' normalized_missing_other='+str(r['other']),flush=True)
 # Do not expose changed names. Identify only the predeclared expected CSS chunk class.
 print('EZ_MANIFEST_DIAG winter_card_snow_css_added='+str(int(added.get('static/css/WinterCardSnow.HASH.css',0)==1))+' pointer_blob_exact='+str(int(git(src,'rev-parse',x['candidate_source']+':public/seasonal-pointer-20261210-demo-overlap-r7.js')==x['pointer_blob'])),flush=True)
 pointer='seasonal-pointer-20261210-demo-overlap-r7.js'
 req(pointer in actual)
 pointer_bytes=actual[pointer].read_bytes();pointer_blob=hashlib.sha1(('blob '+str(len(pointer_bytes))+'\0').encode()+pointer_bytes).hexdigest()
 print('EZ_MANIFEST_DIAG pointer_wire_blob_exact='+str(int(pointer_blob==x['pointer_blob'])),flush=True)
 req(len(z)==413 and blocked_set==EXCLUDED and 'index.html' in z and len(tutorials)==107 and tutorial_matches==107 and len(actual)==409 and wire_blocked==0 and pointer_blob==x['pointer_blob'])
 shutil.rmtree(src);shutil.rmtree(private)
 print('EZ_MANIFEST_DIAG gates=pass deployment=0 alias_write=0',flush=True)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kw):return None
def baseline():
 x=json.loads(cfg.read_text());tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 headers={'Authorization':'Bearer '+tok,'Accept':'application/json','User-Agent':'ez-manifest-diagnostic'}
 def get(path):
  url='https://api.vercel.com'+path+'?'+urllib.parse.urlencode({'teamId':x['team']})
  q=urllib.request.Request(url,headers=headers,method='GET')
  with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(q,timeout=30) as r:
   b=r.read(8*1024*1024+1);req(len(b)<=8*1024*1024);return json.loads(b)
 dep=lambda id:get('/v13/deployments/'+id)
 ident=lambda obj:obj.get('id')or obj.get('uid')
 project=lambda obj:obj.get('projectId')or(obj.get('project')or{}).get('id')
 def anchor():
  t=dep(x['alias']);req(ident(t)==x['previous_deployment'] and project(t)==x['project'] and t.get('readyState')=='READY')
 anchor()
 old=dep(x['previous_deployment']);req(ident(old)==x['previous_deployment'] and project(old)==x['project'] and old.get('readyState')=='READY')
 t=get('/v6/deployments/'+x['previous_deployment']+'/files')
 if isinstance(t,dict):t=t.get('files',t.get('fileTree'))
 actual={}
 def walk(nodes,prefix=''):
  req(isinstance(nodes,list))
  for n in nodes:
   name=n['name'];req(isinstance(name,str) and name not in ('','.','..') and '/' not in name);k=prefix+name
   if n['type']=='directory':walk(n['children'],k+'/')
   else:
    req(n['type']=='file');k=k[4:] if k.startswith('src/') else k;req(k not in actual and re.fullmatch('[a-f0-9]{40}',n.get('uid','')));actual[k]=n['uid']
 walk(t);req(len(actual)==409 and not any(blocked(k) for k in actual));anchor()
 fd=os.open(baseline_file,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(canon(actual))
 print('EZ_MANIFEST_BASELINE read_only=1 files=409 exact_fixed=1 deployment=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);mode=sys.argv[1];req(mode in ('admit','baseline','build'));{'admit':admit,'baseline':baseline,'build':build}[mode]()
 except Exception as e:
  print('EZ_DIRECT result=fail stage='+(sys.argv[1] if len(sys.argv)>1 and sys.argv[1] in ('admit','baseline','build') else 'other')+' class='+('http_'+str(e.code) if isinstance(e,urllib.error.HTTPError) else type(e).__name__)+' alias_write=0 production=0',flush=True);sys.exit(78)
