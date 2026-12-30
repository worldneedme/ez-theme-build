"""Exact B17 WebKit warm transition diagnosis, original frozen gate remains authoritative."""
import importlib.util,os,sys,re,json,shutil,base64,urllib.request,urllib.parse,urllib.error,time,math,subprocess
from pathlib import Path
def module(name,file):
 spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(file))
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
s=module('theme17','ez-demo-b17-theme-ordinary-r1.py');v=s.v;p=s.p;z=s.s;r=s.r;u=s.u;t=s.t;b=s.b;n=s.n;old=s.old;proof=s.proof;engine=s.engine;theme=s.theme;kind=s.kind;req=b.req
MARKER='ci/ez-demo-b17-theme-transition-diagnostic-20261230-r1.request'
s.MARKER=s.g.MARKER=v.MARKER=v.g.MARKER=p.MARKER=p.g.MARKER=z.MARKER=z.g.MARKER=r.MARKER=u.MARKER=u.g.MARKER=t.MARKER=t.g.MARKER=t.z.MARKER=t.z.q.MARKER=t.z.p.MARKER=t.z.d.MARKER=n.MARKER=b.MARKER=MARKER
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b17-theme-transition-diagnostic-20261230-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b17-theme-transition-diagnostic-20261230-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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



b.admit_actual_run=u.g.admit_actual_run=z.g.admit_actual_run=p.g.admit_actual_run=v.g.admit_actual_run=s.g.admit_actual_run=admit_actual_run
def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique);prior=x.pop('b17_theme_provenance')
 z.prior(prior,'ez-demo-b17-theme-ordinary-20261230-r1',{'native_ch':'success','native_wk':'failure','verdict':'failure'},b'operation=one-shot-demo-preview\n')
 os.environ['INPUT_JSON']=b.canon(x);s.admit()
 print('EZ_B17_TRANSITION_PRIOR exact_head=1 historical_red_retained=1 no_values=1',flush=True)
def prepare():s.prepare()
def witness():s.witness()
def run_native():
 f=proof/'ez-snowcap-native-b6-r1.cjs'
 expected='a1a1739eef2ec044853870eddd5d0c32aedcffe1e07cbd63f405237ccd274113'
 replacement=b.W/'control'/'ci'/'ez-snowcap-b17-theme-transition-diagnostic-r1.cjs'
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



