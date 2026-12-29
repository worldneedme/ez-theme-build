"""Independent exact B12 date rebind; no fixture result transfer."""
import hashlib,importlib.util,json,os,re,shutil,subprocess,sys,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
spec=importlib.util.spec_from_file_location('compiled_map',Path(__file__).with_name('ez-demo-b12-compiled-map-diagnostic-r1.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);t=m.t
q=t.q;p=t.p;d=t.d;n=t.n;b=t.b;req=b.req
MARKER='ci/ez-demo-b13-ch-shm-capacity-20261229-r1.request'
b.MARKER=n.MARKER=d.MARKER=p.MARKER=q.MARKER=t.MARKER=m.MARKER=MARKER
ispec=importlib.util.spec_from_file_location('b13_date_map',Path(__file__).with_name('ez-b13-date-map-common-r1.py'))
bm=importlib.util.module_from_spec(ispec);ispec.loader.exec_module(bm)
scope=b.P/'b12-calendar-hidden.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b13-ch-shm-capacity-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b13-ch-shm-capacity-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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


def receipt_prior(x):
 z=x.pop('receipt_prior');req(set(z)=={'b13_hidden','b12_sterile','b12_host','b13_receipt','b13_alttab','b13_lifecycle','b13_crash'})
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 cases={'b13_hidden':('ez-demo-b13-calendar-hidden-20261229-r1',{'native_ch':'failure','native_wk':'success','verdict':'failure'}),'b12_sterile':('ez-native-b-host-transport-20261229-r1',{'native_ch':'success','verdict':'success'}),'b12_host':('ez-demo-b12-calendar-hidden-host-20261229-r1',{'native_ch':'success','verdict':'success'}),'b13_receipt':('ez-demo-b13-ch-restore-receipt-20261229-r1',{'native_ch':'success','verdict':'success'}),'b13_alttab':('ez-demo-b13-ch-alttab-20261229-r1',{'native_ch':'success','verdict':'success'}),'b13_lifecycle':('ez-demo-b13-ch-host-lifecycle-20261229-r1',{'native_ch':'success','verdict':'success'}),'b13_crash':('ez-demo-b13-ch-crash-signature-20261229-r1',{'native_ch':'success','verdict':'success'})}
 def get(p):
  u='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+p
  with op.open(urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-receipt-provenance'},method='GET'),timeout=15) as f:
   r=f.read(2097153);req(f.status==200 and len(r)<=2097152);return json.loads(r)
 for k,(s,jobs) in cases.items():
  a=z[k];req(set(a)=={'run_id','control','trigger','job_ch'} and all(type(a[v])is str and re.fullmatch(r'[0-9]{6,20}' if v in ('run_id','job_ch') else r'[a-f0-9]{40}',a[v]) for v in a))
  for v in a.values():print('::add-mask::'+v,flush=True)
  r=get('/actions/runs/'+a['run_id']);path='.github/workflows/'+s+'.yml';req(r['head_sha']==a['trigger'] and r['head_branch']=='ci/'+s and r['run_attempt']==1 and r['event']=='push' and r['status']=='completed' and r['conclusion']==jobs['verdict'] and r['path'] in (path,path+'@refs/heads/ci/'+s))
  j=get('/actions/runs/'+a['run_id']+'/jobs?filter=latest&per_page=100');req(j['total_count']==len(j['jobs'])==len(jobs) and {v['name']:v['conclusion'] for v in j['jobs']}==jobs and str(next(v for v in j['jobs'] if v['name']=='native_ch')['id'])==a['job_ch'])
  h=get('/compare/'+a['control']+'...'+a['trigger']);req(h['ahead_by']==1 and h['behind_by']==0 and len(h['files'])==1 and h['files'][0]['filename']=='ci/'+s+'.request' and h['files'][0]['status']=='added')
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
 rows=joblog(z['b13_receipt']['job_ch'])
 req(selected(rows,'EZ_B13_CH_RECEIPT_DIAGNOSTIC ')==['original_primary_pass=0 prior_red_retained=1 no_product_vote=1 no_wk_rerun=1 production=0'])
 vals=selected(rows,'EZ_B13_CH_RECEIPT_WINDOW ');req(len(vals)==1)
 row=json.loads(vals[0].split(' window_ms=',1)[0]);req(row['entered']==0 and row['accepted']==0 and row['schema_reject']==0 and row['parse_reject']==0 and row['overflow'] is False)
 rows=joblog(z['b13_alttab']['job_ch'])
 req(selected(rows,'EZ_B13_CH_ALT_TAB_DIAGNOSTIC ')==['capability_established=1 B_primary_pass=0 original_A_red_retained=1 no_product_vote=1 no_wk_rerun=1 production=0'])
 vals=selected(rows,'EZ_B13_CH_RECEIPT_WINDOW ');req(len(vals)==1);r=json.loads(vals[0].split(' window_ms=',1)[0]);req(r['A_close']==r['B_close']==1 and r['entered']==r['accepted']==0 and r['overflow'] is False)
 rows=joblog(z['b13_lifecycle']['job_ch'])
 req(selected(rows,'EZ_B13_CH_HOST_LIFECYCLE_DIAGNOSTIC ')==['capability_established=1 B_primary_pass=0 original_A_red_retained=1 no_product_vote=1 no_wk_rerun=1 production=0'])
 vals=selected(rows,'EZ_B13_CH_HOST_LIFECYCLE_POST ');req(len(vals)==1);v=json.loads(vals[0]);req(v['browser']=={'exit':-5,'state':'exited'} and v['A']['exists'] is False and v['B']['exists'] is False and v['server']['state']=='running' and v['xvfb_count']==1 and v['openbox_count']==1 and v['post_original_gate'] and v['pre_sigterm'])
 print('EZ_B13_CH_CRASH_PRIOR prior_SIGTRAP=1 both_XID_gone=1 server_WM_alive=1 no_vote_transfer=1',flush=True)
 rows=joblog(z['b13_crash']['job_ch'])
 req(selected(rows,'EZ_B13_CH_CRASH_SIGNATURE_DIAGNOSTIC ')==['capability_established=1 B_primary_pass=0 original_A_red_retained=1 no_product_vote=1 no_wk_rerun=1 production=0'])
 vals=selected(rows,'EZ_B13_CH_CRASH_CLASS_POST ');req(len(vals)==1);v=json.loads(vals[0])
 req(v['browser_exit']==-5 and v['resource_before']['shm_total']==v['resource_after']['shm_total']==1073741824 and v['resource_before']['shm_available']==1073741824 and v['resource_after']['shm_available']==18096128 and v['counter_delta']['memory_events']['oom']==0 and v['counter_delta']['memory_events']['oom_kill']==0 and v['diagnostic_only'] is True and v['product_vote']==0 and v['pre_sigterm'] is True)
 print('EZ_B13_CH_SHM_PRIOR prior_capacity=1073741824 prior_available_after=18096128 prior_SIGTRAP=1 no_vote_transfer=1',flush=True)
def admit():
 raw=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique);receipt_prior(raw);x=bm.admit_scope(raw)
 fields={'b12_actual_run','b12_actual_trigger','b12_canonical_sha256','b12_wire_sha256','b12_index_sha1','b12_index_sha256','prior_hidden_run','prior_hidden_trigger','prior_hidden_control','prior_hidden_job_ch','prior_hidden_job_wk'}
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
 print('EZ_DATE_HIDDEN_PRIOR wk3_native_exact_retained=1 old_ch_hidden3_restore_red=1 no_wk_rerun=1 no_product_vote_transfer=1',flush=True)
 os.environ['INPUT_JSON']=b.canon(x);m.admit();n.put(scope,z)
def exact():
 return bm.exact(b.wire)
def prepare():
 bm.prepare(b.wire)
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
def closed_projection(row,case):
 # This runs after the entire original native subprocess terminates. No extra browser reads.
 req(case in ('dec_start','year_turn','jan_end') and row['originalTotalDeadlineMs']==3000 and row['nativeFocusAction'] is False)
 start=row['sincePageMs'];elapsed=row['elapsedWallMs'];req(type(start) in (int,float) and 0<=start<=3600000 and type(elapsed) in (int,float) and 0<=elapsed<=10000)
 seq=row['arrivalOrder'];v=row['intermediate'];req(type(seq)is list and type(v)is list and len(seq)==len(v)<=88 and all(type(n)is int and 1<=n<=88 for n in seq) and len(set(seq))==len(seq))
 norm=[]
 for i in v:
  k=i['kind'];n=i['seq'];time=i['time'];hid=i['hidden'];vis=i['visibility'];focus=i['focus']
  req(k in ('foreground','foreground_sample') and type(n)is int and 1<=n<=88 and type(time) in (int,float) and 0<=time<=3600000 and type(hid)is bool and vis in ('hidden','visible') and type(focus)is bool)
  o={'kind':k,'seq':n,'relative_ms':round(time-start,3),'hidden':hid,'visibility':vis,'focus':focus}
  if k=='foreground':
   req(i['event'] in ('visibilitychange','focus','blur') and i['trusted'] is True);o.update(event=i['event'],trusted=True)
  else:
   a=i['visibleSeq'];t=i['visibleTime'];req(type(a)is int and 1<=a<n and type(t) in (int,float) and 0<=t<=time);o.update(visible_seq=a,visible_relative_ms=round(t-start,3))
  norm.append(o)
 req(sorted(seq)==[i['seq'] for i in norm] and all(a['relative_ms']<=b['relative_ms'] for a,b in zip(norm,norm[1:])))
 focus_rows=row['nativeFocus'];req(type(focus_rows)is list and len(focus_rows)<=2)
 focus_out=[]
 for i in focus_rows:
  req(i['label'] in ('after_native_activation','actual_foreground_ready') and i['class'] in ('A','A_child','B','B_child','root','WM_frame','other','invalid') and type(i['elapsedWallMs']) in (int,float) and 0<=i['elapsedWallMs']<=10000)
  focus_out.append({'label':i['label'],'class':i['class'],'elapsed_ms':round(i['elapsedWallMs'],3)})
 post=[i for i in norm if i['relative_ms']>=0];visible=[i for i in post if i.get('kind')=='foreground' and i.get('event')=='visibilitychange' and not i['hidden'] and i['visibility']=='visible']
 focus=[i for i in post if i['focus'] and not i['hidden'] and i['visibility']=='visible'];samples=[i for i in post if i['kind']=='foreground_sample']
 last=visible[-1] if visible else None
 links=all(any(j['seq']==i['visible_seq'] and j.get('event')=='visibilitychange' and not j['hidden'] and abs(j['relative_ms']-i['visible_relative_ms'])<=.001 for j in norm) for i in samples)
 out={'case':case,'elapsed_ms':round(elapsed,3),'original_deadline_ms':3000,'actual_snapshot_pass':row['actualSample'],'native_focus_existing':focus_out,'accepted_rows':norm,'arrival_order':seq,'post_samples':len(samples),'trusted_visible_relative_ms':last['relative_ms'] if last else None,'first_focus_true_relative_ms':focus[0]['relative_ms'] if focus else None,'sample_links_exact':links,'diagnostic_only':1,'no_product_vote':1}
 print('EZ_B13_CH_RESTORE_EXISTING '+json.dumps(out,sort_keys=True,separators=(',',':')),flush=True)
def run():
 # Host resource observation only; no allocation, no change to browser/fixture timing.
 host={}
 for line in Path('/proc/meminfo').read_text().splitlines():
  mt=re.fullmatch(r'(MemTotal|MemAvailable):\s+([0-9]+) kB',line)
  if mt:host[mt[1]]=int(mt[2])*1024
 req(set(host)=={'MemTotal','MemAvailable'} and 0<host['MemAvailable']<=host['MemTotal']<2**63)
 print('EZ_B13_CH_SHM_HOST '+json.dumps({'total_bytes':host['MemTotal'],'available_bytes':host['MemAvailable']},sort_keys=True,separators=(',',':')),flush=True)
 req(os.environ['HARK_DOC_ENGINE']=='chromium');s=exact();work=b.P/'ordinary-calendar';work.mkdir(mode=0o700);shell=b.W/'control/ci/ez-b12-calendar-hidden-r1.sh';log=b.P/'ordinary-calendar.log'
 env={k:os.environ[k] for k in ('PATH','HOME','GITHUB_ACTIONS','RUNNER_ENVIRONMENT','GITHUB_WORKSPACE','RUNNER_TEMP','GITHUB_RUN_ID','HARK_DOC_ENGINE')};env.update(ORDINARY_THEME='light',DATE_INDEX_SHA256=s['index2'],ORDINARY_WIRE=str(b.wire),ORDINARY_FIXTURE=str(b.P/'ordinary-fixture'),ORDINARY_WORK=str(work))
 with log.open('xb') as f:
  os.fchmod(f.fileno(),0o600);rc=subprocess.run(['bash',str(shell)],env=env,stdout=f,stderr=subprocess.STDOUT,timeout=1250).returncode
 req(log.stat().st_size<=8388608)
 terminal=[];hidden=[];projected=set();receipt=[];capability=[];lifecycle=[];crash=[]
 for line in log.read_text(errors='replace').splitlines():
  if line.startswith('EZ_ORDINARY_PRODUCT_CALENDAR_RESUME_PASS '):
   row=json.loads(line.split(' ',1)[1]);terminal.append(row);print(line,flush=True)
  elif line.startswith('EZ_ORDINARY_PRODUCT_CALENDAR_HIDDEN '):
   row=json.loads(line.split(' ',1)[1]);hidden.append(row);print(line,flush=True)
  elif os.environ['HARK_DOC_ENGINE']=='chromium' and line.startswith(('EZ_ORDINARY_PRODUCT_RESTORE_DRIVER ','EZ_ORDINARY_PRODUCT_RESTORE_DRIVER_FAIL ')):
   case=hidden[-1]['case'] if hidden else None
   try:
    req(case not in projected);closed_projection(json.loads(line.split(' ',1)[1]),case);projected.add(case)
   except Exception:print('EZ_B13_CH_RESTORE_EXISTING invalid=1 diagnostic_only=1 no_product_vote=1',flush=True)
  elif line.startswith('EZ_ORDINARY_PRODUCT_ALT_TAB_CAPABILITY '):
   row=json.loads(line.split(' ',1)[1]);req(row['case']=='jan_end' and row['native_key_count']==1 and row['diagnostic_only'] is True and row['product_vote']==0 and type(row['established']) is bool and ((row['actual_A_active'] is True and row['actual_A_viewable'] is True) if row['established'] else (row['actual_A_active'] is None and row['actual_A_viewable'] is None)))
   capability.append(row);print('EZ_B13_ALT_TAB_CAPABILITY '+json.dumps({k:row[k] for k in ('case','established','actual_A_active','actual_A_viewable','native_key_count','elapsed_ms')},sort_keys=True,separators=(',',':')),flush=True)
  elif line.startswith('EZ_ORDINARY_PRODUCT_CH_RECEIPT_WINDOW '):
   row=json.loads(line.split(' ',1)[1]);v=row['counts'];keys={'entered','parse_ok','parse_reject','schema_reject','accepted','pending','a_foreground','a_sample','other','unknown','pre_enter_completed','pre_enter_accepted_a','A_open','A_close','B_open','B_close'}
   req(row['case']=='jan_end' and row['window_ms']==3000 and row['diagnostic_only'] is True and row['product_vote']==0 and set(v)==keys|{'overflow','close_records'} and all(type(v[k])is int and 0<=v[k]<=2048 for k in keys) and type(v['overflow'])is bool and v['entered']==v['parse_reject']+v['schema_reject']+v['accepted']+v['pending'] and v['accepted']==sum(v[k] for k in ('a_foreground','a_sample','other','unknown')))
   records=v['close_records'];req(type(records)is list and len(records)==v['A_close']+v['B_close']<=64)
   for i,r in enumerate(records):
    req(set(r)=={'role','order','relative_ms','flags'} and r['role'] in ('A','B') and r['order']==i+1 and type(r['relative_ms'])is int and 0<=r['relative_ms']<=3000 and set(r['flags'])=={'writable_ended','request_aborted','response_destroyed','socket_destroyed'} and all(type(x)is bool or x is None for x in r['flags'].values()))
   req(all(a['relative_ms']<=b['relative_ms'] for a,b in zip(records,records[1:])) and sum(r['role']=='A' for r in records)==v['A_close'])
   receipt.append(v);print('EZ_B13_CH_RECEIPT_WINDOW '+json.dumps(v,sort_keys=True,separators=(',',':'))+' window_ms=3000 B_host_spy_not_launched=1 diagnostic_only=1 no_product_vote=1',flush=True)
  elif line.startswith('EZ_ORDINARY_PRODUCT_CH_CRASH_CLASS_POST '):
   row=json.loads(line.split(' ',1)[1]);req(set(row)=={'engine','theme','case','browser_exit','stderr_available','fatal','resource_before','resource_after','counter_delta','post_original_gate','pre_sigterm','diagnostic_only','product_vote'} and row['engine']=='chromium' and row['case']=='jan_end' and row['post_original_gate'] is True and row['pre_sigterm'] is True and row['diagnostic_only'] is True and row['product_vote']==0 and type(row['stderr_available'])is bool and (row['browser_exit'] is None or type(row['browser_exit'])is int and -255<=row['browser_exit']<=255))
   f=row['fatal'];kinds={'fatal','check','dcheck','signal','other_crash'};categories={'focus_visibility','x11_window','gpu_viz','network','mojo_ipc','renderer_blink','sequence_thread','shared_memory','memory','sandbox_zygote','unknown'};roles={'browser_pid','other_pid','unknown_pid'}
   req(set(f)=={'kinds','categories','processes','first','truncated'} and set(f['kinds'])==kinds and set(f['categories'])==categories and set(f['processes'])==roles and type(f['truncated'])is bool)
   req(all(type(i)is int and 0<=i<=4096 for k in ('kinds','categories','processes') for i in f[k].values()) and sum(f['kinds'].values())==sum(f['categories'].values())==sum(f['processes'].values())<=4096)
   first=f['first'];req((first is None)==(sum(f['kinds'].values())==0))
   if first: req(set(first)=={'kind','category','process'} and first['kind'] in kinds and first['category'] in categories and first['process'] in roles)
   sk={'memory_events','memory_current','memory_max','pids_current','pids_max','pressure_us','shm_total','shm_available'}
   ev={'low','high','max','oom','oom_kill','oom_group_kill'};pressure={'some','full'}
   def number(v):return v is None or type(v)is int and 0<=v<2**63
   for x in (row['resource_before'],row['resource_after']):
    req(type(x)is dict and set(x)==sk and all(number(x[k]) for k in sk-{'memory_events','pressure_us'}))
    for k,keys in [('memory_events',ev),('pressure_us',pressure)]:
     v=x[k];req(v is None or type(v)is dict and set(v)<=keys and all(type(n)is int and number(n) for n in v.values()))
   req(set(row['counter_delta'])=={'memory_events','pressure_us'})
   for k,v in row['counter_delta'].items():
    if v is not None:
     a=row['resource_before'][k];b0=row['resource_after'][k];req(type(a)is dict and type(b0)is dict and set(v)==set(a)==set(b0) and all(type(n)is int and number(n) and n==b0[j]-a[j] for j,n in v.items()))
   req(all(x['shm_total']==2147483648 and type(x['shm_available']) is int and 0<=x['shm_available']<=2147483648 for x in (row['resource_before'],row['resource_after'])))
   crash.append(row);print('EZ_B13_CH_CRASH_CLASS_POST '+json.dumps(row,sort_keys=True,separators=(',',':')),flush=True)
  elif line.startswith('EZ_ORDINARY_PRODUCT_HOST_LIFECYCLE_POST '):
   row=json.loads(line.split(' ',1)[1]);req(set(row)=={'engine','theme','case','browser','server','xvfb_count','openbox_count','A','B','browser_log_counts','browser_log_available','browser_log_truncated','post_original_gate','pre_sigterm','diagnostic_only','product_vote'} and row['engine']=='chromium' and row['case']=='jan_end' and row['post_original_gate'] is True and row['pre_sigterm'] is True and row['diagnostic_only'] is True and row['product_vote']==0)
   for k in ('browser','server'):
    v=row[k];req(set(v)=={'state','exit'} and v['state'] in ('running','exited','unknown') and (v['exit'] is None or type(v['exit'])is int and -255<=v['exit']<=255))
   for k in ('A','B'):
    v=row[k];req(set(v)=={'exists','map','hidden','active'} and all(type(v[a])is bool or v[a] is None for a in ('exists','hidden','active')) and v['map'] in (None,'IsViewable','IsUnviewable','IsUnMapped'))
   req(all(row[k] is None or type(row[k])is int and 0<=row[k]<=32 for k in ('xvfb_count','openbox_count')) and set(row['browser_log_counts'])=={'crash','oom','x_disconnect','unknown_lines'} and all(type(v)is int and 0<=v<=4096 for v in row['browser_log_counts'].values()) and type(row['browser_log_available'])is bool and type(row['browser_log_truncated'])is bool)
   lifecycle.append(row);print('EZ_B13_CH_HOST_LIFECYCLE_POST '+json.dumps(row,sort_keys=True,separators=(',',':')),flush=True)
  elif line.startswith('EZ_ORDINARY_PRODUCT_CALENDAR_RESTORE_DIAG '):
   row=json.loads(line.split(' ',1)[1]);req(row['failedStage'] in ('native_alt_tab_capability','calendar_foreground_ready','calendar_restored_snapshot') and type(row['foregroundReports'])is int and 0<=row['foregroundReports']<=88 and type(row['trustedVisible'])is bool and type(row['foregroundFocus'])is bool and row['originalTotalDeadlineMs']==3000)
   print('EZ_FINAL_DATE_RESTORE_DIAG '+json.dumps({k:row[k] for k in ('case','failedStage','foregroundReports','trustedVisible','foregroundFocus','elapsedWallMs','originalTotalDeadlineMs')},sort_keys=True,separators=(',',':')),flush=True)
  elif line.startswith('EZ_ORDINARY_PRODUCT_FAIL '):
   row=json.loads(line.split(' ',1)[1]);print('EZ_FINAL_DATE_HIDDEN_RED stage='+row['stage']+' reason='+row['reason'],flush=True)
 if os.environ['HARK_DOC_ENGINE']=='chromium':
  for item in hidden:
   if item['case'] not in projected:print('EZ_B13_CH_RESTORE_EXISTING missing=1 case='+item['case']+' diagnostic_only=1 no_product_vote=1',flush=True)
 cases={'dec_start':('2026-12-09','2026-12-10',False,True),'year_turn':('2026-12-31','2027-01-01',True,True),'jan_end':('2027-01-15','2027-01-16',True,False)}
 req(len(crash)==1 and len(lifecycle)==1 and len(capability)==1 and len(hidden)==1 and hidden[0]['case']=='jan_end' and len(receipt)==1 and not receipt[0]['overflow'] and len(terminal)<=1)
 x=hidden[0];req(x['trustedHidden'] and x['nativeHidden']['hidden'] and x['nativeHidden']['map']!='IsViewable' and min(x['hiddenWallMs'],x['hiddenMonotonicMs'],x['realElapsedMs'])>=1700 and x['hiddenSamples']>=2)
 req((rc==0)==(len(terminal)==1) and (not terminal or capability[0]['established']))
 if terminal:
  x=terminal[0];req(x['case']=='jan_end' and x['trustedHidden'] and x['trustedVisible'] and x['actualX11'] and x['nativeClicks'] and x['beforeActive'] is True and x['afterActive'] is False and 0<=x['restoreMs']<=3000)
 exact();print('EZ_B13_CH_SHM_CAPACITY_DIAGNOSTIC capacity_bytes=2147483648 capability_established='+str(int(capability[0]['established']))+' B_primary_pass='+str(int(rc==0))+' original_A_red_retained=1 no_product_vote=1 no_wk_rerun=1 production=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','remote','ordinary_prepare','run'));{'admit':admit,'prepare':prepare,'remote':n.remote,'ordinary_prepare':ordinary_prepare,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_FINAL_DATE_HIDDEN_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
