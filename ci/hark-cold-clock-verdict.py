"""Read-only current-run aggregate, fixed numeric projections only, no acceptance."""
import json,math,os,re,subprocess

def req(x):
 if not x:raise ValueError('cold-clock diagnostic aggregate rejected')
def get(path,raw=False):
 q=subprocess.run(['gh','api','--method','GET',path],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=45,check=False);req(q.returncode==0 and len(q.stdout)<=16*1024*1024);return q.stdout.decode() if raw else json.loads(q.stdout)
def n(v):req(type(v) in (int,float) and math.isfinite(v) and 0<=v<=30000);return v
def count(v):req(type(v) is int and 0<=v<=100000);return v
def flag(v):req(type(v) is bool);return v
def stats(x):
 req(set(x)=={'count','max_ms','p50_ms','p90_ms'} and count(x['count'])<=512)
 return {'count':x['count'],**{k:None if x[k] is None else n(x[k]) for k in ('max_ms','p50_ms','p90_ms')}}
def find(s,tag,projection):
 out=[]
 # Accept only the actual GitHub timestamped event record, never command echoes.
 pat=re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,9})?Z "+re.escape(tag)+r" (.+)")
 for l in s.splitlines():
  m=pat.fullmatch(l)
  if m:
   x=json.loads(m[1]);v=projection(x)
   if v is not None:out.append(v)
 req(len(out)<=1);return out[0] if out else None
def blank(x):
 req(set(x)=={'native_rc','sterile','blank'} and type(x['native_rc']) is int and len(x['sterile'])==2)
 st=[]
 for q in x['sterile']:
  req(set(q)=={'count','elapsed_ms','max_gap_ms','first_six_ms','sustained'});st.append({'count':count(q['count']),'elapsed_ms':n(q['elapsed_ms']),'max_gap_ms':None if q['max_gap_ms'] is None else n(q['max_gap_ms']),'first_six_ms':n(q['first_six_ms']),'sustained':flag(q['sustained'])})
 q=x['blank'];req(set(q)=={'frames','qualified','ready_ms','visible','focused','expired','gaps_count','max_gap_ms','p50_gap_ms','p90_gap_ms','pass','diagnostic_only','release_eligible'} and q['diagnostic_only'] is True and q['release_eligible'] is False)
 b={k:count(q[k]) for k in ('frames','qualified','gaps_count')};b.update({k:None if q[k] is None else n(q[k]) for k in ('ready_ms','max_gap_ms','p50_gap_ms','p90_gap_ms')});b.update({k:flag(q[k]) for k in ('visible','focused','expired','pass')});req(b['pass']==(x['native_rc']==0));return {'native_rc':x['native_rc'],'sterile':st,'blank':b}
def product(x):
 q=x.get('data',{}).get('cold_clock')
 if q is None:return None
 req(set(q)=={'clock_domain','work','callback_wait','deadline_wait','lost','cold_passed','ready_ms','ready_frames','observed_frames','diagnostic_only','release_eligible'} and q['clock_domain']=='page_performance_now' and q['diagnostic_only'] is True and q['release_eligible'] is False)
 return {'clock_domain':q['clock_domain'],'work':stats(q['work']),'callback_wait':stats(q['callback_wait']),'deadline_wait':stats(q['deadline_wait']),'lost':count(q['lost']),'cold_passed':flag(q['cold_passed']),'ready_ms':n(q['ready_ms']),'ready_frames':count(q['ready_frames']),'observed_frames':None if q['observed_frames'] is None else count(q['observed_frames'])}
def main():
 req(os.environ.get('GITHUB_JOB')=='verdict' and os.environ.get('GITHUB_RUN_ATTEMPT')=='1' and os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted');repo=os.environ['GITHUB_REPOSITORY'];req(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo));run=int(os.environ['GITHUB_RUN_ID']);T=os.environ['GITHUB_SHA'];url='repos/'+repo
 rr=get(url+'/actions/runs/'+str(run));owner=os.environ['GITHUB_REPOSITORY_OWNER'];req((rr['id'],rr['head_sha'],rr['run_attempt'],rr['run_number'],rr['event'],rr['head_branch'])==(run,T,1,1,'push',os.environ['GITHUB_REF'].removeprefix('refs/heads/')) and rr['repository']['full_name']==rr['head_repository']['full_name']==repo and rr['actor']['login']==rr['triggering_actor']['login']==owner)
 j=get(url+'/actions/runs/'+str(run)+'/attempts/1/jobs?per_page=100');req(j['total_count']==len(j['jobs'])==4);by={q['name']:q for q in j['jobs']};req(set(by)=={'admission','blank','product','verdict'})
 ids=[q['id'] for q in j['jobs']];req(len(set(ids))==4 and all(type(v) is int and v>0 for v in ids))
 for k,x in by.items():
  req((x['head_sha'],x['run_id'],x['run_attempt'])==(T,run,1))
  if k!='verdict':req(x['status']=='completed' and x['conclusion'] in ('success','failure'))
  else:req(x['status']=='in_progress' and x['conclusion'] is None)
 req(by['admission']['conclusion']=='success')
 b=find(get(url+'/actions/jobs/'+str(by['blank']['id'])+'/logs',True),'HARK_LONG_BLANK_SAFE',blank)
 p=find(get(url+'/actions/jobs/'+str(by['product']['id'])+'/logs',True),'HARK_FULL_SAFE_DIAGNOSTIC',product)
 complete=b is not None and p is not None
 report={'blank_job':by['blank']['conclusion'],'product_job':by['product']['conclusion'],'blank':b,'product':p,'complete':complete,'product_strict_pass':by['product']['conclusion']=='success' and p is not None and p['cold_passed'],'same_clock_only':True,'mechanism_proven':False,'diagnostic_only':True,'full_original_gate_required':True,'release_eligible':False}
 print('HARK_COLD_CLOCK_DIAGNOSTIC_VERDICT '+json.dumps(report,separators=(',',':'),allow_nan=False),flush=True)
 req(complete)
if __name__=='__main__':
 try:main()
 except Exception:print('HARK_COLD_CLOCK_DIAGNOSTIC_REJECTED no_values=1 release_eligible=0',flush=True);raise SystemExit(78)
