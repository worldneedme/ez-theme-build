from pathlib import Path
import datetime,json,os,re,runpy,subprocess,time,urllib.request
assert __debug__
P=runpy.run_path(str(Path(__file__).resolve().with_name('hark-fixed-old-split-proof-r3.py')))
ARMS,ENGINES,INDEX,SEAM,SOURCE,PRIOR=(P[k] for k in ('ARMS','ENGINES','INDEX','SEAM','SOURCE','PRIOR'))
jobkey,checkrows=P['jobkey'],P['checkrows']
negative=P['negative']
run=int(os.environ['GITHUB_RUN_ID']);T=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',T)
assert os.environ['GITHUB_ACTIONS']=='true' and os.environ['RUNNER_ENVIRONMENT']=='github-hosted' and os.environ['GITHUB_RUN_ATTEMPT']=='1' and os.environ['GITHUB_REPOSITORY']=='worldneedme/ez-theme-build' and os.environ['GITHUB_API_URL']=='https://api.github.com'
keys={jobkey(e,a) for e in ENGINES for a in ARMS};ns=os.environ['NEEDS_JSON'];assert len(ns.encode())<=122880;needs=json.loads(ns);assert set(needs)==keys|{'admission'} and all(x['result']=='success' for x in needs.values())
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
opener=urllib.request.build_opener(NoRedirect)
def api(path):
 req=urllib.request.Request('https://api.github.com/repos/worldneedme/ez-theme-build/'+path,headers={'Authorization':'Bearer '+os.environ['GH_READ_TOKEN'],'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'})
 with opener.open(req,timeout=20) as r:
  assert r.status==200 and r.geturl()==req.full_url;return json.load(r)
