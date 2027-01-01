"""B21 foreground native date: real existing Git preview admission, no remote-tree claim."""
import base64,hashlib,importlib.util,json,os,re,sys,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
spec=importlib.util.spec_from_file_location('date_original',Path(__file__).with_name('ez-demo-b11-date-boundary-r1.py'))
q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q);b=q.b;n=q.n;req=b.req
ispec=importlib.util.spec_from_file_location('map_original',Path(__file__).with_name('ez-b21-exact-compiled-map-r2.py'))
m=importlib.util.module_from_spec(ispec);ispec.loader.exec_module(m)
MARKER='ci/ez-demo-b21-date-foreground-20270101-r2.request'
b.MARKER=n.MARKER=q.MARKER=MARKER
scope=b.P/'b21-date-focused-private.json';summary=b.P/'b21-date-wire-private.json';remote_receipt=b.P/'b21-date-current-receipt.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b21-date-foreground-20270101-r2';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b21-date-foreground-20270101-r2.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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

def verify_dual(p):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError()
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def get(path):
  q=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-b18-date-provenance'},method='GET')
  with op.open(q,timeout=12) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 suffix='ez-b21-exact-compiled-map-20261231-r2';branch='ci/'+suffix;path='.github/workflows/'+suffix+'.yml';marker='ci/'+suffix+'.request';c=p['control'];t=p['trigger'];rid=p['run_id']
 r=get('/actions/runs/'+str(rid));req(r['id']==rid and r['run_attempt']==1 and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['path'] in (path,path+'@refs/heads/'+branch) and r['status']=='completed' and r['conclusion']=='success' and r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower() and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner)
 runs=get('/actions/runs?head_sha='+t+'&per_page=100');req(runs['total_count']==len(runs['workflow_runs'])==1 and runs['workflow_runs'][0]['id']==rid)
 wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['path']==path)
 jobs=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100');req(jobs['total_count']==len(jobs['jobs'])==3 and {j['name']:j['id'] for j in jobs['jobs']}=={'compile_a':p['job_compile_a'],'compile_b':p['job_compile_b'],'verdict':p['job_verdict']} and all(j['status']=='completed' and j['conclusion']=='success' and j['run_id']==rid for j in jobs['jobs']))
 expected_steps={'compile_a':'Exact B20 parent and fresh B21 source-inverse dual map proof','compile_b':'Exact B20 parent and fresh B21 source-inverse closed map proof'}
 req(all(any(s['name']==expected_steps[j['name']] and s['conclusion']=='success' for s in j['steps']) for j in jobs['jobs'] if j['name']!='verdict'))
 cmp=get('/compare/'+c+'...'+t);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==marker and cmp['files'][0]['status']=='added')
 commit=get('/git/commits/'+t);req([v['sha'] for v in commit['parents']]==[c])
 f=get('/contents/'+marker+'?ref='+t);req(base64.b64decode(f['content'])==b'run\n')

def data():return n.read(scope)
def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 req(set(x)=={'source_repository','approved_control','approved_trigger','git_preview_receipt','actual_dual','proof_ref','historical_ref','historical_fixture_sha256','legacy_date_fixture_blob','legacy_date_codec_blob','fixed_anchor'})
 for k in ('approved_control','approved_trigger','proof_ref','historical_ref','legacy_date_fixture_blob','legacy_date_codec_blob'):req(m.dig(x[k],40))
 req(m.dig(x['historical_fixture_sha256'],64))
 ca=x['git_preview_receipt'];p=x['actual_dual'];fa=x['fixed_anchor']
 req(set(ca)=={'kind','candidate','deployment_id','immutable_host','project_id','team_id','source','target','state','branch_alias','raw_index_bytes','raw_index_sha256','tutorial_count','tutorial_bytes','tutorial_mismatches','dual_run_id','dual_jobs_passed','dual_jobs_total','canonical_count','wire_count','canonical_sha256','wire_sha256','index1_sha1','index2_sha256','remote_tree_verified','raw_index_observed_beijing','tutorial_observed_beijing','deployment_readback_beijing','user_admission_approval'})
 req(ca['kind']=='git_preview_user_approved_admission' and ca['source']=='git' and ca['state']=='READY' and ca['target'] is None and ca['remote_tree_verified'] is False and m.dig(ca['candidate'],40))
 req(ca['raw_index_sha256']==ca['index2_sha256'] and ca['raw_index_bytes']==6407 and ca['tutorial_count']==107 and ca['tutorial_mismatches']==0 and ca['tutorial_bytes']==7940954)
 req(ca['dual_run_id']==p['run_id'] and ca['dual_jobs_passed']==ca['dual_jobs_total']==3 and ca['canonical_count']==413 and ca['wire_count']==409)
 req(all(m.dig(ca[k],40 if k=='index1_sha1' else 64) for k in ('canonical_sha256','wire_sha256','index1_sha1','index2_sha256')))
 req(set(p)=={'run_id','control','trigger','job_compile_a','job_compile_b','job_verdict'} and p=={'run_id':52931833849,'trigger':'fc4c38b1ab0a8de7ae449c9ce2e7557188890bd3','control':'0fa857b9eb35345d4c5b03a7130c3658f91d3770','job_compile_a':163876328114,'job_compile_b':163876328562,'job_verdict':163877280045})
 req(set(fa)=={'project','team','alias','deployment','index1','index2'} and m.dig(fa['index1'],40) and m.dig(fa['index2'],64) and fa['deployment']!=ca['deployment_id'] and fa['alias']!=ca['immutable_host'])
 def redact(v):
  if isinstance(v,str):print('::add-mask::'+v,flush=True)
  elif isinstance(v,dict):
   for j in v.values():redact(j)
 redact(x)
 c=b.W/'control';req(b.git(c,'rev-parse','HEAD')==x['approved_trigger'] and b.git(c,'show','-s','--format=%P','HEAD')==x['approved_control'])
 req(b.git(c,'diff','--name-status',x['approved_control'],'HEAD')=='A\t'+MARKER and (c/MARKER).read_bytes()==b'operation=one-shot-demo-preview\n')
 ev=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text());admit_actual_run(x,ev)
 verify_dual(p)
 n.put(scope,x)
 print('EZ_FORE_GIT_ADMISSION exact_dual=1 external_preview_receipt=1 remote_tree_verified=0 native_vote=0 production=0',flush=True)
