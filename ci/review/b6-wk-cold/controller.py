"""Future review controller. No active workflow or marker in this commit."""
import importlib.util,os,re,json,sys,shutil,subprocess,urllib.request,urllib.parse,urllib.error
from pathlib import Path
W=Path(os.environ['GITHUB_WORKSPACE']);C=W/'control';S=W/'strict-reference';HERE=C/'ci/review/b6-wk-cold'
STRICT_REF='c9f07209709926cf7df9c73652a810dbd74a1751'
STRICT_FILE='ci/ez-demo-direct-geometry-snowcap-v3-b6-geometry-r8.py'
STRICT_SHA='bfc8af603ceb3743eb377c2c62fef11edd4e5544d3ca46e9725ec7d183728263'
FUTURE_BRANCH='refs/heads/ci/ez-demo-b6-wk-cold-ordinary-20261229-r2'
FUTURE_MARKER='ci/ez-demo-b6-wk-cold-ordinary-20261229-r2.request'
EXTRA='strict_reference_commit ordinary_reference_commit ordinary_capability_run ordinary_capability_trigger ordinary_wk_light_run ordinary_wk_light_trigger ordinary_wk_dark_run ordinary_wk_dark_trigger ordinary_background_run ordinary_background_trigger prior_dual_run prior_dual_trigger'.split()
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
 branch=FUTURE_BRANCH.removeprefix('refs/heads/');path='.github/workflows/ez-demo-b6-wk-cold-ordinary-20261229-r2.yml'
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
def admit():
 public_reference();req(ARM=='ordinary' and b.LANE=='candidate' and b.MODE=='normal' and b.ENGINE=='webkit')
 raw=os.environ['INPUT_JSON'];q=json.loads(raw,object_pairs_hook=b.uniq)
 req(set(q)==set(b.FIELDS)|set(EXTRA) and all(type(v)is str for v in q.values()))
 extra={k:q[k] for k in EXTRA};base={k:q[k] for k in b.FIELDS}
 for k,v in extra.items():req(re.fullmatch('[1-9][0-9]{0,18}' if k.endswith('_run') else '[a-f0-9]{40}',v))
 req(extra['strict_reference_commit']==STRICT_REF and extra['ordinary_reference_commit']==extra['ordinary_background_trigger'])
 b.masked(extra)
 # Original exact one-shot predicates; only new future marker/ref names are bound.
 b.MARKER=FUTURE_MARKER;b.BRANCH=FUTURE_BRANCH;b.C=C
 try:os.environ['INPUT_JSON']=json.dumps(base,separators=(',',':'));b.admit()
 finally:os.environ['INPUT_JSON']=raw
 b.put(BASE_D/'dual-proof.json',extra)
 current_run(base)
 # Public prior actual run metadata, no values printed; failures remain failures.
 proof_run(extra,'ordinary_capability_run','ordinary_capability_trigger','ci/ez-native-wm-capability-20261229-r4','.github/workflows/ez-native-wm-capability-20261229-r4.yml','success',{'probe (webkit)':'success','probe (chromium)':'success','verdict':'success'})
 proof_run(extra,'ordinary_wk_light_run','ordinary_wk_light_trigger','ci/ez-demo-snowcap-ordinary-background-20261229-r1','.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r1.yml','failure',{'native (candidate, webkit, dark)':'failure','native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','native (candidate, webkit, light)':'success','verdict':'failure'})
 proof_run(extra,'ordinary_wk_dark_run','ordinary_wk_dark_trigger','ci/ez-demo-snowcap-ordinary-background-20261229-r2','.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r2.yml','failure',{'native (candidate, chromium, light)':'failure','native (candidate, webkit, dark)':'success','native (candidate, chromium, dark)':'failure','verdict':'failure'})
 proof_run(extra,'ordinary_background_run','ordinary_background_trigger','ci/ez-demo-snowcap-ordinary-background-20261229-r8','.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r8.yml','success',{'native (candidate, chromium, light)':'success','native (candidate, chromium, dark)':'success','verdict':'success'})
 proof_run(extra,'prior_dual_run','prior_dual_trigger','ci/ez-demo-b6-wk-cold-dual-20261229-r1','.github/workflows/ez-demo-b6-wk-cold-dual-20261229-r1.yml','failure',{'cold (strict)':'failure','cold (ordinary)':'failure'})
 req(b.git(C,'merge-base',extra['ordinary_reference_commit'],'HEAD')==extra['ordinary_reference_commit'])
 print('EZ_DUAL_COLD_ADMIT strict_original=1 ordinary_capability=1 ordinary_wk_light=1 ordinary_wk_dark=1 ordinary_ch_two_themes=1 prior_red_preserved=1 scope_exact=1 independent_runners=1 production=0',flush=True)
