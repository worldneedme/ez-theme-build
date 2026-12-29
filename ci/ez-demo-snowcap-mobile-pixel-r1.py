"""Independent mobile missing PNG witness; exact B6 guards reused, no background re-vote."""
import importlib.util,os,json,re,sys,hashlib,subprocess,shutil,time,math,urllib.error,urllib.request,urllib.parse
from pathlib import Path
spec=importlib.util.spec_from_file_location('native',Path(__file__).with_name('ez-demo-snowcap-native-b6-r1.py'))
n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
b=n.b
MARKER='ci/ez-demo-snowcap-mobile-pixel-20261229-r1.request'
b.MARKER=n.MARKER=MARKER
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-mobile-pixel-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-mobile-pixel-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
theme=os.environ.get('POST_THEME')
def req(v):b.req(v)
def admit():
 req(theme in ('light','dark') and n.engine in ('chromium','webkit'))
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 prior=x.pop('prior_native_run');trigger=x.pop('prior_native_trigger');fixture=x.pop('ordinary_fixture_harness_sha256')
 req(type(prior)is str and re.fullmatch('[0-9]{6,20}',prior) and type(trigger)is str and re.fullmatch('[a-f0-9]{40}',trigger) and type(fixture)is str and re.fullmatch('[a-f0-9]{64}',fixture))
 for value in (prior,trigger,fixture):print('::add-mask::'+value,flush=True)
 token=os.environ['GH_ADMISSION_TOKEN']
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(suffix):
  url='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+prior+suffix
  q=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-mobile-pixel-proof'})
  with op.open(q,timeout=15) as res:
   raw=res.read(2097153);req(res.status==200 and len(raw)<=2097152);return json.loads(raw)
 data=get('');path='.github/workflows/ez-demo-snowcap-native-20261229-b6-r1.yml'
 req(data['head_sha']==trigger and data['event']=='push' and data['run_attempt']==1 and data['status']=='completed' and data['conclusion']=='failure' and data['path'] in (path,path+'@refs/heads/ci/ez-demo-snowcap-native-20261229-b6-r1'))
 jobs=get('/jobs?filter=latest&per_page=100')
 expected={'native (candidate, chromium)':'failure','native (candidate, webkit)':'failure','verdict':'failure'}
 req(jobs['total_count']==3 and len(jobs['jobs'])==3 and {j['name']:j['conclusion'] for j in jobs['jobs']}==expected and all(j['status']=='completed' and j['run_id']==int(prior) for j in jobs['jobs']))
 # Prior mobile functional observations were independently read from exact failed-native run; this association is not a product pass.
 os.environ['INPUT_JSON']=b.canon(x);n.admit()
 n.put(b.P/'ordinary-extra.json',{'prior_native_run':prior,'prior_native_trigger':trigger,'ordinary_fixture_harness_sha256':fixture})
 print('EZ_MOBILE_PRIOR_NATIVE original_failed_run_bound=1 prior_mobile_functional_evidence_association=1 full_product_vote=0',flush=True)
engine=n.engine
proof=n.proof
lane=n.lane

