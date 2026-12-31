"""Read-only deployed byte paired mobile mask observation. Generic control only."""
import base64,hashlib,json,os,re,shutil,subprocess,sys,urllib.parse,urllib.request,urllib.error,concurrent.futures,importlib.util,struct,time
from pathlib import Path
W=Path(os.environ['GITHUB_WORKSPACE']);P=Path(os.environ['RUNNER_TEMP']);CONTROL=W/'control';S=P/'b20-mask-scope.json'
MARKER='ci/ez-b20-mask-tint-s47-timing-20261231-r3.request'
LANE=os.environ['B20_MASK_ENGINE'];req=lambda v: None if v else (_ for _ in ()).throw(RuntimeError('strict mask guard'))
def h(v):return hashlib.sha256(v).hexdigest()
def dig(v,n):return type(v)is str and re.fullmatch('[a-f0-9]{'+str(n)+'}',v)
def unique(rows):
 d={}
 for k,v in rows:req(k not in d);d[k]=v
 return d
def put(p,v):
 req(not p.exists() and not p.is_symlink());fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'w') as f:json.dump(v,f,separators=(',',':'))
def read():return json.loads(S.read_text(),object_pairs_hook=unique)
def git(p,*a,raw=False):
 z=subprocess.check_output(['git','-C',str(p),*a],stderr=subprocess.DEVNULL);return z if raw else z.decode().rstrip('\n')
