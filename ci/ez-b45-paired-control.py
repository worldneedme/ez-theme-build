"""Counterbalanced, read-only same-runner diagnostic, no release vote."""
import contextlib,importlib.util,json,math,os,re,shutil,subprocess,sys
from pathlib import Path
W=Path(os.environ['GITHUB_WORKSPACE']); P=Path(os.environ['RUNNER_TEMP']); HERE=Path(__file__).resolve().parent
Q=P/'ez-b45-pair-private'; MARKER='ci/ez-demo-direct-geometry-snowcap-v3-b45-paired-20261229-r1.request'
BRANCH='refs/heads/ci/ez-demo-direct-geometry-snowcap-v3-b45-paired-20261229-r1'
MODE=os.environ.get('PAIR_MODE',''); ORDER=os.environ.get('PAIR_ORDER','')
NAMES={'a':'ez-demo-direct-geometry-snowcap-v3-b4-geometry-r4.py','b':'ez-demo-direct-geometry-snowcap-v3-b5-geometry-r7.py'}
EXTRA={'prior_stage_deployment','prior_stage_index_sha1','prior_stage_index_sha256','prior_stage_wire_sha256','stage_wire_sha256'}
NEW={'v3_response_source','v3_shed_hop_numstat_sha256','v3_shed_union_numstat_sha256','v3_shed_accum_blob'}
def req(v):
 if not v: raise RuntimeError()
def uniq(rows):
 q={}
 for k,v in rows:req(k not in q);q[k]=v
 return q
def j(x):return json.dumps(x,separators=(',',':'),allow_nan=False)
def read(p):
 req(p.is_file() and not p.is_symlink() and p.stat().st_size<2*1024*1024)
 return json.loads(p.read_text(),object_pairs_hook=uniq)
def put(p,x):
 with p.open('x') as f:os.fchmod(f.fileno(),0o600);f.write(j(x))
def scoped(role):
 @contextlib.contextmanager
 def ctx():
  req(role in NAMES)
  sw=W/('pair-'+role);sp=Q/role
  keys={'GITHUB_WORKSPACE':str(sw),'RUNNER_TEMP':str(sp),'GEOMETRY_LANE':'candidate','GEOMETRY_ENGINE':'webkit','GEOMETRY_MODE':MODE}
  before={k:os.environ.get(k) for k in keys};os.environ.update(keys)
  try:
   spec=importlib.util.spec_from_file_location('pair_original_'+role,HERE/NAMES[role]);b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
   b.C=W/'control';b.MARKER=MARKER;b.BRANCH=BRANCH
   yield b
  finally:
   for k,v in before.items():
    if v is None:os.environ.pop(k,None)
    else:os.environ[k]=v
 return ctx()
def admit():
 req(not Q.exists() and not (W/'pair-a').exists() and not (W/'pair-b').exists())
 q=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=uniq)
 with scoped('b') as b:req(set(q)==set(b.FIELDS)|EXTRA and all(type(v)is str for v in q.values()))
 for k in ('prior_stage_wire_sha256','stage_wire_sha256','prior_stage_index_sha256'):req(re.fullmatch('[a-f0-9]{64}',q[k]))
 req(re.fullmatch('[a-f0-9]{40}',q['prior_stage_index_sha1']) and re.fullmatch('dpl_[A-Za-z0-9]+',q['prior_stage_deployment']))
 req(len({q['stage_deployment'],q['prior_stage_deployment'],q['deployment']})==3 and q['stage_wire_sha256']!=q['prior_stage_wire_sha256'])
 for k in EXTRA:print('::add-mask::'+q[k],flush=True)
 Q.mkdir(mode=0o700)
 for role in ('a','b'):
  (Q/role).mkdir(mode=0o700);(W/('pair-'+role)).mkdir(mode=0o700)
 vals={k:v for k,v in q.items() if k not in EXTRA};prior={k:v for k,v in vals.items() if k not in NEW}
 prior.update(candidate_source=q['v3_response_source'],stage_deployment=q['prior_stage_deployment'],index_sha1=q['prior_stage_index_sha1'],index_sha256=q['prior_stage_index_sha256'])
 put(Q/'wire.json',{'a':q['prior_stage_wire_sha256'],'b':q['stage_wire_sha256']})
 old=os.environ['INPUT_JSON']
 try:
  for role,x in [('a',prior),('b',vals)]:
   with scoped(role) as b:
    req(set(x)==set(b.FIELDS));os.environ['INPUT_JSON']=j(x);b.admit()
 finally:os.environ['INPUT_JSON']=old
 print('EZ_B45_PAIR_ADMIT pass roles=2 private_scopes=2 diagnostic_only=1 release_eligible=0 production=0',flush=True)
