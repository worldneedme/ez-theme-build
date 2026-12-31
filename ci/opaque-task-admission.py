"""Generic public admission only; no product or target service topology."""
import base64,json,os,re,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
def req(ok):
 if not ok:raise RuntimeError('admission guard')
def hex40(v):return type(v)is str and re.fullmatch(r'[a-f0-9]{40}',v)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):raise RuntimeError('redirect')
op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
def get(url,token=None):
 headers={'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'opaque-task-admission'}
 if token:headers['Authorization']='Bearer '+token
 with op.open(urllib.request.Request(url,headers=headers,method='GET'),timeout=12) as r:
  req(r.status==200);raw=r.read(2097153);req(len(raw)<=2097152);return json.loads(raw)
PHASE='run_admission'
def pre_admit(x,job):
 global PHASE
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();run=int(e['GITHUB_RUN_ID'])
 req(job=='task' and e['GITHUB_JOB']==job and e['RUNNER_ENVIRONMENT']=='github-hosted')
 req(e['GITHUB_EVENT_NAME']=='push' and e['GITHUB_RUN_ATTEMPT']=='1' and e['GITHUB_ACTOR'].lower()==owner and e['GITHUB_TRIGGERING_ACTOR'].lower()==owner)
 c=x['approved_control'];t=x['approved_trigger'];req(hex40(c) and hex40(t) and c!=t and e['GITHUB_SHA']==t)
 branch='ci/opaque-task-20261231-r4';ref='refs/heads/'+branch;path='.github/workflows/opaque-task-20261231-r4.yml';marker='ci/opaque-task-20261231-r4.request'
 req(e['GITHUB_REF']==ref and e['GITHUB_WORKFLOW_REF']==repo+'/'+path+'@'+ref)
 ev=json.loads(Path(e['GITHUB_EVENT_PATH']).read_text())
 req(ev['before']==c and ev['after']==t and ev['ref']==ref and ev['created'] is False and ev['deleted'] is False and ev['forced'] is False and ev['sender']['login'].lower()==owner and ev['repository']['full_name'].lower()==repo.lower() and len(ev['commits'])==1 and ev['commits'][0]['id']==t)
 if {'added','modified','removed'}<=ev['commits'][0].keys():req(ev['commits'][0]['added']==[marker] and not ev['commits'][0]['modified'] and not ev['commits'][0]['removed'])
 token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 def api(s):return get('https://api.github.com/repos/'+repo+s,token)
 actual=api('');req(actual['private'] is False and actual['id']==x['public_repo_id'] and actual['full_name'].lower()==repo.lower())
 def exact(r):
  req(r['id']==run and r['run_attempt']==1 and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['path'] in (path,path+'@'+ref) and r['repository']['id']==actual['id'] and r['head_repository']['id']==actual['id'] and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner and r['status']=='in_progress' and r['conclusion'] is None)
 for i in range(6):
  try:
   r=api('/actions/runs/'+str(run));z=api('/actions/runs?head_sha='+t+'&per_page=100');req(type(z['total_count']) is int and 0<=z['total_count']<=1 and len(z['workflow_runs'])==z['total_count'])
   if r['status']=='in_progress' and z['total_count']==1 and z['workflow_runs'][0]['status']=='in_progress':exact(r);exact(z['workflow_runs'][0]);break
  except urllib.error.HTTPError as ex:
   if ex.code not in (404,500,502,503,504):raise
  if i==5:raise RuntimeError('run not admitted')
  time.sleep(3*(i+1))
 wf=api('/actions/workflows/'+str(r['workflow_id']));req(wf['id']==r['workflow_id'] and wf['path']==path)
 cmp=api('/compare/'+c+'...'+t);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==marker and cmp['files'][0]['status']=='added')
 req([p['sha'] for p in api('/git/commits/'+t)['parents']]==[c] and base64.b64decode(api('/contents/'+marker+'?ref='+t)['content'],validate=False)==b'run\n')
 PHASE='private_visibility'
 q=x['approved_private_identity'];req(type(q)is dict and set(q)=={'repository','id','private'} and q['private'] is True and type(q['id']) is int and q['id']>0 and q['id']!=actual['id'] and q['repository']==x['repository'] and re.fullmatch('[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',q['repository']) and q['repository'].split('/')[0].lower()==owner)
 # This is only a supplemental anonymous non-public read; it does not assert live private:true.
 # Exact private:true/id must be obtained by the already-authorized owner API before SET, in approved scope.
 try:get('https://api.github.com/repos/'+q['repository'])
 except urllib.error.HTTPError as ex:req(ex.code==404)
 else:raise RuntimeError('private identity publicly readable')
 return run