def dg(z):req(set(z)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and all(dig(z[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')) and (z['canonical_count'],z['wire_count'])==(413,409))
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-b20-mask-tint-s47-timing-20261231-r3';ref='refs/heads/'+branch;path='.github/workflows/ez-b20-mask-tint-s47-timing-20261231-r3.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
 req(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo) and run_id>0 and trigger!=control)
 req(e['GITHUB_EVENT_NAME']=='push' and e['GITHUB_RUN_ATTEMPT']=='1' and e['GITHUB_SHA']==trigger and e['GITHUB_REF']==ref and e['GITHUB_WORKFLOW_REF']==repo+'/'+path+'@'+ref)
 req(e['RUNNER_ENVIRONMENT']=='github-hosted' and e['GITHUB_ACTOR'].lower()==owner and e['GITHUB_TRIGGERING_ACTOR'].lower()==owner)
 req(x['source_repository'].split('/')[0].lower()==owner and x['source_repository'].lower()!=repo.lower())
 req(ev['before']==control and ev['after']==trigger and ev['ref']==ref and ev['created'] is False and ev['forced'] is False and ev['deleted'] is False)
 req(ev['sender']['login'].lower()==owner and ev['repository']['full_name'].lower()==repo.lower() and len(ev['commits'])==1 and ev['commits'][0]['id']==trigger)
 event_commit=ev['commits'][0]
 if {'added','modified','removed'} <= event_commit.keys():req(event_commit['added']==[MARKER] and not event_commit['modified'] and not event_commit['removed'])
 token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 class NoAdmissionRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError()
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoAdmissionRedirect())
 def get(resource,params=None):
  url='https://api.github.com/repos/'+repo+resource
  if params:url+='?'+urllib.parse.urlencode(params)
  q=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-direct-admission'},method='GET')
  with op.open(q,timeout=12) as r:
   req(r.status==200);raw=r.read(2*1024*1024+1);req(len(raw)<=2*1024*1024);return json.loads(raw)
 def exact(r):
  req(r['id']==run_id and r['run_attempt']==1 and r['head_sha']==trigger and r['head_branch']==branch and r['event']=='push')
  req(r['path'] in (path,path+'@'+ref) and r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower())
  req(r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner and type(r['workflow_id']) is int and r['workflow_id']>0)
  req(r['status'] in ('queued','requested','pending','in_progress') and r['conclusion'] is None)
 for tries in range(6):
  try:
   r=get('/actions/runs/'+str(run_id));exact(r)
   z=get('/actions/runs',{'head_sha':trigger,'per_page':100});count=z['total_count'];runs=z['workflow_runs'];req(type(count) is int and 0<=count<=1 and len(runs)==count)
   if count==1:
    exact(runs[0]);req(runs[0]['workflow_id']==r['workflow_id']);wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['id']==r['workflow_id'] and wf['path']==path)
    if r['status']=='in_progress' and runs[0]['status']=='in_progress':
     print('EZ_DIRECT_RUN_ADMISSION pass attempt=1 exact_run=1 unique_head=1 owner=1 readonly=1',flush=True);return
  except urllib.error.HTTPError as ex:
   if ex.code not in (404,500,502,503,504):raise RuntimeError()
  except (TimeoutError,urllib.error.URLError):pass
  if tries<5:time.sleep(3*(tries+1))
 raise RuntimeError()

def prove_compiled_map(x):
 q=x['compiled_map_provenance'];req(isinstance(q,dict) and set(q)=={'run_id','control','trigger','job_compile_a','job_compile_b','job_verdict'})
 req(type(q['run_id']) is int and q['run_id']>0 and dig(q['control'],40) and dig(q['trigger'],40) and q['control']!=q['trigger'] and all(type(q[k])is int and q[k]>0 for k in ('job_compile_a','job_compile_b','job_verdict')))
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 suffix='ez-b20-exact-compiled-map-20261230-r1'
 branch='ci/'+suffix;path='.github/workflows/'+suffix+'.yml';marker='ci/'+suffix+'.request';c=q['control'];t=q['trigger'];rid=q['run_id']
 class NoProvenanceRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError('provenance redirect')
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoProvenanceRedirect())
 def get(resource):
  u='https://api.github.com/repos/'+repo+resource
  a=urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-compiled-map-provenance'},method='GET')
  with op.open(a,timeout=12) as r:
   req(r.status==200);b=r.read(2097153);req(len(b)<=2097152);return json.loads(b)
 r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['run_attempt']==1 and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['path'] in (path,path+'@refs/heads/'+branch) and r['status']=='completed' and r['conclusion']=='success')
 req(r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower() and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner)
 a=get('/actions/runs?head_sha='+t+'&per_page=100')
 req(a['total_count']==1 and len(a['workflow_runs'])==1 and a['workflow_runs'][0]['id']==rid)
 wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['id']==r['workflow_id'] and wf['path']==path)
 z=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100')
 req(z['total_count']==3 and len(z['jobs'])==3 and {v['name']:v['conclusion'] for v in z['jobs']}=={'compile_a':'success','compile_b':'success','verdict':'success'} and {v['name']:v['id'] for v in z['jobs']}=={'compile_a':q['job_compile_a'],'compile_b':q['job_compile_b'],'verdict':q['job_verdict']} and all(v['status']=='completed' and v['run_id']==rid for v in z['jobs']))
 cmp=get('/compare/'+c+'...'+t);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==marker and cmp['files'][0]['status']=='added')
 commit=get('/git/commits/'+t);req([v['sha'] for v in commit['parents']]==[c])
 f=get('/contents/'+marker+'?ref='+t);req(base64.b64decode(f['content'])==b'run\n')
 print('EZ_B20_COMPILED_MAP_PROVENANCE exact=1 dual_success=1 unique_head=1 direct_marker=1 readonly=1 no_values=1',flush=True)

