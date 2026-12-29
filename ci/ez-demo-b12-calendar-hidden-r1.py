"""Independent exact B12 date rebind; no fixture result transfer."""
import hashlib,importlib.util,json,os,re,shutil,subprocess,sys,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
spec=importlib.util.spec_from_file_location('compiled_map',Path(__file__).with_name('ez-demo-b12-compiled-map-diagnostic-r1.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);t=m.t
q=t.q;p=t.p;d=t.d;n=t.n;b=t.b;req=b.req
MARKER='ci/ez-demo-b12-calendar-hidden-host-20261229-r1.request'
b.MARKER=n.MARKER=d.MARKER=p.MARKER=q.MARKER=t.MARKER=m.MARKER=MARKER
scope=b.P/'b12-calendar-hidden.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b12-calendar-hidden-host-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b12-calendar-hidden-host-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 fields={'b12_actual_run','b12_actual_trigger','b12_canonical_sha256','b12_wire_sha256','b12_index_sha1','b12_index_sha256','prior_hidden_run','prior_hidden_trigger','prior_hidden_control','prior_hidden_job_ch','prior_hidden_job_wk','prior_hidden_r3_run','prior_hidden_r3_trigger','prior_hidden_r3_control','prior_hidden_r3_job_ch','prior_ring_r2_run','prior_ring_r2_trigger','prior_ring_r2_control','prior_ring_r2_job_ch','prior_sterile_run','prior_sterile_trigger','prior_sterile_control','prior_sterile_job_ch','prior_sterile_job_verdict'}
 z={k:x.pop(k) for k in fields}
 for k,v in z.items():
  req(type(v)is str and re.fullmatch(r'[0-9]{6,20}' if k.endswith('_run') or '_job_' in k else r'[a-f0-9]{64}' if k.endswith('sha256') else r'[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(s,run=z['b12_actual_run']):
  u='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+run+s
  with op.open(urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-final-date'},method='GET'),timeout=15) as f:
   r=f.read(2097153);req(f.status==200 and len(r)<=2097152);return json.loads(r)
 r=get('');path='.github/workflows/ez-demo-b12-compiled-map-diagnostic-20261229-r1.yml'
 req(r['head_sha']==z['b12_actual_trigger'] and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='success' and r['path'] in (path,path+'@refs/heads/ci/ez-demo-b12-compiled-map-diagnostic-20261229-r1'))
 j=get('/jobs?filter=latest&per_page=100');req(j['total_count']==len(j['jobs'])==3 and set(v['name'] for v in j['jobs'])=={'native_ch','native_wk','verdict'} and all(v['status']=='completed' and v['conclusion']=='success' and v['run_id']==int(z['b12_actual_run']) for v in j['jobs']))
 req(all(any(s['name']=='Compile corrected exact private source and record local wire commitment' and s['conclusion']=='success' for s in v['steps']) for v in j['jobs'] if v['name']!='verdict'))
 def resource(path):
  u='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+path
  with op.open(urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-ordinary-receipt'},method='GET'),timeout=15) as f:raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);return json.loads(raw)
 hs='ez-demo-b12-calendar-hidden-20261229-r2';pt=z['prior_hidden_trigger']
 req(all(resource('/git/ref/heads/'+k+'/'+hs)['object']['sha']==pt for k in ('ci','trigger')))
 cm=resource('/commits/'+pt);req([q0['sha'] for q0 in cm['parents']]==[z['prior_hidden_control']] and [(q0['filename'],q0['status']) for q0 in cm['files']]==[('ci/'+hs+'.request','added')])
 ar=resource('/actions/runs?head_sha='+pt+'&event=push&per_page=100');req(ar['total_count']==len(ar['workflow_runs'])==1 and str(ar['workflow_runs'][0]['id'])==z['prior_hidden_run'])
 h=get('',z['prior_hidden_run']);hp='.github/workflows/ez-demo-b12-calendar-hidden-20261229-r2.yml'
 req(h['head_sha']==z['prior_hidden_trigger'] and h['head_branch']=='ci/ez-demo-b12-calendar-hidden-20261229-r2' and h['event']=='push' and h['run_attempt']==1 and h['status']=='completed' and h['conclusion']=='failure' and h['path'] in (hp,hp+'@refs/heads/ci/ez-demo-b12-calendar-hidden-20261229-r2'))
 hj=get('/jobs?filter=latest&per_page=100',z['prior_hidden_run']);req(hj['total_count']==len(hj['jobs'])==3 and {v['name']:v['conclusion'] for v in hj['jobs']}=={'native_ch':'failure','native_wk':'success','verdict':'failure'})
 by={v['name']:v for v in hj['jobs']};req(str(by['native_ch']['id'])==z['prior_hidden_job_ch'] and str(by['native_wk']['id'])==z['prior_hidden_job_wk'] and all(v['status']=='completed' and str(v['run_id'])==z['prior_hidden_run'] for v in by.values()))
 for k in ('native_ch','native_wk'):
  req(all(any(s['name']==name and s['conclusion']=='success' for s in by[k]['steps']) for name in ('Compile corrected exact private source and record local wire commitment','Prepare exact private ordinary fixture')))
  req(any(s['name']=='Genuine native hidden midnight and resume three cases' and s['conclusion']==('success' if k=='native_wk' else 'failure') for s in by[k]['steps']))
 def joblog(job):
  # Exact prior job logs only; do not forward bearer through redirects or expose signed URL.
  u='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/jobs/'+job+'/logs'
  class NoLogRedirect(urllib.request.HTTPRedirectHandler):
   def redirect_request(self,*args,**kwargs):return None
  p=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoLogRedirect())
  try:
   with p.open(urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-ordinary-receipt'},method='GET'),timeout=25) as f:raw=f.read(8388609);req(f.status==200 and len(raw)<=8388608);return raw.decode('utf8').splitlines()
  except urllib.error.HTTPError as err:
   req(err.code in (301,302,303,307,308));target=err.headers.get('Location')
  for _ in range(3):
   req(type(target)is str and len(target)<8192);x=urllib.parse.urlsplit(target);host=x.hostname or ''
   req(x.scheme=='https' and x.username is None and x.password is None and x.port in (None,443) and not x.fragment and (host.endswith('.blob.core.windows.net') or host.endswith('.actions.githubusercontent.com') or host.endswith('.githubusercontent.com')))
   try:
    with p.open(urllib.request.Request(target,headers={'User-Agent':'ez-ordinary-receipt'},method='GET'),timeout=35) as f:raw=f.read(8388609);req(f.status==200 and len(raw)<=8388608);return raw.decode('utf8').splitlines()
   except urllib.error.HTTPError as err:req(err.code in (301,302,303,307,308));target=err.headers.get('Location')
  raise RuntimeError()
 def selected(lines,prefix):
  a=[]
  for l in lines:
   m0=re.fullmatch(r'\d{4}-\d{2}-\d{2}T[0-9:.]+Z (.*)',l)
   if m0 and m0[1].startswith(prefix):a.append(m0[1][len(prefix):])
  return a
 rows=joblog(z['prior_hidden_job_wk']);req(selected(rows,'EZ_FINAL_DATE_BYTES ')==['exact_prior4=1 fresh=1 no_votes_transferred=1 production=0'])
 priorwk=[json.loads(v) for v in selected(rows,'EZ_ORDINARY_PRODUCT_CALENDAR_RESUME_PASS ')]
 cases={'dec_start':('2026-12-09','2026-12-10',False,True),'year_turn':('2026-12-31','2027-01-01',True,True),'jan_end':('2027-01-15','2027-01-16',True,False)}
 req(len(priorwk)==3 and {v['case'] for v in priorwk}==set(cases) and all(v['engine']=='webkit' and (v['before'],v['after'],v['beforeActive'],v['afterActive'])==cases[v['case']] and v['trustedHidden'] and v['trustedVisible'] and v['actualX11'] and v['naturalMidnight'] and v['nativeClicks'] and 0<=v['restoreMs']<=3000 for v in priorwk))
 req(selected(rows,'EZ_FINAL_DATE_HIDDEN_STRICT ')==['engine=webkit cases=3 synthetic_calendar_only=1 native_X11=1 no_virtual_visibility=1 production=0'])
 oldch=joblog(z['prior_hidden_job_ch']);ch=[json.loads(v) for v in selected(oldch,'EZ_ORDINARY_PRODUCT_CALENDAR_HIDDEN ')]
 req(len(ch)==3 and {v['case'] for v in ch}==set(cases) and all(v['engine']=='chromium' and v['trustedHidden'] and v['nativeHidden']['hidden'] and v['nativeHidden']['map']!='IsViewable' and min(v['hiddenWallMs'],v['hiddenMonotonicMs'],v['realElapsedMs'])>=1700 for v in ch))
 req(selected(oldch,'EZ_FINAL_DATE_HIDDEN_RED ')==['stage=calendar_restore reason=observer_deadline']*3 and not selected(oldch,'EZ_ORDINARY_PRODUCT_CALENDAR_RESUME_PASS '))
 rs='ez-demo-b12-calendar-hidden-20261229-r3';rt=z['prior_hidden_r3_trigger'];rr=z['prior_hidden_r3_run']
 req(all(resource('/git/ref/heads/'+k+'/'+rs)['object']['sha']==rt for k in ('ci','trigger')))
 cm=resource('/commits/'+rt);req([a0['sha'] for a0 in cm['parents']]==[z['prior_hidden_r3_control']] and [(v['filename'],v['status']) for v in cm['files']]==[('ci/'+rs+'.request','added')])
 hx=get('',rr);rp='.github/workflows/'+rs+'.yml';req(hx['head_sha']==rt and hx['head_branch']=='ci/'+rs and hx['event']=='push' and hx['run_attempt']==1 and hx['status']=='completed' and hx['conclusion']=='failure' and hx['path'] in (rp,rp+'@refs/heads/ci/'+rs))
 ar=resource('/actions/runs?head_sha='+rt+'&event=push&per_page=100');req(ar['total_count']==len(ar['workflow_runs'])==1 and str(ar['workflow_runs'][0]['id'])==rr)
 jx=get('/jobs?filter=latest&per_page=100',rr);req(jx['total_count']==len(jx['jobs'])==2 and {v['name']:v['conclusion'] for v in jx['jobs']}=={'native_ch':'failure','verdict':'failure'})
 row=next(v for v in jx['jobs'] if v['name']=='native_ch');req(str(row['id'])==z['prior_hidden_r3_job_ch'] and row['status']=='completed' and str(row['run_id'])==rr and any(s['name']=='Compile corrected exact private source and record local wire commitment' and s['conclusion']=='success' for s in row['steps']) and any(s['name']=='Genuine native hidden midnight and resume three cases' and s['conclusion']=='failure' for s in row['steps']))
 logs=joblog(z['prior_hidden_r3_job_ch']);req(selected(logs,'EZ_FINAL_DATE_BYTES ')==['exact_prior4=1 fresh=1 no_votes_transferred=1 production=0'])
 r3hidden=[json.loads(v) for v in selected(logs,'EZ_ORDINARY_PRODUCT_CALENDAR_HIDDEN ')];req(len(r3hidden)==3 and {v['case'] for v in r3hidden}==set(cases) and all(v['trustedHidden'] and v['nativeHidden']['hidden'] and v['nativeHidden']['map']!='IsViewable' and min(v['hiddenWallMs'],v['hiddenMonotonicMs'],v['realElapsedMs'])>=1700 for v in r3hidden))
 r3=[json.loads(v) for v in selected(logs,'EZ_FINAL_DATE_RESTORE_DIAG ')];req(len(r3)==3 and {v['case'] for v in r3}==set(cases) and all(v['failedStage']=='calendar_foreground_ready' and v['trustedVisible'] is False and v['originalTotalDeadlineMs']==3000 for v in r3))
 req(selected(logs,'EZ_FINAL_DATE_HIDDEN_RED ')==['stage=calendar_foreground_ready reason=actual_visible_restore']*3 and not selected(logs,'EZ_ORDINARY_PRODUCT_CALENDAR_RESUME_PASS '))
 def bind_prior(suffix,control,trigger,run,wanted):
  req(all(resource('/git/ref/heads/'+k+'/'+suffix)['object']['sha']==trigger for k in ('ci','trigger')))
  cm=resource('/commits/'+trigger);req([a0['sha'] for a0 in cm['parents']]==[control] and [(v['filename'],v['status']) for v in cm['files']]==[('ci/'+suffix+'.request','added')])
  rr=get('',run);path='.github/workflows/'+suffix+'.yml'
  req(rr['head_sha']==trigger and rr['head_branch']=='ci/'+suffix and rr['event']=='push' and rr['run_attempt']==1 and rr['status']=='completed' and rr['path'] in (path,path+'@refs/heads/ci/'+suffix))
  ar=resource('/actions/runs?head_sha='+trigger+'&event=push&per_page=100');req(ar['total_count']==len(ar['workflow_runs'])==1 and str(ar['workflow_runs'][0]['id'])==run)
  j=get('/jobs?filter=latest&per_page=100',run);req(j['total_count']==len(j['jobs'])==len(wanted) and {v['name']:v['conclusion'] for v in j['jobs']}==wanted and all(v['status']=='completed' and str(v['run_id'])==run for v in j['jobs']))
  return {v['name']:v for v in j['jobs']}
 # Exact prior ring-red diagnostic retained. Prior controller reports filter omitted B ring rows; accepted delivery was unproven.
 pr=bind_prior('ez-demo-b12-calendar-hidden-dual-20261229-r2',z['prior_ring_r2_control'],z['prior_ring_r2_trigger'],z['prior_ring_r2_run'],{'native_ch':'failure','verdict':'failure'})
 req(str(pr['native_ch']['id'])==z['prior_ring_r2_job_ch'] and any(s['name']=='Compile corrected exact private source and record local wire commitment' and s['conclusion']=='success' for s in pr['native_ch']['steps']))
 lr=joblog(z['prior_ring_r2_job_ch']);req(selected(lr,'EZ_FINAL_DATE_BYTES ')==['exact_prior4=1 fresh=1 no_votes_transferred=1 production=0'])
 old=selected(lr,'EZ_DATE_HIDDEN_RING_DIAGNOSTIC ');req(len(old)==1);old=json.loads(old[0]);req(old['case']=='jan_end' and old['classification']=='ring_unresolved' and old['projections']==[] and old['primary_post_reports']==0 and old['primary_visible_event'] is False and old['primary_gate_pass'] is False and old['original_deadline_ms']==3000 and old['product_vote']==0)
 sr=bind_prior('ez-native-b-host-transport-20261229-r1',z['prior_sterile_control'],z['prior_sterile_trigger'],z['prior_sterile_run'],{'native_ch':'success','verdict':'success'})
 req(str(sr['native_ch']['id'])==z['prior_sterile_job_ch'] and str(sr['verdict']['id'])==z['prior_sterile_job_verdict'])
 sl=joblog(z['prior_sterile_job_ch']);req(selected(sl,'EZ_STERILE_HOST_ADMIT ')==['own_exact=1 prior_ring_red_retained=1 prior_actual_hidden=1 no_B12_build=1 no_source=1 native_layer_exact=1 no_product_vote=1 production=0'])
 proof=selected(sl,'EZ_STERILE_TRANSPORT ');req(len(proof)==1);proof=json.loads(proof[0]);trace=proof['server_trace']
 req(proof['native_hidden'] and proof['native_activation'] and proof['primary_real_visible_focus'] and 0<=proof['primary_elapsed_ms']<=3000 and proof['window_deadline_ms']==3000 and proof['B_title_ack_count']>=2 and proof['B_title_last']['sample']=='oo' and proof['B_title_last']['post']=='oo' and proof['B_title_last']['identity']=='11' and proof['B_title_last']['visible']=='01' and proof['product_vote']==0)
 req(trace['issued']==1 and trace['stream_present'] and trace['write_return'] is True and trace['write_callback']==1 and trace['projection_enter']==trace['projection_accepted']==2 and trace['projection_rejected']==trace['parse_reject']==trace['schema_reject']==0)
 caps=selected(sl,'EZ_STERILE_CAPABILITY_OBSERVED ');req(len(caps)==1);caps=json.loads(caps[0]);req(caps['actual_B_host_ack'] and caps['native_two_XID'] and caps['trusted_shift'] and caps['native_hidden'] and caps['server_trace'] and caps['diagnostic_only']==1 and caps['no_product_vote']==1)
 print('EZ_PRODUCT_HOST_PRIOR sterile_native_host_HTTP2=1 ring_R2_red_retained=1 original_A_primary_unresolved=1 no_product_vote_transfer=1',flush=True)
 print('EZ_DATE_HIDDEN_R3_PRIOR native_hidden3=1 primary_restore_red3_retained=1 no_product_vote=1',flush=True)
 print('EZ_DATE_HIDDEN_PRIOR wk3_native_exact_retained=1 old_ch_hidden3_restore_red=1 no_wk_rerun=1 no_product_vote_transfer=1',flush=True)
 os.environ['INPUT_JSON']=b.canon(x);m.admit();n.put(scope,z)
def exact():
 z=n.read(scope);s=t.wire()
 req((s['canonical'],s['wire'],s['index1'],s['index2'])==(z['b12_canonical_sha256'],z['b12_wire_sha256'],z['b12_index_sha1'],z['b12_index_sha256']))
 return s
def prepare():
 m.prepare();exact()
 print('EZ_FINAL_DATE_BYTES exact_prior4=1 fresh=1 no_votes_transferred=1 production=0',flush=True)
def ordinary_prepare():
 s=exact();z=n.read(n.extra);v=n.read(b.P/'ordinary-extra.json')
 for directory,key in ((b.W/'proof','proof_ref'),(b.W/'historic','historical_ref')):
  req(b.git(directory,'rev-parse','HEAD')==z[key] and not b.git(directory,'status','--porcelain'))
  for a in [('--get','core.sshCommand'),('--get-regexp',r'^http\\..*\\.extraheader$')]:
   x=subprocess.run(['git','-C',str(directory),'config','--local',*a],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(x.returncode==1 and not x.stdout)
 target=b.P/'ordinary-fixture';target.mkdir(mode=0o700)
 for src,dst,want in ((b.W/'proof/harness/smoke-hark-winter-composition.cjs',target/'fixture.cjs',v['ordinary_fixture_harness_sha256']),(b.W/'historic/harness/notice-fixture.readonly',target/'codec.readonly',z['historical_fixture_sha256'])):
  req(src.is_file() and not src.is_symlink() and b.h(src.read_bytes())==want);dst.write_bytes(src.read_bytes())
 req(v['ordinary_fixture_harness_sha256']=='4d3cac5712c4de6d99cce3a5c0ac0ef77fc6a62aded2802d05122f804bc07c98')
def run():
 req(os.environ['HARK_DOC_ENGINE']=='chromium');s=exact();work=b.P/'ordinary-calendar';work.mkdir(mode=0o700);shell=b.W/'control/ci/ez-b12-calendar-hidden-r1.sh';log=b.P/'ordinary-calendar.log'
 env={k:os.environ[k] for k in ('PATH','HOME','GITHUB_ACTIONS','RUNNER_ENVIRONMENT','GITHUB_WORKSPACE','RUNNER_TEMP','GITHUB_RUN_ID','HARK_DOC_ENGINE')};env.update(ORDINARY_THEME='light',DATE_INDEX_SHA256=s['index2'],ORDINARY_WIRE=str(b.wire),ORDINARY_FIXTURE=str(b.P/'ordinary-fixture'),ORDINARY_WORK=str(work))
 with log.open('xb') as f:
  os.fchmod(f.fileno(),0o600);rc=subprocess.run(['bash',str(shell)],env=env,stdout=f,stderr=subprocess.STDOUT,timeout=1250).returncode
 req(log.stat().st_size<=8388608)
 primary=[];hidden=[];dual=[];fail=[]
 for line in log.read_text(errors='replace').splitlines():
  if line.startswith('EZ_ORDINARY_PRODUCT_CALENDAR_DIAGNOSTIC_PRIMARY_COMPLETE '):primary.append(json.loads(line.split(' ',1)[1]))
  elif line.startswith('EZ_ORDINARY_PRODUCT_CALENDAR_HIDDEN '):
   row=json.loads(line.split(' ',1)[1]);hidden.append(row);print(line,flush=True)
  elif line.startswith('EZ_ORDINARY_PRODUCT_CALENDAR_RING_PROJECTION '):dual.append(json.loads(line.split(' ',1)[1]))
  elif line.startswith('EZ_ORDINARY_PRODUCT_FAIL '):
   row=json.loads(line.split(' ',1)[1]);fail.append(row);print('EZ_FINAL_DATE_HIDDEN_DIAGNOSTIC_RED stage='+row['stage']+' reason='+row['reason'],flush=True)
 req(len(hidden)==len(dual)==1 and len(primary)<=1 and len(fail)<=1)
 h=hidden[0];u=dual[0];req(h['case']==u['case']=='jan_end' and h['engine']==u['engine']=='chromium' and h['before']=='2027-01-15' and h['after']=='2027-01-16' and h['trustedHidden'] and h['nativeHidden']['hidden'] and h['nativeHidden']['map']!='IsViewable' and min(h['hiddenWallMs'],h['hiddenMonotonicMs'],h['realElapsedMs'])>=1700 and h['hiddenSamples']>=2)
 req(u['diagnostic_only'] is True and u['product_vote']==0 and u['native_activation_returned'] is True and u['original_deadline_ms']==3000)
 keys=('primary_gate_pass','primary_hidden_event','primary_visible_event','primary_post_visible_focus','ring_history_consistent');req(all(type(u[k])is bool for k in keys))
 req(0<=u['primary_post_reports']<=88 and u['native_focus_class'] in ('A','A_child','B','B_child','root','WM_frame','other','invalid') and 0<=u['elapsed_wall_ms']<=7000)
 req(u['primary_visible_delta_ms'] is None or isinstance(u['primary_visible_delta_ms'],(int,float)) and 0<=u['primary_visible_delta_ms']<=7000)
 ps=u['projections'];req(type(ps)is list and len(ps)<=2 and len({v['sample'] for v in ps})==len(ps))
 pkeys={'sample','document_identity_exact','ring_count','ring_full','hidden_anchor_in_ring','trusted_visible_in_ring','trusted_visible_delta_ms','sample_delta_ms','absent_only_through_sample','actual_hidden','actual_visibility','actual_focus'}
 for v in ps:
  req(set(v)==pkeys and v['sample'] in (1,2) and type(v['ring_count'])is int and 0<=v['ring_count']<=48 and v['ring_full']==(v['ring_count']==48))
  req(all(type(v[k])is bool for k in ('document_identity_exact','ring_full','hidden_anchor_in_ring','trusted_visible_in_ring','absent_only_through_sample')))
  req(not v['trusted_visible_in_ring'] or v['document_identity_exact'] and v['hidden_anchor_in_ring'] and isinstance(v['trusted_visible_delta_ms'],(int,float)) and 0<=v['trusted_visible_delta_ms']<=7000)
  req(not v['absent_only_through_sample'] or v['document_identity_exact'] and v['hidden_anchor_in_ring'] and not v['ring_full'] and not v['trusted_visible_in_ring'] and isinstance(v['sample_delta_ms'],(int,float)) and 0<=v['sample_delta_ms']<=7000)
  req(v['sample_delta_ms'] is None or isinstance(v['sample_delta_ms'],(int,float)) and -1000<=v['sample_delta_ms']<=7000)
  req(v['actual_visibility'] in ('hidden','visible',None) and (v['actual_hidden'] is None or type(v['actual_hidden'])is bool) and (v['actual_focus'] is None or type(v['actual_focus'])is bool))
 if rc==0:
  req(u['primary_gate_pass'] and len(primary)==1 and not fail and primary[0]['afterActive'] is False and primary[0]['nativeClicks'] is True and primary[0]['trustedVisible'] is True and 0<=primary[0]['restoreMs']<=3000)
 else:req(len(fail)==1 and not primary)
 # Both deterministic projections reported, never select a late sample or substitute for strict gate.
 trace=u['server_trace'];host=u['host_ack'];req(type(host)is dict and set(host)=={'count','spy_alive','spy_error','last_elapsed_ms','samples'} and type(host['count'])is int and 0<=host['count']<=64 and type(host['spy_alive'])is bool and type(host['spy_error'])is bool and (host['last_elapsed_ms'] is None or -5000<=host['last_elapsed_ms']<=3000))
 hs=host['samples'];req(type(hs)is list and len(hs) in (0,2) and bool(hs)==bool(host['count']))
 req(not hs or [v['slot'] for v in hs]==[1,2])
 for v in hs:
  req(set(v)=={'slot','sample','post','error','identity','full','count','hidden_us','visible_us','sample_us','actual_hidden','actual_focus','exact_hidden_identity','trusted_visible_after_since'} and v['slot'] in (1,2) and v['sample'] in ('n','b','o','e') and v['post'] in ('n','p','o','r','e') and v['error'] in ('n','i','s','t','o') and v['identity'] in ('u','0','1') and v['full'] in ('u','0','1') and v['actual_hidden'] in ('u','0','1') and v['actual_focus'] in ('u','0','1'))
  req(type(v['count'])is int and 0<=v['count']<=48 and all(type(v[k])is int and 0<=v[k]<=3600000000 for k in ('hidden_us','visible_us','sample_us')) and type(v['exact_hidden_identity'])is bool and type(v['trusted_visible_after_since'])is bool)
  req(not v['trusted_visible_after_since'] or v['exact_hidden_identity'] and v['hidden_us']<=v['visible_us']<=v['sample_us'])
 req(trace is None or set(trace)=={'kind','id','issued','stream_present','write_return','write_callback','drain','stream_close','stream_error','report_enter','parse_ok','parse_reject','ring_enter','ring_accepted','ring_rejected','reject_reason'})
 if trace:
  req(trace['kind']=='calendar_ring_trace' and type(trace['id'])is int and 1<=trace['id']<=2048 and trace['issued']==1 and trace['stream_present'] is True and type(trace['write_return'])is bool)
  req(all(type(trace[k])is int and 0<=trace[k]<=2048 for k in ('write_callback','drain','stream_close','stream_error','report_enter','parse_ok','parse_reject','ring_enter','ring_accepted','ring_rejected')) and trace['write_callback']<=1 and trace['drain']<=1)
  req(set(trace['reject_reason'])=={'id','duplicate','schema'} and all(type(v)is int and 0<=v<=2 for v in trace['reject_reason'].values()) and sum(trace['reject_reason'].values())==trace['ring_rejected'])
  req(trace['ring_accepted']==len(ps) and trace['ring_enter']==trace['ring_accepted']+trace['ring_rejected'] and trace['parse_ok']+trace['parse_reject']<=trace['report_enter'])
 av=u['primary_visible_event'];bv=any(v['trusted_visible_in_ring'] for v in ps);hv=any(v['trusted_visible_after_since'] for v in hs)
 usable=any(v['document_identity_exact'] and v['hidden_anchor_in_ring'] for v in ps);absent=any(v['absent_only_through_sample'] for v in ps)
 if not av and (bv or hv):classification='actual_visible_independent_primary_missing'
 elif av and (bv or hv):classification='both_actual_visible_paths'
 elif av:classification='primary_actual_visible_only'
 elif trace and trace['ring_rejected']:classification='server_ring_rejected'
 elif hs and any(v['sample']=='e' for v in hs):classification='B_projection_closed_error'
 elif hs and any(v['sample']=='o' for v in hs) and not ps:classification='B_projected_no_accepted_POST'
 elif absent:classification='no_visible_through_valid_sample_only'
 elif ps:classification='ring_received_unresolved'
 else:classification='host_and_ring_unresolved'
 safe={k:u[k] for k in (*keys,'primary_post_reports','primary_visible_delta_ms','native_focus_class','elapsed_wall_ms','original_deadline_ms')}
 print('EZ_PRODUCT_HOST_RING_DIAGNOSTIC '+json.dumps({'case':'jan_end','classification':classification,**safe,'projections':ps,'host_ack':host,'server_trace':trace,'primary_rc':rc,'diagnostic_only':1,'old_R2_R3_red_retained':1,'product_vote':0,'production':0},sort_keys=True,separators=(',',':')),flush=True)
 req(trace and (usable or bool(hs) or trace['ring_rejected']>0))

 exact();print('EZ_PRODUCT_HOST_RING_OBSERVATION_COMPLETE cases=1 existing_ring_only=1 reports_filter_corrected=1 primary_original_deadline=3000 no_late_retry=1 no_synthetic_visibility=1 no_product_vote=1 production=0',flush=True)

if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','remote','ordinary_prepare','run'));{'admit':admit,'prepare':prepare,'remote':n.remote,'ordinary_prepare':ordinary_prepare,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_FINAL_DATE_HIDDEN_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
