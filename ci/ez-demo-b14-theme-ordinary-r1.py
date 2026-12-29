"""Fresh B14 six original native theme arms and independent actual own-card route proof."""
import importlib.util,os,sys,re,json,shutil,base64,urllib.request,urllib.parse,urllib.error,time,hashlib,math,subprocess
from pathlib import Path
def module(name,file):
 spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(file))
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
r=module('route13','ez-demo-b13-route-first-q-r1.py');u=r.u;t=u.t;b=t.b;n=t.n;old=t.old;proof=old.proof;engine=old.engine;theme=old.theme;kind=old.kind;req=b.req
g=module('map14','ez-b14-theme-map-r1.py')
MARKER='ci/ez-demo-b14-theme-ordinary-20261229-r1.request'
r.MARKER=u.MARKER=u.g.MARKER=t.MARKER=t.g.MARKER=t.z.MARKER=t.z.q.MARKER=t.z.p.MARKER=t.z.d.MARKER=n.MARKER=b.MARKER=g.MARKER=MARKER
extra=b.P/'b14-theme-extra.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b14-theme-ordinary-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b14-theme-ordinary-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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


b.admit_actual_run=u.g.admit_actual_run=g.admit_actual_run=admit_actual_run
def prior(p,suffix,jobs,marker):
 req(set(p)=={'run_id','control','trigger'} and type(p['run_id'])is int and p['run_id']>0 and g.dig(p['control'],40) and g.dig(p['trigger'],40))
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(s):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-theme-b14'})
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 rid=str(p['run_id']);run=get('/actions/runs/'+rid);path='.github/workflows/'+suffix+'.yml';branch='ci/'+suffix
 req(run['head_sha']==p['trigger'] and run['event']=='push' and run['run_attempt']==1 and run['status']=='completed' and run['conclusion']==('success' if all(v=='success' for v in jobs.values()) else 'failure') and run['path'] in (path,path+'@refs/heads/'+branch))
 j=get('/actions/runs/'+rid+'/jobs?filter=latest&per_page=100');req(j['total_count']==len(jobs) and {v['name']:v['conclusion'] for v in j['jobs']}==jobs)
 one=get('/actions/runs?head_sha='+p['trigger']+'&per_page=100');req(one['total_count']==1 and one['workflow_runs'][0]['id']==p['run_id'])
 cmp=get('/compare/'+p['control']+'...'+p['trigger']);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==branch+'.request')
 req(base64.b64decode(get('/contents/'+branch+'.request?ref='+p['trigger'])['content'])==marker)