def stage_proof(z,side):
 req(type(z)is dict and set(z)=={'run_id','control','trigger','job','deployment','source','expected'})
 req(type(z['run_id'])is int and z['run_id']>0 and type(z['job'])is int and z['job']>0 and all(dig(z[k],40) for k in ('control','trigger','source')) and re.fullmatch(r'dpl_[A-Za-z0-9]+',z['deployment']));dg(z['expected'])
 repo=os.environ['GITHUB_REPOSITORY'];owner=os.environ['GITHUB_REPOSITORY_OWNER'].lower();token=os.environ['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 suffix='ez-b18-fixed-demo-stage-20261230-r1' if side=='before' else 'ez-b20-fixed-demo-stage-20261230-r1'
 marker='ci/'+suffix+'.request';branch='ci/'+suffix;wf='.github/workflows/'+suffix+'.yml'
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*a,**k):return None
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def get(p):
  q=urllib.request.Request('https://api.github.com/repos/'+repo+p,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'},method='GET')
  with op.open(q,timeout=15) as r:b=r.read(2097153);req(r.status==200 and len(b)<=2097152);return json.loads(b,object_pairs_hook=unique)
 rid=z['run_id'];c=z['control'];t=z['trigger'];r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='success' and r['path'].split('@')[0]==wf and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner and r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower())
 rr=get('/actions/runs?head_sha='+t+'&per_page=100');req(rr['total_count']==1 and len(rr['workflow_runs'])==1 and rr['workflow_runs'][0]['id']==rid)
 j=get('/actions/runs/'+str(rid)+'/jobs?per_page=100');req(j['total_count']==1 and len(j['jobs'])==1 and j['jobs'][0]['id']==z['job'] and j['jobs'][0]['name']=='stage' and j['jobs'][0]['status']=='completed' and j['jobs'][0]['conclusion']=='success')
 g=get('/compare/'+c+'...'+t);req(g['ahead_by']==1 and g['behind_by']==0 and len(g['files'])==1 and g['files'][0]['filename']==marker and g['files'][0]['status']=='added')
 req([v['sha'] for v in get('/git/commits/'+t)['parents']]==[c])
 req(base64.b64decode(get('/contents/'+marker+'?ref='+t)['content'])==(b'operation=one-shot-demo-preview\n' if side=='before' else b'run\n'))
