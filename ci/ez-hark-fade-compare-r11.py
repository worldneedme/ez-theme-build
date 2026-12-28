import hashlib,json,os,re,shutil,subprocess,sys,time,urllib.error,urllib.parse,urllib.request,tempfile
from pathlib import Path
P=Path(os.environ['RUNNER_TEMP']); W=Path(os.environ['GITHUB_WORKSPACE']); cfg=P/'ez-fade-input.json'; private=P/'ez-fade-private'; wire=P/'ez-fade-wire'
KEYS='source_repository baseline_source candidate_source baseline_css_blob candidate_css_blob baseline_wire_manifest_sha256 historical_ref approved_control approved_trigger'.split()
MARKER='ci/ez-hark-fade-compare-20261228-r11.request'
EXCLUDED={'Wxqq123/pass.php','theme/Wxqq123/password.php','theme/metron/img/tutorial.tar.gz','theme/metron/img/tutorial/img.zip'}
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
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-hark-fade-compare-20261228-r11';ref='refs/heads/'+branch;path='.github/workflows/ez-hark-fade-compare-20261228-r11.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
     print('EZ_FADE_RUN_ADMISSION pass attempt=1 exact_run=1 unique_head=1 owner=1 readonly=1',flush=True);return
  except urllib.error.HTTPError as ex:
   if ex.code not in (404,500,502,503,504):raise RuntimeError()
  except (TimeoutError,urllib.error.URLError):pass
  if tries<5:time.sleep(3*(tries+1))
 raise RuntimeError()