def expected():
 d=data()['git_preview_receipt'];return {'canonical':d['canonical_sha256'],'wire':d['wire_sha256'],'index1':d['index1_sha1'],'index2':d['index2_sha256'],'canonical_count':413,'wire_count':409}
def exact():
 e=expected();req(n.read(summary)==e);f=m.files(b.wire);req(len(f)==409 and not any(k in m.EXCLUDE for k in f))
 rows=[[k,m.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(f.items())];raw=f['index.html'].read_bytes();req(m.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==e['wire'] and m.h(raw)==e['index2'] and hashlib.sha1(raw).hexdigest()==e['index1']);return e
def prepare():
 z=data();c=z['git_preview_receipt']['candidate'];src=b.W/'source';m.checkout(src,c)
 r,exclude=m.build(src,b.wire,c,'candidate');req(r==expected() and len(exclude)==4 and {v[0] for v in exclude}==m.EXCLUDE)
 n.put(summary,r);exact()
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('exact_expected=1\n')
 print('EZ_FORE_GIT_BUILD fresh4=1 canonical413=1 wire409=1 tutorials107=1 no_prior_vote=1',flush=True)
def date_prepare():
 exact();z=data();n.put(q.scope,{'b11_source':z['git_preview_receipt']['candidate'],'legacy_date_fixture_blob':z['legacy_date_fixture_blob'],'legacy_date_codec_blob':z['legacy_date_codec_blob']})
 n.put(n.extra,{k:z[k] for k in ('proof_ref','historical_ref','historical_fixture_sha256')});q.wire=exact;q.date_prepare()
def date(mode):q.wire=exact;q.date(mode)
def remote(post=False):
 f=data()['fixed_anchor'];tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def call(path):
  url='https://api.vercel.com'+path+'?'+urllib.parse.urlencode({'teamId':f['team']})
  with op.open(urllib.request.Request(url,headers={'Authorization':'Bearer '+tok,'Accept':'application/json','User-Agent':'ez-season-proof'},method='GET'),timeout=30) as r:
   raw=r.read(8388609);req(r.status==200 and len(raw)<=8388608);return json.loads(raw,object_pairs_hook=b.unique)
 p=call('/v9/projects/'+f['project']);req(p['id']==f['project'] and p['accountId']==f['team'] and (p.get('ssoProtection')or{}).get('deploymentType')=='all_except_custom_domains')
 def alias_exact():
  d=call('/v13/deployments/'+f['alias']);req((d.get('id')or d.get('uid'))==f['deployment'] and d['readyState']=='READY')
  a=call('/v4/aliases/'+f['alias']);req(a['alias']==f['alias'] and a['deploymentId']==f['deployment'] and a['projectId']==f['project'] and a.get('deletedAt') is None and a.get('redirect') is None)
 alias_exact()
 for suffix in ('/','/?clearance_native='+str(time.time_ns())):
  with op.open(urllib.request.Request('https://'+f['alias']+suffix,headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'ez-season-proof'},method='GET'),timeout=30) as a:
   raw=a.read(1048577);req(a.status==200 and len(raw)<=1048576 and b.h(raw)==f['index2'] and hashlib.sha1(raw).hexdigest()==f['index1'])
 alias_exact()
 if remote_receipt.exists():req(n.read(remote_receipt)==f)
 else:n.put(remote_receipt,f)
 if post:exact()
 print('EZ_FORE_FIXED_ANCHOR readonly=1 raw_exact=1 external_preview_recheck_required=1 production=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','remote','remote_after','date_prepare','date','rollover'))
  {'admit':admit,'prepare':prepare,'remote':remote,'remote_after':lambda:remote(True),'date_prepare':date_prepare,'date':lambda:date('matrix'),'rollover':lambda:date('rollover')}[sys.argv[1]]()
 except Exception as e:print('EZ_FINAL_DATE_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