a=api(f'actions/runs/{run}');assert (a['id'],a['head_sha'],a['run_attempt'],a['event'])==(run,T,1,'push') and a['repository']['full_name']=='worldneedme/ez-theme-build' and a['actor']['login']=='worldneedme' and a['triggering_actor']['login']=='worldneedme'
q=api(f'actions/runs/{run}/attempts/1/jobs?per_page=100');assert q['total_count']<=100 and len(q['jobs'])==q['total_count']
api_names={f'old-static-{e}-{a} / arm':jobkey(e,a) for e in ENGINES for a in ARMS}
x=[j for j in q['jobs'] if j['name'].startswith('old-static-')];assert len(x)==14 and {j['name'] for j in x}==set(api_names) and len({j['id'] for j in x})==14
by={api_names[j['name']]:j for j in x}
def ms(s):return int(datetime.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()*1000)
def check_run(j):assert (j['run_id'],j['run_attempt'],j['head_sha'],j['status'],j['conclusion'])==(run,1,T,'completed','success')
def records(raw,tag):return [json.loads(x[len(tag)+1:]) for x in raw if x.startswith(tag+' ')]
first=[];last=[];sums={};neg_profiles=[];now=time.time_ns()//1000000
for e in ENGINES:
 logs=[];total=0
 for i,a in enumerate(ARMS):
  key=jobkey(e,a);j=by[key];check_run(j);assert set(needs[key]['outputs'])=={'proof'};s=needs[key]['outputs']['proof'];assert 1<=len(s.encode())<=(9000 if e=='webkit' and a in ('1440-light','1440-dark') else 8192);p=json.loads(s)
  assert set(p)=={'engine','arm','source','priorId','index_before','index_after','seam_before','seam_after','start_utc_ms','formal_end_utc_ms','v','run','T','attempt','job','order','end_utc_ms','elapsed_ms','rc','rows','supplement'}
  assert (p['engine'],p['arm'],p['source'],p['priorId'],p['index_before'],p['index_after'],p['seam_before'],p['seam_after'],p['v'],p['run'],p['T'],p['attempt'],p['job'],p['order'],p['rc'])==(e,a,SOURCE,PRIOR,INDEX,INDEX,SEAM,SEAM,1,run,T,1,key,i,0)
  t0,t1,tf,dt=(p[k] for k in ('start_utc_ms','end_utc_ms','formal_end_utc_ms','elapsed_ms'));assert all(type(x) is int for x in (t0,t1,tf,dt)) and 0<dt<=75000 and ms(j['started_at'])<=t0<=tf<=t1<=min(now,ms(j['completed_at'])+999) and abs((tf-t0)-dt)<=1000 and t1-tf<=60000
  first.append(t0);last.append(t1);total+=dt
  logs.append(checkrows(p['rows'],e,a))
  if a=='global':assert p['supplement']==[]
  else:
   ss=checkrows(p['supplement'],e,'global').splitlines();z=records(ss,'HARK_STATIC_FRAME_ENV');assert len(z)==1 and z[0]['engine']==e and z[0]['where']=='same-engine-sterile-before-cold-contexts' and z[0]['visible'] is True and z[0]['count']==6 and z[0]['elapsed']<=1000
 assert total<=75000;sums[e]=total;raw=''.join(logs).splitlines()
 env=records(raw,'HARK_STATIC_FRAME_ENV')
 assert len(env)==1 and env[0]['engine']==e and env[0]['where']=='same-engine-sterile-before-cold-contexts' and env[0]['visible'] is True and env[0]['count']==6 and env[0]['elapsed']<=1000
 cold=records(raw,'HARK_STATIC_COLD_FRAME_ENV')
 assert len(cold)==11 and {(x['width'],x['height'],x['theme'],x['mode'],x['motion']) for x in cold}=={(w,h,t,m,motion) for w,h,t in ((320,700,'light'),(390,844,'light'),(390,844,'dark'),(1440,900,'light'),(1440,900,'dark')) for m,motion in (('cold-reduced','reduce'),('normal','no-preference'))}|{(390,844,'light','ordinary','no-preference')}
 assert all(x['engine']==e and x['where']=='same-profile-sterile-before-fresh-context' and x['visible'] is True and x['focused'] is True and x['count']>=6 and x['elapsed']<=1000 and len(x['gaps'])==x['count']-1 and min(x['gaps'])>=0 and max(x['gaps'])<=100 and sum(x['gaps'])>=319 for x in cold)
 load=records(raw,'HARK_STATIC_RUNNER_LOAD')
 assert len([x for x in load if x['where']=='before-product-open'])==10 and len([x for x in load if x['where']=='profile-finally'])==5
 foreground=records(raw,'HARK_STATIC_FOREGROUND')
 assert len(foreground)==11 and all(x['before']['visible'] is True and x['after']['visible'] is True for x in foreground)
 rows=records(raw,'HARK_STATIC_ATOMIC_READY');neg=records(raw,'HARK_STATIC_KNOWN_OLD_NEGATIVE')
 assert len(neg)<= (2 if e=='webkit' else 0) and len(rows)+len(neg)==20
 for n in neg:
  assert negative(n,e,str(n['width'])+'-'+n['theme'])==n
  neg_profiles.append(e+'-'+str(n['width'])+'-'+n['theme']+'-'+n['mode'])
 key=lambda x:(x['width'],x['theme'],x['mode'])
 wanted={(w,t,m) for w,t in ((320,'light'),(390,'light'),(390,'dark'),(1440,'light'),(1440,'dark')) for m in ('normal','cold-reduced','live-normal','live-reduced')}
 assert len({key(x) for x in rows})==len(rows) and len({key(x) for x in neg})==len(neg) and not ({key(x) for x in rows}&{key(x) for x in neg}) and {key(x) for x in rows+neg}==wanted
 for x in rows:
  assert x['engine']==e and x['maxCount']==1 and x['readyMs']<=2500
  c=x['lastCard'];assert all(c[k] is True for k in ('loaded','fadeDone','identity','portal','aligned')) and c['opacity']>=.99
  z=x['independentDOM'];assert z['documentVisible'] is True and z['originCount']>=1 and z['paperCount']>=1 and z['activeCount']>=1 and z['allArt']>=1
  assert len(x['rafGaps'])==x['frames'] and all(t>=0 for t in x['rafGaps'])
  if x['mode'] in ('normal','cold-reduced'):assert x['readyMs']>=1000 and x['readyFrames']>=6
  else:assert x['initialCount']==1 and x['zeroFrames']==0 and x['nodeChanges']==0
 static=[x for x in raw if x.startswith('HARK_SLEIGH_STATIC engine='+e+' ') and x.endswith(' result=pass')];assert len(static)==6
 for w,t in ((320,'light'),(390,'light'),(390,'dark'),(1440,'light'),(1440,'dark')):
  row=[x for x in static if re.fullmatch(rf'HARK_SLEIGH_STATIC engine={e} width={w} theme={t} .* normal=static reduced=static shadow=static result=pass',x)];assert len(row)==1
  subprocess.run(['awk','{for(i=1;i<=NF;i++){split($i,a,"=");v[a[1]]=a[2]}} END {exit !(NR==1 && v["settleFrames"]>=6 && v["settleMs"]<=2500 && v["entranceRelative"]<.2 && v["frames"]>=3 && v["sampleMs"]>=180 && v["drift"]<.2 && v["relative"]<.2)}'],input=row[0]+'\n',text=True,env={**os.environ,'LC_ALL':'C'},check=True)
 assert static.count(f'HARK_SLEIGH_STATIC engine={e} mode=ordinary no_christmas_art=1 result=pass')==1
 print(f'HARK_OLD_SPLIT_ENGINE engine={e} arms=7 global=1 sustained=11 atomic_strict={len(rows)} atomic_known_negative={len(neg)} static=6 elapsed_ms={total} cap_ms=75000 outcome={"admitted_known_negative" if neg else "strict_pass"}')
assert len(first)==len(last)==14 and 0<=now-min(first)<=480000
assert len(set(neg_profiles))==len(neg_profiles)<=2 and set(neg_profiles)<={'webkit-1440-light-cold-reduced','webkit-1440-dark-cold-reduced'}
summary={'run':run,'T':T,'attempt':1,'arms':14,'first_start_utc_ms':min(first),'last_end_utc_ms':max(last),'sum_ms':sums,'source':SOURCE,'priorId':PRIOR,'index':INDEX,'seam':SEAM,'known_negative_count':len(neg_profiles),'old_strict_atomic_count':40-len(neg_profiles),'old_known_negative_profiles':sorted(neg_profiles)}
with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('proof='+json.dumps(summary,separators=(',',':'),sort_keys=True)+'\n')
print('HARK_OLD_SPLIT_VERDICT '+json.dumps(summary,separators=(',',':'),sort_keys=True))