def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=unique)
 req(set(x)==set(KEYS) and all(type(v)is str for v in x.values()))
 for k,v in x.items():
  pat=r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+' if k=='source_repository' else r'[a-f0-9]{64}' if k=='baseline_wire_manifest_sha256' else r'[a-f0-9]{40}';req(re.fullmatch(pat,v));print('::add-mask::'+v,flush=True)
 c=W/'control';e=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
 req(git(c,'rev-parse','HEAD')==x['approved_trigger'] and git(c,'show','-s','--format=%P','HEAD')==x['approved_control'])
 req(git(c,'diff','--name-status',x['approved_control'],'HEAD')=='A\t'+MARKER and (c/MARKER).read_bytes()==b'operation=one-shot-fade-compare\n')
 admit_actual_run(x,e)
 fd=os.open(cfg,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(canon(x))
 print('EZ_FADE_ADMIT pass first_attempt=1 no_deploy=1',flush=True)
def build():
 x=json.loads(cfg.read_text());src=W/'source';a,b=x['baseline_source'],x['candidate_source'];css='public/css/hark-ios-fade.css'
 req(git(src,'rev-parse','HEAD')==b and git(src,'show','-s','--format=%P','HEAD')==a and git(src,'rev-list','--count',a+'..'+b)=='1' and not git(src,'status','--porcelain'))
 req(git(src,'diff','--name-status',a,b)=='M\t'+css and git(src,'diff','--numstat',a,b)=='2\t1\t'+css)
 req(git(src,'rev-parse',a+':'+css)==x['baseline_css_blob'] and git(src,'rev-parse',b+':'+css)==x['candidate_css_blob'])
 old=subprocess.check_output(['git','-C',str(src),'show',a+':'+css],stderr=subprocess.DEVNULL);new=(src/css).read_bytes()
 req(old!=new and b'backdrop-filter: blur(12px) saturate(125%);' in old and b'backdrop-filter: blur(12px) saturate(125%);' in new)
 with tempfile.TemporaryDirectory(prefix='ez-fade-reverse-',dir=P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   q=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(q.returncode==0);return q.stdout
  idx('read-tree',b);patch=idx('diff','--binary','--full-index','--no-ext-diff',a,b);req(bool(patch));idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--no-ext-diff','--exit-code',a))
 req(not git(src,'status','--porcelain'))
 for args in [('--get','core.sshCommand'),('--get-regexp',r'^http\..*\.extraheader$')]:
  q=subprocess.run(['git','-C',str(src),'config','--local',*args],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)
 req(subprocess.run(['git','-C',str(src),'checkout','--detach',a],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0 and not git(src,'status','--porcelain'))
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 private.mkdir(mode=0o700);(private/'home').mkdir(mode=0o700);wire.mkdir(mode=0o700);out=private/'dist'
 env={k:v for k,v in os.environ.items() if k in ('PATH','HOME','LANG','LC_ALL','TZ','CI','GITHUB_ACTIONS','RUNNER_ENVIRONMENT','RUNNER_TEMP','NODE_PATH')};env['HOME']=str(private/'home');env['npm_config_cache']=str(private/'cache')
 for n,cmd in enumerate([['npm','ci','--ignore-scripts','--no-audit','--no-fund'],['npm','run','build','--','--outDir',str(out)]]):
  with (private/f'log{n}').open('xb') as f:
   os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,cwd=src,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=480).returncode
  print('EZ_FADE_BUILD_STEP step='+str(n)+' exit='+str(rc),flush=True);req(rc==0)
 z=mapfiles(out);req(len(z)==413 and {k for k in z if blocked(k)}==EXCLUDED and 'index.html' in z and 'css/hark-ios-fade.css' in z)
 req(z['css/hark-ios-fade.css'].read_bytes()==old and b'./css/hark-ios-fade.css' in z['index.html'].read_bytes())
 tutorials=[k for k in z if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tutorials)==107)
 for k in tutorials:
  v=z[k].read_bytes();req(v[:4]==b'RIFF' and v[8:12]==b'WEBP' and v==(src/'public'/k).read_bytes())
 for k,p in z.items():
  if k in EXCLUDED:continue
  dest=wire/'A'/k;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
 shutil.copytree(wire/'A',wire/'B');(wire/'B/css/hark-ios-fade.css').write_bytes(new)
 ma,mb=mapfiles(wire/'A'),mapfiles(wire/'B');req(set(ma)==set(mb) and len(ma)==409 and not any(blocked(k) for k in ma))
 baseline_map=[[k,hashlib.sha1(ma[k].read_bytes()).hexdigest()] for k in sorted(ma)]
 req(h(canon(baseline_map).encode())==x['baseline_wire_manifest_sha256'])
 different=[k for k in sorted(ma) if ma[k].read_bytes()!=mb[k].read_bytes()];req(different==['css/hark-ios-fade.css'])
 historical=W/'historical'/'harness'/'notice-fixture.readonly';req(historical.is_file() and not historical.is_symlink() and h(historical.read_bytes())=='1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3')
 (wire/'fixture.readonly').write_bytes(historical.read_bytes());os.chmod(wire/'fixture.readonly',0o600)
 manifest={'schema':1,'baseline_source':a,'candidate_source':b,'baseline_css_blob':x['baseline_css_blob'],'candidate_css_blob':x['candidate_css_blob'],'baseline_wire_manifest_sha256':x['baseline_wire_manifest_sha256'],'wire_files':409,'tutorials':107,'index_sha256':h(ma['index.html'].read_bytes()),'base_css_sha256':h(old),'candidate_css_sha256':h(new),'other_bytes_equal':True}
 (wire/'manifest.json').write_text(canon(manifest));os.chmod(wire/'manifest.json',0o600)
 shutil.rmtree(src);shutil.rmtree(W/'historical');shutil.rmtree(private)
 print('EZ_FADE_BUILD pass source_reverse=1 canonical=413 wire=409 pinned_historical_wire=1 tutorials=107 static_only_delta=1 no_deploy=1',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);m=sys.argv[1];req(m in ('admit','build'));{'admit':admit,'build':build}[m]()
 except Exception as e:print('EZ_FADE_CONTROL fail stage='+('admit' if len(sys.argv)>1 and sys.argv[1]=='admit' else 'build')+' class='+type(e).__name__+' no_values=1 no_deploy=1',flush=True);sys.exit(78)
