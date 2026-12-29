"""Exact sterile native host transport capability admission, read-only provenance."""
import os,sys,json,re,hashlib,base64,time,subprocess,urllib.request,urllib.error,urllib.parse
from pathlib import Path
stage='scope';repo=os.environ['GITHUB_REPOSITORY'];owner=os.environ['GITHUB_REPOSITORY_OWNER'].lower();token=os.environ['GH_READ_TOKEN']
def req(v):
 if not v:raise RuntimeError(stage)
def unique(pairs):
 z={}
 for k,v in pairs:req(k not in z);z[k]=v
 return z
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None
op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
def fetch(path,logs=False):
 q=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-sterile-host','X-GitHub-Api-Version':'2022-11-28'},method='GET')
 try:
  with op.open(q,timeout=25) as f:raw=f.read(8388609);req(f.status==200 and len(raw)<=8388608);return raw
 except urllib.error.HTTPError as e:
  req(logs and e.code in (301,302,303,307,308));target=e.headers.get('Location')
 for _ in range(3):
  req(type(target)is str and len(target)<8192);u=urllib.parse.urlsplit(target);h=u.hostname or ''
  req(u.scheme=='https' and u.username is None and u.password is None and u.port in (None,443) and not u.fragment and (h.endswith('.blob.core.windows.net') or h.endswith('.actions.githubusercontent.com') or h.endswith('.githubusercontent.com')))
  try:
   with op.open(urllib.request.Request(target,headers={'User-Agent':'ez-sterile-host'},method='GET'),timeout=35) as f:raw=f.read(8388609);req(f.status==200 and len(raw)<=8388608);return raw
  except urllib.error.HTTPError as e:req(e.code in (301,302,303,307,308));target=e.headers.get('Location')
 raise RuntimeError(stage)
def get(p):return json.loads(fetch(p),object_pairs_hook=unique)
def marker(c,t,s):
 for k in ('ci','trigger'):req(get('/git/ref/heads/'+k+'/'+s)['object']['sha']==t)
 q=get('/commits/'+t);req(q['sha']==t and [p['sha'] for p in q['parents']]==[c] and len(q['files'])==1)
 a=q['files'][0];req(a['filename']=='ci/'+s+'.request' and a['status']=='added' and a['additions']==1 and a['deletions']==0)
 req(base64.b64decode(get('/contents/ci/'+s+'.request?ref='+t)['content'])==b'operation=one-shot-demo-preview\n')