def prior_special_red(x,second=False,b20=False,diag=False,admission=False,active=False,focused=False,fullband=False):
 q=x['prior_full_band_red' if fullband else 'prior_layer_r4_red' if focused else 'prior_layer_r3_red' if active else 'prior_layer_r2_red' if admission else 'prior_layer_red' if diag else 'prior_b20_special_red' if b20 else 'prior_special_r2_red' if second else 'prior_special_red'];req(type(q)is dict and set(q)=={'run_id','control','trigger','job_chromium','job_webkit','job_verdict'})
 req(type(q['run_id'])is int and q['run_id']>0 and dig(q['control'],40) and dig(q['trigger'],40) and all(type(q[k])is int and q[k]>0 for k in ('job_chromium','job_webkit','job_verdict')))
 repo=os.environ['GITHUB_REPOSITORY'];token=os.environ['GH_ADMISSION_TOKEN'];owner=os.environ['GITHUB_REPOSITORY_OWNER'].lower()
 suffix='ez-b20-mask-tint-full-band-20261231-r1' if fullband else 'ez-b20-mask-layer-diagnostic-20261230-r4' if focused else 'ez-b20-mask-layer-diagnostic-20261230-r3' if active else 'ez-b20-mask-layer-diagnostic-20261230-r2' if admission else 'ez-b20-mask-layer-diagnostic-20261230-r1' if diag else 'ez-b20-mobile-mask-special-20261230-r1' if b20 else 'ez-b19-mobile-mask-special-20261230-r2' if second else 'ez-b19-mobile-mask-special-20261230-r1';marker='ci/'+suffix+'.request';wf='.github/workflows/'+suffix+'.yml';branch='ci/'+suffix
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*a,**k):return None
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def get(p):
  z=urllib.request.Request('https://api.github.com/repos/'+repo+p,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'},method='GET')
  with op.open(z,timeout=15) as r:b=r.read(2097153);req(r.status==200 and len(b)<=2097152);return json.loads(b,object_pairs_hook=unique)
 rid=q['run_id'];c=q['control'];t=q['trigger'];r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='failure' and r['path'].split('@')[0]==wf and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner and r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower())
 rr=get('/actions/runs?head_sha='+t+'&per_page=100');req(rr['total_count']==1 and len(rr['workflow_runs'])==1 and rr['workflow_runs'][0]['id']==rid)
 j=get('/actions/runs/'+str(rid)+'/jobs?per_page=100');req(j['total_count']==3 and len(j['jobs'])==3 and {v['name']:v['id'] for v in j['jobs']}=={'native (chromium)':q['job_chromium'],'native (webkit)':q['job_webkit'],'verdict':q['job_verdict']} and all(v['status']=='completed' and v['conclusion']==('success' if fullband and v['name']=='native (webkit)' else 'failure') for v in j['jobs']))
 for v in j['jobs']:
  if v['name'].startswith('native '):
   step='Exact one-shot scope and protected deployment provenance' if admission else 'Read only both exact protected deployment wires, no alias write' if second and v['name']=='native (chromium)' else 'Actual isolated browser observations, no physical iPhone claim'
   req(any(s['name']==step and s['conclusion']==('success' if fullband and v['name']=='native (webkit)' else 'failure') for s in v['steps']))
 g=get('/compare/'+c+'...'+t);req(g['ahead_by']==1 and g['behind_by']==0 and len(g['files'])==1 and g['files'][0]['filename']==marker and g['files'][0]['status']=='added')
 req([v['sha'] for v in get('/git/commits/'+t)['parents']]==[c] and base64.b64decode(get('/contents/'+marker+'?ref='+t)['content'])==b'run\n')
 print('EZ_B20_MASK_PRIOR_RED exact=1 '+('fullband_ch_control_red=1 wk_diagnostic_complete=1' if fullband else 'focused_layer_control_both_red=1' if focused else 'active_layer_control_both_red=1' if active else 'admission_control_both_red=1' if admission else 'layer_control_both_red=1' if diag else 'wk_native_red=1 ch_remote_red=1' if second else 'native_both_red=1')+' no_vote_transfer=1',flush=True)

def prior_s47_red(x):
 q=x['prior_s47_red'];req(type(q)is dict and set(q)=={'run_id','control','trigger','job_light','job_dark','job_verdict'})
 req(type(q['run_id'])is int and q['run_id']>0 and dig(q['control'],40) and dig(q['trigger'],40) and all(type(q[k])is int and q[k]>0 for k in ('job_light','job_dark','job_verdict')))
 repo=os.environ['GITHUB_REPOSITORY'];token=os.environ['GH_ADMISSION_TOKEN'];owner=os.environ['GITHUB_REPOSITORY_OWNER'].lower()
 suffix='ez-b20-mask-tint-s47-20261231-r2';marker='ci/'+suffix+'.request';wf='.github/workflows/'+suffix+'.yml';branch='ci/'+suffix
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*a,**k):return None
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def get(p):
  z=urllib.request.Request('https://api.github.com/repos/'+repo+p,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'},method='GET')
  with op.open(z,timeout=15) as r:b=r.read(2097153);req(r.status==200 and len(b)<=2097152);return json.loads(b,object_pairs_hook=unique)
 rid=q['run_id'];c=q['control'];t=q['trigger'];r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='failure' and r['path'].split('@')[0]==wf and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner and r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower())
 rr=get('/actions/runs?head_sha='+t+'&per_page=100');req(rr['total_count']==1 and len(rr['workflow_runs'])==1 and rr['workflow_runs'][0]['id']==rid)
 j=get('/actions/runs/'+str(rid)+'/jobs?per_page=100');req(j['total_count']==3 and len(j['jobs'])==3 and {v['name']:v['id'] for v in j['jobs']}=={'native (light)':q['job_light'],'native (dark)':q['job_dark'],'verdict':q['job_verdict']} and all(v['status']=='completed' and v['conclusion']=='failure' for v in j['jobs']))
 for v in j['jobs']:
  if v['name'].startswith('native '):req(any(s['name']=='Actual isolated browser observations, no physical iPhone claim' and s['conclusion']=='failure' for s in v['steps']))
 g=get('/compare/'+c+'...'+t);req(g['ahead_by']==1 and g['behind_by']==0 and len(g['files'])==1 and g['files'][0]['filename']==marker and g['files'][0]['status']=='added')
 req([v['sha'] for v in get('/git/commits/'+t)['parents']]==[c] and base64.b64decode(get('/contents/'+marker+'?ref='+t)['content'])==b'run\n')
 print('EZ_B20_TINT_S47_PRIOR exact=1 both_control_red=1 no_vote_transfer=1',flush=True)

