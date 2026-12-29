"""Exact dual compiled map proof. Generic control only."""
import base64,hashlib,json,os,re,shutil,subprocess,sys,tempfile,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
from collections import Counter
P=Path(os.environ['RUNNER_TEMP']); W=Path(os.environ['GITHUB_WORKSPACE'])
CONTROL=W/'control'; R=P/'exact-map-b14-runtime'; INPUT=P/'exact-map-b14-input.json'
MARKER='ci/ez-b14-exact-compiled-map-20261229-r1.request'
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
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-b14-exact-compiled-map-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-b14-exact-compiled-map-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 suffix='ez-b13-exact-compiled-map-20261229-r1'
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
 print('EZ_B13_COMPILED_MAP_PROVENANCE exact=1 dual_success=1 unique_head=1 direct_marker=1 readonly=1 no_values=1',flush=True)
PATHS={'src/assets/styles/components/_winter-snow.scss','src/components/common/WinterCardSnow.vue','src/views/layout/MainBoard.vue'}
def admit():
 req(LANE in LANES)
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=unique)
 req(set(x)=={'source_repository','approved_control','approved_trigger','candidate_source','chain','union_numstat_sha256','candidate_parent','candidate_tree','parent_tree','approved_delta','hop_patch_sha256','prior_b13_map','prior_b13_digests'})
 for k in ('approved_control','approved_trigger','candidate_source','candidate_parent','candidate_tree','parent_tree'):req(dig(x[k],40))
 req(re.fullmatch('[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',x['source_repository']) and dig(x['union_numstat_sha256'],64) and dig(x['hop_patch_sha256'],64))
 q=x['chain'];req(type(q)is list and len(q)==15 and set(q[0])=={'source'} and dig(q[0]['source'],40))
 for a in q[1:]:req(set(a)=={'source','numstat_sha256'} and dig(a['source'],40) and dig(a['numstat_sha256'],64))
 req(len({a['source'] for a in q})==15 and q[-2]['source']==x['candidate_parent'] and q[-1]['source']==x['candidate_source'])
 d=x['approved_delta'];req(type(d)is list and len(d)==3 and {u['path'] for u in d}==PATHS and [u['path'] for u in d]==sorted(PATHS))
 for u in d:
  req(set(u)=={'path','before_blob','after_blob','before_sha256','after_sha256','additions','deletions','patch_sha256'})
  req(all(dig(u[k],40 if 'blob' in k else 64) for k in ('before_blob','after_blob','before_sha256','after_sha256','patch_sha256')) and u['before_blob']!=u['after_blob'] and u['before_sha256']!=u['after_sha256'])
  req(all(type(u[k])is int and 0<=u[k]<=32 for k in ('additions','deletions')) and u['additions']+u['deletions']>0)
 d=x['prior_b13_digests'];req(set(d)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and all(dig(d[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')) and (d['canonical_count'],d['wire_count'])==(413,409))
 def mask(z):
  if isinstance(z,str):print('::add-mask::'+z,flush=True)
  elif isinstance(z,list):
   for a in z:mask(a)
  elif isinstance(z,dict):
   for k,a in z.items():
    if k!='path':mask(a)
 mask(x)
 ev=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text());admit_actual_run(x,ev);prove_compiled_map({'compiled_map_provenance':x['prior_b13_map']})
 c=x['approved_control'];t=x['approved_trigger'];req(git(CONTROL,'rev-parse','HEAD')==t and git(CONTROL,'show','-s','--format=%P',t)==c)
 req(git(CONTROL,'diff','--name-status','--no-renames',c,t)=='A\t'+MARKER and git(CONTROL,'show',t+':'+MARKER,raw=True)==b'operation=one-shot-demo-preview\n')
 put(INPUT,x);print('EZ_B14_MAP_ADMIT exact=1 no_values=1 production=0',flush=True)
def checkout(p,ref):
 req(p.is_dir() and not p.is_symlink() and git(p,'rev-parse','HEAD')==ref and not git(p,'status','--porcelain'))
 r=subprocess.run(['git','-C',str(p),'config','--local','--get-regexp',r'^(core\.sshcommand|http\..*\.extraheader)$'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);req(r.returncode==1)
def files(root):
 req(root.is_dir() and not root.is_symlink())
 entries=list(root.rglob('*'));req(all(not p.is_symlink() and (p.is_dir() or p.is_file()) for p in entries))
 return {p.relative_to(root).as_posix():p for p in entries if p.is_file()}
def prove(x):
 src=W/'b14-source';checkout(src,x['candidate_source']);q=x['chain'];base=q[0]['source'];prev=base
 for row in q[1:]:
  v=row['source'];req(git(src,'show','-s','--format=%P',v)==prev and git(src,'merge-base',prev,v)==prev)
  req(h(git(src,'diff','--numstat','--no-renames',prev,v).encode())==row['numstat_sha256']);prev=v
 union=git(src,'diff','--numstat','--no-renames',base,prev)
 req(len(union.splitlines())==12 and h(union.encode())==x['union_numstat_sha256'] and git(src,'rev-list','--count',base+'..'+prev)=='14')
 with tempfile.TemporaryDirectory(prefix='ez-visual-reverse-',dir=P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*a,payload=None):
   p=subprocess.run(['git','-C',str(src),*a],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(p.returncode==0);return p.stdout
  idx('read-tree',prev)
  for left,right in reversed(list(zip(q,q[1:]))):
   a,b=left['source'],right['source'];diff=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,b);req(bool(diff))
   idx('apply','--cached','--reverse','--check','-',payload=diff);idx('apply','--cached','--reverse','-',payload=diff);req(not idx('diff','--cached','--no-ext-diff','--exit-code',a))
 print('EZ_VISUAL_SOURCE_CHAIN exact_hops=14 union12=1 reverse=1',flush=True)
def tree(p,ref):
 rows=git(p,'ls-tree','-r',ref).splitlines()
 return {line.split('\t',1)[1]:line.split('\t',1)[0] for line in rows}
def scoped_blocks(data):
 blocks=re.findall(rb'<style\b([^>]*)>(.*?)</style>',data,re.S)
 q=[z for a,z in blocks if re.search(rb'(?:^|\s)scoped(?:\s|=|$)',a)]
 req(1<=len(q)<=4);return q
def source_proof(x):
 src=W/'b14-source';old=W/'b14-before';prove(x);checkout(old,x['candidate_parent'])
 c=x['candidate_source'];b=x['candidate_parent'];req(git(src,'rev-parse',c+'^{tree}')==x['candidate_tree'] and git(src,'rev-parse',b+'^{tree}')==x['parent_tree'])
 t0=tree(src,b);t1=tree(src,c);req(set(t0)==set(t1) and {k for k in t0 if t0[k]!=t1[k]}==PATHS and len(t0)-3==1115)
 opts=('diff','--binary','--full-index','--no-ext-diff','--no-renames',b,c)
 req(h(git(src,*opts,raw=True))==x['hop_patch_sha256'])
 expect=[]
 for u in x['approved_delta']:
  path=u['path'];raw0=git(src,'show',b+':'+path,raw=True);raw1=git(src,'show',c+':'+path,raw=True)
  req(h(raw0)==u['before_sha256'] and h(raw1)==u['after_sha256'] and git(src,'rev-parse',b+':'+path)==u['before_blob'] and git(src,'rev-parse',c+':'+path)==u['after_blob'])
  req((old/path).read_bytes()==raw0 and (src/path).read_bytes()==raw1 and h(git(src,*opts,'--',path,raw=True))==u['patch_sha256'])
  expect.append(str(u['additions'])+'\t'+str(u['deletions'])+'\t'+path)
 req(git(src,'diff','--numstat','--no-renames',b,c)=='\n'.join(expect))
 # The unchanged entry import graph establishes permitted output families.
 for path,needles in [('src/appInit.js',[b"import './assets/styles/index.scss';",b"import('./components/common/WinterCardSnow.vue')"]),('src/router/index.js',[b"import('@/views/layout/MainBoard.vue')"]),('src/assets/styles/index.scss',[b'@include meta.load-css("./components/winter-snow");'])]:
  raw=git(src,'show',c+':'+path,raw=True);req(raw==git(src,'show',b+':'+path,raw=True) and all(raw.count(n)==1 for n in needles))
 lock=json.loads((src/'package-lock.json').read_text())['packages'];req(lock['node_modules/@vitejs/plugin-vue']['version']=='6.0.11' and lock['node_modules/@vue/compiler-sfc']['version']=='3.5.18')
 path='src/views/layout/MainBoard.vue';raw0=git(src,'show',b+':'+path,raw=True);raw1=git(src,'show',c+':'+path,raw=True)
 strip=lambda r:re.sub(rb'<style\b[^>]*>.*?</style>',b'',r,flags=re.S)
 req(strip(raw0)==strip(raw1) and len(scoped_blocks(raw0))==len(scoped_blocks(raw1)))
 keyset=lambda raw:sorted(set(re.findall(rb'@(?:-webkit-)?keyframes\s+([A-Za-z_][A-Za-z0-9_-]*)',b'\n'.join(scoped_blocks(raw)))))
 keys=keyset(raw0);req(keys==keyset(raw1) and 1<=len(keys)<=16)
 prefix=path.encode('utf-8');variants=[(hashlib.sha256(prefix+raw0).hexdigest()[:8].encode(),hashlib.sha256(prefix+raw1).hexdigest()[:8].encode())]
 if raw0.startswith(b'\xef\xbb\xbf'):
  req(raw1.startswith(b'\xef\xbb\xbf'));variants.append((hashlib.sha256(prefix+raw0[3:]).hexdigest()[:8].encode(),hashlib.sha256(prefix+raw1[3:]).hexdigest()[:8].encode()))
 variants=list(dict.fromkeys(variants));req(all(o!=n for o,n in variants))
 print('EZ_B14_SOURCE exact3_patch=1 full_reverse_chain14=1 union12=1 unchanged1115=1 entry_graph=1 lock_pinned=1 no_values=1',flush=True)
 return variants,keys
def build(source,dest,ref,tag):
 raw=P/('exact-map-b14-raw-'+tag);req(not raw.exists() and not dest.exists())
 env={'HOME':os.environ['HOME'],'PATH':os.environ['PATH'],'CI':'true','TZ':'UTC','LANG':'C.UTF-8'}
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 with (P/('exact-map-b14-build-'+tag+'.log')).open('wb') as log:
  for cmd,timeout in [(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],480),(['npm','run','build','--','--outDir',str(raw)],420)]:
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
 shutil.rmtree(raw);print('EZ_B14_MAP_BUILD phase='+tag+' canonical413=1 wire409=1 excluded4=1 tutorials107=1 pointer_exact=1 no_values=1',flush=True)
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
def compiled_compare(before,after,variants,keyframes):
 req(len(before)==len(after)==409)
 ga,gc=path_groups(before),path_groups(after)
 req(set(ga)==set(gc) and all(len(ga[k])==len(gc[k]) for k in ga))
 old={k:v.read_bytes() if isinstance(v,Path) else v for k,v in before.items()}
 new={k:v.read_bytes() if isinstance(v,Path) else v for k,v in after.items()}
 def found(x,t,kind):return [k for k,v in x.items() if k.startswith('static/'+kind+'/') and t in v]
 valid=[]
 for o,n in variants:
  u,v=b'data-v-'+o,b'data-v-'+n
  if all(found(old,u,k) and found(new,v,k) and not found(old,v,k) and not found(new,u,k) for k in ('css','js')):valid.append((o,n))
 req(len(valid)==1);o,n=valid[0]
 scope={b'data-v-'+n:b'data-v-'+o}
 for k in keyframes:
  a,b=k+b'-'+o,k+b'-'+n;req(found(old,a,'css') and found(new,b,'css') and not found(old,b,'css') and not found(new,a,'css'));scope[b]=a
 stripped={}
 for k,raw in new.items():
  if any(t in raw for t in scope):req(k.startswith(('static/css/','static/js/')));raw=normal(raw,scope)
  stripped[k]=raw
 na,nc=name_map(old),name_map(new);pairs={}
 for k in ga:
  x,y=ga[k],gc[k]
  if len(x)==1:pairs[y[0]]=x[0];continue
  aa={h(normal(old[v],na)):v for v in x};cc={h(normal(stripped[v],nc)):v for v in y}
  # Duplicated family only pairs via exact unique normalized content.
  req(len(aa)==len(x)==len(cc) and set(aa)==set(cc));pairs.update({cc[v]:aa[v] for v in aa})
 req(len(pairs)==409 and len(set(pairs.values()))==409)
 changed=[(Path(k).name.encode(),Path(v).name.encode()) for k,v in pairs.items() if k!=v]
 repl=dict(changed);req(len(repl)==len(changed) and len(set(repl.values()))==len(repl))
 # Lazy component and global entry/style names follow pinned source imports
 # and actual Vite output family. Unknown normalized differences are red.
 allowed={'static/js/WinterCardSnow.@.js':'winter_js','static/css/MainBoard.@.css':'board_css','static/css/appInit.@.css':'global_css'}
 changed_code=Counter();other_fail=Counter();tuts=0;raw_changed=0
 for k,v in pairs.items():
  kind='css' if k.startswith('static/css/') else 'js' if k.startswith('static/js/') else 'index' if k=='index.html' else 'other'
  raw_changed+=int(k!=v or new[k]!=old[v])
  same=normal(stripped[k],repl)==old[v] if kind!='other' else k==v and new[k]==old[v]
  if not same:
   tag=allowed.get(path_key(k))
   if tag is not None and path_key(v)==path_key(k):changed_code[tag]+=1
   else:other_fail[kind]+=1
  if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k):tuts+=1;req(k==v and new[k]==old[v])
 print('EZ_B14_MAP_CLASSIFICATION '+json.dumps({'changed':dict(changed_code),'unexplained':dict(other_fail),'raw_changed':raw_changed,'tutorials':tuts},separators=(',',':'))+' no_values=1',flush=True)
 req(not other_fail and set(changed_code)==set(allowed.values()) and tuts==107 and raw_changed>0)
 print('EZ_B14_MAP_CLOSED all409_paired=1 noncode_exact=1 tutorials107_parent_exact=1 approved_code_families_only=1 normalized_refs=1 source_inverse=1 compiled_semantic_inverse=0 no_values=1',flush=True)
 return True
def prepare():
 x=read();variants,keys=source_proof(x);before=P/'exact-map-b14-before-wire';after=P/'exact-map-b14-after-wire'
 a,ex0=build(W/'b14-before',before,x['candidate_parent'],'parent')
 req(a==x['prior_b13_digests']);print('EZ_B14_MAP_PARENT exact_pinned_B13_four=1 no_values=1',flush=True)
 b,ex1=build(W/'b14-source',after,x['candidate_source'],'candidate')
 req(ex0==ex1 and compiled_compare(files(before),files(after),variants,keys))
 for k in ('canonical','wire','index1','index2'):req(dig(b[k],40 if k=='index1' else 64))
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:
  for k in ('canonical','wire','index1','index2'):f.write(k+'='+b[k]+'\n')
 print('EZ_B14_MAP_COMPILE_EXACT candidate413=1 wire409=1 closed409=1 source_inverse=1 compiled_semantic_inverse=0 native_vote=0 production=0 no_values=1',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare'));{'admit':admit,'prepare':prepare}[sys.argv[1]]()
 except Exception as e:
  import traceback
  for row in traceback.extract_tb(e.__traceback__)[-4:]:print('EZ_B14_MAP_FAILURE function='+row.name+' line='+str(row.lineno)+' no_values=1',flush=True)
  print('EZ_B14_MAP_BLOCK stage='+sys.argv[1]+' class='+type(e).__name__+' no_values=1 production=0',flush=True);raise SystemExit(78)
