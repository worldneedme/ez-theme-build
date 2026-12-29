"""Read-only legacy shop replay against exact admitted new candidate bytes."""
import importlib.util,json,hashlib,os,re,shutil,subprocess,sys,tempfile,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
spec=importlib.util.spec_from_file_location('base',Path(__file__).with_name('ez-demo-toast-native-lifecycle-r1.py'))
l=importlib.util.module_from_spec(spec);spec.loader.exec_module(l)
d=l.d;n=l.n;b=l.b;req=b.req
MARKER='ci/ez-demo-b9-regression-stock-20261229-r1.request'
b.MARKER=n.MARKER=d.MARKER=l.MARKER=MARKER
scope=b.P/'commerce-extra.json';legacy=b.W/'shop-legacy-control';stock=b.W/'stock-control';oldsource=b.W/'shop-old-source';fixture=b.W/'shop-old-fixture';hide=b.W/'stock-hide-proof'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b9-regression-stock-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b9-regression-stock-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 fields={'stock_baseline_source','stock_baseline_blob','stock_hide_source','stock_hide_blob','stock_fixture_ref','stock_fixture_sha256'}
 z={k:x.pop(k) for k in fields}
 for k,v in z.items():
  req(type(v)is str and re.fullmatch('[a-f0-9]{64}' if k.endswith('sha256') else '[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 os.environ['INPUT_JSON']=b.canon(x);l.admit();n.put(scope,z)

def prepare():
 z=n.read(scope)
 f='src/views/shop/Shop.vue'
 # The current admitted private B9 carries the exact approved display-only hide blob.
 req(b.git(b.W/'toast-source','rev-parse','HEAD:'+f)==z['stock_hide_blob'])
 req(b.git(legacy,'rev-parse','HEAD')=='a75dac35883a6cb67c7e7fd97b1b5c2c929004e1' and b.git(legacy,'rev-parse','HEAD:ci/hark-shop-period-grid-run.cjs')=='cea033b8b4376183d37556796394cc40c3097047')
 req(b.git(stock,'rev-parse','HEAD')=='d96a91ee53f9ceb22506542adf348dcbae1724e7')
 for path,blob in (('ci/ez-shop-stock-native-suffix.cjs','78eca3a98f091c5ec58da7c8384e2ce9ab08bd4e'),('ci/ez-shop-stock-build.sh','ba79a733afa5b49f136b5719152c80d100cdc71a')):
  req(b.git(stock,'rev-parse','HEAD:'+path)==blob and b.git(stock,'hash-object',path)==blob)
 for p,key in ((oldsource,'stock_baseline_source'),(hide,'stock_hide_source'),(fixture,'stock_fixture_ref')):
  req(p.is_dir() and not p.is_symlink() and b.git(p,'rev-parse','HEAD')==z[key] and not b.git(p,'status','--porcelain'))
  for args in (['--get','core.sshCommand'],['--get-regexp',r'^http\\..*\\.extraheader$']):
   req(subprocess.run(['git','-C',str(p),'config','--local',*args],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==1)
 req(b.git(hide,'show','-s','--format=%P','HEAD')==z['stock_baseline_source'])
 req(b.git(hide,'diff','--name-status','--no-renames','HEAD^','HEAD')=='M\t'+f)
 for p,k in ((oldsource,'stock_baseline_blob'),(hide,'stock_hide_blob')):
  req(b.git(p,'rev-parse','HEAD:'+f)==z[k] and b.git(p,'hash-object',f)==z[k])
 aa,cc=(p.joinpath(f).read_bytes() for p in (oldsource,hide));import difflib
 req(aa[:aa.index(b'<style')]==cc[:cc.index(b'<style')]);diff=list(difflib.ndiff(aa.decode().splitlines(),cc.decode().splitlines()))
 req(len([x for x in diff if x.startswith('+ ')])==2 and not any(x.startswith('- ') for x in diff))
 a=fixture/'harness/notice-fixture.readonly';req(a.is_file() and not a.is_symlink() and b.h(a.read_bytes())==z['stock_fixture_sha256'])
 adapter=(stock/'ci/ez-shop-stock-build.sh').read_text();req(adapter.count("<<'PY'")==3)
 code=adapter.split("<<'PY'\n")[3].split('\nPY\n')[0]
 target=b.P/'commerce-stock-native.cjs';req(not target.exists())
 subprocess.run([sys.executable,'-I','-B','-c',code,str(legacy/'ci/hark-shop-period-grid-run.cjs'),str(stock/'ci/ez-shop-stock-native-suffix.cjs'),str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 target.chmod(0o600);req(target.stat().st_size<=1000000)
 l.prepare()
 fixture_copy=b.P/'commerce-notice-fixture';req(not fixture_copy.exists());fixture_copy.write_bytes(a.read_bytes());fixture_copy.chmod(0o600)
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 out=b.P/'commerce-old-dist';req(not out.exists())
 for label,cmd,limit in (('npm',['npm','ci','--ignore-scripts','--no-audit','--no-fund'],480),('build',['npm','run','build','--','--outDir',str(out)],420)):
  with (b.P/('commerce-old-'+label+'.log')).open('xb') as log:
   os.fchmod(log.fileno(),0o600);req(subprocess.run(cmd,cwd=oldsource,stdout=log,stderr=subprocess.STDOUT,timeout=limit).returncode==0)
 files=b.mapfiles(out);req(len(files)==412 and 'index.html' in files and any(k.startswith('static/js/Shop.') for k in files))
 req(not b.git(oldsource,'diff','--name-only'));shutil.rmtree(oldsource);shutil.rmtree(fixture);shutil.rmtree(hide)
 print('EZ_STOCK_OLD_PROOF exact_immutable_source=1 approved_hide_blob=1 fixture=1 old_files412=1 new_wire409=1 no_values=1 production=0',flush=True)

def run():
 z=n.read(scope)
 legacy_file=b.P/'commerce-stock-native.cjs';req(legacy_file.is_file() and not legacy_file.is_symlink())
 # Run the original body byte-for-byte; receipt metadata is legacy source context, not a B9 one-file claim.
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 p=b.P/'commerce-io';p.mkdir(mode=0o700)
 for k in ('shop-period-before','shop-period-after','ez-faq-playwright'):(p/k).mkdir()
 (p/'notice-deploy-workflow.yml').touch(mode=0o600)
 old=b.P/'commerce-old-dist';fixture_path=b.P/'commerce-notice-fixture';play=b.P/'ez-faq-playwright'
 for src in (old,b.wire,play,fixture_path,legacy_file,node,p):req(src.exists() and not src.is_symlink() and ',' not in str(src))
 data=b.mapfiles(b.wire);rows=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(data.items())]
 ext=n.read(l.extra);req(len(data)==409 and b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==ext['toast_wire_sha256'])
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none']
 for k,v in {'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','GITHUB_ACTIONS':'true','CI':'true','RUNNER_TEMP':'/hark-run','HARK_UI_ONLY':'1','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','NOTICE_ONLINE':'0'}.items():cmd+=['--env',k+'='+v]
 for src,dst,ro in ((p,'/hark-run',False),(old,'/hark-run/shop-period-before',True),(b.wire,'/hark-run/shop-period-after',True),(fixture_path,'/hark-run/notice-deploy-workflow.yml',True),(play,'/hark-run/ez-faq-playwright',True),(node,'/hark/node',True),(legacy_file,'/hark/period.cjs',True)):
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if ro else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL','1020','/hark/node','/hark/period.cjs']
 logfile=b.P/'commerce-native.log'
 with logfile.open('xb') as f:
  os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=1050).returncode
 req(logfile.stat().st_size<=8388608)
 if rc!=0:
  rows=[v for v in logfile.read_text(errors='replace').splitlines() if re.fullmatch(r'EZ_SHOP_STOCK_BLOCKED [a-z-]{1,50} (?:timeout|assert|type|other)',v)]
  if len(rows)==1:print(rows[0],flush=True)
 req(rc==0)
 out=p/'hark-shop-period-evidence';req(out.is_dir() and not out.is_symlink())
 names={f'{e}-{w}x{h}-{t}-{s}.png' for e in ('chromium','webkit') for w,h in ((1440,900),(390,1000)) for t in ('light','dark') for s in ('before','after','comparison')}
 req({x.name for x in out.iterdir()}==names|{'receipt.json'})
 for f in out.iterdir():
  req(f.is_file() and not f.is_symlink() and f.stat().st_size<=8388608)
  if f.suffix=='.png':req(f.open('rb').read(8)==b'\x89PNG\r\n\x1a\n')
 r=json.loads((out/'receipt.json').read_text());req(set(r)=={'rows','screenshots','synthetic','deployed','production'})
 req(r['screenshots']==24 and r['synthetic'] is True and r['deployed'] is False and r['production'] is False)
 req(len(r['rows'])==20 and {(x['engine'],x['w'],x['h'],x['theme']) for x in r['rows']}=={(e,w,h,t) for e in ('chromium','webkit') for w,h in ((1440,900),(390,1000),(320,1000),(768,1024),(769,1024)) for t in ('light','dark')})
 for row in r['rows']:
  req(row['healthy_before']==2 and row['healthy_after']==0 and row['warning']==1 and row['sold_out']==1 and row['purchase_enabled']==3 and row['purchase_disabled']==1 and row['period_3x3']==4 and row['keyboard']==1 and row['no_overflow'] is True)
 print('EZ_B9_STOCK_STRICT paired20=1 png24_in_runner=1 hidden_healthy=1 warning_soldout_retained=1 original_native_purchase_navigation=1 original_geometry=1 expected_new_wire=1 no_values=1 no_upload=1 production=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','remote','run'));{'admit':admit,'prepare':prepare,'remote':n.remote,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_STOCK_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