def admit():
 req(LANE=='chromium' and os.environ['B20_MASK_THEME'] in ('light','dark'))
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=unique)
 req(set(x)=={'source_repository','approved_control','approved_trigger','historical_ref','fixture_sha256','project','project_name','team','alias','other_alias','other_deployment','compiled_map_provenance','stage_before','stage_after','prior_special_red','prior_special_r2_red','prior_b20_special_red','prior_layer_red','prior_layer_r2_red','prior_layer_r3_red','prior_layer_r4_red','prior_full_band_red','prior_s47_red'})
 req(all(dig(x[k],40) for k in ('approved_control','approved_trigger','historical_ref')) and dig(x['fixture_sha256'],64))
 for k,pat in [('source_repository',r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+'),('project',r'prj_[A-Za-z0-9]+'),('project_name',r'[a-z0-9-]+'),('team',r'team_[A-Za-z0-9]+'),('alias',r'[a-z0-9-]+\.vercel\.app'),('other_alias',r'[a-z0-9-]+\.vercel\.app'),('other_deployment',r'dpl_[A-Za-z0-9]+')]:req(type(x[k])is str and re.fullmatch(pat,x[k]))
 req('demo' in x['project_name'] and x['alias']==x['project_name']+'.vercel.app' and x['other_alias']!=x['alias'] and x['other_alias'].startswith(x['project_name']+'-'))
 def mask(z):
  if type(z)is str:print('::add-mask::'+z,flush=True)
  elif type(z)is dict:
   for v in z.values():mask(v)
 mask(x)
 req(x['stage_before']['deployment']!=x['stage_after']['deployment'] and x['stage_before']['source']!=x['stage_after']['source'] and x['other_deployment'] not in (x['stage_before']['deployment'],x['stage_after']['deployment']))
 ev=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text());admit_actual_run(x,ev);prove_compiled_map(x);prior_special_red(x);prior_special_red(x,second=True);prior_special_red(x,b20=True);prior_special_red(x,diag=True);prior_special_red(x,admission=True);prior_special_red(x,active=True);prior_special_red(x,focused=True);prior_special_red(x,fullband=True);prior_s47_red(x);stage_proof(x['stage_before'],'before');stage_proof(x['stage_after'],'after')
 c=x['approved_control'];t=x['approved_trigger'];req(git(CONTROL,'rev-parse','HEAD')==t and git(CONTROL,'show','-s','--format=%P',t)==c and git(CONTROL,'diff','--name-status','--no-renames',c,t)=='A\t'+MARKER and git(CONTROL,'show',t+':'+MARKER,raw=True)==b'run\n')
 put(S,x);print('EZ_B20_MASK_ADMIT exact=1 protected_both_stages=1 no_values=1 production=0',flush=True)
def download():
 x=read();tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*a,**k):return None
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def get(p,limit=8*1024*1024):
  z=urllib.request.Request('https://api.vercel.com'+p+'?'+urllib.parse.urlencode({'teamId':x['team']}),headers={'Authorization':'Bearer '+tok,'Accept':'application/json'},method='GET')
  with op.open(z,timeout=30) as r:b=r.read(limit+1);req(r.status==200 and len(b)<=limit);return json.loads(b,object_pairs_hook=unique)
 def project(q):return q.get('projectId') or (q.get('project')or{}).get('id')
 def dep(i):
  q=get('/v13/deployments/'+i);req((q.get('id')or q.get('uid')) and project(q)==x['project'] and q.get('readyState')=='READY' and q.get('target') is None);return q
 def alias(host,d):
  q=get('/v4/aliases/'+host);req(q.get('alias')==host and q.get('deploymentId')==d and q.get('projectId')==x['project'] and q.get('deletedAt') is None and q.get('redirect') is None and (q.get('deployment') is None or q['deployment'].get('id')==d))
 def anchor():
  old=x['stage_before']['deployment'];alias(x['alias'],old);alias(x['other_alias'],x['other_deployment'])
  p=get('/v9/projects/'+x['project']);req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and type(p.get('ssoProtection'))is dict and p['ssoProtection'].get('deploymentType')=='all_except_custom_domains' and ('enabled' not in p['ssoProtection'] or p['ssoProtection']['enabled'] is True))
  d=x['stage_after']['deployment'];a=get('/v2/deployments/'+d+'/aliases');req(type(a)is dict and a.get('aliases')==[])
 def wire(z,dest):
  i=z['deployment'];q=dep(i);req((q.get('id')or q.get('uid'))==i)
  meta=q.get('meta')or{};e=z['expected'];release=h((h((z['control']+z['trigger']).encode())+str(z['run_id'])).encode())
  req(meta.get('ezDirectSource')==z['source'] and meta.get('ezDirectWire')==e['wire'] and meta.get('ezDirectIndex')==e['index2'] and meta.get('ezDirectRelease')==release)
  raw=get('/v6/deployments/'+i+'/files');raw=raw.get('files',raw.get('fileTree')) if isinstance(raw,dict) else raw
  paths={}
  def walk(nodes,base=''):
   req(type(nodes)is list)
   for f in nodes:
    n=f['name'];req(type(n)is str and n not in ('','.','..') and '/' not in n and '\\' not in n and not any(ord(c)<32 for c in n))
    k=base+n
    if f['type']=='directory':walk(f['children'],k+'/')
    else:
     req(f['type']=='file');k=k[4:] if k.startswith('src/') else k;req(k not in paths and dig(f['uid'],40) and not re.search(r'(?:^|/)(?:\.env(?:\.[^/]*)?|\.git)(?:/|$)|\.(?:php|zip|rar|7z|tar\.gz|map)$',k,re.I));paths[k]=f['uid']
  walk(raw);req(len(paths)==409 and paths.get('index.html')==e['index1'])
  tuts=[k for k in paths if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tuts)==107)
  dest.mkdir(mode=0o700);rows=[];total=0
  for k,uid in sorted(paths.items()):
   v=get('/v8/deployments/'+i+'/files/'+uid,16*1024*1024);req(type(v)is dict and type(v.get('data'))is str)
   b=base64.b64decode(v['data'],validate=True);req(len(b)<=12*1024*1024 and hashlib.sha1(b).hexdigest()==uid);total+=len(b);req(total<=256*1024*1024)
   if k in tuts:req(b[:4]==b'RIFF' and b[8:12]==b'WEBP')
   f=dest/k;req(not f.exists());f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b);f.chmod(0o600);rows.append([k,h(b),len(b)])
  req(h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==e['wire'] and h((dest/'index.html').read_bytes())==e['index2'])
  return {r[0]:r[1:] for r in rows if r[0] in tuts}
 anchor();before=wire(x['stage_before'],P/'b18-mask-before-wire');after=wire(x['stage_after'],P/'b20-mask-after-wire');req(before==after);anchor()
 print('EZ_B20_MASK_REMOTE exact409_each=1 tutorial107_each_identical=1 raw_index_both=1 immutable_protected=1 alias_unchanged=1 no_values=1 production=0',flush=True)
