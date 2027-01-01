"""B21 original four-arm geometry; historical B6 and fixed B18 distinct from fresh local B21 candidate. Draft; unbound proof fails closed."""
import hashlib,importlib.util,os,re,json,sys,shutil,subprocess,urllib.request,urllib.parse,urllib.error
from pathlib import Path
W=Path(os.environ['GITHUB_WORKSPACE']);C=W/'control';S=W/'strict-reference';HERE=C/'ci/review/theme-wk-cold'
STRICT_REF='c9f07209709926cf7df9c73652a810dbd74a1751'
STRICT_FILE='ci/ez-demo-direct-geometry-snowcap-v3-b6-geometry-r8.py'
STRICT_SHA='bfc8af603ceb3743eb377c2c62fef11edd4e5544d3ca46e9725ec7d183728263'
FUTURE_BRANCH='refs/heads/ci/ez-demo-b21-geometry-four-20270101-r1'
FUTURE_MARKER='ci/ez-demo-b21-geometry-four-20270101-r1.request'
ARM=os.environ.get('DUAL_ARM')
spec=importlib.util.spec_from_file_location('strict_native',S/STRICT_FILE)
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
BASE_D=b.D;BASE_P=b.P
def req(v):
 if not v:raise RuntimeError()
def readsha(p,want):
 req(p.is_file() and not p.is_symlink() and b.H(p.read_bytes())==want)
def public_reference():
 req(b.git(S,'rev-parse','HEAD')==STRICT_REF and not b.git(S,'status','--porcelain'))
 readsha(S/STRICT_FILE,STRICT_SHA)