def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique);m=x.pop('b14_map');expected=x.pop('b14_expected');p=x.pop('b14_map_provenance');route=x.pop('b13_route_provenance')
 req(set(expected)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and (expected['canonical_count'],expected['wire_count'])==(413,409) and all(g.dig(expected[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')))
 req(m['approved_control']==x['approved_control'] and m['approved_trigger']==x['approved_trigger'] and m['source_repository']==x['source_repository'] and m['candidate_parent']==x['b13_map']['candidate_source'] and m['prior_b13_digests']==x['b13_expected'] and m['prior_b13_map']==x['b13_map_provenance'])
 prior(p,'ez-b14-exact-compiled-map-20261229-r1',{'compile_a':'success','compile_b':'success','verdict':'success'},b'run\n')
 prior(route,'ez-demo-b13-route-first-q-20261229-r1',{'native_ch':'failure','verdict':'failure'},b'operation=one-shot-demo-preview\n')
 for k in ('canonical','wire','index1','index2'):print('::add-mask::'+expected[k],flush=True)
 os.environ['INPUT_JSON']=b.canon(x);r.admit()
 os.environ['INPUT_JSON']=b.canon(m);g.LANE='compile_a' if engine=='chromium' else 'compile_b';g.admit();n.put(extra,expected)
def prepare():
 # Reuse original fixture/B12 baseline preparation, not another B13 build.
 t.prepare();x=g.read();expected=n.read(extra);g.source_proof(x)
 dest=b.P/'exact-map-b14-after-wire';actual,excluded=g.build(b.W/'b14-source',dest,x['candidate_source'],'candidate')
 req(actual==expected and {row[0] for row in excluded}==g.EXCLUDE and len(excluded)==4)
 for k,digest,size in excluded:
  raw=g.git(b.W/'b14-before','show',x['candidate_parent']+':public/'+k,raw=True);req(len(raw)==size and g.h(raw)==digest)
 prior_wire=b.P/'theme-b14-old-b12-wire';req(not prior_wire.exists());b.wire.rename(prior_wire);dest.rename(b.wire)
 verify()
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('b14_theme_exact=1\n')
 print('EZ_B14_THEME_BYTES exact_expected4=1 canonical413=1 wire409=1 tutorials107=1 source_inverse=1 prior_map_closed=1 no_values=1 production=0',flush=True)
def verify():
 x=n.read(extra);files=g.files(b.wire);rows=[[k,g.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(files.items())];req(len(rows)==409 and g.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==x['wire'])
 raw=files['index.html'].read_bytes();req(hashlib.sha1(raw).hexdigest()==x['index1'] and g.h(raw)==x['index2'])
def witness():t.witness()
def project():
 log=b.P/('ez-snowcap-native-warm-'+theme+'.log');req(log.is_file() and not log.is_symlink() and log.stat().st_size<=8388608)
 lines=log.read_text(errors='replace').splitlines();rows=[(x.startswith('HARK_ROUTE_FIRST_Q_RED '),json.loads(x.split(' ',1)[1])) for x in lines if x.startswith(('HARK_ROUTE_FIRST_Q_RED ','HARK_ROUTE_FIRST_Q_PASS '))]
 req(len(rows)<=1)
 if not rows:
  print('EZ_ROUTE_FIRST_Q_OBSERVED projection=0 no_values=1',flush=True);return
 is_red,r=rows[0];req(set(r)=={'engine','width','theme','firstComplete','phase','t','level','thickness','alpha','paused','vis','hidden','card','bank','upper','bounds','art','paths','layout'} and r['engine']==engine and r['width']==1440 and r['theme']==theme and type(r['firstComplete'])is bool and r['phase'] in (None,'thin','growing','shedding','rest','full','static') and r['paused'] in (None,'true','false') and r['vis'] in ('visible','hidden','prerender') and type(r['hidden'])is bool)
 def num(v):return type(v) in (int,float) and math.isfinite(v) and abs(v)<=1e7
 def vec(v,n0=None,allow_none=False):
  return type(v)is list and (len(v)==n0 if n0 is not None else len(v)<=6) and all(num(x) or (allow_none and x is None) for x in v)
 req(all(num(r[k]) for k in ('t','level','thickness','alpha')) and all(vec(r[k],4) for k in ('card','bank','upper','bounds')) and len(r['art'])==4 and all(vec(q,4) for q in r['art']))
 req(1<=len(r['paths'])<=16);actual_bad=0;cx,cy,cw,_=r['card']
 for i,q in enumerate(r['paths']):
  req(set(q)=={'i','box','opacity','fillNone','tested','violation'} and q['i']==i and vec(q['box'],4) and num(q['opacity']) and 0<=q['opacity']<=1 and type(q['fillNone'])is bool and type(q['tested'])is bool and q['tested']==(not q['fillNone'] and q['opacity']>.02) and vec(q['violation'],4))
  x,y,w,h=q['box'];expected=[max(0,cx-.25-x),max(0,x+w-cx-cw-.25),max(0,cy-6-y),max(0,y+h-cy-4)]
  req(all(abs(a-c)<=1e-7 for a,c in zip(q['violation'],expected)));actual_bad+=int(q['tested'] and any(a>0 for a in expected))
 req((actual_bad>0)==is_red)
 l=r['layout'];req(set(l)=={'time','width','height','scrollY','routeEnter','themeSwitch','nodes'} and all(num(l[k]) for k in ('time','width','height','scrollY')) and all(type(l[k])is bool for k in ('routeEnter','themeSwitch')))
 req(set(l['nodes'])=={'card','bank','accumulation','upper','lower','anchor','board','cardParent','cabin','tree','sleigh','snowman'})
 for v in l['nodes'].values():
  if v is None:continue
  req(set(v)=={'rect','relative','matrix','translate','scale','opacity','enterClass','running','animations'} and vec(v['rect'],4) and vec(v['relative'],4) and (v['matrix'] is None or vec(v['matrix'],6,True)) and vec(v['translate'],allow_none=True) and vec(v['scale'],allow_none=True) and num(v['opacity']) and type(v['enterClass'])is bool and type(v['running'])is int and 0<=v['running']<=8 and len(v['animations'])<=8)
  for z in v['animations']:req(set(z)=={'play','time','duration'} and z['play'] in ('idle','running','paused','finished','pending','other') and all(z[k] is None or num(z[k]) for k in ('time','duration')))
 print('EZ_B14_THEME_FIRST_Q '+b.canon(r)+' failed_paths='+str(actual_bad)+' original_red='+str(int(is_red))+' no_values=1',flush=True)
 portal=[json.loads(v.split(' ',1)[1]) for v in lines if v.startswith('HARK_B14_ROUTE_PORTAL ')]
 req(len(portal)<=1)
 if is_red:req(not portal)
 ok=False
 if portal:
  w=portal[0];req(set(w)=={'engine','width','theme','portal'} and w['engine']==engine and w['theme']==theme and w['width']==1440)
  p=w['portal']
  if p is not None:
   req(set(p)=={'own','offset','dx','dy','dw','clip','originPointer','bankPointer','capPointer','capOffset','padding','originZ','contentZ','fadeZ'} and all(type(p[k])is bool for k in ('own','offset','clip','originPointer','bankPointer','capPointer')) and all(p[k] is None or num(p[k]) for k in ('dx','dy','dw','capOffset','padding','originZ','contentZ','fadeZ')))
   ok=all(p[k] is True for k in ('own','offset','clip','originPointer','bankPointer','capPointer')) and all(num(p[k]) and abs(p[k])<=.25 for k in ('dx','dy','dw')) and p['capOffset']==-7 and p['padding']==21 and p['originZ']==4 and p['contentZ']==1 and num(p['fadeZ']) and p['fadeZ']>p['contentZ']
  print('EZ_B14_THEME_PORTAL '+b.canon(w)+' original_q_independent=1 pass='+str(int(ok))+' no_values=1',flush=True)
 return not is_red and ok
def run_native():
 f=proof/'ez-snowcap-native-b6-r1.cjs'
 expected='153954ab55b84a0d6fa0b64826b77b228e68a3c4f85f0f1df1067185d56c76a0'
 replacement=b.W/'control'/'ci'/'ez-snowcap-b14-theme-route-r1.cjs'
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
 verify()
 if kind=='warm':
  try:run_native()
  except Exception:
   try:project()
   except Exception:print('EZ_B14_THEME_PROJECTION_UNAVAILABLE original_failure_preserved=1 no_values=1',flush=True)
   raise
  req(project() is True);return
 req(kind=='early')
 if engine!='webkit':old.run();return
 work=b.P/'ordinary-product';work.mkdir(mode=0o700);env=dict(os.environ);env.update(ORDINARY_WIRE=str(b.wire),ORDINARY_FIXTURE=str(b.P/'ordinary-fixture'),ORDINARY_WORK=str(work),ORDINARY_THEME='light')
 import subprocess
 subprocess.run(['bash',str(b.W/'control'/'ci'/'ez-demo-snowcap-early-native-r1.sh')],env=env,check=True,timeout=900)

if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'remote':n.remote,'prepare':prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_B14_THEME_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
