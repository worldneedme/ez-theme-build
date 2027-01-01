"""Exact dual compiled map proof. Generic control only."""
import base64,hashlib,json,os,re,shutil,subprocess,sys,tempfile,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
from collections import Counter
P=Path(os.environ['RUNNER_TEMP']); W=Path(os.environ['GITHUB_WORKSPACE'])
CONTROL=W/'control'; R=P/'exact-map-runtime'; INPUT=P/'exact-map-input.json'
MARKER='ci/ez-b21-exact-compiled-map-20261231-r2.request'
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
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-b21-exact-compiled-map-20261231-r2';ref='refs/heads/'+branch;path='.github/workflows/ez-b21-exact-compiled-map-20261231-r2.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 suffix=x['suffix'];expected_marker=x['marker'];outcomes=x.get('outcomes',{'compile_a':'success','compile_b':'success','verdict':'success'});req(suffix in ('ez-b18-exact-compiled-map-20261230-r1','ez-b18-fresh-dual-map-20261230-r1','ez-b19-exact-compiled-map-20261230-r1','ez-b19-exact-compiled-map-20261230-r2','ez-b20-exact-compiled-map-20261230-r1','ez-b20-mask-tint-full-band-20261231-r1','ez-b20-mask-tint-s47-timing-20261231-r3','ez-b21-exact-compiled-map-20261231-r1'))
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
 req(r['id']==rid and r['run_attempt']==1 and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['path'] in (path,path+'@refs/heads/'+branch) and r['status']=='completed' and r['conclusion']==('success' if all(v=='success' for v in outcomes.values()) else 'failure'))
 req(r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower() and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner)
 a=get('/actions/runs?head_sha='+t+'&per_page=100')
 req(a['total_count']==1 and len(a['workflow_runs'])==1 and a['workflow_runs'][0]['id']==rid)
 wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['id']==r['workflow_id'] and wf['path']==path)
 z=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100')
 req(z['total_count']==3 and len(z['jobs'])==3 and {v['name']:v['conclusion'] for v in z['jobs']}==outcomes and all(v['status']=='completed' for v in z['jobs']))
 if 'job_ids' in x:req({v['name']:v['id'] for v in z['jobs']}==x['job_ids'])
 if suffix=='ez-b21-exact-compiled-map-20261231-r1':req(any(v['name']=='compile_b' and any(u['name']=='Exact B20 parent and fresh B21 source-inverse closed map proof' and u['conclusion']=='failure' for u in v['steps']) for v in z['jobs']))
 if suffix in ('ez-b20-mask-tint-full-band-20261231-r1','ez-b20-mask-tint-s47-timing-20261231-r3'):
  req('job_ids' in x and all(any(u['name']=='Actual isolated browser observations, no physical iPhone claim' and u['conclusion']==outcomes[v['name']] for u in v['steps']) for v in z['jobs'] if v['name'].startswith('native ')))
 cmp=get('/compare/'+c+'...'+t);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==marker and cmp['files'][0]['status']=='added')
 commit=get('/git/commits/'+t);req([v['sha'] for v in commit['parents']]==[c])
 f=get('/contents/'+marker+'?ref='+t);req(base64.b64decode(f['content'])==expected_marker)
 print('EZ_COMPILED_MAP_PROVENANCE exact=1 expected_job_map=1 unique_head=1 direct_marker=1 readonly=1 no_values=1',flush=True)
PATHS={'src/views/layout/MainBoard.vue'}
def prove_prior_topbar_diagnostic_red(x):
 q=x['prior_topbar_diagnostic_red'];req(isinstance(q,dict) and set(q)=={'run_id','control','trigger','topbar_job'})
 req(type(q['run_id']) is int and q['run_id']>0 and type(q['topbar_job'])is int and q['topbar_job']>0 and dig(q['control'],40) and dig(q['trigger'],40) and q['control']!=q['trigger'])
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 suffix='ez-b19-topbar-band-diagnostic-20261230-r1'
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
 req(r['id']==rid and r['run_attempt']==1 and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['path'] in (path,path+'@refs/heads/'+branch) and r['status']=='completed' and r['conclusion']=='failure')
 req(r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower() and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner)
 a=get('/actions/runs?head_sha='+t+'&per_page=100')
 req(a['total_count']==1 and len(a['workflow_runs'])==1 and a['workflow_runs'][0]['id']==rid)
 wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['id']==r['workflow_id'] and wf['path']==path)
 z=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100')
 req(z['total_count']==2 and len(z['jobs'])==2 and {v['name']:v['conclusion'] for v in z['jobs']}=={'topbar':'failure','diagnostic_verdict':'failure'} and any(v['name']=='topbar' and v['id']==q['topbar_job'] and v['run_id']==rid and any(u['name']=='Original paired OCI native test and receipt validation' and u['conclusion']=='failure' for u in v['steps']) for v in z['jobs']) and all(v['status']=='completed' for v in z['jobs']))
 cmp=get('/compare/'+c+'...'+t);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==marker and cmp['files'][0]['status']=='added')
 commit=get('/git/commits/'+t);req([v['sha'] for v in commit['parents']]==[c])
 f=get('/contents/'+marker+'?ref='+t);req(base64.b64decode(f['content'])==b'run\n')
 print('EZ_B20_PRIOR_TOPBAR_DIAGNOSTIC_RED exact=1 topbar_native_red=1 unique_head=1 direct_marker=1 readonly=1 no_vote_transfer=1 no_values=1',flush=True)
def prove_paired(x,key,full):
 q=x[key];req(type(q)is dict and set(q)=={'run_id','control','trigger','job_a','job_b','job_verdict'})
 req(all(type(q[k])is int and q[k]>0 for k in ('job_a','job_b','job_verdict')))
 a='native (chromium)' if full else 'native (light)';b='native (webkit)' if full else 'native (dark)'
 prove_compiled_map({'compiled_map_provenance':{k:q[k] for k in ('run_id','control','trigger')},'suffix':'ez-b20-mask-tint-full-band-20261231-r1' if full else 'ez-b20-mask-tint-s47-timing-20261231-r3','marker':b'run\n','outcomes':{a:'failure' if full else 'success',b:'success','verdict':'failure' if full else 'success'},'job_ids':{a:q['job_a'],b:q['job_b'],'verdict':q['job_verdict']}})
 print('EZ_B21_PRIOR_PAIRED_DIAGNOSTIC exact=1 no_vote_transfer=1 no_values=1',flush=True)