def current_run(scope):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER']
 branch=FUTURE_BRANCH.removeprefix('refs/heads/');path='.github/workflows/ez-demo-b21-geometry-four-20270101-r1.yml'
 req(e['GITHUB_WORKFLOW_REF']==repo+'/'+path+'@'+FUTURE_BRANCH and e['GITHUB_RUN_ATTEMPT']=='1')
 token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kw):raise RuntimeError()
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def get(suffix):
  r=urllib.request.Request('https://api.github.com/repos/'+repo+suffix,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-dual-cold-admission'},method='GET')
  with op.open(r,timeout=15) as f:
   z=f.read(2*1024*1024+1);req(f.status==200 and len(z)<=2*1024*1024);return json.loads(z,object_pairs_hook=b.uniq)
 run=int(e['GITHUB_RUN_ID']);head=scope['approved_trigger']
 def exact(q):
  req(q['id']==run and q['head_sha']==head and q['head_branch']==branch and q['run_attempt']==1 and q['event']=='push' and q['path'].split('@')[0]==path and q['repository']['full_name']==repo and q['head_repository']['full_name']==repo and q['actor']['login']==owner and q['triggering_actor']['login']==owner and type(q['workflow_id']) is int and q['workflow_id']>0 and q['conclusion'] is None and q['status'] in ('queued','requested','pending','in_progress'))
 for k in range(6):
  try:
   q=get('/actions/runs/'+str(run));exact(q)
   z=get('/actions/runs?'+urllib.parse.urlencode({'head_sha':head,'per_page':100}));req(0<=z['total_count']<=1 and len(z['workflow_runs'])==z['total_count'])
   if z['total_count']==1:
    v=z['workflow_runs'][0];exact(v);req(v['workflow_id']==q['workflow_id'])
    w=get('/actions/workflows/'+str(q['workflow_id']));req(w['id']==q['workflow_id'] and w['path']==path)
    if q['status']==v['status']=='in_progress':
     print('EZ_DUAL_COLD_RUN exact_owner=1 unique_head=1 attempt=1 readonly=1 production=0',flush=True);return
  except urllib.error.HTTPError as ex:
   if ex.code not in (404,500,502,503,504):raise
  except (TimeoutError,urllib.error.URLError):pass
  if k<5:__import__('time').sleep(3*(k+1))
 raise RuntimeError()
def proof_run(scope,run_key,trigger_key,branch,path,conclusion,jobs):
 token=os.environ['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kw):raise RuntimeError()
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 repo=os.environ['GITHUB_REPOSITORY'];run=int(scope[run_key])
 def get(suffix):
  q=urllib.request.Request('https://api.github.com/repos/'+repo+suffix,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-ordinary-cold-proof'},method='GET')
  with opener.open(q,timeout=30) as r:
   raw=r.read(4*1024*1024+1);req(r.status==200 and len(raw)<=4*1024*1024);return json.loads(raw,object_pairs_hook=b.uniq)
 q=get('/actions/runs/'+str(run))
 req(q['id']==run and q['run_attempt']==1 and q['head_sha']==scope[trigger_key] and q['head_branch']==branch and q['event']=='push' and q['status']=='completed' and q['conclusion']==conclusion and q['path'].split('@')[0]==path and q['repository']['full_name']==repo and q['head_repository']['full_name']==repo and q['actor']['login']==os.environ['GITHUB_REPOSITORY_OWNER'] and q['triggering_actor']['login']==os.environ['GITHUB_REPOSITORY_OWNER'])
 z=get('/actions/runs/'+str(run)+'/jobs?filter=all&per_page=100')
 req(z['total_count']==len(jobs)==len(z['jobs']) and {i['name']:i['conclusion'] for i in z['jobs']}==jobs and all(i['status']=='completed' and i['run_id']==run for i in z['jobs']))
FIELDS='approved_control approved_trigger source_repository candidate_source candidate_tree candidate_parent index_sha1 index_sha256 canonical_sha256 wire_sha256 fresh_b21_map_run fresh_b21_map_trigger geometry_old_dist geometry_old_source geometry_old_index geometry_old_manifest geometry_old_wire proof_ref historical_ref historical_fixture_sha256 git_preview_admission_json git_preview_admission_sha256'.split()
def admit():
 public_reference()
 req(ARM=='strict' and b.LANE=='candidate' and (b.ENGINE,b.MODE) in (('chromium','normal'),('chromium','cold-reduced'),('webkit','normal'),('webkit','cold-reduced')))
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.uniq)
 req(set(x)==set(FIELDS) and all(type(v)is str for v in x.values()))
 for k,v in x.items():
  if k=='git_preview_admission_json':req(len(v)<=4096)
  elif k=='source_repository':req(re.fullmatch('[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',v) and v.split('/')[0]==os.environ['GITHUB_REPOSITORY_OWNER'] and v!=os.environ['GITHUB_REPOSITORY'])
  elif k.endswith('_run'):req(re.fullmatch('[1-9][0-9]{0,18}',v))
  elif k.endswith('_sha256') or k in ('geometry_old_index','geometry_old_manifest','geometry_old_wire'):req(re.fullmatch('[a-f0-9]{64}',v))
  else:req(re.fullmatch('[a-f0-9]{40}',v))
 b.masked(x)
 e=b.read(Path(os.environ['GITHUB_EVENT_PATH']))
 req(os.environ['GITHUB_RUN_ATTEMPT']==os.environ['GITHUB_RUN_NUMBER']=='1' and os.environ['GITHUB_EVENT_NAME']=='push' and os.environ['RUNNER_ENVIRONMENT']=='github-hosted')
 req(os.environ['GITHUB_ACTOR']==os.environ['GITHUB_REPOSITORY_OWNER'] and os.environ['GITHUB_TRIGGERING_ACTOR']==os.environ['GITHUB_REPOSITORY_OWNER'])
 req(e['repository']['full_name']==os.environ['GITHUB_REPOSITORY'] and os.environ['GITHUB_REF']==FUTURE_BRANCH and e['before']==x['approved_control']==os.environ['APPROVED_CONTROL'] and not e['created'] and not e['forced'] and e['after']==x['approved_trigger']==os.environ['APPROVED_TRIGGER']==os.environ['GITHUB_SHA'])
 req(b.git(C,'rev-parse','HEAD')==x['approved_trigger'] and b.git(C,'show','-s','--format=%P','HEAD')==x['approved_control'])
 req(b.git(C,'diff','--name-status',x['approved_control'],'HEAD')=='A\t'+FUTURE_MARKER and (C/FUTURE_MARKER).read_bytes()==b'operation=one-shot-demo-geometry-readonly\n')
 current_run(x)
 proof_run(x,'fresh_b21_map_run','fresh_b21_map_trigger','ci/ez-b21-exact-compiled-map-20261231-r2','.github/workflows/ez-b21-exact-compiled-map-20261231-r2.yml','success',{'compile_a':'success','compile_b':'success','verdict':'success'})
 v=x['git_preview_admission_json'];r=json.loads(v,object_pairs_hook=b.uniq)
 req(v==json.dumps(r,sort_keys=True,ensure_ascii=True,separators=(',',':')) and b.H(v.encode('ascii'))==x['git_preview_admission_sha256'])
 req(set(r)==set('kind candidate deployment_id immutable_host project_id team_id source target state branch_alias raw_index_bytes raw_index_sha256 tutorial_count tutorial_bytes tutorial_mismatches dual_run_id dual_jobs_passed dual_jobs_total canonical_count wire_count canonical_sha256 wire_sha256 index1_sha1 index2_sha256 remote_tree_verified raw_index_observed_beijing tutorial_observed_beijing deployment_readback_beijing user_admission_approval'.split()))
 req(r['kind']=='git_preview_user_approved_admission' and r['candidate']==x['candidate_source'] and r['source']=='git' and r['target'] is None and r['state']=='READY')
 req(re.fullmatch('dpl_[A-Za-z0-9]+',r['deployment_id']) and re.fullmatch('prj_[A-Za-z0-9]+',r['project_id']) and re.fullmatch('team_[A-Za-z0-9]+',r['team_id']) and all(re.fullmatch('[a-z0-9-]+[.]vercel[.]app',r[k]) for k in ('immutable_host','branch_alias')))
 req(r['raw_index_bytes']==6407 and r['raw_index_sha256']==x['index_sha256'] and r['tutorial_count']==107 and r['tutorial_bytes']==7940954 and r['tutorial_mismatches']==0)
 req(r['dual_run_id']==int(x['fresh_b21_map_run']) and r['dual_jobs_passed']==r['dual_jobs_total']==3 and r['canonical_count']==413 and r['wire_count']==409)
 req(r['canonical_sha256']==x['canonical_sha256'] and r['wire_sha256']==x['wire_sha256'] and r['index1_sha1']==x['index_sha1'] and r['index2_sha256']==x['index_sha256'] and r['remote_tree_verified'] is False)
 req(all(type(r[k]) is str and 0<len(r[k])<=64 for k in ('raw_index_observed_beijing','tutorial_observed_beijing','deployment_readback_beijing')) and re.fullmatch('Sentinel_[a-f0-9]{32}',r['user_admission_approval']))
 BASE_D.mkdir(mode=0o700);b.put(b.cfg,x);b.put(BASE_D/'theme-extra.json',{'b21_source':x['candidate_source'],'b21_index_sha256':x['index_sha256']})
 print('EZ_GEOMETRY_GIT_PREVIEW_ADMISSION external_pre=1 source_receipt=1 remote_files_complete=0 remote_enumeration_exception=1 prior_stage_vote=0 historical_repeat_not_run=1 production=0',flush=True)
def prepare():
 public_reference();b.C=S;x=b.cfgread();old=b.R/'.geom-prior-dist/dist';historic=b.R/'.ez-period-historic';proof=b.R/'.geom-proof';src=b.R/'.b21-candidate'
 b.req(b.git(b.R,'rev-parse','HEAD')=='ab5c09d7b85709d64a33d937cdacc6100909954f' and not b.git(b.R,'status','--porcelain','--untracked-files=no'))
 for p,ref,label in [(old.parent,x['geometry_old_dist'],'old-dist'),(proof,x['proof_ref'],'proof'),(historic,x['historical_ref'],'historic'),(src,x['candidate_source'],'candidate')]:b.checkrepo(p,ref,label)
 req(b.git(src,'rev-parse','HEAD^{tree}')==x['candidate_tree'] and b.git(src,'show','-s','--format=%P','HEAD')==x['candidate_parent'])
 b.render(x)
 req((old/'SOURCE_COMMIT').read_text().strip()==x['geometry_old_source'] and (old/'BUILD_RUN_ID').read_text().strip()=='51944505187')
 b.capt(['python3','ci/hark-geometry-prior-proof.py',str(old),str(proof/'FILE_SHA256SUMS'),'stamped'],'oldproof')
 a=b.maps(old);req({'SOURCE_COMMIT','BUILD_RUN_ID','SMOKE_RESULT.txt'}.issubset(a));a={k:p for k,p in a.items() if k not in ('SOURCE_COMMIT','BUILD_RUN_ID','SMOKE_RESULT.txt')}
 req(len(a)==413 and b.canonical(a)==x['geometry_old_manifest'] and b.H(a['index.html'].read_bytes())==x['geometry_old_index'] and b.wire(a)==x['geometry_old_wire'])
 f=historic/'harness/notice-fixture.readonly';req(f.is_file() and not f.is_symlink() and b.H(f.read_bytes())==x['historical_fixture_sha256'])
 dest=BASE_P/'notice-deploy-workflow.yml';req(not dest.exists());shutil.copyfile(f,dest);dest.chmod(0o600)
 out=BASE_P/'shop-period-after';req(not out.exists());home=BASE_D/'b21-home';home.mkdir(mode=0o700);env=b.envsafe();env['HOME']=str(home);env['npm_config_cache']=str(BASE_D/'b21-cache')
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'b21-npm',src,env,480)
 b.capt(['npm','run','build','--','--outDir',str(out)],'b21-build',src,env,480)
 c=b.maps(out);req(len(c)==413 and {k for k in c if b.blocked(k)}==b.EXCLUDED and all(a[k].read_bytes()==c[k].read_bytes() for k in b.EXCLUDED))
 tutorials=[k for k in c if re.fullmatch(r'theme/metron/img/tutorial/[^/]+[.]webp',k)];req(len(tutorials)==107 and all(k in a and a[k].read_bytes()==c[k].read_bytes()==(src/'public'/k).read_bytes() and c[k].read_bytes()[:4]==b'RIFF' and c[k].read_bytes()[8:12]==b'WEBP' for k in tutorials))
 f=b.read(b.R/'ci/hark-doc-carousel-fixture-r4.json');assets=f['assets'];req(len(assets)==18 and len({v['path'] for v in assets})==18)
 for o in assets:
  k=o['path'].lstrip('/');req(k in a and k in c)
  for t in (a,c):
   raw=t[k].read_bytes();req(raw[:4]==b'RIFF' and raw[8:12]==b'WEBP' and len(raw)==o['size'] and b.S(b'blob '+str(len(raw)).encode()+b'\0'+raw)==o['git'])
 rows=[[k,b.H(v.read_bytes()),v.stat().st_size] for k,v in sorted(c.items())]
 req(b.wire(c)==x['wire_sha256'] and b.H(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==x['canonical_sha256'] and b.S(c['index.html'].read_bytes())==x['index_sha1'] and b.H(c['index.html'].read_bytes())==x['index_sha256'])
 m=b.canonical(c);req(m!=x['geometry_old_manifest']);b.put(BASE_D/'candidate.json',{'manifest':m,'index':x['index_sha256'],'wire':x['wire_sha256']})
 shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(BASE_D/'b21-cache',ignore_errors=True)
 print('EZ_GEOMETRY_B21_FRESH_LOCAL exact413=1 wire409=1 tutorial107=1 exact_independent_digest4=1 historical_comparator_exact=1 historical_fixture_exact=1 source_removed=1 production=0',flush=True)
# Read already-produced host diagnostics only after native measurement terminates.
# No new scheduler calls, browser hooks, product warmup or witness changes.
def project_existing_host(p):
 import math
 if not p.is_file() or p.is_symlink() or p.stat().st_size>8*1024*1024:
  print('EZ_WK_HOST_PROJECTION_UNAVAILABLE reason=missing_or_size observational_only=1',flush=True);return
 lines=p.read_text(errors='replace').splitlines()
 def emit(kind,v):print('EZ_WK_HOST_'+kind+' '+json.dumps(dict(v,observational_only=True,strict_gate_vote=False),separators=(',',':'),sort_keys=True,allow_nan=False),flush=True)
 def exact(v,keys):req(type(v)is dict and set(v)==set(keys.split()));return v
 def num(v,limit=10**18):req(type(v) in (int,float) and math.isfinite(v) and 0<=v<=limit);return v
 def uint(v,limit=10**18):req(type(v)is int);return num(v,limit)
 def nums(v,keys,limit=10**18):return {k:num(x,limit) for k,x in exact(v,keys).items()}
 def tagged(tag):
  return [json.loads(l[len(tag)+1:],object_pairs_hook=b.uniq) for l in lines if l.startswith(tag+' ')]
 def host_ready():
  heads=tagged('HARK_HOST_READY');samples=tagged('HARK_HOST_READY_SAMPLE')
  req(1<=len(heads)<=2 and len(samples)<=18)
  for q in heads+samples:
   req(q.get('scope')=='geometry' and q.get('lane')=='candidate' and q.get('mode')==b.MODE);num(q.get('elapsed_s'),120)
  x=exact(heads[0],'scope lane mode elapsed_s result fixed_wait_s interval_s max_s threshold consecutive')
  req(x['result']=='begin' and (x['fixed_wait_s'],x['interval_s'],x['max_s'],x['consecutive'])==(30,5,90,3) and x['threshold']=={'cpu':10,'io':5,'memory':0.1})
  rows=[]
  for i,q in enumerate(samples,1):
   exact(q,'scope lane mode elapsed_s ordinal interval_s delta_us stall_pct avg10 throttle_delta valid streak')
   req(q['ordinal']==i and type(q['valid'])is bool);uint(q['streak'],18)
   rows.append({'ordinal':i,'interval_s':num(q['interval_s'],120),'stall_pct':nums(q['stall_pct'],'cpu io memory',100),'avg10':nums(q['avg10'],'cpu io memory',100),'throttle_delta':nums(q['throttle_delta'],'nr_throttled throttled_usec'),'valid':q['valid'],'streak':q['streak']});nums(q['delta_us'],'cpu io memory')
  terminal='incomplete'
  if len(heads)==2:
   v=heads[1];terminal=v.get('result')
   if terminal=='pass':exact(v,'scope lane mode elapsed_s result samples streak prebrowser');req(v['samples']==len(rows) and v['streak']==3 and v['prebrowser']==1)
   else:
    exact(v,'scope lane mode elapsed_s result reason');req(terminal=='fail' and v['reason'] in ('deadline','metric_unavailable','metric_nonmonotonic','deadline_no_ready_streak'));terminal=v['reason']
  emit('READY',{'available':True,'terminal':terminal,'rows':rows,'clock':'host_monotonic_relative_not_page'})
 def snapshots():
  rows=[]
  for q in tagged('HARK_GEOMETRY_HOST_SNAPSHOT'):
   exact(q,'lane mode engine phase cpu_count load memory_kb cgroup_cpu cpu_pressure memory_pressure io_pressure process_count')
   req(q['lane']=='candidate' and q['mode']==b.MODE and q['engine']==b.ENGINE and q['phase'] in ('before-container','after-container') and q['phase'] not in [v['phase'] for v in rows])
   req(type(q['load'])is list and len(q['load'])==3)
   def optmap(v,keys):
    req(type(v)is dict and set(v)<=set(keys.split()));return {k:num(x) for k,x in v.items()}
   rows.append({'phase':q['phase'],'cpu_count':uint(q['cpu_count'],4096),'load':[num(v,100000) for v in q['load']],'memory_kb':optmap(q['memory_kb'],'MemTotal MemAvailable SwapFree'),'cgroup_cpu':optmap(q['cgroup_cpu'],'usage_usec nr_periods nr_throttled throttled_usec'),'pressure':{k:optmap(q[k+'_pressure'],'avg10 avg60 avg300 total') for k in ('cpu','io','memory')},'process_count':uint(q['process_count'],1000000)})
  req(bool(rows) and [v['phase'] for v in rows]==['before-container','after-container'][:len(rows)])
  emit('SNAPSHOTS',{'available':True,'complete':len(rows)==2,'rows':rows,'clock':'snapshot_order_only_not_page'})
 def aggregates():
  name='hark-full-aggregate-observer.py';f=b.R/'ci'/name;template=S/'ci/full-templates'/(name+'.template')
  req(f.is_file() and not f.is_symlink() and template.is_file() and not template.is_symlink() and f.read_bytes()==template.read_bytes())
  spec=importlib.util.spec_from_file_location('exact_host_projector',f);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  d={}
  for l in lines:
   if l.startswith(('HARK_FULL_AGGREGATE_SAMPLE ','HARK_FULL_AGGREGATE_STATUS ')):req(m.project(l,d,'geometry_'+b.ENGINE+'_candidate_'+('reduced' if b.MODE=='cold-reduced' else 'normal')))
  rows=d.get('aggregate_scheduler_samples',[]);status=d.get('aggregate_scheduler_status')
  req(bool(rows) or status is not None)
  # The pinned projector has already validated every field and closed schema.
  # Numeric aggregate values remain nullable: no missing value becomes zero.
  def summarize(vals,delta=False):
   present=[num(v) for v in vals if v is not None];return {'available_count':len(present),'max':max(present) if present else None,'sum_delta':sum(present) if delta and present else None}
  def get(d,*keys):
   for k in keys:
    if d is None:return None
    d=d[k]
   return d
  fields={}
  for scope,kind,keys in [('host','runqueue',('procs_running','procs_blocked')),('host','cpu_ticks_delta',('user','nice','system','idle','iowait','irq','softirq','steal')),('container','cpu_delta',('usage_usec','user_usec','system_usec','nr_periods','nr_throttled','throttled_usec'))]:
   for k in keys:fields[scope+'_'+k]=summarize([get(q[scope],kind,k) for q in rows],kind!='runqueue')
  for scope in ('host','container'):
   for kind in ('cpu','io','memory'):
    for pressure in ('some','full'):
     for key in ('avg10','delta_us'):
      vals=[]
      for q in rows:
       z=get(q[scope],'pressure',kind)
       vals.append(z[pressure][key] if z is not None and pressure in z else None)
      fields[scope+'_'+kind+'_'+pressure+'_'+key]=summarize(vals,key=='delta_us')
  fields['host_context_switches_delta']=summarize([get(q['host'],'context_switches_delta') for q in rows],True)
  req(len(rows)<=110)
  emit('AGGREGATE',{'available':True,'recorded_samples':len(rows),'status':status,'fields':fields,'clock':'host_monotonic_aggregate_not_page','page_clock_domain_verified':False})
 for label,fn in [('ready',host_ready),('snapshots',snapshots),('aggregate',aggregates)]:
  if label=='ready' and b.ENGINE=='chromium':
   emit('UNAVAILABLE',{'available':False,'category':label,'reason':'original_not_applicable'});continue
  try:fn()
  except Exception:emit('UNAVAILABLE',{'available':False,'category':label,'reason':'absent_or_closed_schema'})
# Outer-shell diagnostics only. No modifications to the original native function,
# browser witness, commands, timeouts, predicates, fixture or product.
STAGES=('admission','image','node-version','fixture-paths','old-proof','candidate-proof','fixture-digest','adapters','node-parse','mount-staging','prewarm','host-quiescence','before-snapshot','container','observer-finalize','after-snapshot','receipt','cleanup','original-verdict')
RANGES=((2,8),(9,10),(11,12),(13,14),(15,21),(22,23),(24,24),(25,30),(31,31),(32,37),(41,41),(42,42),(44,44),(49,54),(55,59),(60,60),(61,61),(62,62),(64,65))
def render_stage_observer():
 x=b.cfgread();z=b.read(BASE_D/'theme-extra.json')
 x=dict(x,candidate_source=z['b21_source'],index_sha256=z['b21_index_sha256'])
 repl={'GEOMETRY_OLD_DIST':x['geometry_old_dist'],'GEOMETRY_OLD_SOURCE':x['geometry_old_source'],'GEOMETRY_OLD_SOURCE_SHORT':x['geometry_old_source'][:8],'CANDIDATE_SOURCE':x['candidate_source'],'CANDIDATE_SOURCE_SHORT':x['candidate_source'][:8],'GEOMETRY_OLD_INDEX':x['geometry_old_index'],'GEOMETRY_OLD_MANIFEST':x['geometry_old_manifest'],'GEOMETRY_OLD_WIRE':x['geometry_old_wire'],'CANDIDATE_INDEX':x['index_sha256'],'PROOF_REF':x['proof_ref'],'HISTORICAL_FIXTURE':x['historical_ref'],'HISTORICAL_FIXTURE_SHA256':x['historical_fixture_sha256']}
 n='hark-date-geometry-candidate-oci.sh'
 template=S/'ci/full-templates'/(n+'.template')
 p=b.R/'ci'/n
 req(template.is_file() and not template.is_symlink() and p.is_file() and not p.is_symlink())
 original=template.read_text()
 for k in set(re.findall(r'@@([A-Z0-9_]+)@@',original)):
  req(k in repl);original=original.replace('@@'+k+'@@',repl[k])
 req(p.read_text()==original and original.endswith('\n'))
 lines=original.splitlines(keepends=True);req(len(lines)==65)
 starts={a:k for k,(a,v) in zip(STAGES,RANGES)}
 ends={v:k for k,(a,v) in zip(STAGES,RANGES)}
 req(len(starts)==len(ends)==len(STAGES))
 # Never use external processes or change shell error/exit behavior. All markers
 # are built-in printf, and container/receipt preserve the existing rc variable.
 out=[];inserted=[]
 for i,line in enumerate(lines,1):
  if i in starts:
   k=starts[i];inserted.append(len(out));out.append("printf 'EZ_WK_OUTER_STAGE "+k+" begin\\n'\n")
  out.append(line)
  if i in ends:
   k=ends[i];inserted.append(len(out))
   if k in ('container','receipt'):
    out.append("printf 'EZ_WK_OUTER_STAGE "+k+" end %s\\n' \"$rc\"\n")
   else:out.append("printf 'EZ_WK_OUTER_STAGE "+k+" end 0\\n'\n")
 req(''.join(v for i,v in enumerate(out) if i not in set(inserted))==original and len(inserted)==2*len(STAGES))
 p.write_text(''.join(out));p.chmod(0o600)
 print('EZ_WK_OUTER_OBSERVER original_reversible=1 stage_count='+str(len(STAGES))+' diagnostic_vote=0 production=0',flush=True)
def project_stage_observer(p):
 # Capture file is private and retained only until original workflow cleanup.
 # No unknown content, paths, or raw output can cross this projection.
 if not p.is_file() or p.is_symlink() or p.stat().st_size>8*1024*1024:
  print('EZ_WK_OUTER_UNAVAILABLE reason=missing_or_size diagnostic_vote=0',flush=True);return
 expected=[(k,v) for k in STAGES for v in ('begin','end')]
 rows=[]
 for line in p.read_text(errors='replace').splitlines():
  if not line.startswith('EZ_WK_OUTER_STAGE '):continue
  m=re.fullmatch(r'EZ_WK_OUTER_STAGE ([a-z-]+) (begin|end)(?: ([0-9]{1,3}))?',line)
  req(m is not None and len(rows)<len(expected))
  k,v,rc=m.groups();req((k,v)==expected[len(rows)] and ((v=='begin' and rc is None) or (v=='end' and rc is not None and 0<=int(rc)<=255 and (k in ('container','receipt') or rc=='0'))))
  rows.append((k,v,None if rc is None else int(rc)))
 for k,v,rc in rows:
  print('EZ_WK_OUTER_PHASE stage='+k+' state='+v+(' rc='+str(rc) if rc is not None else '')+' diagnostic_vote=0',flush=True)
 nxt=expected[len(rows)] if len(rows)<len(expected) else ('complete','complete')
 print('EZ_WK_OUTER_SUMMARY markers='+str(len(rows))+' next_stage='+nxt[0]+' next_state='+nxt[1]+' diagnostic_vote=0 production=0',flush=True)

def project_lifecycle(p):
 import math
 if not p.is_file() or p.is_symlink() or p.stat().st_size>8*1024*1024:
  print('EZ_B13_LIFECYCLE_UNAVAILABLE reason=missing_or_size diagnostic_vote=0',flush=True);return False
 phases=('stage','cold','seed','transition-frame','transition-result','route-reentry','cleanup-reentry','lifecycle-reentry-1','lifecycle-reentry-2','listener-lifecycle','arm-pass','diagnostic-only')
 known={'aligned','deadline','bad_transition_start','setup_deadline','identity_or_art','missing_real_cancel','missing_real_end','redacted-enum','other'}
 counts={k:0 for k in phases};records=[];failure=None
 def number(v):return type(v) in (int,float) and math.isfinite(v) and abs(v)<=10**9
 def selected(q,keys):return {k:q[k] for k in keys if k in q and (type(q[k])is bool or number(q[k]))}
 for l in p.read_text(errors='replace').splitlines():
  if l.startswith('HARK_GEOMETRY_CONTROL result=fail'):
   m=re.fullmatch(r'HARK_GEOMETRY_CONTROL result=fail stage=([a-z-]{1,32}) kind=(cold|assertion|other)',l)
   req(m is not None and m[1] in ('launch','sterile-global','sterile-profile','open','admission','cold','controlled','diagnostic-cold-failed','route-reentry','listener-lifecycle','other') and failure is None)
   failure={'stage':m[1],'kind':m[2]}
  if not l.startswith('HARK_GEOMETRY_REGRESSION '):continue
  q=json.loads(l.split(' ',1)[1],object_pairs_hook=b.uniq);phase=q.get('phase');req(phase in phases and q.get('lane')=='candidate' and q.get('engine')==b.ENGINE and q.get('mode')==b.MODE)
  counts[phase]+=1;req(sum(counts.values())<=2000)
  if phase=='transition-frame':continue
  row={'phase':phase};row.update(selected(q,('passed','ready','readyMs','readyFrames','frames','stable','firstReady','maxStale','cancel','sawIntermediate','reverse','release','oldDetached','newCard','restored','errors','controlled','routeReentry','coldPassed','gateMs','consecutive','tolerance','maxCenterError','maxCenterWidthError','maxCenterShadowWidthError')))
  if phase=='stage':
   req(q.get('step') in ('launch','sterile-global','sterile-profile','open') and q.get('state') in ('begin','pass'));row.update(step=q['step'],state=q['state'])
  if phase=='transition-result':
   req(q.get('kind') in known);row['kind']=q['kind'];ev=q.get('events');req(type(ev)is list and len(ev)<=2000)
   req(all(type(x)is dict and x.get('kind') in ('transitionrun','transitionstart','transitionend','transitioncancel','redacted-enum') for x in ev));row['event_counts']={k:sum(x['kind']==k for x in ev) for k in ('transitionrun','transitionstart','transitionend','transitioncancel','redacted-enum')}
  if phase=='listener-lifecycle':
   pairs=q.get('pairs');rows=q.get('rows');req(type(pairs)is list and len(pairs)<=2 and type(rows)is list and len(rows)<=128)
   row['pair_count']=len(pairs);row['active_pair_count']=sum(type(x)is dict and x.get('active') is True for x in pairs)
   req(all(type(x)is dict and x.get('kind') in ('add','remove','redacted-enum') for x in rows));row['listener_counts']={k:sum(x['kind']==k for x in rows) for k in ('add','remove','redacted-enum')}
  records.append(row);req(len(records)<=64)
 print('EZ_B13_LIFECYCLE_PHASES '+json.dumps({'counts':counts,'records':records,'failure':failure,'diagnostic_vote':0,'strict_vote':0},separators=(',',':'),sort_keys=True,allow_nan=False),flush=True)
 return bool(records)

def apply_b14_candidate_portal():
 req(b.LANE=='candidate')
 src=C/'ci/review/theme-wk-cold/b14-candidate-portal.py';dst=b.R/'ci'/src.name
 req(src.is_file() and not src.is_symlink() and not dst.exists());shutil.copyfile(src,dst);dst.chmod(0o600)
 shell=b.R/'ci/hark-date-geometry-candidate-oci.sh';s=shell.read_text()
 anchor='python3 ci/hark-geometry-regression-adapt.py "$work/runner.cjs" ci/hark-geometry-regression-tail-webkit-split.cjs'
 insert='\npython3 -I -B ci/b14-candidate-portal.py "$work/runner.cjs"'
 req(s.count(anchor)==1 and insert not in s)
 patched=s.replace(anchor,anchor+insert,1)
 req(patched.replace(insert,'',1)==s);shell.write_text(patched);shell.chmod(0o600)
 print('EZ_B14_CANDIDATE_PORTAL desktop_parent_offsetParent_exact=1 old_unchanged=1 original_clocks=1 production=0',flush=True)
def apply_b15_wk_shm():
 req(b.LANE=='candidate' and b.ENGINE in ('webkit','chromium'))
 shell=b.R/'ci/hark-date-geometry-candidate-oci.sh'
 req(shell.is_file() and not shell.is_symlink())
 s=shell.read_bytes()
 anchor=b'--ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g'
 replacement=anchor.replace(b'--shm-size 1g',b'--shm-size 2g')
 req(s.count(anchor)==1 and replacement not in s)
 if b.ENGINE=='webkit':
  patched=s.replace(anchor,replacement,1)
  req(len(patched)==len(s) and patched.count(replacement)==1 and patched.replace(replacement,anchor,1)==s)
  shell.write_bytes(patched);shell.chmod(0o600)
def apply_b18_gtk_headed():
 req((b.LANE,b.ENGINE,b.MODE) in (('candidate','webkit','normal'),('candidate','webkit','cold-reduced')))
 shell=b.R/'ci/hark-date-geometry-candidate-oci.sh'
 req(shell.is_file() and not shell.is_symlink())
 s=shell.read_text()
 patches=[
  ('node --check "$work/runner.cjs"', 'python3 -I -B -c \'import sys;from pathlib import Path;p=Path(sys.argv[1]);s=p.read_bytes();a=b\'"\'"\'launch=()=>({chromium,webkit})[which].launch()\'"\'"\';z=b\'"\'"\'launch=()=>({chromium,webkit})[which].launch({headless:false})\'"\'"\';assert s.count(a)==1 and z not in s;t=s.replace(a,z,1);assert t.replace(z,a,1)==s;p.write_bytes(t)\' "$work/runner.cjs"\nnode --check "$work/runner.cjs"'),
  ('--signal=KILL 95 /hark/node /hark-run/runner.cjs', '--signal=KILL 95 /bin/bash -ec \'set -euo pipefail\n[[ -x /usr/bin/Xvfb && -x /usr/bin/xauth && -x /usr/bin/xvfb-run ]]\n[[ -x /ms-playwright/webkit-2215/pw_run.sh && -x /ms-playwright/webkit-2215/minibrowser-gtk/MiniBrowser ]]\n[[ "$(sha256sum /ms-playwright/webkit-2215/pw_run.sh | cut -d" " -f1)" == a85baad3d8c07173ac387a59b41500c382b21ed692afe0964d29aac247ccc63b ]]\n[[ -z "${DISPLAY:-}" && -z "${WAYLAND_DISPLAY:-}" ]]\nexport GDK_BACKEND=x11\nexec /usr/bin/xvfb-run -n 91 -s \'"\'"\'-screen 0 1920x1080x24 -nolisten tcp\'"\'"\' /bin/bash -ec \'"\'"\'[[ "$DISPLAY" == :91 && "$GDK_BACKEND" == x11 ]]; printf "%s\\n" "EZ_B18_NATIVE_GTK_RUNTIME capability=1 display=x11 revision=2215"; exec /hark/node /hark-run/runner.cjs\'"\'"\'\n\''),
  ('  rm -rf -- "$io";rm -f -- "$raw";arms=$((arms+1));if ((rc));then failed=$((failed+1));fi', '  if [[ "$(grep -Fxc \'EZ_B18_NATIVE_GTK_RUNTIME capability=1 display=x11 revision=2215\' "$raw" || true)" == 1 ]];then printf \'EZ_B18_GTK_RUNTIME proved=1 backend=gtk-x11 revision=2215\\n\';else rc=79;printf \'EZ_B18_GTK_RUNTIME proved=0 reason=capability_or_display_unavailable\\n\';fi\n  rm -rf -- "$io";rm -f -- "$raw";arms=$((arms+1));if ((rc));then failed=$((failed+1));fi'),
 ]
 p=s
 for a,z in patches:
  req(p.count(a)==1 and z not in p);p=p.replace(a,z,1)
 q=p
 for a,z in reversed(patches):
  req(q.count(z)==1);q=q.replace(z,a,1)
 req(q==s)
 shell.write_text(p);shell.chmod(0o600)
 print('EZ_B18_GTK_CONTROL exact_inverse=1 same_oci=1 original_witness_predicates=1 separate_infra_prewarm_unchanged=1 production=0',flush=True)
def apply_b18_receipt_observer():
 req((b.LANE,b.ENGINE,b.MODE) in (('candidate','webkit','normal'),('candidate','webkit','cold-reduced')))
 src=HERE/'receipt-observer.py';dst=b.R/'ci'/src.name
 req(src.is_file() and not src.is_symlink() and not dst.exists())
 readsha(src,'77febd82129b8ffb216bb47ebb836be09d9a9d804b684fa75edc5201042938de')
 shutil.copyfile(src,dst);dst.chmod(0o600)
 p=b.R/'ci/hark-date-geometry-candidate-oci.sh';req(p.is_file() and not p.is_symlink())
 s=p.read_text()
 a='python3 ci/hark-geometry-regression-receipt-webkit-split.py "$raw" "$HARK_GEOMETRY_ENGINE" "$lane" "$mode" "$rc"'
 z=a.replace('python3 ci/','python3 ci/receipt-observer.py ci/',1)
 req(s.count(a)==1 and z not in s)
 t=s.replace(a,z,1);req(t.replace(z,a,1)==s)
 p.write_text(t);p.chmod(0o600)
 print('EZ_B18_RECEIPT_OBSERVER_CONTROL exact_inverse=1 original_predicates_immutable=1 postmeasure_only=1 production=0',flush=True)
def project_receipt_observer(p):
 req(p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024*1024)
 ids={4,5,8,11,15,17,22,33,34,35,37,38,39,40,42,43,46,47,49,51,53,54,55,57,58,59,61,62,65,66,67,69,77,79,80,82,83,85,87,88,90,96,97,98,99,102,103,104,105,106,107,108,111,113,117,121,122,123}
 rows=[l for l in p.read_text(errors='replace').splitlines() if l.startswith('EZ_B18_RECEIPT_OBSERVER ')]
 req(len(rows)==1)
 m=re.fullmatch(r'EZ_B18_RECEIPT_OBSERVER kind=(assertion|admission|identity|other|pass) id=([0-9]{1,3})',rows[0])
 req(m is not None)
 k,i=m.groups();i=int(i)
 req((k=='assertion' and i in ids|{0}) or (k!='assertion' and i==0))
 print('EZ_B18_RECEIPT_CLOSED kind='+k+' id='+str(i)+' original_predicates_unchanged=1 observation_vote=0',flush=True)
def native():
 public_reference();b.C=S;render_stage_observer();apply_b14_candidate_portal();apply_b15_wk_shm()
 gtk=b.ENGINE=='webkit' and b.MODE in ('normal','cold-reduced')
 if gtk:apply_b18_gtk_headed();apply_b18_receipt_observer()
 try:b.native()
 finally:
  print('EZ_B18_SHM_ENV requested_gib='+('2' if b.ENGINE=='webkit' else '1')+' actual_usage=unmeasured prewarm_unchanged=1 old_unchanged=1 observational_only=1 strict_gate_vote=0',flush=True)
  if gtk:
   try:
    p=BASE_D/'native.log';req(p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024*1024)
    rows=p.read_text(errors='replace').splitlines()
    good=rows.count('EZ_B18_GTK_RUNTIME proved=1 backend=gtk-x11 revision=2215')
    bad=rows.count('EZ_B18_GTK_RUNTIME proved=0 reason=capability_or_display_unavailable')
    print('EZ_B18_GTK_ACTUAL backend_proved='+str(int(good==1 and bad==0))+' original_gate_unchanged=1',flush=True)
   except Exception:print('EZ_B18_GTK_ACTUAL backend_proved=0 evidence_unavailable=1',flush=True)
  for fn in (project_existing_host,project_stage_observer,project_lifecycle)+((project_receipt_observer,) if gtk else ()):
   try:fn(BASE_D/'native.log')
   except Exception:print('EZ_B14_POSTMEASURE_UNAVAILABLE reason=closed_schema observational_only=1 strict_gate_vote=0',flush=True)
 b.put(BASE_D/'theme-native.json',{'strict_original':True})
def final():
 public_reference()
 p=BASE_D/'theme-native.json';ok=p.is_file() and not p.is_symlink() and b.read(p)=={'strict_original':True}
 print('EZ_B21_GEOMETRY_FINAL strict_vote='+str(int(ok))+' candidate_local=1 historical_reference_exact=1 prior_votes_transferred=0 remote_enumeration_exception=1 production=0',flush=True)
 req(ok)
if __name__=='__main__':
 try:
  os.umask(0o077);req(ARM=='strict');{'admit':admit,'prepare':prepare,'native':native,'final':final}[sys.argv[1]]()
 except Exception as e:
  print('EZ_THEME_COLD_FAIL stage='+sys.argv[1]+' class='+type(e).__name__+' strict_vote=0 production=0',flush=True);sys.exit(78)
