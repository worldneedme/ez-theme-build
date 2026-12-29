"""Read-only same-run date receipt aggregation. Original red verdict remains immutable."""
import os,sys,json,re,base64,hashlib,time,urllib.request,urllib.error,urllib.parse
from collections import Counter
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None
op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect());cap=8388608
repo=os.environ['GITHUB_REPOSITORY'];owner=os.environ['GITHUB_REPOSITORY_OWNER'].lower()
token=os.environ["GH_READ_TOKEN"]
stage='scope'
def req(x):
 if not x:raise RuntimeError(stage)
def unique(pairs):
 z={}
 for k,v in pairs:req(k not in z);z[k]=v
 return z
def api_path(resource,redirect_log=False):
 req(resource.startswith('/repos/'+repo+'/') and not '..' in resource and re.fullmatch(r'[A-Za-z0-9_./?=&%+:-]+',resource))
 q=urllib.request.Request('https://api.github.com'+resource,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-date-receipt-readonly'},method='GET')
 try:
  with op.open(q,timeout=25) as f:
   req(f.status==200);raw=f.read(cap+1);req(len(raw)<=cap);return raw
 except urllib.error.HTTPError as e:
  if not redirect_log or e.code not in (301,302,303,307,308):raise RuntimeError(stage)
  target=e.headers.get('Location');req(type(target)is str and len(target)<8192)
  for i in range(3):
   u=urllib.parse.urlsplit(target);h=u.hostname or ''
   req(u.scheme=='https' and u.username is None and u.password is None and u.port in (None,443) and not u.fragment and (h.endswith('.blob.core.windows.net') or h.endswith('.actions.githubusercontent.com') or h.endswith('.githubusercontent.com')))
   # Do not forward API authorization, cookies, or signed URL to outputs.
   try:
    with op.open(urllib.request.Request(target,headers={'User-Agent':'ez-date-receipt-readonly'},method='GET'),timeout=35) as f:
     req(f.status==200);raw=f.read(cap+1);req(len(raw)<=cap);return raw
   except urllib.error.HTTPError as err:
    req(err.code in (301,302,303,307,308));target=err.headers.get('Location');req(type(target)is str and len(target)<8192)
  raise RuntimeError(stage)
def get(s):return json.loads(api_path('/repos/'+repo+s),object_pairs_hook=unique)
def log(job):
 raw=api_path('/repos/'+repo+'/actions/jobs/'+job+'/logs',True)
 return raw.decode('utf8','strict').splitlines()
def body(row):
 # Only process timestamp-prefixed actual log lines; never shell command text.
 m=re.fullmatch(r'\d{4}-\d{2}-\d{2}T[0-9:.]+Z (.*)',row)
 return m.group(1) if m else ''
def messages(rows,prefix):return [body(r)[len(prefix):] for r in rows if body(r).startswith(prefix)]
def exactly(rows,s):req(sum(body(r)==s for r in rows)==1)
def once_json(rows,prefix,count):
 a=messages(rows,prefix);req(len(a)==count);return [json.loads(x,object_pairs_hook=unique) for x in a]
def git_marker(c,t,suffix):
 z=get('/commits/'+t);req(z['sha']==t and [p['sha'] for p in z['parents']]==[c] and len(z['files'])==1)
 f=z['files'][0];req(f['filename']=='ci/'+suffix+'.request' and f['status']=='added' and f['additions']==1 and f['deletions']==0)
 raw=base64.b64decode(get('/contents/ci/'+suffix+'.request?ref='+t)['content']);req(raw==b'operation=one-shot-demo-preview\n')
 req(get('/git/ref/heads/ci/'+suffix)['object']['sha']==t and get('/git/ref/heads/trigger/'+suffix)['object']['sha']==t)
def run_info(run,t,suffix,outcome,jobs):
 d=get('/actions/runs/'+run);path='.github/workflows/'+suffix+'.yml'
 req(str(d['id'])==run and d['head_sha']==t and d['head_branch']=='ci/'+suffix and d['event']=='push' and d['run_attempt']==1 and d['status']=='completed' and d['conclusion']==outcome and d['path'] in (path,path+'@refs/heads/ci/'+suffix))
 req(d['repository']['full_name'].lower()==repo.lower() and d['head_repository']['full_name'].lower()==repo.lower() and d['actor']['login'].lower()==owner and d['triggering_actor']['login'].lower()==owner)
 z=get('/actions/runs?head_sha='+t+'&event=push&per_page=100');req(z['total_count']==len(z['workflow_runs'])==1 and str(z['workflow_runs'][0]['id'])==run)
 a=get('/actions/runs/'+run+'/jobs?filter=latest&per_page=100');req(a['total_count']==len(a['jobs'])==len(jobs))
 by={j['name']:j for j in a['jobs']};req(set(by)==set(jobs))
 for name,(id,outcome) in jobs.items():
  j=by[name];req((id is None or str(j['id'])==id) and j['status']=='completed' and j['conclusion']==outcome and str(j['run_id'])==run and j['head_sha']==t)
 return by
def steps(j,names):
 a=j['steps'];req(all(sum(s['name']==name and s['status']=='completed' and s['conclusion']=='success' for s in a)==1 for name in names))
def blob(ref,path,expected):
 v=get('/contents/'+path+'?ref='+ref);raw=base64.b64decode(v['content'])
 req(v['sha']==expected and hashlib.sha1(('blob '+str(len(raw))).encode()+b'\0'+raw).hexdigest()==expected)
 return raw.decode('utf8')
DATES={'2026-12-09':False,'2026-12-26':True,'2026-12-27':True,'2026-12-30':True,'2026-12-31':True,'2027-01-01':True,'2027-01-15':True,'2027-01-16':False,'2027-01-17':False,'2027-02-01':False,'2025-12-30':True,'2025-12-31':False,'2026-01-15':False,'2027-12-30':True,'2027-12-31':False,'2028-01-15':False}
LAND={'2026-12-10':True,**DATES}
ROLL=[('2026-12-09','2026-12-10',False,True),('2026-12-30','2026-12-31',True,True),('2026-12-31','2027-01-01',True,True),('2027-01-15','2027-01-16',True,False),('2027-12-30','2027-12-31',True,False)]
def date_rows(rows,eng):
 ch=eng=='chromium';n=39 if ch else 37
 dat=once_json(rows,'EZ_B11_DATE_ROW ',n)
 want=[]
 def add(case,date,active,width,theme,route,effects=None):
  want.append((case,date,eng,active,active,2 if active else 1 if effects is None else effects,width,theme,route))
 # Explicit cases tuple includes reduced active effect count override below.
 for w in (390,1440):
  for t in ('light','dark'):
   for r in ('more','dashboard'):add('original-normal','2026-12-10',True,w,t,r)
 add('original-direct','2026-12-10',True,390,'dark','more')
 for day,active in DATES.items():add('natural-'+day,day,active,390,'dark','more')
 for case,day,active in [('force-on','2027-01-16',True),('holiday-on','2027-01-16',True),('force-off','2027-01-15',False)]:add(case,day,active,390,'dark','more')
 if ch:
  add('original-route-off','2026-12-10',False,390,'dark','more')
  want.append(('original-reduced','2026-12-10',eng,True,True,1,390,'dark','more'))
 for day,active in [('2026-12-30',True),('2027-01-15',True),('2027-01-16',False)]:
  for w,t in [(1440,'light'),(1440,'dark'),(390,'light')]:add('extra-'+day,day,active,w,t,'more')
 keys=('case','date','engine','holiday','sleigh','effects','width','theme','route')
 req(all(set(x)==set(keys) and type(x['holiday'])is bool and type(x['sleigh'])is bool and type(x['effects'])is int for x in dat) and Counter(tuple(x[k] for k in keys) for x in dat)==Counter(want))
 landing=once_json(rows,'HARK_DATE_NATURAL_LANDING ',17)
 req({x['day']:x['active'] for x in landing}==LAND and all(set(x)=={'active','day','engine','modalOpened','sameBytes','versioned'} and x['engine']==eng and type(x['active'])is bool and x['modalOpened'] is True and x['sameBytes'] is True and x['versioned'] is True for x in landing))
 rolls=once_json(rows,'HARK_B11_ROLLOVER ',5);req([(x['beforeDay'],x['afterDay'],x['beforeActive'],x['afterActive']) for x in rolls]==ROLL)
 req(all(x['engine']==eng and x['nativeClicks'] is True and x['naturalMidnight'] is True and type(x['beforeActive'])is bool and type(x['afterActive'])is bool and 0<x['pageMs']<=70000 and 0<x['wallMs']<=70000 and abs(x['wallMs']-x['pageMs'])<1000 for x in rolls))
 for mode,png in [('matrix',56 if ch else 54),('rollover',10)]:
  rec=[x for x in messages(rows,'EZ_B11_DATE_RECEIPT ') if x.startswith('engine='+eng+' mode='+mode+' ')]
  req(len(rec)==1 and re.fullmatch('engine='+eng+' mode='+mode+' native_pngs='+str(png)+r' png_manifest_sha256=[a-f0-9]{64} actual_browser=1 synthetic_calendar=1 no_upload=1',rec[0]))
 exactly(rows,'EZ_B11_DATE_NATIVE_STRICT engine='+eng+' original_probes='+str(17 if ch else 15)+' expanded_probes='+str(30 if ch else 28)+' extras=9 landing=17 local_wire=1 synthetic_calendar=1 native_inputs=1 no_upload=1 production=0')
 exactly(rows,'EZ_B11_DATE_ROLLOVER_STRICT engine='+eng+' foreground_midnight=5 wall_clock=1 native_inputs=1 local_wire=1 ordinary_resume_separate_required=1 no_upload=1 production=0')
 exactly(rows,'EZ_B11_DATE_ARM date=success rollover=success ordinary_resume_separate_required=1')
def main():
 global stage
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=unique)
 fields={'approved_control','approved_trigger','date_control','date_trigger','date_run','date_job_ch','date_job_wk','date_job_verdict','date_scope_sha256','date_wrapper_blob','date_workflow_blob','map_module_blob','map_control','map_trigger','map_run','map_job_verdict','canonical_sha256','wire_sha256','index_sha1','index_sha256'}
 req(set(x)==fields and token and re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo))
 for k,v in x.items():
  req(type(v)is str and re.fullmatch(r'[0-9]{6,20}' if k.endswith('_run') or '_job_' in k else r'[a-f0-9]{64}' if k.endswith('sha256') else r'[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 stage='admit';suffix='ez-demo-b12-date-aggregate-20261229-r1';ref='refs/heads/ci/'+suffix;path='.github/workflows/'+suffix+'.yml';e=os.environ
 req(e['GITHUB_EVENT_NAME']=='push' and e['GITHUB_RUN_ATTEMPT']=='1' and e['GITHUB_SHA']==x['approved_trigger'] and e['GITHUB_REF']==ref and e['GITHUB_WORKFLOW_REF']==repo+'/'+path+'@'+ref and e['RUNNER_ENVIRONMENT']=='github-hosted' and e['GITHUB_ACTOR'].lower()==e['GITHUB_TRIGGERING_ACTOR'].lower()==owner)
 event=json.load(open(e['GITHUB_EVENT_PATH']));req(event['before']==x['approved_control'] and event['after']==x['approved_trigger'] and event['ref']==ref and not event['created'] and not event['forced'] and not event['deleted'] and len(event['commits'])==1 and event['commits'][0]['id']==x['approved_trigger'])
 git_marker(x['approved_control'],x['approved_trigger'],suffix)
 for i in range(6):
  rr=get('/actions/runs?head_sha='+x['approved_trigger']+'&event=push&per_page=100')
  req(rr['total_count']<=1)
  if rr['total_count']==1:break
  time.sleep(3*(i+1))
 req(rr['total_count']==1 and len(rr['workflow_runs'])==1)
 rr=rr['workflow_runs'][0];req(str(rr['id'])==e['GITHUB_RUN_ID'] and rr['head_sha']==x['approved_trigger'] and rr['head_branch']=='ci/'+suffix and rr['run_attempt']==1 and rr['event']=='push' and rr['path'] in (path,path+'@'+ref))
 stage='prior_map';ms='ez-demo-b12-compiled-map-diagnostic-20261229-r1'
 git_marker(x['map_control'],x['map_trigger'],ms)
 jobs=run_info(x['map_run'],x['map_trigger'],ms,'success',{'native_ch':(None,'success'),'native_wk':(None,'success'),'verdict':(x['map_job_verdict'],'success')})
 for k in ('native_ch','native_wk'):steps(jobs[k],['Compile corrected exact private source and record local wire commitment'])
 lines=log(x['map_job_verdict']);exactly(lines,'EZ_B12_MAP_DUAL_BYTES canonical413='+x['canonical_sha256']+' wire409='+x['wire_sha256']+' index1='+x['index_sha1']+' index2='+x['index_sha256']+' tutorials107=1 exclusions4=1 no_values=1')
 exactly(lines,'EZ_B12_MAP_DUAL_EXACT original_reverse_witness=1 native_vote=0 full_product_vote=0 production=0')
 stage='prior_date';ds='ez-demo-b12-date-rebind-20261229-r2';git_marker(x['date_control'],x['date_trigger'],ds)
 jobs=run_info(x['date_run'],x['date_trigger'],ds,'failure',{'native_ch':(x['date_job_ch'],'success'),'native_wk':(x['date_job_wk'],'success'),'verdict':(x['date_job_verdict'],'failure')})
 control=blob(x['date_control'],'ci/ez-demo-b12-date-rebind-r1.py',x['date_wrapper_blob']);workflow=blob(x['date_control'],'.github/workflows/'+ds+'.yml',x['date_workflow_blob']);map_source=blob(x['date_control'],'ci/ez-demo-b12-compiled-map-diagnostic-r1.py',x['map_module_blob'])
 req("m.prepare();exact()" in control and "s=t.wire()" in control and "(s['canonical'],s['wire'],s['index1'],s['index2'])==(z['b12_canonical_sha256'],z['b12_wire_sha256'],z['b12_index_sha1'],z['b12_index_sha256'])" in control and "q.wire=exact;q.date(mode)" in control)
 req(workflow.count('secrets.EZ_DEMO_B12_DATE_REBIND_R2_JSON')>=2 and workflow.count('INPUT_JSON: ${{ secrets.EZ_DEMO_B12_DATE_REBIND_R2_JSON }}')==2 and 't.compare_wire=compare_wire' in map_source)
 for key,eng in [('ch','chromium'),('wk','webkit')]:
  stage='native_'+key;j=jobs['native_'+key];steps(j,['Admit exact unique first run','Read exact protected candidate, immutable old baseline and authorized fixed map','Compile corrected exact private source and record local wire commitment','Prepare original calendar witness and exact date-only deltas','Setup pinned native environment','Original strict native date matrix and standalone landing','Native foreground natural midnight across year boundary','Require independent date and foreground midnight outcomes','Verify same authorized B6 fixed alias and protected map after native gate','Cleanup private input and logs'])
  rows=log(x['date_job_'+key]);exactly(rows,'EZ_DIRECT_RUN_ADMISSION pass attempt=1 exact_run=1 unique_head=1 owner=1 readonly=1');exactly(rows,'EZ_FINAL_DATE_BYTES exact_prior4=1 fresh=1 no_votes_transferred=1 production=0')
  p=messages(rows,'EZ_B12_MAP_PROOF ');req(len(p)==1 and re.fullmatch(r'normalized409=1 tutorials107=1 exact_scoped_css_rule_reverse=1 same_scope_base_mobile=1 all_other_explained=1 changed_files=[1-9][0-9]* no_values=1 production=0',p[0]))
  date_rows(rows,eng)
  for value in ('canonical','wire','index1','index2'):exactly(rows,"##[warning]Skip output '"+value+"' since it may contain secret.")
  print('EZ_DATE_SAME_RUN_NATIVE engine='+eng+' local_pinned4=1 native_original_expanded=1 extras9=1 landing17=1 foreground5=1 masked_transport4=1',flush=True)
 stage='verdict_red';rows=log(x['date_job_verdict']);exactly(rows,'##[error]Process completed with exit code 1.');req(not messages(rows,'EZ_FINAL_DATE_FOREGROUND_PASS '))
 print('EZ_DATE_SAME_RUN_AGGREGATE both_native_success=1 same_run_exact_head=1 actual_prior_four_local_compare=1 date_matrix_and_foreground=1 original_verdict_red_retained=1 masked_output_transport=1 no_rerun=1 no_reencoding=1 no_private_log_output=1 hidden_resume_separate=1 full_product_vote=0 production=0',flush=True)
if __name__=='__main__':
 try:main()
 except Exception as e:print('EZ_DATE_AGGREGATE_BLOCK stage='+stage+' class='+type(e).__name__+' no_values=1 production=0',flush=True);sys.exit(78)
