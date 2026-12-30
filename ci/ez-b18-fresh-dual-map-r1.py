"""Exact dual compiled map proof. Generic control only."""
import base64,hashlib,json,os,re,shutil,subprocess,sys,tempfile,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
from collections import Counter
P=Path(os.environ['RUNNER_TEMP']); W=Path(os.environ['GITHUB_WORKSPACE'])
CONTROL=W/'control'; R=P/'exact-map-runtime'; INPUT=P/'exact-map-input.json'
MARKER='ci/ez-b18-fresh-dual-map-20261230-r1.request'
LANE=os.environ.get('MAP_LANE','')
LANES={'compile_a','compile_b'}
EXCLUDE={'Wxqq123/pass.php','theme/Wxqq123/password.php','theme/metron/img/tutorial.tar.gz','theme/metron/img/tutorial/img.zip'}
def req(ok):
 if not ok:raise RuntimeError('strict visual guard')
def h(raw):return hashlib.sha256(raw).hexdigest()
def dig(v,n):return type(v)is str and re.fullmatch('[a-f0-9]{'+str(n)+'}',v)
def unique(pairs):
 d={}
 for k,v in pairs:req(k not in d);d[k]=v
 return d
def put(path,x):
 req(not path.exists() and not path.is_symlink())
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'w') as f:json.dump(x,f,separators=(',',':'))
def read():return json.loads(INPUT.read_text(),object_pairs_hook=unique)
def git(p,*args,raw=False):
 r=subprocess.run(['git','-C',str(p),*args],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=False);req(r.returncode==0);return r.stdout if raw else r.stdout.decode().rstrip('\n')
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-b18-fresh-dual-map-20261230-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-b18-fresh-dual-map-20261230-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
   req(r.status==200);raw=r.read(2*1024*1024+1);req(len(raw)<=2*1024*1024);return json.loads(raw)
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

def prove_compiled_map(x):
 q=x['compiled_map_provenance'];req(isinstance(q,dict) and set(q)=={'run_id','control','trigger'})
 req(type(q['run_id']) is int and q['run_id']>0 and dig(q['control'],40) and dig(q['trigger'],40) and q['control']!=q['trigger'])
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 suffix='ez-b17-exact-compiled-map-20261230-r2'
 branch='ci/'+suffix;path='.github/workflows/'+suffix+'.yml';marker='ci/'+suffix+'.request';c=q['control'];t=q['trigger'];rid=q['run_id']
 class NoProvenanceRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError('provenance redirect')
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoProvenanceRedirect())
 def get(resource):
  u='https://api.github.com/repos/'+repo+resource
  a=urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-compiled-map-provenance'},method='GET')
  with op.open(a,timeout=12) as r:
   req(r.status==200);b=r.read(2097153);req(len(b)<=2097152);return json.loads(b)
 r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['run_attempt']==1 and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['path'] in (path,path+'@refs/heads/'+branch) and r['status']=='completed' and r['conclusion']=='success')
 req(r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower() and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner)
 a=get('/actions/runs?head_sha='+t+'&per_page=100')
 req(a['total_count']==1 and len(a['workflow_runs'])==1 and a['workflow_runs'][0]['id']==rid)
 wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['id']==r['workflow_id'] and wf['path']==path)
 z=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100')
 req(z['total_count']==3 and len(z['jobs'])==3 and {v['name']:v['conclusion'] for v in z['jobs']}=={'compile_a':'success','compile_b':'success','verdict':'success'} and all(v['status']=='completed' for v in z['jobs']))
 cmp=get('/compare/'+c+'...'+t);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==marker and cmp['files'][0]['status']=='added')
 commit=get('/git/commits/'+t);req([v['sha'] for v in commit['parents']]==[c])
 f=get('/contents/'+marker+'?ref='+t);req(base64.b64decode(f['content'])==b'run\n')
 print('EZ_B17_COMPILED_MAP_PROVENANCE exact=1 dual_success=1 unique_head=1 direct_marker=1 readonly=1 no_values=1',flush=True)