def instrument_timing_helper(output):
 p=Path(output);src=p.read_text()
 # Existing generic local fixture handler only: count exact already parsed synthetic
 # endpoint arrivals and passive response/finish/failure events. No request changes.
 prefix='\n// Generic isolated visual witness. Inherits exact original offline fixture helper.\n'
 req(src.count(prefix)==1);before,suffix=src.split(prefix,1)
 def replace_one(old,new):
  nonlocal before
  req(before.count(old)==1);before=before.replace(old,new,1)
 replace_one('async function open(browser, base, opts, imports = false) {',"""const ezTimingContexts=new WeakMap();
function ezTimingSnapshot(ctx){
 const z=ezTimingContexts.get(ctx);if(!z)return null;
 return {overflow:z.overflow,slots:z.slots.map(a=>a.slice())};
}
async function open(browser, base, opts, imports = false) {""")
 replace_one("  if(onResponse) ctx.on('response',onResponse);","""  if(onResponse) ctx.on('response',onResponse);
  const ezTrace={overflow:false,slots:Array.from({length:4},()=>[0,0,0,0])},ezRequests=new WeakMap();
  ezTimingContexts.set(ctx,ezTrace);
  const ezInc=(i,j)=>{if(ezTrace.slots[i][j]<32)ezTrace.slots[i][j]++;else ezTrace.overflow=true};
  ctx.on('response',r=>{const i=ezRequests.get(r.request());if(i!==undefined)ezInc(i,1)});
  ctx.on('requestfinished',r=>{const i=ezRequests.get(r);if(i!==undefined)ezInc(i,2)});
  ctx.on('requestfailed',r=>{const i=ezRequests.get(r);if(i!==undefined)ezInc(i,3)});""")
 replace_one("    if (req.method() === 'OPTIONS') return route.fulfill({status:204,headers});","""    if (req.method() === 'OPTIONS') return route.fulfill({status:204,headers});
    const ezSlot=['/passport/auth/login','/user/info','/user/getSubscribe','/user/comm/config'].indexOf(endpoint);
    if(ezSlot>=0){ezRequests.set(req,ezSlot);ezInc(ezSlot,0);}""")
 p.write_text(before+prefix+suffix)