def main():
 global stage
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=unique)
 req(set(x)=={'approved_control','approved_trigger','prior_ring_control','prior_ring_trigger','prior_ring_run','prior_ring_job_ch'} and token and re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo))
 for k,v in x.items():req(type(v)is str and re.fullmatch(r'[0-9]{6,20}' if k.endswith('_run') or '_job_' in k else r'[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 stage='admission';s='ez-native-b-host-transport-20261229-r1';ref='refs/heads/ci/'+s;path='.github/workflows/'+s+'.yml';e=os.environ
 req(e['GITHUB_EVENT_NAME']=='push' and e['GITHUB_RUN_ATTEMPT']=='1' and e['GITHUB_SHA']==x['approved_trigger'] and e['GITHUB_REF']==ref and e['GITHUB_WORKFLOW_REF']==repo+'/'+path+'@'+ref and e['RUNNER_ENVIRONMENT']=='github-hosted' and e['GITHUB_ACTOR'].lower()==e['GITHUB_TRIGGERING_ACTOR'].lower()==owner)
 event=json.load(open(e['GITHUB_EVENT_PATH']));req(event['before']==x['approved_control'] and event['after']==x['approved_trigger'] and event['ref']==ref and not event['created'] and not event['forced'] and not event['deleted'] and len(event['commits'])==1 and event['commits'][0]['id']==x['approved_trigger'])
 marker(x['approved_control'],x['approved_trigger'],s)
 for i in range(6):
  q=get('/actions/runs?head_sha='+x['approved_trigger']+'&event=push&per_page=100');req(q['total_count']<=1)
  if q['total_count']==1:break
  time.sleep(3*(i+1))
 req(q['total_count']==len(q['workflow_runs'])==1);q=q['workflow_runs'][0]
 req(str(q['id'])==e['GITHUB_RUN_ID'] and q['head_sha']==x['approved_trigger'] and q['head_branch']=='ci/'+s and q['event']=='push' and q['run_attempt']==1 and q['path'] in (path,path+'@'+ref))
 stage='prior_red';ps='ez-demo-b12-calendar-hidden-dual-20261229-r2';marker(x['prior_ring_control'],x['prior_ring_trigger'],ps)
 r=get('/actions/runs/'+x['prior_ring_run']);p0='.github/workflows/'+ps+'.yml';req(r['head_sha']==x['prior_ring_trigger'] and r['head_branch']=='ci/'+ps and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='failure' and r['path'] in (p0,p0+'@refs/heads/ci/'+ps))
 a=get('/actions/runs?head_sha='+x['prior_ring_trigger']+'&event=push&per_page=100');req(a['total_count']==len(a['workflow_runs'])==1 and str(a['workflow_runs'][0]['id'])==x['prior_ring_run'])
 j=get('/actions/runs/'+x['prior_ring_run']+'/jobs?filter=latest&per_page=100');req(j['total_count']==len(j['jobs'])==2 and {v['name']:v['conclusion'] for v in j['jobs']}=={'native_ch':'failure','verdict':'failure'})
 n=next(v for v in j['jobs'] if v['name']=='native_ch');req(str(n['id'])==x['prior_ring_job_ch'] and str(n['run_id'])==x['prior_ring_run'] and n['status']=='completed')
 raw=fetch('/actions/jobs/'+x['prior_ring_job_ch']+'/logs',True).decode('utf8')
 def lines(prefix):
  out=[]
  for line in raw.splitlines():
   v=re.fullmatch(r'\d{4}-\d{2}-\d{2}T[0-9:.]+Z (.*)',line)
   if v and v[1].startswith(prefix):out.append(v[1][len(prefix):])
  return out
 req(lines('EZ_FINAL_DATE_BYTES ')==['exact_prior4=1 fresh=1 no_votes_transferred=1 production=0'])
 hidden=lines('EZ_ORDINARY_PRODUCT_CALENDAR_HIDDEN ');diagnostic=lines('EZ_DATE_HIDDEN_RING_DIAGNOSTIC ')
 req(len(hidden)==len(diagnostic)==1);h=json.loads(hidden[0]);d=json.loads(diagnostic[0])
 req(h['case']=='jan_end' and h['before']=='2027-01-15' and h['after']=='2027-01-16' and h['trustedHidden'] and h['nativeHidden']['hidden'] and h['nativeHidden']['map']!='IsViewable' and min(h['hiddenWallMs'],h['hiddenMonotonicMs'],h['realElapsedMs'])>=1700)
 req(d['case']=='jan_end' and d['classification']=='ring_unresolved' and d['projections']==[] and d['primary_post_reports']==0 and d['primary_visible_event'] is False and d['primary_gate_pass'] is False and d['original_deadline_ms']==3000 and d['product_vote']==0)
 stage='environment';root=Path(e['GITHUB_WORKSPACE'])/'control'
 req(subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()==x['approved_trigger'])
 for p,h in [('ez-native-wm-capability-r3.Dockerfile','992dfd3ee01bca7417ed09ae278711a3bcf1521c'),('ez-native-wm-capability-r3-plan.py','88308516ba6fcc8fa69229c464e57f192b48f9f5')]:
  f=root/'ci'/p;req(f.is_file() and not f.is_symlink() and subprocess.check_output(['git','-C',str(root),'hash-object',str(f)],text=True).strip()==h)
 print('EZ_STERILE_HOST_ADMIT own_exact=1 prior_ring_red_retained=1 prior_actual_hidden=1 no_B12_build=1 no_source=1 native_layer_exact=1 no_product_vote=1 production=0',flush=True)
if __name__=='__main__':
 try:main()
 except Exception as e:print('EZ_STERILE_HOST_BLOCK stage='+stage+' class='+type(e).__name__+' no_values=1 production=0',flush=True);sys.exit(78)
