"""One original Chromium dark route arm with a failure-only same-q projection."""
import os,sys,importlib.util,re,json,math,subprocess,shutil,urllib.request,urllib.parse,urllib.error,time
from pathlib import Path
spec=importlib.util.spec_from_file_location('theme13',Path(__file__).with_name('ez-demo-b13-theme-ordinary-r1.py'))
u=importlib.util.module_from_spec(spec);spec.loader.exec_module(u)
t=u.t
b=t.b;n=t.n;req=b.req;old=t.old;proof=old.proof;engine=old.engine;theme=old.theme;kind=old.kind
MARKER='ci/ez-demo-b13-route-first-q-20261229-r1.request'
u.MARKER=u.g.MARKER=t.MARKER=t.g.MARKER=t.z.MARKER=t.z.q.MARKER=t.z.p.MARKER=t.z.d.MARKER=n.MARKER=b.MARKER=MARKER
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b13-route-first-q-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b13-route-first-q-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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

b.admit_actual_run=u.g.admit_actual_run=admit_actual_run
def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 a={k:x.pop(k) for k in ('prior_b13_theme_six_run','prior_b13_theme_six_trigger')}
 for k,v in a.items():
  req(type(v)is str and re.fullmatch('[0-9]{6,20}' if k.endswith('_run') else '[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(s):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+a['prior_b13_theme_six_run']+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-route-first-q'})
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 r=get('');path='.github/workflows/ez-demo-b13-theme-ordinary-20261229-r1.yml'
 req(r['head_sha']==a['prior_b13_theme_six_trigger'] and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='failure' and r['path'] in (path,path+'@refs/heads/ci/ez-demo-b13-theme-ordinary-20261229-r1'))
 j=get('/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {v['name']:v['conclusion'] for v in j['jobs']}=={'native_ch':'failure','native_wk':'success','verdict':'failure'})
 req(all(any(s['name']=='Compile corrected exact private source and record local wire commitment' and s['conclusion']=='success' for s in v['steps']) for v in j['jobs'] if v['name']!='verdict'))
 os.environ['INPUT_JSON']=b.canon(x);u.admit()
 print('EZ_ROUTE_PRIOR_THEME_SIX exact_head=1 actual_prior_red_retained=1 no_values=1',flush=True)
def prepare():
 u.prepare()
def witness():
 u.witness()
def project():
 log=b.P/'ez-snowcap-native-warm-dark.log';req(log.is_file() and not log.is_symlink() and log.stat().st_size<=8388608)
 lines=log.read_text(errors='replace').splitlines();rows=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ROUTE_FIRST_Q_RED ')]
 req(len(rows)<=1)
 if not rows:
  print('EZ_ROUTE_FIRST_Q_OBSERVED projection=0 no_values=1',flush=True);return
 r=rows[0];req(set(r)=={'engine','width','theme','firstComplete','phase','t','level','thickness','alpha','paused','vis','hidden','card','bank','upper','bounds','art','paths','layout'} and r['engine']=='chromium' and r['width']==1440 and r['theme']=='dark' and type(r['firstComplete'])is bool and r['phase'] in (None,'thin','growing','shedding','rest','full','static') and r['paused'] in (None,'true','false') and r['vis'] in ('visible','hidden','prerender') and type(r['hidden'])is bool)
 def num(v):return type(v) in (int,float) and math.isfinite(v) and abs(v)<=1e7
 def vec(v,n0=None,allow_none=False):
  return type(v)is list and (len(v)==n0 if n0 is not None else len(v)<=6) and all(num(x) or (allow_none and x is None) for x in v)
 req(all(num(r[k]) for k in ('t','level','thickness','alpha')) and all(vec(r[k],4) for k in ('card','bank','upper','bounds')) and len(r['art'])==4 and all(vec(q,4) for q in r['art']))
 req(1<=len(r['paths'])<=16);actual_bad=0;cx,cy,cw,_=r['card']
 for i,q in enumerate(r['paths']):
  req(set(q)=={'i','box','opacity','fillNone','tested','violation'} and q['i']==i and vec(q['box'],4) and num(q['opacity']) and 0<=q['opacity']<=1 and type(q['fillNone'])is bool and type(q['tested'])is bool and q['tested']==(not q['fillNone'] and q['opacity']>.02) and vec(q['violation'],4))
  x,y,w,h=q['box'];expected=[max(0,cx-.25-x),max(0,x+w-cx-cw-.25),max(0,cy-6-y),max(0,y+h-cy-4)]
  req(all(abs(a-c)<=1e-7 for a,c in zip(q['violation'],expected)));actual_bad+=int(q['tested'] and any(a>0 for a in expected))
 req(actual_bad>0)
 l=r['layout'];req(set(l)=={'time','width','height','scrollY','routeEnter','themeSwitch','nodes'} and all(num(l[k]) for k in ('time','width','height','scrollY')) and all(type(l[k])is bool for k in ('routeEnter','themeSwitch')))
 req(set(l['nodes'])=={'card','bank','accumulation','upper','lower','anchor','board','cardParent','cabin','tree','sleigh','snowman'})
 for v in l['nodes'].values():
  if v is None:continue
  req(set(v)=={'rect','relative','matrix','translate','scale','opacity','enterClass','running','animations'} and vec(v['rect'],4) and vec(v['relative'],4) and (v['matrix'] is None or vec(v['matrix'],6,True)) and vec(v['translate'],allow_none=True) and vec(v['scale'],allow_none=True) and num(v['opacity']) and type(v['enterClass'])is bool and type(v['running'])is int and 0<=v['running']<=8 and len(v['animations'])<=8)
  for z in v['animations']:req(set(z)=={'play','time','duration'} and z['play'] in ('idle','running','paused','finished','pending','other') and all(z[k] is None or num(z[k]) for k in ('time','duration')))
 print('EZ_ROUTE_FIRST_Q_RED '+b.canon(r)+' failed_paths='+str(actual_bad)+' original_assertion_red=1 no_values=1',flush=True)
def run_native():
 f=proof/'ez-snowcap-native-b6-r1.cjs'
 expected='21da7c5a69bb0485cc1bcf9441529be9b4a9dd104ff3e9c132d9d02c54186998'
 replacement=b.W/'control'/'ci'/'ez-snowcap-route-first-q-r1.cjs'
 req(replacement.is_file() and not replacement.is_symlink() and b.h(replacement.read_bytes())==expected and f.is_file() and not f.is_symlink())
 f.write_bytes(replacement.read_bytes())
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 for p in (b.wire,proof,b.P/'ez-faq-playwright'):req(p.is_dir() and not p.is_symlink() and ',' not in str(p))
 io=b.P/('ez-season-io-'+kind+'-'+theme);io.mkdir(mode=0o700)
 for n in ('dist','proof','ez-faq-playwright','captures','diagnostic','accumulation'):(io/n).mkdir()
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 for k,v in {'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','CI':'true','GITHUB_ACTIONS':'true','RUNNER_TEMP':'/hark-run','NOTICE_ONLINE':'0','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','HARK_PARITY_ENGINE':engine,'NOTICE_DEPLOY_WORKFLOW':'/hark-run/proof/notice-fixture.readonly','WINTER_MATRIX_VERSION':'candidate','SEASON_COMPARE_CAPTURES':'/hark-run/captures','HARK_WINTER_DIAGNOSTIC_FILE':'/hark-run/diagnostic/result.txt'}.items():cmd+=['--env',k+'='+v]
 for src,dst,readonly in [(io,'/hark-run',True),(io/'captures','/hark-run/captures',False),(io/'diagnostic','/hark-run/diagnostic',False),(io/'accumulation','/hark-run/accumulation',False),(b.wire,'/hark-run/dist',True),(proof,'/hark-run/proof',True),(b.P/'ez-faq-playwright','/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)]:
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if readonly else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL','1000','/hark/node','/hark-run/proof/smoke-hark-winter-composition.cjs']
 old.native_accum(cmd,io)

def run():
 req(engine=='chromium' and theme=='dark' and kind=='warm')
 u.verify()
 try:run_native()
 except Exception:
  try:project()
  except Exception:print('EZ_ROUTE_FIRST_Q_PROJECTION_UNAVAILABLE original_failure_preserved=1 no_values=1',flush=True)
  raise
 project();print('EZ_ROUTE_ORIGINAL_DARK_PASS no_prior_red_erasure=1 no_full_product_vote=1 production=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'remote':n.remote,'prepare':prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_ROUTE_FIRST_Q_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