def prove_prior_b18_map(x):
 q=x['compiled_map_provenance'];req(isinstance(q,dict) and set(q)=={'run_id','control','trigger'})
 req(type(q['run_id']) is int and q['run_id']>0 and dig(q['control'],40) and dig(q['trigger'],40) and q['control']!=q['trigger'])
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 suffix='ez-b18-exact-compiled-map-20261230-r1'
 branch='ci/'+suffix;path='.github/workflows/'+suffix+'.yml';marker='ci/'+suffix+'.request';c=q['control'];t=q['trigger'];rid=q['run_id']
 class NoProvenanceRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError('provenance redirect')
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoProvenanceRedirect())
 def get(resource):
  u='https://api.github.com/repos/'+repo+resource
  a=urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-compiled-map-provenance'},method='GET')
  with op.open(a,timeout=12) as r:
   req(r.status==200);b=r.read(2097153);req(len(b)<=2097152);return json.loads(b)
 r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['run_attempt']==1 and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['path'] in (path,path+'@refs/heads/'+branch) and r['status']=='completed' and r['conclusion']=='success')
 req(r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower() and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner)
 a=get('/actions/runs?head_sha='+t+'&per_page=100')
 req(a['total_count']==1 and len(a['workflow_runs'])==1 and a['workflow_runs'][0]['id']==rid)
 wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['id']==r['workflow_id'] and wf['path']==path)
 z=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100')
 req(z['total_count']==3 and len(z['jobs'])==3 and {v['name']:v['conclusion'] for v in z['jobs']}=={'compile_a':'success','compile_b':'success','verdict':'success'} and all(v['status']=='completed' for v in z['jobs']))
 cmp=get('/compare/'+c+'...'+t);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==marker and cmp['files'][0]['status']=='added')
 commit=get('/git/commits/'+t);req([v['sha'] for v in commit['parents']]==[c])
 f=get('/contents/'+marker+'?ref='+t);req(base64.b64decode(f['content'])==b'run\n')
 print('EZ_B18_PREVIOUS_MAP_PROVENANCE exact=1 dual_success=1 unique_head=1 direct_marker=1 readonly=1 no_values=1',flush=True)