def remote():
 public_reference();b.remotecheck()
def prepare():
 public_reference();b.C=S;b.prepare() # exact original 413/409/107 and old proof.
 if ARM=='strict':return
 x=b.cfgread();extra=b.read(BASE_D/'dual-proof.json')
 wire=BASE_D/'ordinary-wire';fixture=BASE_D/'ordinary-fixture';work=BASE_D/'ordinary-work'
 for p in (wire,fixture,work):p.mkdir(mode=0o700)
 a=b.maps(BASE_P/'shop-period-after')
 req(len(a)==413 and {k for k in a if b.blocked(k)}==b.EXCLUDED and b.wire(a)==x['stage_wire_sha256'])
 for k,v in a.items():
  if k in b.EXCLUDED:continue
  p=wire/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(v,p);p.chmod(0o600)
 z=b.maps(wire);req(len(z)==409 and set(z)==set(a)-b.EXCLUDED and all(z[k].read_bytes()==a[k].read_bytes() for k in z) and b.wire(z)==x['stage_wire_sha256'])
 req(b.H(z['index.html'].read_bytes())==x['index_sha256'] and sum(bool(re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)) for k in z)==107)
 # Exact same original geometry prefix, not previous winter-composition fixture.
 p=b.R/'ci/hark-geometry-prefix.cjs';readsha(p,'28039560bd336f03181d22d8a667edbdbe6ab4af329462efc47822d6cf75a614')
 shutil.copyfile(p,fixture/'fixture.cjs');(fixture/'fixture.cjs').chmod(0o600)
 codec=BASE_P/'notice-deploy-workflow.yml';readsha(codec,x['historical_fixture_sha256']);shutil.copyfile(codec,fixture/'codec.readonly');(fixture/'codec.readonly').chmod(0o600)
 previous=C/'ci/ez-demo-snowcap-ordinary-background-r8-server.cjs';readsha(previous,'8a2745c77cb6dc3b1624792e8b648adde951bafd7655993a9ba8de03c63ac92a')
 for path,want in [('ci/ez-native-wm-capability-r3.Dockerfile','8c10d030b4bec4fd767015c08440c89de9846cb5fb90af577047d5e1fa131596'),('ci/ez-native-wm-capability-r3-plan.py','3695e1ab044a045db0ac289bf5fe03b797c949d0671cda5b8fe0382212cb2675'),('ci/ez-demo-snowcap-ordinary-background-r8-worker.js','0e1d7260e53f086ea34ae0654daae506bd400a97b3ef895fc4f1f900b0419465')]:
  readsha(C/path,want)
 extract=[sys.executable,'-I','-B',str(HERE/'extract-original.py'),str(p),str(b.R/'ci/hark-geometry-witness.cjs'),str(S/'ci/ez-demo-geometry-a1-placement.py'),str(b.R/'ci/hark-geometry-regression-adapt.py'),str(fixture/'probe-bundle.json')]
 # Avoid path variable shadowing: source prefix is retained in fixture.cjs.
 extract[4]=str(b.R/'ci/hark-geometry-prefix.cjs')
 b.capt(extract,'ordinary-extract',b.R,b.envsafe(),60)
 bundle=b.read(fixture/'probe-bundle.json')
 req(bundle['probe_sha256']=='77694b1b3819b3d3c1c6c439be63d6fb99f0d0171d9b828ebf2e49c820a9e7f1' and bundle['sterile_sha256']=='23d1c97779649f02c41a8fd965fc46d560621039ff50e29cf8ec31fb007cddac' and bundle['verify_sha256']=='1c639473023f1020282075749af214c3b391a02b1650c8f9292eb3ba9ec3f62e')
 b.capt([sys.executable,'-I','-B',str(HERE/'adapt-loopback.py'),str(previous),str(fixture/'fixture.cjs'),str(fixture/'server.cjs')],'ordinary-fixture-adapt',b.R,b.envsafe(),60)
 b.capt(['node','--check',str(fixture/'server.cjs')],'ordinary-server-syntax',b.R,b.envsafe(),30)
 print('EZ_DUAL_COLD_ORDINARY_PREPARE exact_wire409=1 exact_tutorial107=1 exact_old_and_source_proof=1 exact_fixture_codec=1 exact_original_probe=1 no_product_write=1 diagnostic_vote=0',flush=True)