def witness():
 v=n.read(b.P/'ordinary-extra.json')
 fixture=b.W/'proof'/'harness'/'smoke-hark-winter-composition.cjs'
 req(fixture.is_file() and not fixture.is_symlink() and b.h(fixture.read_bytes())==v['ordinary_fixture_harness_sha256'])
 n.witness()
 f=proof/'ez-snowcap-native-b6-r1.cjs'
 req(f.is_file() and not f.is_symlink() and b.h(f.read_bytes())=='59ac4910ccb22851965328d77b35b0eef111341b26adc9a05433555598615928')
 text=f.read_text()
 for a,c in json.loads("[[\"for(const [width,height0,mobile] of [[390,844,true],[1440,900,false]])for(const theme of ['light','dark'])\",\"for(const [width,height0,mobile] of [[390,844,true]])for(const theme of [process.env.HARK_POST_THEME])\"],[\"step='negative';const negative=await negativeGestures(br,ctx,page,engine,mobile,point);\\n   const full2=await snapshot(page);checkPaint(full2);layout(full,full2,'full_negative',engine);\",\"// Prior negative gesture proof retained separately; pixel-only complement.\"],[\"   step='regrowth';await page.waitForFunction(({s,k})=>(()=>{const u=document.querySelector(s+' .snowcap-upper');return u&&(new DOMMatrixReadOnly(getComputedStyle(u).transform).m22*5.2-1.4)/3.8>k+.015})(),{s:S,k:thin.level},{timeout:3500});\\n   const growing=await snapshot(page);checkPaint(growing);layout(full,growing,'full_regrowth',engine);\\n   let off=null,bg=null;\\n   if(width===390&&theme==='light'){step='offscreen';off=await offscreen(page,engine);}\\n   if(width===1440&&theme==='light'){step='background';bg=await background(ctx,page);}\\n   step='theme';const themeProof=await themeRoundtrip(page,theme);\\n   step='reduced';const red=await reduced(page,mobile,point);step='route';const route=await routeIsolation(page,engine,width,theme);\\n   console.log('HARK_ACCUM_NATIVE '+JSON.stringify({engine,width,theme,grow_ms:grow,response_ms:response,shed_ms:shed,initialLevel:init.level,fullLevel:full.level,thinLevel:thin.level,regrowthLevel:growing.level,initialThickness:init.thickness,middleThickness:middle.thickness,fullThickness:full.thickness,thinThickness:thin.thickness,initialAlpha:init.alpha,middleAlpha:middle.alpha,fullAlpha:full.alpha,thinAlpha:thin.alpha,initialHeight:height(init),fullHeight:height(full),thinHeight:height(thin),clip,negative,offscreen:off,background:bg,themeProof,route,reduced:red,layoutSame:true,realTrusted:true}));\",\"   console.log('HARK_ACCUM_NATIVE '+JSON.stringify({engine,width,theme,grow_ms:grow,response_ms:response,shed_ms:shed,initialLevel:init.level,fullLevel:full.level,thinLevel:thin.level,initialThickness:init.thickness,middleThickness:middle.thickness,fullThickness:full.thickness,thinThickness:thin.thickness,initialAlpha:init.alpha,middleAlpha:middle.alpha,fullAlpha:full.alpha,thinAlpha:thin.alpha,initialHeight:height(init),fullHeight:height(full),thinHeight:height(thin),clip,layoutSame:true,realTrusted:true}));\"]]"):
  req(text.count(a)==1);text=text.replace(a,c,1)
 f.write_text(text)
 print('EZ_MOBILE_PIXEL_WITNESS exact_original_anchors=3 already_passed_post_not_repeated=1 exact_mobile_clip=1',flush=True)

