"""Static draft: independent 2x2 diagnostic adjudication only, no release."""
import json,math,re,os,urllib.request

def req(x):
 if not x:raise ValueError('paired diagnostic rejected')
def sha(x):req(type(x) is str and re.fullmatch(r'[0-9a-f]{64}',x));return x
def evaluate(receipts,run,T,scope):
 req(type(receipts) is list and len(receipts)==4);sha(scope);req(type(run) is int and run>0 and re.fullmatch(r'[0-9a-f]{40}',T))
 order={'pair_ab':('baseline','optimized'),'pair_ba':('optimized','baseline')};by={}
 keys={'run','T','attempt','scope_sha','pair','ordinal','role','content_commitment','artifact_commitment','execution_commitment','outcome','native_rc','cold_passed','ready_ms','ready_frames','reason','diagnostic_only','release_eligible'}
 for q in receipts:
  req(type(q) is dict and set(q)==keys and (q['run'],q['T'],q['attempt'],q['scope_sha'])==(run,T,1,scope));pair=q['pair'];i=q['ordinal'];role=q['role'];req(pair in order and type(i) is int and i in (1,2) and order[pair][i-1]==role and (pair,role) not in by)
  req(q['diagnostic_only']==1 and q['release_eligible']==0 and type(q['cold_passed']) is bool and type(q['ready_frames']) is int and type(q['ready_ms']) in (int,float) and math.isfinite(q['ready_ms']))
  sha(q['content_commitment']);sha(q['artifact_commitment']);sha(q['execution_commitment'])
  if q['outcome']=='strict_pass':req(q['native_rc']==0 and q['cold_passed'] and q['ready_frames']>=6 and 0<=q['ready_ms']<=2500 and q['reason']=='none')
  else:req(q['outcome']=='cold_deadline_failed' and q['native_rc']==1 and q['cold_passed'] is False and 0<=q['ready_frames']<6 and q['ready_ms']>=2500 and q['reason'] in ('deadline','frame-deadline'))
  by[pair,role]=q
 req(len({q['execution_commitment'] for q in receipts})==4)
 for role in ('baseline','optimized'):
  req(by['pair_ab',role]['content_commitment']==by['pair_ba',role]['content_commitment'])
  req(by['pair_ab',role]['artifact_commitment']==by['pair_ba',role]['artifact_commitment'])
 req(by['pair_ab','baseline']['artifact_commitment']!=by['pair_ab','optimized']['artifact_commitment'])
 bpass=sum(by[p,'optimized']['outcome']=='strict_pass' for p in order)
 afail=sum(by[p,'baseline']['outcome']=='cold_deadline_failed' for p in order)
 req(bpass==2 and afail>=1)
 return {'pairs':2,'formal_arms':4,'optimized_strict_pass':bpass,'baseline_actual_cold_fail':afail,'same_role_bytes_across_pairs':True,'statistical_support_only':True,'mechanism_proven':False,'full_original_gate_required':True,'diagnostic_only':1,'release_eligible':0}

class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
def read_api(path):
 repo=os.environ['GITHUB_REPOSITORY'];token=os.environ['GH_READ_TOKEN'];req(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo) and 1<=len(token)<=16384 and all(33<=ord(c)<127 for c in token))
 url='https://api.github.com/repos/'+repo+path;q=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'})
 with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(q,timeout=20) as r:
  req(r.status==200 and r.geturl()==url);raw=r.read(8*1024*1024+1);req(len(raw)<=8*1024*1024);return json.loads(raw)
def verify_run(run,T):
 r=read_api('/actions/runs/'+str(run));owner=os.environ['GITHUB_REPOSITORY_OWNER'];repo=os.environ['GITHUB_REPOSITORY'];req((r['id'],r['head_sha'],r['run_attempt'],r['run_number'],r['event'],r['head_branch'])==(run,T,1,1,'push',os.environ['GITHUB_REF'].removeprefix('refs/heads/')) and r['repository']['full_name']==r['head_repository']['full_name']==repo and r['actor']['login']==r['triggering_actor']['login']==owner)
 j=read_api('/actions/runs/'+str(run)+'/attempts/1/jobs?per_page=100');req(j['total_count']==len(j['jobs'])==4);by={x['name']:x for x in j['jobs']};req(set(by)=={'admission','pair_ab','pair_ba','verdict'})
 for name,x in by.items():
  req((x['head_sha'],x['run_id'],x['run_attempt'])==(T,run,1))
  if name!='verdict':req(x['status']=='completed' and x['conclusion']=='success')
 for pair,order in {'pair_ab':('baseline','optimized'),'pair_ba':('optimized','baseline')}.items():
  steps=by[pair]['steps'];formal=[q for q in steps if q['name'].startswith('Formal ')];req([q['name'].split()[1] for q in formal]==list(order) and all(q['status']=='completed' and q['conclusion'] in ('success','failure') for q in formal))
def main():
 req(os.environ.get('GITHUB_JOB')=='verdict' and os.environ.get('GITHUB_RUN_ATTEMPT')=='1' and os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted')
 raw=os.environ['HARK_PAIR_NEEDS'];req(0<len(raw.encode())<=65536)
 n=json.loads(raw);req(set(n)=={'admission','pair_ab','pair_ba'} and all(v['result']=='success' for v in n.values()))
 rows=[]
 for pair in ('pair_ab','pair_ba'):
  o=n[pair]['outputs'];req(set(o)=={'baseline','optimized'})
  for role in ('baseline','optimized'):
   req(1<=len(o[role].encode())<=4096);q=json.loads(o[role]);req(q['pair']==pair and q['role']==role);rows.append(q)
 run=int(os.environ['GITHUB_RUN_ID']);T=os.environ['GITHUB_SHA'];verify_run(run,T)
 result=evaluate(rows,run,T,os.environ['HARK_FULL_SCOPE_SHA256'])
 print('HARK_PAIR_DIAGNOSTIC_VERDICT '+json.dumps(result,separators=(',',':'),allow_nan=False),flush=True)
if __name__=='__main__':
 try:main()
 except Exception:print('HARK_PAIR_DIAGNOSTIC_REJECTED no_values=1 release_eligible=0',flush=True);raise SystemExit(78)