def materialize():
 x=read();historical=W/'historic';req(git(historical,'rev-parse','HEAD')==x['historical_ref']);fixture=historical/'harness/notice-fixture.readonly';req(fixture.is_file() and not fixture.is_symlink() and h(fixture.read_bytes())==x['fixture_sha256']);shutil.copyfile(fixture,P/'notice-deploy-workflow.yml');(P/'notice-deploy-workflow.yml').chmod(0o600)
 shutil.rmtree(historical)
 spec=importlib.util.spec_from_file_location('materializer',CONTROL/'ci/ez-b19-mobile-mask-materializer.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.materialize(CONTROL/'ci/full-templates/hark-topbar-run-r2.cjs.template',CONTROL/'ci/ez-b20-mask-tint-s47-timing-driver-r3.cjs',P/'b20-mask-runtime.cjs',x['alias'],x['fixture_sha256'])
 instrument_timing_helper(P/'b20-mask-runtime.cjs')
 print('EZ_B20_MASK_MATERIALIZED source_deleted=1 fixture_exact=1 no_values=1',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','download','materialize'));{'admit':admit,'download':download,'materialize':materialize}[sys.argv[1]]()
 except BaseException as e:
  import traceback
  for row in traceback.extract_tb(e.__traceback__)[-4:]:print('EZ_B20_MASK_FAILURE function='+row.name+' line='+str(row.lineno)+' no_values=1',flush=True)
  print('EZ_B20_MASK_BLOCK production=0 no_values=1');raise SystemExit(78)