def native():
 public_reference();b.C=S
 if ARM=='strict':
  b.native() # no added runtime work or altered original checks
  b.put(BASE_D/'dual-native.json',{'arm':'strict','completed':True})
  return
 x=b.cfgread();env=b.envsafe();env.update({'GITHUB_WORKSPACE':str(b.R),'HARK_DOC_ENGINE':'webkit','HARK_GEOMETRY_ENGINE':'webkit','HARK_GEOMETRY_LANE':'candidate','HARK_GEOMETRY_MODE':'normal','HARK_FULL_LANE':'geometry_webkit_candidate_normal','ORDINARY_THEME':'light','ORDINARY_CONTROL':str(C),'ORDINARY_WIRE':str(BASE_D/'ordinary-wire'),'ORDINARY_FIXTURE':str(BASE_D/'ordinary-fixture'),'ORDINARY_WORK':str(BASE_D/'ordinary-work')})
 values=b.read(BASE_D/'candidate.json')
 for k,v in values.items():env['HARK_GEOMETRY_CANDIDATE_'+k.upper()]=v
 out=BASE_D/'ordinary-receipt.txt';out.touch(mode=0o600,exist_ok=False);env['GITHUB_OUTPUT']=str(out)
 b.capt(['bash','ci/hark-doc-carousel-oci-r4.sh','setup'],'ordinary-setup',b.R,env,690)
 log,rc=b.capt(['bash',str(HERE/'ordinary-run.sh')],'ordinary-native',b.R,env,1200,required=False)
 req(log.stat().st_size<=8*1024*1024)
 rows=[]
 for line in log.read_text(errors='replace').splitlines():
  if line.startswith('EZ_ORDINARY_COLD_DIAGNOSTIC '):
   q=json.loads(line.split(' ',1)[1]);req(q.get('diagnostic_vote')==q.get('strict_vote')==q.get('production')==0 and q.get('first_product_navigation')==1)
   rows.append(q);print('EZ_DUAL_ORDINARY_SAMPLE '+json.dumps(q,separators=(',',':')),flush=True)
  elif re.fullmatch(r'EZ_ORDINARY_COLD_UNAVAILABLE reason=[a-z_]+ diagnostic_vote=0 strict_vote=0 production=0',line) or re.fullmatch(r'EZ_ORDINARY_COLD_CLEANUP all_processes_ended=[01] diagnostic_vote=0 production=0',line) or re.fullmatch(r'EZ_ORDINARY_COLD_NATIVE_RESULT rc=[0-9]+ diagnostic_vote=0 strict_vote=0 production=0',line):
   print(line,flush=True)
  elif line in ('EZ_ORDINARY_COLD_HOST pass original_quiescence=1 original_snapshot=1 prior_blank_only=1 product_read=0','EZ_ORDINARY_COLD_HOST_AFTER pass original_snapshot=1'):print(line,flush=True)
 req(len(rows)<=1)
 if rc==0:req(len(rows)==1 and rows[0]['result']['available'] is True)
 b.put(BASE_D/'dual-native.json',{'arm':'ordinary','completed':rc==0,'sample':len(rows)==1,'diagnostic_vote':0})
 req(rc==0)
def final():
 public_reference();b.remotecheck()
 p=BASE_D/'dual-native.json'
 q=b.read(p) if p.is_file() and not p.is_symlink() else {}
 completed=q.get('arm')==ARM and q.get('completed') is True
 print('EZ_DUAL_COLD_FINAL arm='+ARM+' measurement_complete='+str(int(completed))+' strict_vote='+str(0)+' diagnostic_vote=0 prior_red_preserved=1 production=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);req(ARM=='ordinary');{'admit':admit,'remote':remote,'prepare':prepare,'native':native,'final':final}[sys.argv[1]]()
 except Exception as e:
  print('EZ_DUAL_COLD_FAIL arm='+str(ARM)+' class='+type(e).__name__+' strict_vote=0 diagnostic_vote=0 production=0',flush=True);sys.exit(78)
