"""Original date and trusted tilt local replay at exact admitted new candidate bytes."""
import importlib.util,json,hashlib,os,re,shutil,subprocess,sys,tempfile,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
spec=importlib.util.spec_from_file_location('base',Path(__file__).with_name('ez-demo-toast-native-lifecycle-r1.py'))
l=importlib.util.module_from_spec(spec);spec.loader.exec_module(l)
d=l.d;n=l.n;b=l.b;req=b.req;engine=n.engine
MARKER='ci/ez-demo-b9-regression-date-tilt-20261229-r1.request'
b.MARKER=n.MARKER=d.MARKER=l.MARKER=MARKER
scope=b.P/'date-tilt-extra.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b9-regression-date-tilt-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b9-regression-date-tilt-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
 b.req(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo) and run_id>0 and trigger!=control)
 b.req(e['GITHUB_EVENT_NAME']=='push' and e['GITHUB_RUN_ATTEMPT']=='1' and e['GITHUB_SHA']==trigger and e['GITHUB_REF']==ref and e['GITHUB_WORKFLOW_REF']==repo+'/'+path+'@'+ref)
 b.req(e['RUNNER_ENVIRONMENT']=='github-hosted' and e['GITHUB_ACTOR'].lower()==owner and e['GITHUB_TRIGGERING_ACTOR'].lower()==owner)
 b.req(x['source_repository'].split('/')[0].lower()==owner and x['source_repository'].lower()!=repo.lower())
 b.req(ev['before']==control and ev['after']==trigger and ev['ref']==ref and ev['created'] is False and ev['forced'] is False and ev['deleted'] is False)
 b.req(ev['sender']['login'].lower()==owner and ev['repository']['full_name'].lower()==repo.lower() and len(ev['commits'])==1 and ev['commits'][0]['id']==trigger)
 event_commit=ev['commits'][0]
 if {'added','modified','removed'} <= event_commit.keys():b.req(event_commit['added']==[MARKER] and not event_commit['modified'] and not event_commit['removed'])
 token=e['GH_ADMISSION_TOKEN'];b.req(bool(token.strip()))
 class NoAdmissionRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError()
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoAdmissionRedirect())
 def get(resource,params=None):
  url='https://api.github.com/repos/'+repo+resource
  if params:url+='?'+urllib.parse.urlencode(params)
  q=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-direct-admission'},method='GET')
  with op.open(q,timeout=12) as r:
   b.req(r.status==200);raw=r.read(2*1024*1024+1);b.req(len(raw)<=2*1024*1024);return json.loads(raw)
 def exact(r):
  b.req(r['id']==run_id and r['run_attempt']==1 and r['head_sha']==trigger and r['head_branch']==branch and r['event']=='push')
  b.req(r['path'] in (path,path+'@'+ref) and r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower())
  b.req(r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner and type(r['workflow_id']) is int and r['workflow_id']>0)
  b.req(r['status'] in ('queued','requested','pending','in_progress') and r['conclusion'] is None)
 for tries in range(6):
  try:
   r=get('/actions/runs/'+str(run_id));exact(r)
   z=get('/actions/runs',{'head_sha':trigger,'per_page':100});count=z['total_count'];runs=z['workflow_runs'];b.req(type(count) is int and 0<=count<=1 and len(runs)==count)
   if count==1:
    exact(runs[0]);b.req(runs[0]['workflow_id']==r['workflow_id']);wf=get('/actions/workflows/'+str(r['workflow_id']));b.req(wf['id']==r['workflow_id'] and wf['path']==path)
    if r['status']=='in_progress' and runs[0]['status']=='in_progress':
     print('EZ_DIRECT_RUN_ADMISSION pass attempt=1 exact_run=1 unique_head=1 owner=1 readonly=1',flush=True);return
  except urllib.error.HTTPError as ex:
   if ex.code not in (404,500,502,503,504):raise RuntimeError()
  except (TimeoutError,urllib.error.URLError):pass
  if tries<5:time.sleep(3*(tries+1))
 raise RuntimeError()

b.admit_actual_run=admit_actual_run