def admit():
 req(LANE in LANES)
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=unique)
 req(set(x)=={'source_repository','approved_control','approved_trigger','candidate_source','chain','union_numstat_sha256','candidate_parent','candidate_tree','parent_tree','approved_delta','hop_patch_sha256','prior_b18_map','prior_b18_fresh_map','prior_b18_digests','prior_b19_r1_failure','prior_b19_map','prior_b19_digests','prior_topbar_diagnostic_red','prior_b20_map','prior_b20_digests','approved_insertion','approved_light_stops','prior_b20_paired_fullband','prior_b20_paired_s47','prior_b21_r1_failure'})
 for k in ('approved_control','approved_trigger','candidate_source','candidate_parent','candidate_tree','parent_tree'):req(dig(x[k],40))
 req(re.fullmatch('[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',x['source_repository']) and dig(x['union_numstat_sha256'],64) and dig(x['hop_patch_sha256'],64))
 q=x['chain'];req(type(q)is list and len(q)==23 and set(q[0])=={'source'} and dig(q[0]['source'],40))
 for a in q[1:]:req(set(a)=={'source','numstat_sha256'} and dig(a['source'],40) and dig(a['numstat_sha256'],64))
 req(len({a['source'] for a in q})==23 and q[-2]['source']==x['candidate_parent'] and q[-1]['source']==x['candidate_source'])
 d=x['approved_delta'];req(type(d)is list and len(d)==1 and {u['path'] for u in d}==PATHS and [u['path'] for u in d]==sorted(PATHS))
 for u in d:
  req(set(u)=={'path','before_blob','after_blob','before_sha256','after_sha256','additions','deletions','patch_sha256'})
  req(all(dig(u[k],40 if 'blob' in k else 64) for k in ('before_blob','after_blob','before_sha256','after_sha256','patch_sha256')) and u['before_blob']!=u['after_blob'] and u['before_sha256']!=u['after_sha256'])
  req(all(type(u[k])is int and 0<=u[k]<=32 for k in ('additions','deletions')) and u['additions']+u['deletions']>0)
 for d in (x['prior_b18_digests'],x['prior_b19_digests'],x['prior_b20_digests']):req(set(d)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and all(dig(d[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')) and (d['canonical_count'],d['wire_count'])==(413,409))
 req(type(x['approved_insertion'])is dict and set(x['approved_insertion'])=={'bytes','lines','sha256'} and type(x['approved_insertion']['bytes'])is int and 1<=x['approved_insertion']['bytes']<=4096 and x['approved_insertion']['lines']==14 and dig(x['approved_insertion']['sha256'],64))
 validate_light_specs(x['approved_light_stops'])
 def mask(z):
  if isinstance(z,str):print('::add-mask::'+z,flush=True)
  elif isinstance(z,list):
   for a in z:mask(a)
  elif isinstance(z,dict):
   for k,a in z.items():
    if k not in ('path','approved_light_stops'):mask(a)
 mask(x)
 ev=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text());admit_actual_run(x,ev);prove_compiled_map({'compiled_map_provenance':x['prior_b18_map'],'suffix':'ez-b18-exact-compiled-map-20261230-r1','marker':b'run\n'});prove_compiled_map({'compiled_map_provenance':x['prior_b18_fresh_map'],'suffix':'ez-b18-fresh-dual-map-20261230-r1','marker':b'operation=one-shot-demo-preview\n'});prove_compiled_map({'compiled_map_provenance':x['prior_b19_r1_failure'],'suffix':'ez-b19-exact-compiled-map-20261230-r1','marker':b'run\n','outcomes':{'compile_a':'success','compile_b':'failure','verdict':'failure'}})
 prove_compiled_map({'compiled_map_provenance':x['prior_b19_map'],'suffix':'ez-b19-exact-compiled-map-20261230-r2','marker':b'run\n'})
 prove_prior_topbar_diagnostic_red(x)
 prove_compiled_map({'compiled_map_provenance':x['prior_b20_map'],'suffix':'ez-b20-exact-compiled-map-20261230-r1','marker':b'run\n'})
 prove_paired(x,'prior_b20_paired_fullband',True);prove_paired(x,'prior_b20_paired_s47',False)
 r=x['prior_b21_r1_failure'];req(type(r)is dict and set(r)=={'run_id','control','trigger','job_compile_a','job_compile_b','job_verdict'})
 req(all(type(r[k])is int and r[k]>0 for k in ('job_compile_a','job_compile_b','job_verdict')))
 prove_compiled_map({'compiled_map_provenance':{k:r[k] for k in ('run_id','control','trigger')},'suffix':'ez-b21-exact-compiled-map-20261231-r1','marker':b'run\n','outcomes':{'compile_a':'success','compile_b':'failure','verdict':'failure'},'job_ids':{k:r['job_'+k] for k in ('compile_a','compile_b','verdict')}})
 print('EZ_B21_PRIOR_R1_CONTROL_RED exact=1 no_vote_transfer=1 no_values=1',flush=True)
 c=x['approved_control'];t=x['approved_trigger'];req(git(CONTROL,'rev-parse','HEAD')==t and git(CONTROL,'show','-s','--format=%P',t)==c)
 req(git(CONTROL,'diff','--name-status','--no-renames',c,t)=='A\t'+MARKER and git(CONTROL,'show',t+':'+MARKER,raw=True)==b'run\n')
 put(INPUT,x);print('EZ_B21_MAP_ADMIT exact=1 no_values=1 production=0',flush=True)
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
 req(len(union.splitlines())==12 and h(union.encode())==x['union_numstat_sha256'] and git(src,'rev-list','--count',base+'..'+prev)=='22')
 with tempfile.TemporaryDirectory(prefix='ez-visual-reverse-',dir=P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*a,payload=None):
   p=subprocess.run(['git','-C',str(src),*a],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(p.returncode==0);return p.stdout
  idx('read-tree',prev)
  for left,right in reversed(list(zip(q,q[1:]))):
   a,b=left['source'],right['source'];diff=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,b);req(bool(diff))
   idx('apply','--cached','--reverse','--check','-',payload=diff);idx('apply','--cached','--reverse','-',payload=diff);req(not idx('diff','--cached','--no-ext-diff','--exit-code',a))
 print('EZ_VISUAL_SOURCE_CHAIN exact_hops=22 union12=1 reverse=1',flush=True)
def tree(p,ref):
 rows=git(p,'ls-tree','-r',ref).splitlines()
 return {line.split('\t',1)[1]:line.split('\t',1)[0] for line in rows}
def source_proof(x):
 src=W/'source';old=W/'before';prove(x);checkout(old,x['candidate_parent'])
 c=x['candidate_source'];b=x['candidate_parent'];req(git(src,'rev-parse',c+'^{tree}')==x['candidate_tree'] and git(src,'rev-parse',b+'^{tree}')==x['parent_tree'])
 t0=tree(src,b);t1=tree(src,c);req(set(t0)==set(t1) and {k for k in t0 if t0[k]!=t1[k]}==PATHS and len(t0)==1118 and len(t0)-1==1117)
 opts=('diff','--binary','--full-index','--no-ext-diff','--no-renames',b,c)
 req(h(git(src,*opts,raw=True))==x['hop_patch_sha256'])
 req(len(x['approved_delta'])==1)
 expected={'src/views/layout/MainBoard.vue':(14,0)}
 for u in x['approved_delta']:
  path=u['path'];req(path in PATHS and (u['additions'],u['deletions'])==expected[path])
  raw0=git(src,'show',b+':'+path,raw=True);raw1=git(src,'show',c+':'+path,raw=True)
  req(h(raw0)==u['before_sha256'] and h(raw1)==u['after_sha256'] and git(src,'rev-parse',b+':'+path)==u['before_blob'] and git(src,'rev-parse',c+':'+path)==u['after_blob'])
  req((old/path).read_bytes()==raw0 and (src/path).read_bytes()==raw1 and h(git(src,*opts,'--',path,raw=True))==u['patch_sha256'])
  start=raw0.index(b'/* Mobile iOS only:');end=raw0.index(b'\n  }\n}',start)+1
  spec=x['approved_insertion'];inserted=raw1[end:end+spec['bytes']]
  req(len(inserted)==spec['bytes'] and inserted.count(b'\n')==spec['lines'] and h(inserted)==spec['sha256'] and raw1==raw0[:end]+inserted+raw0[end:])
  req(raw1[:end]+raw1[end+len(inserted):]==raw0)
  rr=list(css_rules(inserted));req(len(rr)==1)
  aa,bb,cc,dd,ctx=rr[0];req(not ctx and {selector_key(inserted[u:v]) for u,v in selector_spans(inserted,aa,bb)}=={TOP+b'>b'} and light_gradient_exact(rule_decl(inserted,cc,dd),x['approved_light_stops']))
 req(set(git(src,'diff','--numstat','--no-renames',b,c).splitlines())=={str(a)+'\t'+str(d)+'\t'+p for p,(a,d) in expected.items()})
 req(git(src,'show','-s','--format=%P',c)==b)
 req(git(src,'show',b+':public/css/hark-ios-fade.css',raw=True)==git(src,'show',c+':public/css/hark-ios-fade.css',raw=True))
 fade=git(src,'show',c+':public/css/hark-ios-fade.css',raw=True);req(not re.search(rb'-webkit-backdrop-filter\s*:',fade) and b'transparent 88%' in fade)
 for ref in (b,c):
  req(git(src,'show',ref+':src/main.js',raw=True).count(b"await import('./appInit.js');")==1)
  req(git(src,'show',ref+':src/appInit.js',raw=True).count(b"import './assets/styles/index.scss';")==1)
  req(git(src,'show',ref+':src/assets/styles/index.scss',raw=True).count(b'@include meta.load-css("./components/winter-snow");')==1)
 # The global style entry and all other source files are unchanged; exact source inverse already proved above.
 print('EZ_B21_SOURCE exact1_patch=1 full_reverse_chain22=1 union12=1 unchanged1117=1 global_entry_graph=1 no_values=1',flush=True)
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
 shutil.rmtree(raw);print('EZ_B21_MAP_BUILD phase='+tag+' canonical413=1 wire409=1 excluded4=1 tutorials107=1 pointer_exact=1 no_values=1',flush=True)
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
# Only the four approved new rules can disappear in the exact CSS inverse.
SUPPORT_M=b'@supports(-webkit-touch-callout:none)'
MOBILE=b'@media(max-width:768px)'
REDUCE_M=b'@media(prefers-reduced-motion:reduce)'
BOTH_M=b'@media(max-width:768px)and(prefers-reduced-motion:reduce)'
BOTH_M_R=b'@media(prefers-reduced-motion:reduce)and(max-width:768px)'
TOP=b'.main-board.hark-sky .hark-ios-fade-top'
MRES=b'.main-board .dashboard-container.winter-own-card-mobile-reserve'
TOP_TINT={TOP+b'>b',b'.dark-theme '+TOP+b'>b'}
def mobile_ctx(ctx,red=False):
 ctx=context_key(ctx)
 if not red:return ctx in ((SUPPORT_M,MOBILE),(MOBILE,SUPPORT_M))
 return ctx in ((SUPPORT_M,MOBILE,REDUCE_M),(SUPPORT_M,BOTH_M),(SUPPORT_M,BOTH_M_R),(BOTH_M,SUPPORT_M),(BOTH_M_R,SUPPORT_M),(MOBILE,SUPPORT_M,REDUCE_M),(MOBILE,REDUCE_M,SUPPORT_M),(SUPPORT_M,REDUCE_M,MOBILE))
def gradient_exact(decl,tail=(37,40)):
 if not decl.startswith(b'background:linear-gradient(') or not decl.endswith(b')'):return False
 z=decl[len(b'background:linear-gradient('):-1];parts=[];start=0
 for i,c in plain_scan(z,0,len(z)):
  if c==b',':parts.append(z[start:i]);start=i+1
 parts.append(z[start:])
 if not parts or parts[0] not in (b'tobottom',b'180deg'):return False
 rgb=b'var(--hark-top-tint-rgb)'
 sf=b'var(--hark-top-tint-safe)'
 specs=[(b'1',None),(b'1',4),(b'.965',9),(b'.82',15),(b'.52',24),(b'var(--hark-top-tint-alpha-57)',32),(b'var(--hark-top-tint-alpha-66)',tail[0]),(b'0',tail[1]),(b'0',100)]
 def choices(a,stop):
  if stop is None:pos={b'0px',b'0'}
  elif stop==100:pos={b'100%'}
  else:pos={b'calc('+sf+b'+'+str(stop).encode()+b'px)'}
  alpha={a}
  if a.startswith(b'.'):alpha.add(b'0'+a)
  colors={b'rgba('+rgb+b','+v+b')' for v in alpha}|{b'rgb('+rgb+b'/'+v+b')' for v in alpha}
  if a==b'1':colors.add(b'rgb('+rgb+b')')
  return colors,pos
 opts=[choices(*v) for v in specs]
 # The existing published minified parent combines adjacent equal colors
 # into a two-position stop. Accept only the two exact plateaus already in
 # the approved gradient, never interpolation/order/value changes.
 i=0;j=1
 while i<len(opts) and j<len(parts):
  colors,pos=opts[i];part=parts[j]
  if i in (0,7):
   c2,p2=opts[i+1]
   if any(part==c+p+q for c in colors&c2 for p in pos for q in p2):
    i+=2;j+=1;continue
  if not any(part==c+p for c in colors for p in pos):return False
  i+=1;j+=1
 return i==len(opts) and j==len(parts)
def target_rule(raw,a,b,c,d,ctx,diag=None):
 keys={selector_key(raw[u:v]) for u,v in selector_spans(raw,a,b)}
 decl=rule_decl(raw,c,d)
 def record(name,selector_ok,ctx_ok,decl_ok):
  if diag is not None:
   diag[name+'_seen']+=1
   diag[name+'_selector']+=int(selector_ok)
   diag[name+'_context']+=int(ctx_ok)
   diag[name+'_decl']+=int(decl_ok)
   diag[name+'_accepted']+=int(selector_ok and ctx_ok and decl_ok)
  return name if selector_ok and ctx_ok and decl_ok else None
 if TOP in keys and b'height:' in decl:
  return record('height',keys=={TOP},mobile_ctx(ctx),decl in (b'height:calc(46px+env(safe-area-inset-top,0px))',b'height:calc(46px+env(safe-area-inset-top,0))'))
 if keys&TOP_TINT and b'background:' in decl:
  return record('tint',keys==TOP_TINT,mobile_ctx(ctx),gradient_exact(decl))
 if MRES in keys:
  if b'padding-top:' in decl:return record('padding',keys=={MRES},mobile_ctx(ctx),decl==b'padding-top:45px')
  if b'transition-property:' in decl:return record('reduced',keys=={MRES},mobile_ctx(ctx,True),decl==b'transition-property:none!important')
  if diag is not None:diag['reserve_other']+=1
 return None
def strip_approved_css(raw,diag=None):
 hits=Counter()
 def walk(lo,hi,ctx):
  out=[];last=lo;count=0
  for a,b,c in nodes(raw,lo,hi):
   head=raw[a:b].strip();out.append(raw[last:a])
   if head.startswith((b'@supports',b'@media')):
    body,n=walk(b+1,c,ctx+(head,))
    if n:count+=n
    if body.strip() or not n:out.append(raw[a:b+1]+body+raw[c:c+1])
   elif not head.startswith(b'@'):
    t=target_rule(raw,a,b,b+1,c,ctx,diag)
    if t:hits[t]+=1;count+=1
    else:out.append(raw[a:c+1])
   else:out.append(raw[a:c+1])
   last=c+1
  out.append(raw[last:hi]);return b''.join(out),count
 result,_=walk(0,len(raw),());return result,hits
def tint_inverse(raw,tail,reverse=False):
 hits=0
 def walk(lo,hi,ctx):
  nonlocal hits
  out=[];last=lo
  for a,b,c in nodes(raw,lo,hi):
   head=raw[a:b].strip();out.append(raw[last:a]);part=raw[a:c+1]
   if head.startswith((b'@supports',b'@media')):
    part=raw[a:b+1]+walk(b+1,c,ctx+(head,))+raw[c:c+1]
   elif not head.startswith(b'@'):
    keys={selector_key(raw[u:v]) for u,v in selector_spans(raw,a,b)}
    decl=rule_decl(raw,b+1,c)
    if keys&TOP_TINT and mobile_ctx(ctx) and b'background:' in decl:
     req(keys==TOP_TINT and gradient_exact(decl,tail));hits+=1
     if reverse:
      req(tail==(36,39));body=raw[b+1:c]
      for src,dest in zip(tail,(37,40)):
       pat=rb'(calc\(\s*var\(--hark-top-tint-safe\)\s*\+\s*)'+str(src).encode()+rb'(px\s*\))'
       body,n=re.subn(pat,lambda m:m.group(1)+str(dest).encode()+m.group(2),body);req(n==1)
      part=raw[a:b+1]+body+raw[c:c+1]
      req(gradient_exact(rule_decl(part,part.index(b'{')+1,len(part)-1),(37,40)))
   out.append(part);last=c+1
  out.append(raw[last:hi]);return b''.join(out)
 return walk(0,len(raw),()),hits

def validate_light_specs(spec):
 req(type(spec)is list and len(spec)==9)
 for i,e in enumerate(spec):
  req(type(e)is dict and set(e)=={'rgb','alpha','stop'} and type(e['rgb'])is list and len(e['rgb'])==3 and all(type(v)is int and 0<=v<=255 for v in e['rgb']))
  req(type(e['alpha'])is str and re.fullmatch(r'(?:0|1|0?\.\d{1,3})',e['alpha']) and 0<=float(e['alpha'])<=1)
  req(e['stop']==[None,4,9,15,24,32,36,39,100][i])
 req(spec[0]=={'rgb':[63,111,166],'alpha':'1','stop':None} and spec[1]=={'rgb':[63,111,166],'alpha':'1','stop':4})
 req(all(float(spec[i]['alpha'])>=float(spec[i+1]['alpha']) for i in range(8)) and all(spec[i]['alpha']=='0' and spec[i]['rgb']==[63,111,166] for i in (7,8)))
def light_gradient_exact(decl,spec,compiled=False,report=None):
 validate_light_specs(spec)
 if report is not None:report.update(failure_index=0,kinds=[],shape='header',colorMatch=None,positionMatch=None)
 if not decl.startswith(b'background:linear-gradient(') or not decl.endswith(b')'):return False
 z=decl[len(b'background:linear-gradient('):-1];parts=[];start=0
 for i,c in plain_scan(z,0,len(z)):
  if c==b',':parts.append(z[start:i]);start=i+1
 parts.append(z[start:])
 if not parts or parts[0] not in (b'tobottom',b'180deg'):return False
 from decimal import Decimal,ROUND_HALF_UP
 sf=b'var(--hark-top-tint-safe)'
 def choices(e):
  rgb=b','.join(str(v).encode() for v in e['rgb']);a=Decimal(e['alpha']);st=e['stop']
  pos={b'0',b'0px'} if st is None else {b'100%'} if st==100 else {b'calc('+sf+b'+'+str(st).encode()+b'px)'}
  alpha=format(a.normalize(),'f').encode();alphas={alpha,e['alpha'].encode()}
  if alpha.startswith(b'0.'):alphas.add(alpha[1:])
  colors={b'rgba('+rgb+b','+v+b')' for v in alphas}|{b'rgb('+rgb+b','+v+b')' for v in alphas}
  rgbhex=bytes(''.join(format(v,'02x') for v in e['rgb']),'ascii')
  if a==1:
   colors|={b'rgb('+rgb+b')',b'#'+rgbhex}
   if all(v%17==0 for v in e['rgb']):colors.add(b'#'+rgbhex[::2])
  byte=a*255;quantized=set()
  if byte==byte.to_integral_value():
   hexa=bytes(format(int(byte),'02x'),'ascii');colors.add(b'#'+rgbhex+hexa)
   if all(v%17==0 for v in e['rgb']+[int(byte)]):colors.add(b'#'+(rgbhex+hexa)[::2])
  # Exact pinned esbuild 0.28.2 parseColorByte math.Round(alpha*255),
  # HexRGBA supported by every pinned cssTarget. No arbitrary tolerance.
  if compiled and byte!=byte.to_integral_value():
   v=int(byte.to_integral_value(rounding=ROUND_HALF_UP))
   hx=rgbhex+bytes(format(v,'02x'),'ascii');quantized.add(b'#'+hx)
   if all(n%17==0 for n in e['rgb']+[v]):quantized.add(b'#'+hx[::2])
  return colors,quantized,pos
 def kind(c,quantized):
  return 'hex_q8_pinned' if c in quantized else 'hex_exact' if c.startswith(b'#') else 'rgba_exact' if c.startswith(b'rgba(') else 'rgb_exact'
 opts=[choices(v) for v in spec];i=0;j=1
 if report is not None:report['shape']='stops'
 while i<len(opts) and j<len(parts):
  exact,quantized,pos=opts[i];colors=exact|quantized;part=parts[j]
  if i in (0,7):
   e2,q2,p2=opts[i+1]
   pair=next((c for c in sorted(colors&(e2|q2)) for p in sorted(pos) for q in sorted(p2) if part==c+p+q),None)
   if pair is not None:
    if report is not None:report['kinds'] += [kind(pair,quantized),kind(pair,q2)]
    i+=2;j+=1;continue
  hit=next((c for c in sorted(colors) for p in sorted(pos) if part==c+p),None)
  if hit is None:
   if report is not None:
    report['failure_index']=i+1
    # Projection only: distinguish an exact color from an exact position.
    # These predicates are never used to admit or normalize CSS.
    posatom=rb'(?:calc\(var\(--hark-top-tint-safe\)\+\d+(?:\.\d+)?px\)|\d+(?:\.\d+)?(?:px|%)|0)'
    posforms=set(pos)
    if i in (0,7):posforms|={p+q for p in pos for q in opts[i+1][2]}
    color_syntax=rb'(?:#(?:[0-9a-f]{3}|[0-9a-f]{4}|[0-9a-f]{6}|[0-9a-f]{8})|rgba?\([^()]+\))'
    report['colorMatch']=any(part.startswith(c) and re.fullmatch(posatom+rb'{1,2}',part[len(c):]) is not None for c in colors)
    report['positionMatch']=any(part.endswith(p) and re.fullmatch(color_syntax,part[:-len(p)]) is not None for p in posforms)
    report['kinds'].append('hex_other' if part.startswith(b'#') else 'rgba_other' if part.startswith(b'rgba(') else 'rgb_other' if part.startswith(b'rgb(') else 'other')
   return False
  if report is not None:report['kinds'].append(kind(hit,quantized))
  i+=1;j+=1
 ok=i==len(opts) and j==len(parts)
 if report is not None:
  report['failure_index']=0 if ok else min(i+1,10);report['shape']='exact' if ok else 'count'
  if ok:report['colorMatch']=report['positionMatch']=True
 return ok
def light_inverse(raw,spec):
 shared=0;new=0;shared_blocks=set()
 def walk(lo,hi,ctx):
  nonlocal shared,new
  out=[];last=lo
  for a,b,c in nodes(raw,lo,hi):
   head=raw[a:b].strip();out.append(raw[last:a]);part=raw[a:c+1]
   if head.startswith((b'@supports',b'@media')):
    part=raw[a:b+1]+walk(b+1,c,ctx+(head,))+raw[c:c+1]
   elif not head.startswith(b'@'):
    keys={selector_key(raw[u:v]) for u,v in selector_spans(raw,a,b)}
    decl=rule_decl(raw,b+1,c)
    if keys&TOP_TINT and mobile_ctx(ctx) and b'background:' in decl:
     if keys==TOP_TINT:
      req(gradient_exact(decl,(36,39)));shared+=1;shared_blocks.add(lo)
     else:
      diag={};order_ok=lo in shared_blocks;selector_ok=keys=={TOP+b'>b'};gradient_ok=light_gradient_exact(decl,spec,compiled=True,report=diag)
      print('EZ_B21_MAP_LIGHT_RULE '+json.dumps({'context_order':int(order_ok),'selector':int(selector_ok),'gradient':int(gradient_ok),**diag},separators=(',',':'))+' no_values=1',flush=True)
      req(order_ok and selector_ok and gradient_ok);new+=1;part=b''
   out.append(part);last=c+1
  out.append(raw[last:hi]);return b''.join(out)
 return walk(0,len(raw),()),shared,new

def scope_id(fileset,graph):
 # Find the real compiled scope shared by MainBoard's scoped root and content area,
 # independently of hashed CSS filenames. The source's keyframes share that scope.
 candidates=[]
 for k,raw in fileset.items():
  if not k.startswith('static/css/'):continue
  r=set(re.findall(rb'\.main-board\[data-v-([a-f0-9]{8})\]',raw))
  c=set(re.findall(rb'\.content-area\[data-v-([a-f0-9]{8})\]',raw))
  for id in r&c:
   if all(b'floatingBall'+str(i).encode()+b'-'+id in raw for i in (1,2,3)):candidates.append(id)
 req(len(set(candidates))==1)
 return candidates[0]
def scope_map(old_id,new_id):
 if old_id==new_id:return {}
 z={b'data-v-'+new_id:b'data-v-'+old_id}
 for i in (1,2,3):
  p=b'floatingBall'+str(i).encode()+b'-';z[p+new_id]=p+old_id
 return z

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
 

def is_module(id,target):
 return id==target or id.startswith(target+'?') or id.startswith('\x00'+target+'?')
WINTER='@root/src/components/common/WinterCardSnow.vue'
MAIN='@root/src/views/layout/MainBoard.vue'
STYLE='@root/src/assets/styles/index.scss'
def owner(graph,target):
 hits={name for name,row in graph.items() if any(is_module(id,target) for id in row['modules'])}
 req(len(hits)==1);return next(iter(hits))
def normalized_module(id,old_id,new_id):
 # Normalize the measured component scope only inside the approved MainBoard IDs.
 if old_id==new_id or not is_module(id,MAIN):return id
 return re.sub(r'(?<=[?&])(?:id|scoped)='+new_id.decode()+r'(?=&|$)',lambda m:m.group().replace(new_id.decode(),old_id.decode()),id)
def compiled_compare(before,after,g0,g1,light_specs):
 req(len(before)==len(after)==409)
 ga,gc=path_groups(before),path_groups(after)
 req(set(ga)==set(gc) and all(len(ga[k])==len(gc[k]) for k in ga))
 old={k:v.read_bytes() if isinstance(v,Path) else v for k,v in before.items()}
 new={k:v.read_bytes() if isinstance(v,Path) else v for k,v in after.items()}
 na,nc=name_map(old),name_map(new)
 old_w,new_w=owner(g0,WINTER),owner(g1,WINTER);old_m,new_m=owner(g0,MAIN),owner(g1,MAIN)
 req(path_key(old_w)==path_key(new_w) and path_key(old_m)==path_key(new_m) and (old_w==old_m)==(new_w==new_m))
 oid,nid=scope_id(old,g0),scope_id(new,g1);sm=scope_map(oid,nid)
 stripped={};old_found=0;found=0;new_shared=0;cssfiles=set()
 for k,raw in old.items():
  if k.startswith('static/css/'):
   unchanged,n,m=light_inverse(raw,light_specs);req(unchanged==raw and m==0);old_found+=n
 for k,raw in new.items():
  if k.startswith('static/css/'):
   raw,s,n=light_inverse(raw,light_specs);new_shared+=s;found+=n
   if n:cssfiles.add(k)
  norm=normal(raw,sm)
  if norm!=raw:req(k.startswith(('static/css/','static/js/')))
  stripped[k]=norm
 print('EZ_B21_MAP_LIGHT_COUNTS '+json.dumps({'parent_shared_exact':int(old_found==1),'candidate_shared_exact':int(new_shared==1),'singleton_present':int(found>0),'singleton_exact_count':int(found==1),'singleton_family_exact':int(len(cssfiles)==1)},separators=(',',':'))+' no_values=1',flush=True)
 req(old_found==new_shared==found==1 and len(cssfiles)==1)
 print('EZ_B21_MAP_TINT_COUNT prior_shared=1 candidate_shared=1 light_inverse1=1 css_families=1 no_values=1',flush=True)
 # A real bijection for all hashed paths. Duplicate family members are resolved
 # only by normalized full byte equality, never guessed order.
 pairs={}
 fixed={new_w:old_w,new_m:old_m}
 req(len(fixed)==len(set(fixed.values())))
 for group in ga:
  xs=list(ga[group]);ys=list(gc[group])
  for n,o in fixed.items():
   if n in ys or o in xs:req(n in ys and o in xs);pairs[n]=o;ys.remove(n);xs.remove(o)
  if len(xs)==1:req(len(ys)==1);pairs[ys[0]]=xs[0];continue
  if not xs:req(not ys);continue
  aa={h(normal(old[v],na)):v for v in xs};cc={h(normal(stripped[v],nc)):v for v in ys}
  req(len(aa)==len(xs)==len(cc)==len(ys) and set(aa)==set(cc));pairs.update({cc[v]:aa[v] for v in aa})
 req(len(pairs)==409 and len(set(pairs.values()))==409)
 changes=[(Path(k).name.encode(),Path(v).name.encode()) for k,v in pairs.items() if k!=v]
 repl=dict(changes);req(len(repl)==len(changes) and len(set(repl.values()))==len(repl))
 # The graph is actual Rollup output. Preserve membership, exports and edges;
 # only the approved MainBoard module can change metadata; winter and style stay exact.
 req(set(g0)=={pairs[k] for k in g1})
 changed_w=0;changed_m=0
 for k,row in g1.items():
  prev=g0[pairs[k]]
  for a in ('imports','dynamic'):
   req(sorted(pairs.get(v,v) for v in row[a])==sorted(prev[a]))
  mapped={normalized_module(id,oid,nid):v for id,v in row['modules'].items()}
  req(len(mapped)==len(row['modules']) and set(mapped)==set(prev['modules']))
  for id,v in mapped.items():
   u=prev['modules'][id]
   if is_module(id,WINTER):
    req(k==new_w and u==v)
   elif is_module(id,MAIN):
    req(k==new_m);changed_m+=int(u!=v)
    req(u['removed']==v['removed'] and u['renderedExports']==v['renderedExports'])
   else:req(u==v)
 req(changed_w==0)
 raw_changed=0;tuts=0;bad=Counter();winter_changed=False
 for k,v in pairs.items():
  kind='css' if k.startswith('static/css/') else 'js' if k.startswith('static/js/') else 'index' if k=='index.html' else 'other'
  raw_changed+=int(k!=v or new[k]!=old[v])
  same=(normal(stripped[k],repl)==old[v]) if kind!='other' else (k==v and new[k]==old[v])
  if k==new_w:winter_changed=not same
  if not same:bad[kind]+=1
  if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k):tuts+=1;req(k==v and new[k]==old[v])
 print('EZ_B21_MAP_CLASSIFICATION '+json.dumps({'approved_light_inverse1':int(found==1),'css_families':len(cssfiles),'measured_component_scope':1,'winter_owner_changed':int(winter_changed),'winter_modules':changed_w,'main_modules':changed_m,'unexplained':dict(bad),'raw_changed':raw_changed,'tutorials':tuts},separators=(',',':'))+' no_values=1',flush=True)
 req(not bad and not winter_changed and tuts==107 and raw_changed>0)
 print('EZ_B21_MAP_CLOSED all409_paired=1 noncode_exact=1 tutorials107_parent_exact=1 approved_light_inverse1=1 other_css_bytes_exact=1 normalized_refs_and_scope=1 source_inverse=1 actual_js_graph_owner=1 no_values=1',flush=True)
 return True

def selftest():
 # Synthetic parser checks only; no native/product vote.
 tint=b'background:linear-gradient(to bottom,rgba(var(--hark-top-tint-rgb),1) 0px,rgba(var(--hark-top-tint-rgb),1) calc(var(--hark-top-tint-safe) + 4px),rgba(var(--hark-top-tint-rgb),.965) calc(var(--hark-top-tint-safe) + 9px),rgba(var(--hark-top-tint-rgb),.82) calc(var(--hark-top-tint-safe) + 15px),rgba(var(--hark-top-tint-rgb),.52) calc(var(--hark-top-tint-safe) + 24px),rgba(var(--hark-top-tint-rgb),var(--hark-top-tint-alpha-57)) calc(var(--hark-top-tint-safe) + 32px),rgba(var(--hark-top-tint-rgb),var(--hark-top-tint-alpha-66)) calc(var(--hark-top-tint-safe) + 37px),rgba(var(--hark-top-tint-rgb),0) calc(var(--hark-top-tint-safe) + 40px),rgba(var(--hark-top-tint-rgb),0) 100%)'
 height=TOP+b'{height:calc(46px + env(safe-area-inset-top,0px))}'
 grad=b','.join(sorted(TOP_TINT))+b'{'+tint+b'}'
 pad=MRES+b'{padding-top:45px}';red=MRES+b'{transition-property:none!important}'
 old=b'.unchanged{color:red}'
 fixture=old+SUPPORT_M+b'{'+MOBILE+b'{'+height+grad+pad+REDUCE_M+b'{'+red+b'}}}'
 a,c=strip_approved_css(fixture);req(a==old and c==Counter({'height':1,'tint':1,'padding':1,'reduced':1}))
 combined=old+SUPPORT_M+b'{'+MOBILE+b'{'+height+grad+pad+b'}'+BOTH_M+b'{'+red+b'}}'
 a,c=strip_approved_css(combined);req(a==old and c==Counter({'height':1,'tint':1,'padding':1,'reduced':1}))

 # Exact two-position plateau spelling witnessed in the published parent.
 compressed=fixture.replace(b'rgba(var(--hark-top-tint-rgb),1) 0px,rgba(var(--hark-top-tint-rgb),1) calc(var(--hark-top-tint-safe) + 4px)',b'rgba(var(--hark-top-tint-rgb),1) 0px calc(var(--hark-top-tint-safe) + 4px)').replace(b'rgba(var(--hark-top-tint-rgb),0) calc(var(--hark-top-tint-safe) + 40px),rgba(var(--hark-top-tint-rgb),0) 100%',b'rgba(var(--hark-top-tint-rgb),0) calc(var(--hark-top-tint-safe) + 40px) 100%')
 a,c=strip_approved_css(compressed);req(a==old and c==Counter({'height':1,'tint':1,'padding':1,'reduced':1}))
 a,c=strip_approved_css(combined.replace(BOTH_M,BOTH_M_R));req(a==old and c==Counter({'height':1,'tint':1,'padding':1,'reduced':1}))
 for wrong in (compressed.replace(b'4px)',b'5px)',1),compressed.replace(b'40px)',b'44px)',1),compressed.replace(b'100%',b'99%',1)):
  a,c=strip_approved_css(wrong);req(a!=old or sum(c.values())!=4)

 for wrong in (fixture.replace(b'45px',b'21px'),fixture.replace(b'46px',b'44px'),fixture.replace(b'40px)',b'44px)'),fixture.replace(SUPPORT_M,b'@supports(display:grid)'),fixture+b'.foreign{color:blue}',fixture.replace(b'none!important',b'all!important')):
  a,c=strip_approved_css(wrong);req(a!=old or sum(c.values())!=4)
 for base in (fixture,compressed,combined):
  orig,n=tint_inverse(base,(37,40));req(orig==base and n==1)
  cand=base.replace(b'+ 37px)',b'+ 36px)').replace(b'+ 40px)',b'+ 39px)')
  restored,n=tint_inverse(cand,(36,39),True);req(restored==base and n==1)
  for bad in (cand.replace(b'36px)',b'35px)'),cand.replace(b'39px)',b'40px)'),cand.replace(b'.965',b'.964'),cand.replace(b'100%',b'99%',1)):
   try:tint_inverse(bad,(36,39),True)
   except RuntimeError:pass
   else:req(False)
  foreign=cand+b'.foreign{color:red}';restored,n=tint_inverse(foreign,(36,39),True);req(n==1 and restored!=base)
 # Synthetic light gradient parameters, distinct from private candidate scope.
 spec=[{'rgb':[63,111,166],'alpha':'1','stop':None},{'rgb':[63,111,166],'alpha':'1','stop':4}]+[{'rgb':[64,112,167],'alpha':a,'stop':p} for a,p in (('.9',9),('.8',15),('.5',24),('.2',32),('.05',36))]+[{'rgb':[63,111,166],'alpha':'0','stop':39},{'rgb':[63,111,166],'alpha':'0','stop':100}]
 def spell(e):
  p=e['stop'];pos=b'0px' if p is None else b'100%' if p==100 else b'calc(var(--hark-top-tint-safe) + '+str(p).encode()+b'px)'
  return b'rgba('+b','.join(str(i).encode() for i in e['rgb'])+b','+e['alpha'].encode()+b') '+pos
 light=TOP+b'>b{background:linear-gradient(to bottom,'+b','.join(spell(e) for e in spec)+b')}'
 base=SUPPORT_M+b'{'+MOBILE+b'{'+grad.replace(b'+ 37px)',b'+ 36px)').replace(b'+ 40px)',b'+ 39px)')+b'}}'
 raw=base[:-2]+light+base[-2:];restored,s,n=light_inverse(raw,spec);req(restored==base and s==n==1)
 restored,s,n=light_inverse(base,spec);req(restored==base and s==1 and n==0)
 for bad in (raw.replace(b'.9)',b'.91)'),raw.replace(b'64,112,167',b'64,113,167',1),raw.replace(b'39px)',b'40px)',1)):
  try:light_inverse(bad,spec)
  except RuntimeError:pass
  else:req(False)
 foreign=raw+b'.foreign{color:blue}';restored,s,n=light_inverse(foreign,spec);req(restored!=base and s==n==1)
 block=SUPPORT_M+b'{'+MOBILE+b'{'
 for bad in (block+light+base[len(block):],base+block+light+b'}}',block+light+b'}}'):
  try:light_inverse(bad,spec)
  except RuntimeError:pass
  else:req(False)
 # Source exact decimal remains a distinct proof from deterministic compiled hex.
 rounded=raw.replace(b'rgba(64,112,167,.9)',b'#4070a7e6')
 restore,s,n=light_inverse(rounded,spec);req(restore==base and s==n==1)
 for bad in (rounded.replace(b'#4070a7e6',b'#4070a7e5'),raw.replace(b'rgba(63,111,166,0)',b'transparent')):
  try:light_inverse(bad,spec)
  except RuntimeError:pass
  else:req(False)
 print('B21_STATIC_SYNTHETIC exact_original_shared_and_light_inverse=1 negative_stops=1 unrelated_bytes_fail=1 pinned_q8_exact=1 zero_rgb_exact=1')

def prepare():
 x=read();req(source_proof(x));before=P/'exact-map-before-wire';after=P/'exact-map-after-wire'
 if LANE=='compile_a':
  a,ex0=build(W/'before',before,x['candidate_parent'],'parent')
  b,ex1=build(W/'source',after,x['candidate_source'],'candidate')
 else:
  req(LANE=='compile_b')
  a,ex0,g0=graph_build(W/'before',before,x['candidate_parent'],'parent')
  b,ex1,g1=graph_build(W/'source',after,x['candidate_source'],'candidate')
 req(a==x['prior_b20_digests']);print('EZ_B21_MAP_PARENT exact_pinned_B20_four=1 no_values=1',flush=True)
 req(ex0==ex1)
 if LANE=='compile_b':
  req(compiled_compare(files(before),files(after),g0,g1,x['approved_light_stops']))
  print('EZ_B21_MAP_GRAPH_LANE parent413=1 candidate413=1 local_only=1 no_values=1',flush=True)
 else:print('EZ_B21_MAP_NORMAL_LANE parent413=1 candidate413=1 no_graph_plugin=1 no_values=1',flush=True)
 for k in ('canonical','wire','index1','index2'):req(dig(b[k],40 if k=='index1' else 64))
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:
  for k in ('canonical','wire','index1','index2'):f.write(k+'='+b[k]+'\n')
 print('EZ_B21_MAP_COMPILE_EXACT candidate413=1 wire409=1 source_inverse=1 lane='+LANE+' native_vote=0 production=0 no_values=1',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','selftest'));{'admit':admit,'prepare':prepare,'selftest':selftest}[sys.argv[1]]()
 except Exception as e:
  import traceback
  for row in traceback.extract_tb(e.__traceback__)[-4:]:print('EZ_B21_MAP_FAILURE function='+row.name+' line='+str(row.lineno)+' no_values=1',flush=True)
  print('EZ_B21_MAP_BLOCK stage='+sys.argv[1]+' class='+type(e).__name__+' no_values=1 production=0',flush=True);raise SystemExit(78)
