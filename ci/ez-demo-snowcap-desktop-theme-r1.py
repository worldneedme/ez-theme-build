"""Independent desktop theme-boundary diagnosis and original raw pixels; exact B6 guards reused, no background re-vote."""
import importlib.util,os,json,re,sys,hashlib,subprocess,shutil,time,math,urllib.error,urllib.request,urllib.parse
from pathlib import Path
spec=importlib.util.spec_from_file_location('native',Path(__file__).with_name('ez-demo-snowcap-native-b6-r1.py'))
n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
b=n.b
MARKER='ci/ez-demo-snowcap-desktop-theme-20261229-r1.request'
b.MARKER=n.MARKER=MARKER
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-desktop-theme-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-desktop-theme-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 req(theme=='light')
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 desktop_run=x.pop('prior_desktop_post_run');desktop_trigger=x.pop('prior_desktop_post_trigger')
 req(type(desktop_run)is str and re.fullmatch('[0-9]{6,20}',desktop_run) and type(desktop_trigger)is str and re.fullmatch('[a-f0-9]{40}',desktop_trigger))
 ordinary8=x.pop('prior_ordinary_r8_run');ordinary8_trigger=x.pop('prior_ordinary_r8_trigger')
 req(type(ordinary8)is str and re.fullmatch('[0-9]{6,20}',ordinary8) and type(ordinary8_trigger)is str and re.fullmatch('[a-f0-9]{40}',ordinary8_trigger))
 ordinary_run=x.pop('prior_ordinary_run');ordinary_trigger=x.pop('prior_ordinary_trigger')
 ordinary2=x.pop('prior_ordinary_r2_run');ordinary2_trigger=x.pop('prior_ordinary_r2_trigger')
 ordinary3=x.pop('prior_ordinary_r3_run');ordinary3_trigger=x.pop('prior_ordinary_r3_trigger')
 ordinary4=x.pop('prior_ordinary_r4_run');ordinary4_trigger=x.pop('prior_ordinary_r4_trigger')
 ordinary5=x.pop('prior_ordinary_r5_run');ordinary5_trigger=x.pop('prior_ordinary_r5_trigger')
 ordinary6=x.pop('prior_ordinary_r6_run');ordinary6_trigger=x.pop('prior_ordinary_r6_trigger')
 ordinary7=x.pop('prior_ordinary_r7_run');ordinary7_trigger=x.pop('prior_ordinary_r7_trigger')
 capability=x.pop('ordinary_popup_capability_run');capability_trigger=x.pop('ordinary_popup_capability_trigger')
 req(all(type(v)is str and re.fullmatch('[0-9]{6,20}',v) for v in (ordinary7,capability)) and all(type(v)is str and re.fullmatch('[a-f0-9]{40}',v) for v in (ordinary7_trigger,capability_trigger)))
 req(type(ordinary6)is str and re.fullmatch('[0-9]{6,20}',ordinary6) and type(ordinary6_trigger)is str and re.fullmatch('[a-f0-9]{40}',ordinary6_trigger))
 req(type(ordinary5)is str and re.fullmatch('[0-9]{6,20}',ordinary5) and type(ordinary5_trigger)is str and re.fullmatch('[a-f0-9]{40}',ordinary5_trigger))
 req(type(ordinary4)is str and re.fullmatch('[0-9]{6,20}',ordinary4) and type(ordinary4_trigger)is str and re.fullmatch('[a-f0-9]{40}',ordinary4_trigger))
 req(type(ordinary3)is str and re.fullmatch('[0-9]{6,20}',ordinary3) and type(ordinary3_trigger)is str and re.fullmatch('[a-f0-9]{40}',ordinary3_trigger))
 req(type(ordinary2)is str and re.fullmatch('[0-9]{6,20}',ordinary2) and type(ordinary2_trigger)is str and re.fullmatch('[a-f0-9]{40}',ordinary2_trigger))
 req(type(ordinary_run)is str and re.fullmatch('[0-9]{6,20}',ordinary_run) and type(ordinary_trigger)is str and re.fullmatch('[a-f0-9]{40}',ordinary_trigger))
 req(n.engine in ('chromium','webkit') and theme=='light')
 prior=x.pop('prior_native_run');trigger=x.pop('prior_native_trigger');fixture=x.pop('ordinary_fixture_harness_sha256')
 req(type(prior)is str and re.fullmatch('[0-9]{6,20}',prior) and type(trigger)is str and re.fullmatch('[a-f0-9]{40}',trigger) and type(fixture)is str and re.fullmatch('[a-f0-9]{64}',fixture))
 # Prior native run is immutable evidence association only, never a vote here.
 token=os.environ['GH_ADMISSION_TOKEN']
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 url='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+prior
 q=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-ordinary-proof'})
 with op.open(q,timeout=15) as res:
  data=json.loads(res.read(2097153));req(res.status==200 and data['head_sha']==trigger and data['event']=='push' and data['run_attempt']==1 and data['status']=='completed' and data['conclusion']=='failure' and data['path'] in ('.github/workflows/ez-demo-snowcap-native-20261229-b6-r1.yml','.github/workflows/ez-demo-snowcap-native-20261229-b6-r1.yml@refs/heads/ci/ez-demo-snowcap-native-20261229-b6-r1'))
 # Earlier actual ordinary background result: bind sole WK light success, no full-product vote.
 def get_prior(suffix,run=ordinary_run):
  u='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+run+suffix
  q=urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-ordinary-proof'})
  with op.open(q,timeout=15) as res:
   raw=res.read(2097153);req(res.status==200 and len(raw)<=2097152);return json.loads(raw)
 old=get_prior('');old_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r1.yml'
 req(old['head_sha']==ordinary_trigger and old['event']=='push' and old['run_attempt']==1 and old['status']=='completed' and old['conclusion']=='failure' and old['path'] in (old_path,old_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r1'))
 jobs=get_prior('/jobs?filter=latest&per_page=100');expected={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','native (candidate, webkit, dark)':'failure','native (candidate, webkit, light)':'success','verdict':'failure'}
 req(jobs['total_count']==5 and len(jobs['jobs'])==5 and {j['name']:j['conclusion'] for j in jobs['jobs']}==expected and all(j['status']=='completed' and j['run_id']==int(ordinary_run) for j in jobs['jobs']))
 old2=get_prior('',ordinary2);old2_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r2.yml'
 req(old2['head_sha']==ordinary2_trigger and old2['event']=='push' and old2['run_attempt']==1 and old2['status']=='completed' and old2['conclusion']=='failure' and old2['path'] in (old2_path,old2_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r2'))
 jobs2=get_prior('/jobs?filter=latest&per_page=100',ordinary2);expected2={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','native (candidate, webkit, dark)':'success','verdict':'failure'}
 req(jobs2['total_count']==4 and len(jobs2['jobs'])==4 and {j['name']:j['conclusion'] for j in jobs2['jobs']}==expected2 and all(j['status']=='completed' and j['run_id']==int(ordinary2) for j in jobs2['jobs']))
 old3=get_prior('',ordinary3);old3_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r3.yml'
 req(old3['head_sha']==ordinary3_trigger and old3['event']=='push' and old3['run_attempt']==1 and old3['status']=='completed' and old3['conclusion']=='failure' and old3['path'] in (old3_path,old3_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r3'))
 jobs3=get_prior('/jobs?filter=latest&per_page=100',ordinary3);expected3={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','verdict':'failure'}
 req(jobs3['total_count']==3 and len(jobs3['jobs'])==3 and {j['name']:j['conclusion'] for j in jobs3['jobs']}==expected3 and all(j['status']=='completed' and j['run_id']==int(ordinary3) for j in jobs3['jobs']))
 old4=get_prior('',ordinary4);old4_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r4.yml'
 req(old4['head_sha']==ordinary4_trigger and old4['event']=='push' and old4['run_attempt']==1 and old4['status']=='completed' and old4['conclusion']=='failure' and old4['path'] in (old4_path,old4_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r4'))
 jobs4=get_prior('/jobs?filter=latest&per_page=100',ordinary4);expected4={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','verdict':'failure'}
 req(jobs4['total_count']==3 and len(jobs4['jobs'])==3 and {j['name']:j['conclusion'] for j in jobs4['jobs']}==expected4 and all(j['status']=='completed' and j['run_id']==int(ordinary4) for j in jobs4['jobs']))
 old5=get_prior('',ordinary5);old5_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r5.yml'
 req(old5['head_sha']==ordinary5_trigger and old5['event']=='push' and old5['run_attempt']==1 and old5['status']=='completed' and old5['conclusion']=='failure' and old5['path'] in (old5_path,old5_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r5'))
 jobs5=get_prior('/jobs?filter=latest&per_page=100',ordinary5);expected5={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','verdict':'failure'}
 req(jobs5['total_count']==3 and len(jobs5['jobs'])==3 and {j['name']:j['conclusion'] for j in jobs5['jobs']}==expected5 and all(j['status']=='completed' and j['run_id']==int(ordinary5) for j in jobs5['jobs']))
 old6=get_prior('',ordinary6);old6_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r6.yml'
 req(old6['head_sha']==ordinary6_trigger and old6['event']=='push' and old6['run_attempt']==1 and old6['status']=='completed' and old6['conclusion']=='failure' and old6['path'] in (old6_path,old6_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r6'))
 jobs6=get_prior('/jobs?filter=latest&per_page=100',ordinary6);expected6={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','verdict':'failure'}
 req(jobs6['total_count']==3 and len(jobs6['jobs'])==3 and {j['name']:j['conclusion'] for j in jobs6['jobs']}==expected6 and all(j['status']=='completed' and j['run_id']==int(ordinary6) for j in jobs6['jobs']))
 old7=get_prior('',ordinary7);old7_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r7.yml'
 req(old7['head_sha']==ordinary7_trigger and old7['event']=='push' and old7['run_attempt']==1 and old7['status']=='completed' and old7['conclusion']=='failure' and old7['path'] in (old7_path,old7_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r7'))
 jobs7=get_prior('/jobs?filter=latest&per_page=100',ordinary7);expected7={'native (candidate, chromium, light)':'failure','native (candidate, chromium, dark)':'failure','verdict':'failure'}
 req(jobs7['total_count']==3 and len(jobs7['jobs'])==3 and {j['name']:j['conclusion'] for j in jobs7['jobs']}==expected7 and all(j['status']=='completed' and j['run_id']==int(ordinary7) for j in jobs7['jobs']))
 cap=get_prior('',capability);cap_path='.github/workflows/ez-native-wm-ch-popup-20261229-r1.yml'
 req(cap['head_sha']==capability_trigger and cap['event']=='push' and cap['run_attempt']==1 and cap['status']=='completed' and cap['conclusion']=='failure' and cap['path'] in (cap_path,cap_path+'@refs/heads/ci/ez-native-wm-ch-popup-20261229-r1'))
 cj=get_prior('/jobs?filter=latest&per_page=100',capability);ce={'probe (independent)':'success','probe (popup)':'failure','probe (normal_opener)':'success','verdict':'failure'}
 req(cj['total_count']==4 and len(cj['jobs'])==4 and {j['name']:j['conclusion'] for j in cj['jobs']}==ce and all(j['status']=='completed' and j['run_id']==int(capability) for j in cj['jobs']))
 old8=get_prior('',ordinary8);old8_path='.github/workflows/ez-demo-snowcap-ordinary-background-20261229-r8.yml'
 req(old8['head_sha']==ordinary8_trigger and old8['event']=='push' and old8['run_attempt']==1 and old8['status']=='completed' and old8['conclusion']=='success' and old8['path'] in (old8_path,old8_path+'@refs/heads/ci/ez-demo-snowcap-ordinary-background-20261229-r8'))
 jobs8=get_prior('/jobs?filter=latest&per_page=100',ordinary8);expected8={'native (candidate, chromium, light)':'success','native (candidate, chromium, dark)':'success','verdict':'success'}
 req(jobs8['total_count']==3 and len(jobs8['jobs'])==3 and {j['name']:j['conclusion'] for j in jobs8['jobs']}==expected8 and all(j['status']=='completed' and j['run_id']==int(ordinary8) for j in jobs8['jobs']))
 oldnative=get_prior('/jobs?filter=latest&per_page=100',prior)
 expected_native={'native (candidate, chromium)':'failure','native (candidate, webkit)':'failure','verdict':'failure'}
 req(oldnative['total_count']==3 and len(oldnative['jobs'])==3 and {j['name']:j['conclusion'] for j in oldnative['jobs']}==expected_native and all(j['status']=='completed' and j['run_id']==int(prior) for j in oldnative['jobs']))
 dp=get_prior('',desktop_run);dp_path='.github/workflows/ez-demo-snowcap-desktop-post-20261229-r1.yml'
 req(dp['head_sha']==desktop_trigger and dp['event']=='push' and dp['run_attempt']==1 and dp['status']=='completed' and dp['conclusion']=='failure' and dp['path'] in (dp_path,dp_path+'@refs/heads/ci/ez-demo-snowcap-desktop-post-20261229-r1'))
 dj=get_prior('/jobs?filter=latest&per_page=100',desktop_run);de={f'native (candidate, {e}, {t})':'failure' for e in ('chromium','webkit') for t in ('light','dark')};de['verdict']='failure'
 req(dj['total_count']==5 and len(dj['jobs'])==5 and {j['name']:j['conclusion'] for j in dj['jobs']}==de and all(j['status']=='completed' and j['run_id']==int(desktop_run) for j in dj['jobs']))
 print('EZ_DESKTOP_PRIOR_POST original_failure_four=1 theme_boundary_diagnosis_only=1 no_full_product_vote=1',flush=True)
 print('EZ_DESKTOP_PRIOR_BACKGROUND wk_light_success=1 wk_dark_success=1 ch_light_success=1 ch_dark_success=1 original_native_red_retained=1 independent_post_only=1 no_full_product_vote=1',flush=True)
 os.environ['INPUT_JSON']=b.canon(x);n.admit()
 n.put(b.P/'ordinary-extra.json',{'prior_native_run':prior,'prior_native_trigger':trigger,'ordinary_fixture_harness_sha256':fixture})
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
 for a,c in json.loads("[[\"for(const [width,height0,mobile] of [[390,844,true],[1440,900,false]])for(const theme of ['light','dark'])\",\"for(const [width,height0,mobile] of [[1440,900,false]])for(const theme of ['light'])\"],[\"step='negative';const negative=await negativeGestures(br,ctx,page,engine,mobile,point);\\n   const full2=await snapshot(page);checkPaint(full2);layout(full,full2,'full_negative',engine);\",\"const negative=null; // independently passed in the exact previous desktop proof\"],[\"   if(width===390&&theme==='light'){step='offscreen';off=await offscreen(page,engine);}\\n   if(width===1440&&theme==='light'){step='background';bg=await background(ctx,page);}\",\"   // Exact previous real window background evidence retained, not repeated.\"],[\"   await take('thin');\",\"   await take('thin');\\n   console.log('HARK_DESKTOP_PIXEL_CLIP '+JSON.stringify({engine,width,theme,clip}));\"],[\"async function themeRoundtrip(page,theme){\",\"function themeProjection(q){\\n if(!q)return null;\\n const [cx,cy,cw]=q.card;\\n return {time:q.t,phase:q.phase,level:q.level,thickness:q.thickness,alpha:q.alpha,card:q.card,\\n  paths:q.paths.map((p,i)=>({i,box:p.box,opacity:p.opacity,painted:p.fill!=='none'&&p.opacity>.02,\\n   delta:[cx-.25-p.box[0],p.box[0]+p.box[2]-(cx+cw+.25),cy-6-p.box[1],p.box[1]+p.box[3]-(cy+4)]})),\\n  theme:q.layoutDiag.theme,themeSwitch:q.layoutDiag.themeSwitch,routeEnter:q.layoutDiag.routeEnter,\\n  nodes:Object.fromEntries(['card','bank','accumulation','upper','lower','anchor','board','cardParent'].map(k=>[k,q.layoutDiag.nodes[k]]))};\\n}\\nasync function themeLater(page,engine,theme,expectDark){\\n for(let i=0;i<8;i++){\\n  const ok=await page.evaluate(()=>new Promise(resolve=>{const t=setTimeout(()=>resolve(false),120);requestAnimationFrame(()=>{clearTimeout(t);resolve(true)})})).catch(()=>false);\\n  if(!ok)break;\\n  const q=await snapshot(page).catch(()=>null);\\n  const extra=await page.evaluate(()=>{\\n   const r=document.querySelector('.winter-snow-origin.is-active.is-christmas'),e=r?.querySelector('.winter-paper-accumulation');\\n   const finite=x=>Number.isFinite(x)?x:null;\\n   const rect=n=>{const a=n.getBoundingClientRect();return [a.x,a.y,a.width,a.height]};\\n   const mat=m=>m?[m.a,m.b,m.c,m.d,m.e,m.f].map(finite):null;\\n   const obj=n=>{\\n    if(!n)return null;const s=getComputedStyle(n);let transform=null;\\n    try{transform=mat(new DOMMatrixReadOnly(s.transform==='none'?'matrix(1,0,0,1,0,0)':s.transform))}catch{}\\n    return {rect:rect(n),ctm:typeof n.getScreenCTM==='function'?mat(n.getScreenCTM()):null,transform,\\n     style:[s.top,s.left,s.width,s.height,s.getPropertyValue('--ws-cap-offset-y'),s.getPropertyValue('--ws-cap-height')].map(v=>finite(parseFloat(v))),\\n     running:n.getAnimations().filter(a=>a.playState==='running'||a.playState==='pending').length};\\n   };\\n   const v=e?.viewBox?.baseVal,scheme=getComputedStyle(document.documentElement).colorScheme;\\n   return {time:performance.now(),theme:document.documentElement.classList.contains('dark-theme')?'dark':'light',\\n    darkLayer:!!e?.classList.contains('is-dark'),themeSwitch:document.body.classList.contains('theme-switching'),\\n    colorScheme:['normal','light','dark','light dark','dark light','only light','only dark'].includes(scheme)?scheme:'other',\\n    viewBox:v?[v.x,v.y,v.width,v.height]:null,\\n    nodes:{root:obj(r),cap:obj(e),wrap:obj(e?.closest('.winter-snow-cap-wrap')),body:obj(e?.closest('.winter-snow-cap-body')),\\n     upper:obj(e?.querySelector('.snowcap-upper')),lower:obj(e?.querySelector('.snowcap-lower')),shake:obj(e?.querySelector('.snowcap-shake')),\\n     alpha:obj(e?.querySelector('.snowcap-alpha')),card:obj(document.querySelector('.dashboard-container .welcome-card'))}};\\n  }).catch(()=>null);\\n  console.log('HARK_DESKTOP_THEME_LATER '+JSON.stringify({engine,theme,expectDark,frame:i+1,originalSample:false,sample:themeProjection(q),extra}));\\n }\\n}\\nasync function themeRoundtrip(page,theme,engine){\"],[\"  const q=await snapshot(page);checkPaint(q);\\n  must(q.level>=before.level-.025,'theme_reset');\",\"  const q=await snapshot(page);\\n  try{checkPaint(q);must(q.level>=before.level-.025,'theme_reset');}\\n  catch(err){\\n   console.log('HARK_DESKTOP_THEME_ORIGINAL '+JSON.stringify({engine,theme,expectDark,code:err?.accumCode??'unknown',passed:false,before:themeProjection(before),sample:themeProjection(q)}));\\n   if(err?.accumCode==='paint_bounds'){try{await themeLater(page,engine,theme,expectDark)}catch{}}\\n   throw err;\\n  }\\n  console.log('HARK_DESKTOP_THEME_ORIGINAL '+JSON.stringify({engine,theme,expectDark,code:'pass',passed:true,before:themeProjection(before),sample:themeProjection(q)}));\"],[\"step='theme';const themeProof=await themeRoundtrip(page,theme);\",\"step='theme';const themeProof=await themeRoundtrip(page,theme,engine);\"],[\"   step='reduced';const red=await reduced(page,mobile,point);step='route';const route=await routeIsolation(page,engine,width,theme);\",\"   const red=null,route=null; // diagnostic lane is not a vote on the independent post checks\"]]"):
  req(text.count(a)==1);text=text.replace(a,c,1)
 f.write_text(text)
 print('EZ_DESKTOP_THEME_WITNESS exact_original_anchors=8 old_background_not_repeated=1 mobile_not_repeated=1 negative_not_repeated=1 first_snapshot_original=1',flush=True)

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

def project_theme(lines):
 def finite(v,lo=-1000000,hi=1000000):return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi
 def vec(v,n,nullable=False):return type(v)is list and len(v)==n and all((nullable and x is None) or finite(x) for x in v)
 phases={'thin','growing','shedding','rest','full','static'}
 def frame(v):
  if v is None:return None
  req(set(v)=={'time','phase','level','thickness','alpha','card','paths','theme','themeSwitch','routeEnter','nodes'} and finite(v['time'],0,1000000) and v['phase'] in phases and all(finite(v[k],-10,20) for k in ('level','thickness','alpha')) and vec(v['card'],4) and v['theme'] in ('light','dark') and all(type(v[k])is bool for k in ('themeSwitch','routeEnter')))
  cx,cy,cw,_=v['card'];req(type(v['paths'])is list and len(v['paths'])<=16)
  bad=False
  for i,p in enumerate(v['paths']):
   req(set(p)=={'i','box','opacity','painted','delta'} and p['i']==i and vec(p['box'],4) and finite(p['opacity'],0,1) and type(p['painted'])is bool and vec(p['delta'],4))
   x,y,w,h=p['box'];expect=[cx-.25-x,x+w-(cx+cw+.25),cy-6-y,y+h-(cy+4)]
   req(all(abs(a-c)<1e-6 for a,c in zip(p['delta'],expect)))
   bad=bad or (p['painted'] and any(a>0 for a in p['delta']))
  ids={'card','bank','accumulation','upper','lower','anchor','board','cardParent'};req(set(v['nodes'])==ids)
  for k,q in v['nodes'].items():
   if q is None:continue
   req(set(q)=={'rect','relative','matrix','translate','scale','identity','opacity','enterClass','running','animations'} and vec(q['rect'],4) and vec(q['relative'],4) and (q['matrix'] is None or vec(q['matrix'],6,True)) and q['identity']==k and finite(q['opacity'],0,1) and type(q['enterClass'])is bool)
   req(all(type(q[n])is list and len(q[n])<=3 and vec(q[n],len(q[n]),True) for n in ('translate','scale')) and type(q['running'])is int and 0<=q['running']<=8 and type(q['animations'])is list and len(q['animations'])<=8)
   for a in q['animations']:req(set(a)=={'play','time','duration'} and a['play'] in ('idle','running','paused','finished','pending') and (a['time'] is None or finite(a['time'])) and (a['duration'] is None or finite(a['duration'],0,1000000)))
  return bad
 def extra(v):
  if v is None:return
  req(set(v)=={'time','theme','darkLayer','themeSwitch','colorScheme','viewBox','nodes'} and finite(v['time'],0,1000000) and v['theme'] in ('light','dark') and type(v['darkLayer'])is bool and type(v['themeSwitch'])is bool and v['colorScheme'] in ('normal','light','dark','light dark','dark light','only light','only dark','other') and (v['viewBox'] is None or vec(v['viewBox'],4)))
  req(set(v['nodes'])=={'root','cap','wrap','body','upper','lower','shake','alpha','card'})
  for q in v['nodes'].values():
   if q is None:continue
   req(set(q)=={'rect','ctm','transform','style','running'} and vec(q['rect'],4) and (q['ctm'] is None or vec(q['ctm'],6,True)) and (q['transform'] is None or vec(q['transform'],6,True)) and vec(q['style'],6,True) and type(q['running'])is int and 0<=q['running']<=64)
 rows=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_DESKTOP_THEME_ORIGINAL ')]
 late=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_DESKTOP_THEME_LATER ')]
 req(len(rows)<=2 and len(late)<=8)
 for i,q in enumerate(rows):
  req(set(q)=={'engine','theme','expectDark','code','passed','before','sample'} and q['engine']==engine and q['theme']==theme=='light' and q['expectDark'] is (i==0) and type(q['passed'])is bool and q['code'] in ('pass','paint_bounds','layer_semantics','paint_path_set','theme_reset','unknown') and q['passed']==(q['code']=='pass'))
  frame(q['before']);bad=frame(q['sample'])
  if q['code']=='paint_bounds':req(bad is True and i==len(rows)-1)
  if q['passed']:req(bad is False)
  print('EZ_DESKTOP_THEME_ORIGINAL '+b.canon(q)+' original_snapshot=1 observation_only=1 no_values=1',flush=True)
 for i,q in enumerate(late):
  req(set(q)=={'engine','theme','expectDark','frame','originalSample','sample','extra'} and q['engine']==engine and q['theme']==theme=='light' and type(q['expectDark'])is bool and q['frame']==i+1 and q['originalSample'] is False and rows and rows[-1]['code']=='paint_bounds' and q['expectDark']==rows[-1]['expectDark'])
  frame(q['sample']);extra(q['extra'])
  if q['sample'] is not None:req(q['sample']['time']>=rows[-1]['sample']['time'])
  if q['extra'] is not None and q['sample'] is not None:req(q['extra']['time']>=q['sample']['time'])
  print('EZ_DESKTOP_THEME_LATER '+b.canon(q)+' original_snapshot=0 observation_only=1 no_values=1',flush=True)
 return rows

def native_accum(cmd,io):
 # Independent missing post and pixel proof only; original classic gate is bound by evidence, not rerun.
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
 theme_rows=project_theme(lines)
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
 keys={'engine','width','theme','grow_ms','response_ms','shed_ms','initialLevel','fullLevel','thinLevel','regrowthLevel','initialThickness','middleThickness','fullThickness','thinThickness','initialAlpha','middleAlpha','fullAlpha','thinAlpha','initialHeight','fullHeight','thinHeight','clip','negative','offscreen','background','themeProof','route','reduced','layoutSame','realTrusted'}
 for q in qs:
  req(set(q)==keys and q['engine']==engine and q['width']==1440 and q['theme']==theme)
  req(numeric(q['grow_ms'],20000,30000) and numeric(q['response_ms'],0,100) and numeric(q['shed_ms'],170,270))
  for k0 in ('initialLevel','fullLevel','thinLevel','regrowthLevel'):req(numeric(q[k0],-.02,1.02))
  for k0 in ('initialThickness','middleThickness','fullThickness','thinThickness'):req(numeric(q[k0],1.35,5.25))
  for k0 in ('initialAlpha','middleAlpha','fullAlpha','thinAlpha'):req(numeric(q[k0],.46,.80))
  for k0 in ('initialHeight','fullHeight','thinHeight'):req(numeric(q[k0],0,10))
  req(abs(q['fullThickness']-5.2)<=.04 and abs(q['thinThickness']-1.4)<=.08 and .60<=q['middleAlpha']<=.70 and q['fullHeight']>q['initialHeight']+1 and q['fullHeight']>q['thinHeight']+1 and q['regrowthLevel']>q['thinLevel']+.015)
  req(q['negative'] is None and q['layoutSame'] is True and q['realTrusted'] is True and q['route'] is None)
  off=q['offscreen'];bg=q['background']
  req(off is None and bg is None)
  th=q['themeProof'];req(set(th)=={'before','after','roundtrip'} and th['roundtrip'] is True and all(numeric(th[k0],-.02,1.02) for k0 in ('before','after')) and th['after']>=th['before']-.025)
  req(q['reduced'] is None)
  clip=q['clip'];req(set(clip)=={'x','y','width','height'} and all(type(v)is int for v in clip.values()) and clip['height']==15 and 40<=clip['width']<=q['width'] and 0<=clip['x']<=q['width']-clip['width'] and 0<=clip['y']<=200)
  print('EZ_SNOWCAP_DESKTOP_POST_ROW '+b.canon(q)+' no_values=1',flush=True)
 print('EZ_SNOWCAP_COUNTS rc='+str(rc)+' actual_rows='+str(len(qs))+' expected_rows=1 layout_observations='+str(layout_rows)+' no_values=1 production=0',flush=True)
 pixel_rows=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_DESKTOP_PIXEL_CLIP ')]
 req(len(pixel_rows)<=1)
 pixel_ok=False
 if pixel_rows:
  q=pixel_rows[0];req(set(q)=={'engine','width','theme','clip'} and q['engine']==engine and q['width']==1440 and q['theme']==theme)
  c=q['clip'];req(set(c)=={'x','y','width','height'} and all(type(v)is int for v in c.values()) and c['height']==15 and 40<=c['width']<=1440 and 0<=c['x']<=1440-c['width'] and 0<=c['y']<=200)
  try:
   captures=io/'accumulation'
   names={f'{engine}-{w}-{t}-{k0}.png' for w in (1440,) for t in (theme,) for k0 in ('initial','middle','full','thin')}
   req({v.name for v in captures.iterdir()}==names)
   for q in pixel_rows:
    w,t=q['width'],q['theme'];c=q['clip'];images={}
    for k0 in ('initial','middle','full','thin'):
     f=captures/f'{engine}-{w}-{t}-{k0}.png';req(f.is_file() and not f.is_symlink() and 24<f.stat().st_size<=1048576)
     req(n.accum_dims(f.read_bytes())==(c['width'],15));images[k0]=n.accum_decode(f)
    # Separate 1:1 raw pixel observation of the actual cap band. Same clip
    # each phase; no choosing best pixels, no manufactured improvement gate.
    for first,second in [('initial','middle'),('middle','full'),('full','thin'),('initial','thin')]:
     values=[max(abs(a-b0) for a,b0 in zip(images[first](x,y),images[second](x,y))) for x in range(c['width']) for y in range(4,12)]
     report={'engine':engine,'width':w,'theme':t,'from':first,'to':second,'pixels':len(values),'changed_gt2':sum(i>2 for i in values),'mean':sum(values)/len(values),'p95':sorted(values)[math.ceil(.95*len(values))-1],'max':max(values)}
     print('EZ_SNOWCAP_DESKTOP_REAL_PIXEL '+b.canon(report)+' observation_only=1 no_values=1',flush=True)
     if (first,second)==('full','thin'): req(any(values))
   pixel_ok=True
  except Exception:print('EZ_DESKTOP_THEME_PIXEL_RED original_any_or_png_admission=1 no_values=1',flush=True)
 print('EZ_DESKTOP_THEME_PIXEL_OUTCOME evaluated='+str(int(bool(pixel_rows)))+' pass='+str(int(pixel_ok))+' independent=1 no_full_product_vote=1',flush=True)
 req(rc==0 and len(qs)==1 and layout_rows==5 and not fs and not hidden and {(q['width'],q['theme']) for q in qs}=={(1440,theme)} and len(theme_rows)==2 and all(r['passed'] for r in theme_rows) and pixel_ok)
 print('EZ_DESKTOP_THEME_DIAG_PASS arms=1 wall_clock=1 trusted_tap=1 original_theme=1 original_pixel=1 independent=1 background_rerun=0 full_product_vote=0 no_values=1 production=0',flush=True)

if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'remote':n.remote,'prepare':n.prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_DESKTOP_POST_FAIL class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 product_full_pass=0 production=0',flush=True);sys.exit(78)