def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 fields={'legacy_date_fixture_blob','legacy_date_codec_blob'}
 z={k:x.pop(k) for k in fields}
 for v in z.values():req(type(v)is str and re.fullmatch('[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 os.environ['INPUT_JSON']=b.canon(x);l.admit();n.put(scope,z)

def exact_control(name,ref,paths):
 p=b.W/name;req(p.is_dir() and not p.is_symlink() and b.git(p,'rev-parse','HEAD')==ref and not b.git(p,'status','--porcelain'))
 for path,blob in paths.items():
  f=p/path;req(f.is_file() and not f.is_symlink() and b.git(p,'rev-parse','HEAD:'+path)==blob and b.git(p,'hash-object',str(f))==blob)

def prepare():
 l.prepare()
 z=n.read(scope);prior=n.read(n.extra)
 exact_control('date-control','0a20eada96cdc8bd9614781141e3b771ee275169',{'ci/ez-demo-live-date-r1.py':'a33f575c226d7e35b8834d29f54ca18ed86e3b59'})
 exact_control('tilt-control','1b077d85bc3030da55885efdce4af8bcce923025',{'ci/ez-demo-live-tilt-merged-r3.cjs':'abd21233442ab5d83e95201d373c96f3c5e08072','ci/ez-demo-live-tilt-merged-r3-receipt.py':'1de6216118bc295df9f39d0c633489328eddd6d0'})
 exact_control('v2-control','ef31008d95b47add8c5a323650b12943cda3758b',{})
 exact_control('v2-proof',prior['proof_ref'],{'harness/smoke-demo-oldlayout-calendar.cjs':z['legacy_date_fixture_blob'],'harness/fixture-codec.yml':z['legacy_date_codec_blob']})
 exact_control('v2-historic',prior['historical_ref'],{})
 codec=b.W/'v2-historic/harness/notice-fixture.readonly';req(codec.is_file() and not codec.is_symlink() and b.h(codec.read_bytes())==prior['historical_fixture_sha256'])
 print('EZ_LEGACY_DATE_TILT_FIXTURES exact_immutable_controls=3 private_fixture_blobs=2 historical_codec=1 no_values=1 production=0',flush=True)

def wire():
 ext=n.read(l.extra)
 data=b.mapfiles(b.wire);rows=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(data.items())]
 req(len(data)==409 and b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==ext['toast_wire_sha256'])
 req(hashlib.sha1(data['index.html'].read_bytes()).hexdigest()==ext['toast_index_sha1'] and b.h(data['index.html'].read_bytes())==ext['toast_index_sha256'])
 return ext

def transport(io,script,codec,env,limit):
 ext=wire()
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 play=b.P/'ez-faq-playwright'
 io.mkdir(mode=0o700);(io/'dist').mkdir();(io/'ez-faq-playwright').mkdir();(io/'codec').touch(mode=0o600);(io/'notice-deploy-workflow.yml').touch(mode=0o600);(io/'harness.cjs').touch(mode=0o600)
 for src in (io,script,codec,play,node,b.wire):req(src.exists() and not src.is_symlink() and ',' not in str(src))
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 e={'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','GITHUB_ACTIONS':'true','CI':'true','RUNNER_ENVIRONMENT':'github-hosted','RUNNER_TEMP':'/hark-run','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','NOTICE_ONLINE':'0',**env}
 for k,v in e.items():cmd+=['--env',k+'='+v]
 for src,dst,ro in ((io,'/hark-run',False),(b.wire,'/hark-run/dist',True),(script,'/hark-run/harness.cjs',True),(codec,'/hark-run/codec',True),(codec,'/hark-run/notice-deploy-workflow.yml',True),(play,'/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)):
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if ro else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL',str(limit),'/hark/node','/hark-run/harness.cjs']
 logfile=b.P/(io.name+'.log')
 with logfile.open('xb') as f:
  os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=limit+30).returncode
 req(logfile.stat().st_size<=8388608)
 return rc,logfile

def date():
 req(engine in ('chromium','webkit'));ext=wire();prior=n.read(n.extra)
 private_scope={'candidate_source':ext['toast_candidate_source'],'proof_ref':prior['proof_ref'],'historical_ref':prior['historical_ref'],'index_sha1':ext['toast_index_sha1'],'index_sha256':ext['toast_index_sha256']}
 n.put(b.P/'date-live-private.json',private_scope)
 ctrl=b.W/'date-control/ci/ez-demo-live-date-r1.py'
 with (b.P/'date-patch-private.log').open('xb') as f:
  os.fchmod(f.fileno(),0o600);req(subprocess.run([sys.executable,str(ctrl),'patch'],stdout=f,stderr=subprocess.STDOUT,timeout=90).returncode==0)
 # Original date adapters and harness assertions remain byte-identical to the historical patch result.
 script=b.P/'v2-online-harness/smoke-demo-oldlayout-calendar.cjs'
 io=b.P/'commerce-date-io'
 rc,logfile=transport(io,script,b.W/'v2-proof/harness/fixture-codec.yml',{'NOTICE_DEPLOY_WORKFLOW':'/hark-run/codec','HARK_PARTICLE_DIST':'/hark-run/dist','HARK_MORE_ENGINE':engine,'EXPECTED_COMBINED_INDEX_SHA':ext['toast_index_sha256']},1140)
 if rc!=0:
  # Never emit raw browser logs or private fixture values.
  print('EZ_B9_DATE_NATIVE_RED engine='+engine+' no_values=1',flush=True)
 req(rc==0)
 shutil.copyfile(logfile,io/'date-private.log');n.put(io/'date-live-private.json',private_scope)
 # Receipt assertion body remains original; only change the result metadata from fixed-live to local-wire.
 origin=ctrl.read_text();patched=origin
 for a,c in (("'fixed_live':True","'fixed_live':False"),("'deployment':s['deployment']","'local_wire':True")):
  req(patched.count(a)==1);patched=patched.replace(a,c,1)
 receipt=b.P/'commerce-date-local-receipt.py';receipt.write_text(patched);receipt.chmod(0o600)
 e=dict(os.environ);e['RUNNER_TEMP']=str(io);e['HARK_MORE_ENGINE']=engine
 with (b.P/'commerce-date-receipt.log').open('xb') as f:
  os.fchmod(f.fileno(),0o600);req(subprocess.run([sys.executable,str(receipt),'receipt'],env=e,stdout=f,stderr=subprocess.STDOUT,timeout=90).returncode==0)
 wire();print('EZ_B9_DATE_STRICT engine='+engine+' native='+str(17 if engine=='chromium' else 15)+' extras=3 landing=7 local_wire=1 synthetic_clock=1 no_upload=1 production=0',flush=True)

def tilt():
 req(engine in ('chromium','webkit'));ext=wire()
 io=b.P/'commerce-tilt-io';script=b.W/'tilt-control/ci/ez-demo-live-tilt-merged-r3.cjs'
 rc,logfile=transport(io,script,b.W/'v2-historic/harness/notice-fixture.readonly',{'EZ_TILT_LOCAL_DIST':'/hark-run/dist','EZ_TILT_INDEX_SHA256':ext['toast_index_sha256'],'EZ_TILT_SIDE':'candidate','ENGINE':engine,'IMAGE_OUTPUT':'/hark-run/hark-real-notice-screenshots'},1170)
 if rc!=0:print('EZ_B9_TILT_NATIVE_RED engine='+engine+' no_values=1',flush=True)
 req(rc==0)
 e=dict(os.environ);e['ENGINE']=engine;e['EZ_TILT_SIDE']='candidate'
 with (b.P/'commerce-tilt-receipt.log').open('xb') as f:
  os.fchmod(f.fileno(),0o600);req(subprocess.run([sys.executable,str(b.W/'tilt-control/ci/ez-demo-live-tilt-merged-r3-receipt.py'),str(io/'hark-real-notice-screenshots')],env=e,stdout=f,stderr=subprocess.STDOUT,timeout=90).returncode==0)
 wire();print('EZ_B9_TILT_STRICT engine='+engine+' normal=10 reduced=4 local_wire=1 physical_phone=0 no_upload=1 production=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','remote','date','tilt'));{'admit':admit,'prepare':prepare,'remote':n.remote,'date':date,'tilt':tilt}[sys.argv[1]]()
 except Exception as e:print('EZ_DATE_TILT_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