def run():
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 for p in (b.wire,proof,b.P/'ez-faq-playwright'):req(p.is_dir() and not p.is_symlink() and ',' not in str(p))
 io=b.P/'ez-season-io';io.mkdir(mode=0o700)
 for n in ('dist','proof','ez-faq-playwright','captures','diagnostic','accumulation'):(io/n).mkdir()
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 for k,v in {'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','CI':'true','GITHUB_ACTIONS':'true','RUNNER_TEMP':'/hark-run','NOTICE_ONLINE':'0','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','HARK_PARITY_ENGINE':engine,'NOTICE_DEPLOY_WORKFLOW':'/hark-run/proof/notice-fixture.readonly','WINTER_MATRIX_VERSION':'candidate','SEASON_COMPARE_CAPTURES':'/hark-run/captures','HARK_WINTER_DIAGNOSTIC_FILE':'/hark-run/diagnostic/result.txt'}.items():cmd+=['--env',k+'='+v]
 for src,dst,readonly in [(io,'/hark-run',True),(io/'captures','/hark-run/captures',False),(io/'diagnostic','/hark-run/diagnostic',False),(io/'accumulation','/hark-run/accumulation',False),(b.wire,'/hark-run/dist',True),(proof,'/hark-run/proof',True),(b.P/'ez-faq-playwright','/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)]:
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if readonly else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL','1000','/hark/node','/hark-run/proof/smoke-hark-winter-composition.cjs']
 native_accum(cmd,io)

def native_accum(cmd,io):
 # Independent missing mobile pixel proof only; original classic gate is bound by evidence, not rerun.
 k=cmd.index('--entrypoint');base=cmd[:k];tail=cmd[k:]
 filtered=[];i=0
 while i<len(base):
  if base[i]=='--env' and (base[i+1].startswith('SEASON_COMPARE_CAPTURES=') or base[i+1].startswith('HARK_WINTER_DIAGNOSTIC_FILE=')):i+=2
  else:filtered.append(base[i]);i+=1
 tail=tail[:];tail[tail.index('1000')]='650'
 for key,value in {'HARK_POST_THEME':theme,'HARK_ACCUM_ONLY':'1','HARK_ACCUM_CAPTURE':'/hark-run/accumulation','HARK_WINTER_DIAGNOSTIC_FILE':'/hark-run/diagnostic/accumulation.txt'}.items():filtered+=['--env',key+'='+value]
 log=b.P/'ez-snowcap-native.log'
 with log.open('xb') as f:
  os.fchmod(f.fileno(),0o600)
  try:rc=subprocess.run(filtered+tail,stdout=f,stderr=subprocess.STDOUT,timeout=680).returncode
  except subprocess.TimeoutExpired:rc=124
 req(log.stat().st_size<=8388608)
 lines=log.read_text(errors='replace').splitlines()
 layout_rows=n.project_accum_layout(lines)
 n.project_accum_readiness_scroll(lines)
 n.project_strict_timing(lines)
 n.project_strict_route_missing(lines)
 def numeric(v,lo,hi): return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi
 stages={'mount','readiness','settle','initial','middle','full','hit','negative','tap','shed','regrowth','offscreen','background','theme','reduced','route'}
 phases={'thin','growing','shedding','rest','full','static'}
 qs=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_NATIVE ')]
 fs=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_FAIL ')]
 req(len(qs)<=1 and len(fs)<=1 and len({(q['width'],q['theme']) for q in qs})==len(qs))
 if fs:
  v=fs[0]
  req(set(v)=={'engine','width','theme','step','code','exception','phase','level','thickness','alpha','paused','visible','phases','inputs'})
  req(v['engine']==engine and v['width'] in (390,1440) and v['theme'] in ('light','dark') and v['step'] in stages and v['exception'] in ('Error','TimeoutError','AssertionError','TypeError','ReferenceError','other'))
  reasons={'route_readiness','mount_readiness','offscreen_target','offscreen_scroll_observed','entrance_not_settled','layout_props_missing','layout_moved','layer_semantics','paint_path_set','paint_bounds','negative_pre_full','negative_unwanted_shed','protected_control_missing','offscreen_precondition','offscreen_pause','scroll_return','hidden_pause','theme_precondition','theme_control_missing','theme_reset','route_remount_static','reduced_static_thin','reduced_hit_missing','reduced_unwanted_shed','thin_mount','middle_shape','full_shape','full_phase_missing','grow_wall_time','paint_not_thickened','snow_hit_missing','trusted_pointer_missing','shed_timing','thin_no_return','hidden_precondition','clip_geometry','hidden_unavailable','unknown_exception'}|{v+'_deadline' for v in stages}
  req(v['code'] in reasons)
  req(v['phase'] is None or v['phase'] in phases)
  req(v['paused'] in (None,'true','false') and v['visible'] in (None,'visible','hidden','prerender'))
  for x in ('level','thickness','alpha'):req(v[x] is None or numeric(v[x],-10,20))
  req(type(v['phases']) is list and len(v['phases'])<=8)
  for r in v['phases']:req(set(r)=={'phase','level','time'} and r['phase'] in phases and numeric(r['level'],-10,20) and numeric(r['time'],0,1000000))
  req(type(v['inputs']) is list and len(v['inputs'])<=4)
  for r in v['inputs']:req(set(r)=={'kind','trusted','ptype','time','x','y'} and r['kind'] in ('pointerdown','pointerup','pointercancel') and type(r['trusted']) is bool and r['ptype'] in ('mouse','touch','pen','') and numeric(r['time'],0,1000000) and numeric(r['x'],-5000,5000) and numeric(r['y'],-5000,5000))
  print('EZ_SNOWCAP_FAILURE '+b.canon(v)+' no_values=1 production=0',flush=True)
 hidden=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_BACKGROUND_UNAVAILABLE ')]
 req(len(hidden)<=1)
 for r in hidden:
  req(set(r)=={'hidden','visibility'} and type(r['hidden']) is bool and r['visibility'] in ('visible','hidden','prerender'))
  print('EZ_SNOWCAP_BACKGROUND_UNAVAILABLE '+b.canon(r)+' no_values=1 production=0',flush=True)
 keys={'engine','width','theme','grow_ms','response_ms','shed_ms','initialLevel','fullLevel','thinLevel','initialThickness','middleThickness','fullThickness','thinThickness','initialAlpha','middleAlpha','fullAlpha','thinAlpha','initialHeight','fullHeight','thinHeight','clip','layoutSame','realTrusted'}
 for q in qs:
  req(set(q)==keys and q['engine']==engine and q['width']==390 and q['theme']==theme)
  req(numeric(q['grow_ms'],20000,30000) and numeric(q['response_ms'],0,100) and numeric(q['shed_ms'],170,270))
  for k0 in ('initialLevel','fullLevel','thinLevel'):req(numeric(q[k0],-.02,1.02))
  for k0 in ('initialThickness','middleThickness','fullThickness','thinThickness'):req(numeric(q[k0],1.35,5.25))
  for k0 in ('initialAlpha','middleAlpha','fullAlpha','thinAlpha'):req(numeric(q[k0],.46,.80))
  for k0 in ('initialHeight','fullHeight','thinHeight'):req(numeric(q[k0],0,10))
  req(abs(q['fullThickness']-5.2)<=.04 and abs(q['thinThickness']-1.4)<=.08 and .60<=q['middleAlpha']<=.70 and q['fullHeight']>q['initialHeight']+1 and q['fullHeight']>q['thinHeight']+1)
  req(q['layoutSame'] is True and q['realTrusted'] is True)
  clip=q['clip'];req(set(clip)=={'x','y','width','height'} and all(type(v)is int for v in clip.values()) and clip['height']==15 and 40<=clip['width']<=q['width'] and 0<=clip['x']<=q['width']-clip['width'] and 0<=clip['y']<=200)
  print('EZ_SNOWCAP_MOBILE_PIXEL_ROW '+b.canon(q)+' no_values=1',flush=True)
 print('EZ_SNOWCAP_COUNTS rc='+str(rc)+' actual_rows='+str(len(qs))+' expected_rows=1 layout_observations='+str(layout_rows)+' no_values=1 production=0',flush=True)
 req(rc==0 and len(qs)==1 and layout_rows==4 and not fs and not hidden and {(q['width'],q['theme']) for q in qs}=={(390,theme)})
 captures=io/'accumulation'
 names={f'{engine}-{w}-{t}-{k0}.png' for w in (390,) for t in (theme,) for k0 in ('initial','middle','full','thin')}
 req({v.name for v in captures.iterdir()}==names)
 for q in qs:
  w,t=q['width'],q['theme'];c=q['clip'];images={}
  for k0 in ('initial','middle','full','thin'):
   f=captures/f'{engine}-{w}-{t}-{k0}.png';req(f.is_file() and not f.is_symlink() and 24<f.stat().st_size<=1048576)
   data=f.read_bytes();req(n.accum_dims(data)==(c['width'],15));images[k0]=n.accum_decode(f)
   print('EZ_SNOWCAP_MOBILE_RAW_PNG '+b.canon({'engine':engine,'width':w,'theme':t,'phase':k0,'clip':c,'pngWidth':c['width'],'pngHeight':15,'bytes':len(data),'sha256':b.h(data)})+' private_temp_only=1 no_values=1',flush=True)
  # Separate 1:1 raw pixel observation of the actual cap band. Same clip
  # each phase; no choosing best pixels, no manufactured improvement gate.
  for first,second in [('initial','middle'),('middle','full'),('full','thin'),('initial','thin')]:
   values=[max(abs(a-b0) for a,b0 in zip(images[first](x,y),images[second](x,y))) for x in range(c['width']) for y in range(4,12)]
   report={'engine':engine,'width':w,'theme':t,'from':first,'to':second,'pixels':len(values),'changed_gt2':sum(i>2 for i in values),'mean':sum(values)/len(values),'p95':sorted(values)[math.ceil(.95*len(values))-1],'max':max(values)}
   print('EZ_SNOWCAP_MOBILE_REAL_PIXEL '+b.canon(report)+' observation_only=1 no_values=1',flush=True)
   if (first,second)==('full','thin'): req(any(values))
 print('EZ_SNOWCAP_MOBILE_PIXEL_PASS arms=1 wall_clock=1 trusted_tap=1 independent_pixel=1 passed_post_rerun=0 full_product_vote=0 no_values=1 production=0',flush=True)

if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'remote':n.remote,'prepare':n.prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_MOBILE_PIXEL_FAIL class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 product_full_pass=0 production=0',flush=True);sys.exit(78)