PATHS={'src/assets/styles/components/_winter-snow.scss','src/components/common/WinterCardSnow.vue'}
def admit():
 req(LANE in LANES)
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=unique)
 req(set(x)=={'source_repository','approved_control','approved_trigger','candidate_source','chain','union_numstat_sha256','candidate_parent','candidate_tree','parent_tree','approved_delta','hop_patch_sha256','prior_b17_map','prior_b17_digests','prior_b18_map','prior_b18_digests'})
 for k in ('approved_control','approved_trigger','candidate_source','candidate_parent','candidate_tree','parent_tree'):req(dig(x[k],40))
 req(re.fullmatch('[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',x['source_repository']) and dig(x['union_numstat_sha256'],64) and dig(x['hop_patch_sha256'],64))
 q=x['chain'];req(type(q)is list and len(q)==20 and set(q[0])=={'source'} and dig(q[0]['source'],40))
 for a in q[1:]:req(set(a)=={'source','numstat_sha256'} and dig(a['source'],40) and dig(a['numstat_sha256'],64))
 req(len({a['source'] for a in q})==20 and q[-3]['source']==x['candidate_parent'] and q[-1]['source']==x['candidate_source'])
 d=x['approved_delta'];req(type(d)is list and len(d)==2 and {u['path'] for u in d}==PATHS and [u['path'] for u in d]==sorted(PATHS))
 for u in d:
  req(set(u)=={'path','before_blob','after_blob','before_sha256','after_sha256','additions','deletions','patch_sha256'})
  req(all(dig(u[k],40 if 'blob' in k else 64) for k in ('before_blob','after_blob','before_sha256','after_sha256','patch_sha256')) and u['before_blob']!=u['after_blob'] and u['before_sha256']!=u['after_sha256'])
  req(all(type(u[k])is int and 0<=u[k]<=32 for k in ('additions','deletions')) and u['additions']+u['deletions']>0)
 d=x['prior_b17_digests'];req(set(d)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and all(dig(d[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')) and (d['canonical_count'],d['wire_count'])==(413,409))
 d=x['prior_b18_digests'];req(set(d)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and all(dig(d[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')) and (d['canonical_count'],d['wire_count'])==(413,409))
 def mask(z):
  if isinstance(z,str):print('::add-mask::'+z,flush=True)
  elif isinstance(z,list):
   for a in z:mask(a)
  elif isinstance(z,dict):
   for k,a in z.items():
    if k!='path':mask(a)
 mask(x)
 ev=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text());admit_actual_run(x,ev);prove_compiled_map({'compiled_map_provenance':x['prior_b17_map']});prove_prior_b18_map({'compiled_map_provenance':x['prior_b18_map']})
 c=x['approved_control'];t=x['approved_trigger'];req(git(CONTROL,'rev-parse','HEAD')==t and git(CONTROL,'show','-s','--format=%P',t)==c)
 req(git(CONTROL,'diff','--name-status','--no-renames',c,t)=='A\t'+MARKER and git(CONTROL,'show',t+':'+MARKER,raw=True)==b'operation=one-shot-demo-preview\n')
 put(INPUT,x);print('EZ_B18_MAP_ADMIT exact=1 no_values=1 production=0',flush=True)
def checkout(p,ref):
 req(p.is_dir() and not p.is_symlink() and git(p,'rev-parse','HEAD')==ref and not git(p,'status','--porcelain'))
 r=subprocess.run(['git','-C',str(p),'config','--local','--get-regexp',r'^(core\.sshcommand|http\..*\.extraheader)$'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);req(r.returncode==1)
def files(root):
 req(root.is_dir() and not root.is_symlink())
 entries=list(root.rglob('*'));req(all(not p.is_symlink() and (p.is_dir() or p.is_file()) for p in entries))
 return {p.relative_to(root).as_posix():p for p in entries if p.is_file()}
def prove(x):
 src=W/'source';checkout(src,x['candidate_source']);q=x['chain'];base=q[0]['source'];prev=base
 for row in q[1:]:
  v=row['source'];req(git(src,'show','-s','--format=%P',v)==prev and git(src,'merge-base',prev,v)==prev)
  req(h(git(src,'diff','--numstat','--no-renames',prev,v).encode())==row['numstat_sha256']);prev=v
 union=git(src,'diff','--numstat','--no-renames',base,prev)
 req(len(union.splitlines())==12 and h(union.encode())==x['union_numstat_sha256'] and git(src,'rev-list','--count',base+'..'+prev)=='19')
 with tempfile.TemporaryDirectory(prefix='ez-visual-reverse-',dir=P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*a,payload=None):
   p=subprocess.run(['git','-C',str(src),*a],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(p.returncode==0);return p.stdout
  idx('read-tree',prev)
  for left,right in reversed(list(zip(q,q[1:]))):
   a,b=left['source'],right['source'];diff=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,b);req(bool(diff))
   idx('apply','--cached','--reverse','--check','-',payload=diff);idx('apply','--cached','--reverse','-',payload=diff);req(not idx('diff','--cached','--no-ext-diff','--exit-code',a))
 print('EZ_VISUAL_SOURCE_CHAIN exact_hops=19 union12=1 reverse=1',flush=True)
def tree(p,ref):
 rows=git(p,'ls-tree','-r',ref).splitlines()
 return {line.split('\t',1)[1]:line.split('\t',1)[0] for line in rows}
def source_proof(x):
 src=W/'source';old=W/'before';prove(x);checkout(old,x['candidate_parent'])
 c=x['candidate_source'];b=x['candidate_parent'];req(git(src,'rev-parse',c+'^{tree}')==x['candidate_tree'] and git(src,'rev-parse',b+'^{tree}')==x['parent_tree'])
 t0=tree(src,b);t1=tree(src,c);req(set(t0)==set(t1) and {k for k in t0 if t0[k]!=t1[k]}==PATHS and len(t0)==1118 and len(t0)-2==1116)
 opts=('diff','--binary','--full-index','--no-ext-diff','--no-renames',b,c)
 req(h(git(src,*opts,raw=True))==x['hop_patch_sha256'])
 req(len(x['approved_delta'])==2)
 expected={'src/assets/styles/components/_winter-snow.scss':(3,0),'src/components/common/WinterCardSnow.vue':(20,0)}
 for u in x['approved_delta']:
  path=u['path'];req(path in PATHS and (u['additions'],u['deletions'])==expected[path])
  raw0=git(src,'show',b+':'+path,raw=True);raw1=git(src,'show',c+':'+path,raw=True)
  req(h(raw0)==u['before_sha256'] and h(raw1)==u['after_sha256'] and git(src,'rev-parse',b+':'+path)==u['before_blob'] and git(src,'rev-parse',c+':'+path)==u['after_blob'])
  req((old/path).read_bytes()==raw0 and (src/path).read_bytes()==raw1 and h(git(src,*opts,'--',path,raw=True))==u['patch_sha256'])
 req(set(git(src,'diff','--numstat','--no-renames',b,c).splitlines())=={str(a)+'\t'+str(d)+'\t'+p for p,(a,d) in expected.items()})
 mid=x['chain'][-2]['source'];req(git(src,'show','-s','--format=%P',mid)==b and git(src,'show','-s','--format=%P',c)==mid)
 v=tree(src,mid);req(len(v)==1118 and set(v)==set(t0) and {k for k in v if v[k]!=t0[k]}=={'src/components/common/WinterCardSnow.vue'} and {k for k in v if v[k]!=t1[k]}=={'src/assets/styles/components/_winter-snow.scss'})
 print('EZ_B18_SOURCE_TWO_HOPS intermediate1117_unchanged_each=1 no_values=1',flush=True)
 for ref in (b,c):
  req(git(src,'show',ref+':src/main.js',raw=True).count(b"await import('./appInit.js');")==1)
  req(git(src,'show',ref+':src/appInit.js',raw=True).count(b"import './assets/styles/index.scss';")==1)
  req(git(src,'show',ref+':src/assets/styles/index.scss',raw=True).count(b'@include meta.load-css("./components/winter-snow");')==1)
 # The global style entry and all other source files are unchanged; exact source inverse already proved above.
 print('EZ_B18_SOURCE exact2_patch=1 full_reverse_chain19=1 union12=1 unchanged1116=1 global_entry_graph=1 no_values=1',flush=True)
 return True
def build(source,dest,ref,tag,config=None,graph_path=None):
 raw=P/('exact-map-raw-'+tag);req(not raw.exists() and not dest.exists())
 env={'HOME':os.environ['HOME'],'PATH':os.environ['PATH'],'CI':'true','TZ':'UTC','LANG':'C.UTF-8'}
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 if config is not None:
  req(config.is_file() and graph_path is not None and not graph_path.exists());env['EZ_MAP_GRAPH']=str(graph_path)
 args=['npm','run','build','--','--outDir',str(raw)]+(['--config',str(config)] if config is not None else [])
 with (P/('exact-map-build-'+tag+'.log')).open('wb') as log:
  for cmd,timeout in [(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],480),(args,420)]:
   req(subprocess.run(cmd,cwd=source,env=env,stdout=log,stderr=log,timeout=timeout).returncode==0)
 z=files(raw);req(len(z)==413 and EXCLUDE<=set(z) and 'index.html' in z)
 rows=[];allrows=[];excluded=[];tutorials=0;dest.mkdir(mode=0o700)
 for k,v in sorted(z.items()):
  bn=v.name.lower();data=v.read_bytes();row=[k,h(data),len(data)];allrows.append(row)
  req(bn!='.env' and not bn.startswith('.env.') and (not bn.endswith('.php') or k in EXCLUDE))
  if k in EXCLUDE:excluded.append(row);continue
  req(not bn.endswith(('.zip','.rar','.7z','.tar.gz')))
  if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k):
   tutorials+=1;req(data[:4]==b'RIFF' and data[8:12]==b'WEBP' and git(source,'show',ref+':public/'+k,raw=True)==data)
  out=dest/k;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(v,out);rows.append(row)
 req(tutorials==107 and len(rows)==409 and len(excluded)==4 and {v[0] for v in excluded}==EXCLUDE)
 idx=z['index.html'].read_bytes()
 serial=lambda r:h(json.dumps(r,ensure_ascii=True,separators=(',',':')).encode('ascii'))
 result={'canonical':serial(allrows),'wire':serial(rows),'index1':hashlib.sha1(idx).hexdigest(),'index2':h(idx),'canonical_count':413,'wire_count':409}
 req(git(source,'show',ref+':public/seasonal-pointer-20261210-demo-overlap-r7.js',raw=True)==(dest/'seasonal-pointer-20261210-demo-overlap-r7.js').read_bytes())
 shutil.rmtree(raw);print('EZ_B18_MAP_BUILD phase='+tag+' canonical413=1 wire409=1 excluded4=1 tutorials107=1 pointer_exact=1 no_values=1',flush=True)
 return result,excluded
def normal(raw,mapping):
 if not mapping:return raw
 return re.sub(b'|'.join(re.escape(v) for v in sorted(mapping,key=len,reverse=True)),lambda m:mapping[m.group()],raw)
def path_key(k):return re.sub(r'^(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)$',r'\1.@.\2',k)
def path_groups(x):
 g={}
 for k in x:g.setdefault(path_key(k),[]).append(k)
 return g
def name_map(x):
 pairs=[(Path(k).name.encode(),path_key(k).encode()) for k in x if path_key(k)!=k]
 m=dict(pairs);req(len(m)==len(pairs));return m
# Match only approved literal selector entries, scoped to exact existing support/media rules.
# This parser never normalizes arbitrary CSS; it records spans and balances quotes/comments/parens.
def plain_scan(raw,lo,hi):
 q=None;par=0;br=0;i=lo
 while i<hi:
  c=raw[i:i+1]
  if q is not None:
   if c==b'\\':i+=2;continue
   if c==q:q=None
   i+=1;continue
  if raw[i:i+2]==b'/*':
   j=raw.find(b'*/',i+2,hi);req(j>=0);i=j+2;continue
  if c in (b'"',b"'"):q=c;i+=1;continue
  if c==b'\\':i+=2;continue
  if c==b'(':par+=1
  elif c==b')':par-=1;req(par>=0)
  elif c==b'[':br+=1
  elif c==b']':br-=1;req(br>=0)
  elif par==0 and br==0:yield i,c
  i+=1
 req(q is None and par==0 and br==0)
def css_rules(raw):
 def walk(lo,hi,ctx):
  start=lo;stack=[]
  for i,c in plain_scan(raw,lo,hi):
   if c==b'{':
    if not stack:opening=i;header=(start,i)
    stack.append(i)
   elif c==b'}':
    req(bool(stack));stack.pop()
    if not stack:
     a,b=header;head=raw[a:b].strip();req(bool(head))
     if head.startswith(b'@'):yield from walk(opening+1,i,ctx+(head,))
     else:yield (a,b,opening+1,i,ctx)
     start=i+1
   elif c==b';' and not stack:start=i+1
  req(not stack)
 yield from walk(0,len(raw),())
def selector_spans(raw,a,b):
 start=a
 for i,c in plain_scan(raw,a,b):
  if c==b',':
   lo=start;hi=i
   while lo<hi and raw[lo:lo+1].isspace():lo+=1
   while hi>lo and raw[hi-1:hi].isspace():hi-=1
   req(lo<hi);yield lo,hi;start=i+1
 lo=start;hi=b
 while lo<hi and raw[lo:lo+1].isspace():lo+=1
 while hi>lo and raw[hi-1:hi].isspace():hi-=1
 req(lo<hi);yield lo,hi
def selector_key(z):return re.sub(rb'\s*>\s*',b'>',re.sub(rb'\s+',b' ',z.strip()))
def context_key(z):return tuple(re.sub(rb'\s+',b'',v.strip()) for v in z)
TARGET=b'.winter-snow-origin.is-paper-holiday:not(.is-mobile):not(.is-compact)'
RESERVE=b'.main-board .dashboard-container.winter-own-card-reserve'
CAP=b'.main-board .dashboard-container .welcome-card>'+TARGET
FALLBACK=[b'.main-board:has(>'+TARGET+b'):has(.dashboard-container) .dashboard-container',b'.main-board:has(>'+TARGET+b'):has(.dashboard-container)>.winter-snow-origin.is-paper-holiday']
SUPPORT=b'@supportsselector(:has(*))'
DESKTOP=b'@media(min-width:769px)'
REDUCE=b'@media(prefers-reduced-motion:reduce)'
COMBINED=b'@media(min-width:769px)and(prefers-reduced-motion:reduce)'
def nodes(raw,lo=0,hi=None):
 if hi is None:hi=len(raw)
 start=lo;stack=[];out=[]
 for i,c in plain_scan(raw,lo,hi):
  if c==b'{':
   if not stack:opening=i;header=start
   stack.append(i)
  elif c==b'}':
   req(bool(stack));stack.pop()
   if not stack:
    a=header
    while a<opening and raw[a:a+1].isspace():a+=1
    req(a<opening)
    out.append((a,opening,i));start=i+1
  elif c==b';' and not stack:start=i+1
 req(not stack)
 return out
def nodekey(raw,node):
 return re.sub(rb'\s+',b'',raw[node[0]:node[1]].strip())
def rule_decl(raw,a,b):
 return re.sub(rb'\s+',b'',raw[a:b].strip()).rstrip(b';')
def find_reserve(fileset):
 keys=(RESERVE,CAP,*FALLBACK);found={k:[] for k in keys}
 for name,raw in fileset.items():
  if not name.startswith('static/css/') or RESERVE not in raw:continue
  for a,b,c,d,ctx in css_rules(raw):
   for lo,hi in selector_spans(raw,a,b):
    k=selector_key(raw[lo:hi])
    if k in found:found[k].append((name,context_key(ctx),rule_decl(raw,c,d)))
 return found
def reduced_removals(raw):
 # Only the exact single-rule introduced media block may be removed. If Sass split
 # its existing desktop media around this block, only identical adjacent media headers
 # may be recombined. The full parent CSS byte equality chooses the sole valid inverse.
 def walk(lo,hi,parents):
  siblings=nodes(raw,lo,hi)
  for i,node in enumerate(siblings):
   a,b,c=node;k=nodekey(raw,node)
   if not k.startswith(b'@'):continue
   ctx=tuple(nodekey(raw,v) for v in parents)+(k,)
   if ctx in ((SUPPORT,DESKTOP,REDUCE),(SUPPORT,COMBINED)):
    children=nodes(raw,b+1,c)
    if len(children)==1:
     u,v,w=children[0]
     only=(not raw[b+1:u].strip() and not raw[w+1:c].strip() and selector_key(raw[u:v])==RESERVE and rule_decl(raw,v+1,w)==b'transition-property:none!important')
     if only:
      yield raw[:a]+raw[c+1:]
      if ctx==(SUPPORT,COMBINED) and 0<i<len(siblings)-1:
       prev,nxt=siblings[i-1],siblings[i+1]
       if nodekey(raw,prev)==nodekey(raw,nxt)==DESKTOP and raw[prev[0]:prev[1]]==raw[nxt[0]:nxt[1]] and not raw[prev[2]+1:a].strip() and not raw[c+1:nxt[0]].strip():
        yield raw[:prev[2]]+raw[nxt[1]+1:]
   yield from walk(b+1,c,parents+(node,))
 yield from walk(0,len(raw),())
def inverse_css(old,new,na,nc):
 a=find_reserve(old);b=find_reserve(new)
 normal_ctx=(SUPPORT,DESKTOP)
 req(len(a[RESERVE])==1 and a[RESERVE][0][1:]==(normal_ctx,b'padding-top:21px'))
 req(len(b[RESERVE])==2 and sum(v[1:]==(normal_ctx,b'padding-top:21px') for v in b[RESERVE])==1)
 red=[v for v in b[RESERVE] if v[2]==b'transition-property:none!important']
 req(len(red)==1 and red[0][1] in ((SUPPORT,DESKTOP,REDUCE),(SUPPORT,COMBINED)))
 for k,d in ((CAP,b'--ws-cap-offset-y:-7px'),(FALLBACK[0],b'padding-top:21px'),(FALLBACK[1],b'--ws-cap-offset-y:-7px')):
  req(len(a[k])==len(b[k])==1 and all(v[1:]==(normal_ctx,d) for v in (a[k][0],b[k][0])))
 oldnames={v[0] for z in a.values() for v in z};newnames={v[0] for z in b.values() for v in z}
 req(len(oldnames)==len(newnames)==1)
 oldname=next(iter(oldnames));newname=next(iter(newnames));req(path_key(oldname)==path_key(newname)=='static/css/appInit.@.css')
 candidates=set(reduced_removals(new[newname]));req(1<=len(candidates)<=2)
 matches=[v for v in candidates if normal(v,nc)==normal(old[oldname],na)]
 req(len(matches)==1)
 print('EZ_B18_MAP_CSS_INVERSE single_reduced_transition=1 deterministic_media_shape=1 cap_and_fallback_exact=1 no_values=1',flush=True)
 return oldname,newname,matches[0]

# The second independent build uses a passive output graph witness. Its byte equality is proved by the verdict. The graph stays on the
# private runner only (no artifact, no raw path/module contents in stdout). Normal builds are authoritative.
def graph_build(source,wire,ref,tag):
 side=P/('exact-map-graph-'+tag+'.json');cfg=source/'vite.config.ez-map-witness.mjs'
 req(not wire.exists() and not side.exists() and not cfg.exists())
 cfg.write_text("""import original from './vite.config.js';
import {writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha=s=>createHash('sha256').update(s).digest('hex');
const root=process.cwd();
const relative=s=>s.split(root).join('@root');
const plugin={
 name:'ez-exact-output-graph-witness',apply:'build',enforce:'post',
 writeBundle(_opts,bundle){
  const files={};
  for(const [name,chunk] of Object.entries(bundle)){
   if(chunk.type!=='chunk')continue;
   const modules={};
   for(const [id,info] of Object.entries(chunk.modules)){
    const key=relative(id);
    if(Object.hasOwn(modules,key))throw new Error('duplicate module');
    modules[key]={rendered:info.renderedLength,original:info.originalLength,
     code:typeof info.code==='string'?sha(relative(info.code)):null,
     removed:[...info.removedExports].sort(),renderedExports:[...info.renderedExports].sort()};
   }
   files[name]={imports:[...chunk.imports].sort(),dynamic:[...chunk.dynamicImports].sort(),modules};
  }
  writeFileSync(process.env.EZ_MAP_GRAPH,JSON.stringify(files),{mode:0o600,flag:'wx'});
 }
};
export default async env=>{
 const config=typeof original==='function'?await original(env):await original;
 return {...config,plugins:[...(config.plugins||[]),plugin]};
};
""")
 try:
  result,exclusions=build(source,wire,ref,tag,config=cfg,graph_path=side)
  w=files(wire);req(len(w)==409)
  req(side.is_file() and not side.is_symlink() and side.stat().st_size<=32*1024*1024)
  graph=json.loads(side.read_text(),object_pairs_hook=unique);req(type(graph)is dict and graph and set(graph)<=set(w))
  for name,row in graph.items():
   req(name.startswith('static/js/') and set(row)=={'imports','dynamic','modules'} and type(row['modules'])is dict)
   for key in ('imports','dynamic'):req(type(row[key])is list and all(type(v)is str and len(v)<=1024 for v in row[key]))
   for id,v in row['modules'].items():
    req(type(id)is str and 0<len(id)<=4096 and set(v)=={'rendered','original','code','removed','renderedExports'})
    req(all(type(v[k])is int and v[k]>=0 for k in ('rendered','original')) and (v['code'] is None or dig(v['code'],64)))
    for k in ('removed','renderedExports'):req(type(v[k])is list and all(type(a)is str and len(a)<=4096 for a in v[k]))
  return result,exclusions,graph
 finally:
  if cfg.exists():cfg.unlink()
  if side.exists():side.unlink()
 

def owner(graph):
 target='@root/src/components/common/WinterCardSnow.vue'
 hits={name for name,row in graph.items() if any(id==target or id.startswith(target+'?') or id.startswith('\x00'+target+'?') for id in row['modules'])}
 req(len(hits)==1);return next(iter(hits))
def target_module(id):
 t='@root/src/components/common/WinterCardSnow.vue'
 return id==t or id.startswith(t+'?') or id.startswith('\x00'+t+'?')
def compiled_compare(before,after,g0,g1):
 req(len(before)==len(after)==409)
 ga,gc=path_groups(before),path_groups(after)
 req(set(ga)==set(gc) and all(len(ga[k])==len(gc[k]) for k in ga))
 old={k:v.read_bytes() if isinstance(v,Path) else v for k,v in before.items()}
 new={k:v.read_bytes() if isinstance(v,Path) else v for k,v in after.items()}
 na,nc=name_map(old),name_map(new)
 oldname,newname,reversed_css=inverse_css(old,new,na,nc)
 oldjs,newjs=owner(g0),owner(g1)
 req(path_key(oldjs)==path_key(newjs) and oldjs!=oldname and newjs!=newname)
 # Existing reserve marker stays in the actual owner; native event wake code is new in that same owner.
 token=b'winter-own-card-reserve'
 req(token in old[oldjs] and token in new[newjs])
 req(all(v in new[newjs] for v in (b'cardFadeUp',b'animationend',b'animationcancel')))
 stripped=dict(new);stripped[newname]=reversed_css
 pairs={}
 for k in ga:
  x=list(ga[k]);y=list(gc[k])
  if oldjs in x or newjs in y:
   req(oldjs in x and newjs in y);pairs[newjs]=oldjs;x.remove(oldjs);y.remove(newjs)
  if len(x)==1:pairs[y[0]]=x[0];continue
  if not x:req(not y);continue
  aa={h(normal(old[v],na)):v for v in x};cc={h(normal(stripped[v],nc)):v for v in y}
  req(len(aa)==len(x)==len(cc) and set(aa)==set(cc));pairs.update({cc[v]:aa[v] for v in aa})
 req(len(pairs)==409 and len(set(pairs.values()))==409 and pairs[newname]==oldname and pairs[newjs]==oldjs)
 changes=[(Path(k).name.encode(),Path(v).name.encode()) for k,v in pairs.items() if k!=v]
 repl=dict(changes);req(len(repl)==len(changes) and len(set(repl.values()))==len(repl))
 # Close actual module membership, import/dynamic graph and untouched rendered module metadata.
 req(set(g0)=={pairs[k] for k in g1})
 changed_modules=0
 for k,row in g1.items():
  prev=g0[pairs[k]]
  for a in ('imports','dynamic'):
   req(sorted(pairs.get(v,v) for v in row[a])==sorted(prev[a]))
  req(set(row['modules'])==set(prev['modules']))
  for id,v in row['modules'].items():
   u=prev['modules'][id]
   if target_module(id):
    req(k==newjs);changed_modules+=int(u!=v)
   elif id=='@root/src/assets/styles/index.scss' or id.startswith('@root/src/assets/styles/index.scss?'):
    # Sass entry is source-proven and its actual CSS inverse is checked separately. No arbitrary JS allowance.
    req(u['removed']==v['removed'] and u['renderedExports']==v['renderedExports'])
   else:req(u==v)
 req(changed_modules>0)
 raw_changed=0;tuts=0;bad=Counter();owner_changed=False
 for k,v in pairs.items():
  kind='css' if k.startswith('static/css/') else 'js' if k.startswith('static/js/') else 'index' if k=='index.html' else 'other'
  raw_changed+=int(k!=v or new[k]!=old[v])
  same=(normal(stripped[k],repl)==old[v]) if kind!='other' else (k==v and new[k]==old[v])
  if k==newjs:owner_changed=not same
  elif not same:bad[kind]+=1
  if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k):tuts+=1;req(k==v and new[k]==old[v])
 print('EZ_B18_MAP_CLASSIFICATION '+json.dumps({'approved_reduced_transition_inverse':1,'approved_owner_js':int(owner_changed),'changed_owner_modules':changed_modules,'unexplained':dict(bad),'raw_changed':raw_changed,'tutorials':tuts},separators=(',',':'))+' no_values=1',flush=True)
 req(not bad and owner_changed and tuts==107 and raw_changed>0)
 print('EZ_B18_MAP_CLOSED all409_paired=1 noncode_exact=1 tutorials107_parent_exact=1 approved_reduced_transition_inverse1=1 cap_and_fallback_exact=1 normalized_refs=1 source_inverse=1 actual_js_graph_owner=1 no_values=1',flush=True)
 return True
def selftest():
 # Synthetic review-only cases; no source or actual map is used.
 import contextlib,io
 def css(mode):
  prefix=FALLBACK[0]+b'{padding-top:21px}'+FALLBACK[1]+b'{--ws-cap-offset-y:-7px}'+RESERVE+b'{padding-top:21px}'
  tail=CAP+b'{--ws-cap-offset-y:-7px}';rule=RESERVE+b'{transition-property:none!important}'
  if mode=='old':body=b'@media(min-width:769px){'+prefix+tail+b'}'
  elif mode=='nested':body=b'@media(min-width:769px){'+prefix+b'@media(prefers-reduced-motion:reduce){'+rule+b'}'+tail+b'}'
  elif mode=='split':body=b'@media(min-width:769px){'+prefix+b'}@media(min-width:769px) and (prefers-reduced-motion:reduce){'+rule+b'}@media(min-width:769px){'+tail+b'}'
  else:raise RuntimeError()
  return b'@supports selector(:has(*)){'+body+b'}'
 a='static/css/appInit.abcdefgh.css';b='static/css/appInit.ijklmnop.css'
 j='static/js/scene.abcdefgh.js';k='static/js/scene.ijklmnop.js'
 base={**{'theme/metron/img/tutorial/%d.webp'%n:b'tut' for n in range(107)},**{'asset/%d'%n:b'unchanged' for n in range(299)}}
 old={**base,a:css('old'),j:b'winter-own-card-reserve','index.html':a.encode()+j.encode()}
 def candidate(mode):return {**base,b:css(mode),k:b'winter-own-card-reserve cardFadeUp animationend animationcancel','index.html':b.encode()+k.encode()}
 mod='@root/src/components/common/WinterCardSnow.vue';row=lambda v:{'imports':[],'dynamic':[],'modules':{mod:{'rendered':v}}}
 g0={j:row(1)};g1={k:row(2)}
 with contextlib.redirect_stdout(io.StringIO()):
  req(compiled_compare(old,candidate('nested'),g0,g1));req(compiled_compare(old,candidate('split'),g0,g1))
  new=candidate('split');rejects=[{**new,'asset/0':b'bad'},{**new,b:css('split')+b'.unexpected{color:red}'},{**new,b:css('split').replace(b'transition-property:none!important',b'transition:none!important')},{**new,k:b'winter-own-card-reserve'}]
  for z in rejects:
   try:compiled_compare(old,z,g0,g1)
   except RuntimeError:pass
   else:raise RuntimeError('synthetic negative')
 print('B18_STATIC_SYNTHETIC positive2 negative4 exact_reduced_media_inverse_and_graph_owner=1')
def prepare():
 x=read();req(source_proof(x));before=P/'exact-map-before-wire';after=P/'exact-map-after-wire'
 if LANE=='compile_a':
  a,ex0=build(W/'before',before,x['candidate_parent'],'parent')
  b,ex1=build(W/'source',after,x['candidate_source'],'candidate')
 else:
  req(LANE=='compile_b')
  a,ex0,g0=graph_build(W/'before',before,x['candidate_parent'],'parent')
  b,ex1,g1=graph_build(W/'source',after,x['candidate_source'],'candidate')
 req(a==x['prior_b17_digests']);print('EZ_B18_MAP_PARENT exact_pinned_B17_four=1 no_values=1',flush=True)
 req(b==x['prior_b18_digests']);print('EZ_B18_FRESH_CANDIDATE exact_pinned_previous_B18_four=1 source_same=1 no_values=1',flush=True)
 req(ex0==ex1)
 if LANE=='compile_b':
  req(compiled_compare(files(before),files(after),g0,g1))
  print('EZ_B18_MAP_GRAPH_LANE parent413=1 candidate413=1 local_only=1 no_values=1',flush=True)
 else:print('EZ_B18_MAP_NORMAL_LANE parent413=1 candidate413=1 no_graph_plugin=1 no_values=1',flush=True)
 for k in ('canonical','wire','index1','index2'):req(dig(b[k],40 if k=='index1' else 64))
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('exact_expected=1\n')
 print('EZ_B18_MAP_COMPILE_EXACT candidate413=1 wire409=1 source_inverse=1 lane='+LANE+' native_vote=0 production=0 no_values=1',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare'));{'admit':admit,'prepare':prepare}[sys.argv[1]]()
 except Exception as e:
  import traceback
  for row in traceback.extract_tb(e.__traceback__)[-4:]:print('EZ_B18_MAP_FAILURE function='+row.name+' line='+str(row.lineno)+' no_values=1',flush=True)
  print('EZ_B18_MAP_BLOCK stage='+sys.argv[1]+' class='+type(e).__name__+' no_values=1 production=0',flush=True);raise SystemExit(78)