original_project=s.project
def project_diag():
 f=b.P/('ez-snowcap-native-warm-'+theme+'.log');req(f.is_file() and not f.is_symlink() and f.stat().st_size<=8388608)
 lines=f.read_text(errors='replace').splitlines()
 def rows(prefix):return [json.loads(x.split(' ',1)[1]) for x in lines if x.startswith(prefix+' ')]
 first=rows('HARK_B17_RESERVE_TRANSITION_RED');frames=rows('HARK_B17_RESERVE_TRANSITION_RAF');portals=rows('HARK_B14_ROUTE_PORTAL');owners=rows('HARK_B17_RESERVE_OWNER')
 req(len(first)<=1 and len(frames)<=1 and len(portals)<=1 and len(owners)<=1)
 if not first:
  req(not frames)
  print('EZ_B17_TRANSITION_NO_PADDING_RED captured=0 no_product_vote=1 no_values=1',flush=True);return True
 def num(v):return type(v) in (int,float) and math.isfinite(v) and abs(v)<=1e7
 def flag(v):return type(v)is bool
 def count(v,upper):return type(v)is int and 0<=v<=upper
 def lane(q):return q['engine']==engine and q['width']==1440 and q['theme']==theme
 q=first[0];req(set(q)=={'engine','width','theme','portal','owner','diagnostic'} and lane(q))
 req(portals==[{k:q[k] for k in ('engine','width','theme','portal')}] and owners==[{k:q[k] for k in ('engine','width','theme','owner')}])
 p=q['portal'];o=q['owner'];req(set(p)=={'own','offset','dx','dy','dw','clip','originPointer','bankPointer','capPointer','capOffset','padding','originZ','contentZ','fadeZ'} and all(flag(p[k]) for k in ('own','offset','clip','originPointer','bankPointer','capPointer')) and all(p[k] is None or num(p[k]) for k in ('dx','dy','dw','capOffset','padding','originZ','contentZ','fadeZ')) and p['padding']!=21)
 req(set(o)=={'current','count'} and flag(o['current']) and count(o['count'],1000))
 d=q['diagnostic'];req(type(d)is dict and flag(d['available']))
 if not d['available']:req(set(d)=={'available'})
 else:
  req(set(d)=={'available','t','routeEnter','boardOpacity','reduce','inline','transition','animations','rules','afterPadding'} and all(flag(d[k]) for k in ('routeEnter','reduce')) and all(d[k] is None or num(d[k]) for k in ('t','boardOpacity','afterPadding')))
  i=d['inline'];req(set(i)=={'top','hasTop','hasShorthand'} and (i['top'] is None or num(i['top'])) and flag(i['hasTop']) and flag(i['hasShorthand']))
  tr=d['transition'];req(set(tr)=={'all','padding','none','duration','delay'} and all(flag(tr[k]) for k in ('all','padding','none')) and all(type(tr[k])is list and len(tr[k])<=12 and all(v is None or num(v) for v in tr[k]) for k in ('duration','delay')))
  req(type(d['animations'])is list and len(d['animations'])<=12)
  for a in d['animations']:
   req(set(a)=={'target','type','padding','pending','state','current','start','timeline','duration','delay','progress','end'} and all(flag(a[k]) for k in ('target','padding','pending')) and a['type'] in ('CSSTransition','CSSAnimation','other') and a['state'] in ('idle','running','paused','finished','pending','other') and all(a[k] is None or num(a[k]) for k in ('current','start','timeline','duration','delay','progress','end')))
  v=d['rules'];req(type(v)is dict and set(v)=={'rows','count','inaccessible','truncated','media','support'} and count(v['count'],20001) and count(v['inaccessible'],4096) and all(flag(v[k]) for k in ('truncated','media','support')))
  req(set(v['rows'])=={'reserve','cap','direct','oldLocal','oldAncestor','base'})
  for a in v['rows'].values():req(set(a)=={'total','active','match','decl20','decl21','important'} and all(count(i,20001) for i in a.values()) and a['match']<=a['active']<=a['total'] and all(a[k]<=a['total'] for k in ('decl20','decl21','important')))
 print('EZ_B17_TRANSITION_RED '+b.canon(q)+' original_frozen=1 no_values=1',flush=True)
 if frames:
  f=frames[0];req(set(f)=={'engine','width','theme','frames'} and lane(f) and type(f['frames'])is list and len(f['frames'])<=8)
  for a in f['frames']:
   if a is None:continue
   req(set(a)=={'t','padding','cap','owner','routeEnter','opacity','animations'} and all(a[k] is None or num(a[k]) for k in ('t','padding','cap','opacity')) and all(flag(a[k]) for k in ('owner','routeEnter')) and type(a['animations'])is list and len(a['animations'])<=12)
   for z in a['animations']:req(set(z)=={'pending','current','start','state'} and flag(z['pending']) and z['state'] in ('idle','running','paused','finished','pending','other') and all(z[k] is None or num(z[k]) for k in ('current','start')))
  print('EZ_B17_TRANSITION_POST_RED_RAF '+b.canon(f)+' observation_only=1 original_red_retained=1 no_values=1',flush=True)
 return True
def project():
 ok=False
 try:ok=original_project()
 finally:
  try:project_diag()
  except Exception:print('EZ_B17_TRANSITION_PROJECTION_UNAVAILABLE original_red_retained=1 no_values=1',flush=True)
 return ok
def run():
 req(engine=='webkit' and theme in ('light','dark') and kind=='warm');s.run_native=run_native;s.project=project;s.run()
if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'remote':n.remote,'prepare':prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_B17_TRANSITION_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