def remote():
 wires=read(Q/'wire.json');records=[]
 for role in ('a','b'):
  with scoped(role) as b:
   b.remotecheck();q=read(b.remote);req(q['wire']==wires[role]);records.append(q)
 req(records[0]['files']!=records[1]['files'] and records[0]['fixed_files']==records[1]['fixed_files'])
 print('EZ_B45_PAIR_REMOTE pass stage_maps=2 exact_wire=2 fixed_unchanged=1 deployment=0 production=0',flush=True)
def copy_runtime():
 with scoped('b') as b:
  x=b.cfgread();src=b.R/'.ez-period-candidate'
  req(b.R.is_dir() and not b.R.is_symlink() and b.git(b.R,'rev-parse','HEAD')=='ab5c09d7b85709d64a33d937cdacc6100909954f' and not b.git(b.R,'status','--porcelain','--untracked-files=no'))
  for p,ref,label in [(b.R/'.geom-prior-dist',x['geometry_old_dist'],'old-dist'),(b.R/'.geom-proof',x['proof_ref'],'proof'),(b.R/'.ez-period-historic',x['historical_ref'],'historic'),(src,x['candidate_source'],'candidate')]:b.checkrepo(p,ref,label)
  req(b.git(src,'show','-s','--format=%P','HEAD')==x['v3_response_source'])
  dst=W/'pair-a'/'runtime';req(not dst.exists());shutil.copytree(b.R,dst,symlinks=True)
  subprocess.run(['git','-C',str(dst/'.ez-period-candidate'),'-c','core.hooksPath=/dev/null','checkout','-q','--detach',x['v3_response_source']],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 with scoped('a') as a:a.checkrepo(a.R/'.ez-period-candidate',a.cfgread()['candidate_source'],'candidate')
 print('EZ_B45_PAIR_LOCAL_COPIES pass same_runtime=1 exact_parent=1 credential_config_absent=1 diagnostic_only=1 production=0',flush=True)
def prepare():
 copy_runtime()
 for role in ('a','b'):
  print('EZ_B45_PAIR_PREPARE role='+role+' begin',flush=True)
  with scoped(role) as b:b.prepare()
 print('EZ_B45_PAIR_PREPARE pass source_builds=2 old_proof_checks=2 same_runner=1 native_not_started=1',flush=True)
def safe(q,keys):
 if type(q)is not dict:return {}
 return {k:v for k,v in q.items() if k in keys and type(v) in (int,float,bool) and math.isfinite(v) and 0<=v<10**16}
def sample(role):
 with scoped(role) as b:
  path=b.R/'ci'/'hark-date-geometry-candidate-oci.sh';s=path.read_text()
  a='python3 ci/hark-geometry-regression-adapt.py "$work/runner.cjs" ci/hark-geometry-regression-tail-webkit-split.cjs';req(s.count(a)==1);s=s.replace(a,a+'\npython3 ci/ez-b45-paired-adapter.py "$work/runner.cjs"')
  a='  python3 ci/hark-geometry-regression-receipt-webkit-split.py "$raw"';req(s.count(a)==1);s=s.replace(a,'  python3 ci/ez-b45-paired-projector.py "$raw" || true\n'+a)
  name_anchor='name=hark-geometry-$GITHUB_RUN_ID-$HARK_GEOMETRY_ENGINE-$lane-$mode';req(s.count(name_anchor)==1);s=s.replace(name_anchor,name_anchor+'-pair-'+role)
  path.write_text(s)
  for n in ('ez-b45-paired-adapter.py','ez-b45-paired-projector.py'):shutil.copyfile(HERE/n,b.R/'ci'/n)
  native_ok=False
  try:b.native();native_ok=True
  except Exception:pass
  finally:
   run=os.environ.get('GITHUB_RUN_ID','');req(re.fullmatch('[0-9]+',run))
   subprocess.run(['docker','rm','-f','hark-geometry-'+run+'-webkit-candidate-'+MODE+'-pair-'+role],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=20,check=False)
  log=b.D/'native.log';rows=[]
  if log.is_file() and not log.is_symlink() and log.stat().st_size<=8*1024*1024:
   for line in log.read_text(errors='replace').splitlines():
    if line.startswith('EZ_PAIRED_SUMMARY '):rows.append(json.loads(line.split(' ',1)[1]))
    else:
     try:
      if line.startswith(('HARK_HOST_READY ','HARK_HOST_READY_SAMPLE ')):
       tag,raw=line.split(' ',1);x=json.loads(raw);req(x.get('scope')=='geometry' and x.get('lane')=='candidate' and x.get('mode')==MODE)
       out=safe(x,{'elapsed_s','ordinal','interval_s','streak','valid','samples','prebrowser','fixed_wait_s','max_s','consecutive'})
       for k in ('result','reason'):
        if x.get(k) in ('begin','pass','fail','deadline','metric_unavailable','metric_nonmonotonic','deadline_no_ready_streak'):out[k]=x[k]
       for k in ('stall_pct','avg10','throttle_delta'):out[k]=safe(x.get(k),{'cpu','io','memory','nr_throttled','throttled_usec'})
       print('EZ_B45_PAIR_HOST_READY '+j({'role':role,**out}),flush=True)
      if line.startswith('HARK_GEOMETRY_HOST_SNAPSHOT '):
       x=json.loads(line.split(' ',1)[1]);phase=x.get('phase');req(phase in ('before-container','after-container'))
       out={k:safe(x.get(k),{'avg10','avg60','avg300','total'}) for k in ('cpu_pressure','io_pressure','memory_pressure')}
       out.update({'phase':phase,'cpu':safe(x.get('cgroup_cpu'),{'nr_throttled','throttled_usec','usage_usec','nr_periods'})})
       print('EZ_B45_PAIR_HOST '+j({'role':role,**out}),flush=True)
      if line.startswith('HARK_FULL_AGGREGATE_STATUS '):
       x=json.loads(line.split(' ',1)[1]);out={k:v for k,v in x.items() if k in ('samples','active_samples','missed_slots','unavailable','complete','thread_wait_available','node_clock_domain_verified','observational_only') and type(v) in (int,bool)}
       print('EZ_B45_PAIR_SCHEDULER '+j({'role':role,**out}),flush=True)
     except Exception:print('EZ_B45_PAIR_HOST_PROJECTION_UNAVAILABLE role='+role+' observational_only=1',flush=True)
  complete=len(rows)==1
  if complete:
   row=rows[0];req(row.get('same_runner_container') is True and row.get('diagnostic_only') is True and row.get('release_eligible') is False and row['product']['lane']=='candidate' and row['product']['mode']==MODE)
   print('EZ_B45_PAIR_SAMPLE '+j({'role':role,'order':ORDER,'mode':MODE,'strict_native_pass':native_ok,'diagnostic_only':True,'release_eligible':False,'summary':row}),flush=True)
  else:print('EZ_B45_PAIR_SAMPLE_UNAVAILABLE '+j({'role':role,'order':ORDER,'mode':MODE,'strict_native_pass':native_ok,'diagnostic_only':True,'release_eligible':False}),flush=True)
  return {'role':role,'complete':complete,'native_ok':native_ok}
def native():
 rows=[]
 for role in ORDER:
  print('EZ_B45_PAIR_NATIVE_BEGIN role='+role+' mode='+MODE+' order='+ORDER,flush=True)
  try:rows.append(sample(role))
  except Exception as e:
   print('EZ_B45_PAIR_SAMPLE_ERROR role='+role+' class='+type(e).__name__+' diagnostic_only=1 release_eligible=0',flush=True);rows.append({'role':role,'complete':False,'native_ok':False})
 req([r['role'] for r in rows]==list(ORDER))
 complete=all(r['complete'] for r in rows)
 print('EZ_B45_PAIR_TERMINAL '+j({'order':ORDER,'mode':MODE,'rows':rows,'complete':complete,'same_runner':True,'diagnostic_only':True,'release_eligible':False,'production':False}),flush=True)
 req(complete)
if __name__=='__main__':
 try:
  os.umask(0o077);req(MODE in ('normal','cold-reduced') and ORDER in ('ab','ba'))
  {'admit':admit,'remote':remote,'prepare':prepare,'native':native}[sys.argv[1]]()
 except Exception as e:print('EZ_B45_PAIR_FAIL class='+type(e).__name__+' diagnostic_only=1 release_eligible=0',flush=True);sys.exit(78)
