"""Bind proven exact compilation map to unchanged native notification strict ticket."""
import math,subprocess,hashlib,importlib.util,json,os,re,sys,time,shutil,base64,urllib.error,urllib.parse,urllib.request
from pathlib import Path
spec=importlib.util.spec_from_file_location('mapping',Path(__file__).with_name('ez-demo-b12-compiled-map-diagnostic-r1.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
t=m.t;q=m.q;p=m.p;d=m.d;n=m.n;b=m.b;req=b.req
MARKER='ci/ez-demo-b20-toast-full-strict-20261230-r2.request'
b.MARKER=n.MARKER=d.MARKER=p.MARKER=q.MARKER=t.MARKER=m.MARKER=MARKER
scope=b.P/'b12-toast-r2-extra.json';newscope=b.P/'b13-toast-extra.json'
ms=importlib.util.spec_from_file_location('b13map',Path(__file__).with_name('ez-b13-exact-compiled-map-r1.py'));mm=importlib.util.module_from_spec(ms);ms.loader.exec_module(mm)
s14=importlib.util.spec_from_file_location('native14',Path(__file__).with_name('ez-b14-native-binding-r1.py'));h14=importlib.util.module_from_spec(s14);s14.loader.exec_module(h14)
s15=importlib.util.spec_from_file_location('native15',Path(__file__).with_name('ez-b15-native-binding-r1.py'));h15=importlib.util.module_from_spec(s15);s15.loader.exec_module(h15)
s16=importlib.util.spec_from_file_location('native16',Path(__file__).with_name('ez-b16-native-binding-r1.py'));h16=importlib.util.module_from_spec(s16);s16.loader.exec_module(h16)
s17=importlib.util.spec_from_file_location('native17',Path(__file__).with_name('ez-b17-native-binding-r1.py'));h17=importlib.util.module_from_spec(s17);s17.loader.exec_module(h17)
s18=importlib.util.spec_from_file_location('native18',Path(__file__).with_name('ez-b18-native-binding-r2.py'));h18=importlib.util.module_from_spec(s18);s18.loader.exec_module(h18)
s19=importlib.util.spec_from_file_location('native19',Path(__file__).with_name('ez-b19-native-binding-r1.py'));h19=importlib.util.module_from_spec(s19);s19.loader.exec_module(h19)
s20=importlib.util.spec_from_file_location('native20',Path(__file__).with_name('ez-b20-native-binding-r1.py'));h20=importlib.util.module_from_spec(s20);s20.loader.exec_module(h20)
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b20-toast-full-strict-20261230-r2';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b20-toast-full-strict-20261230-r2.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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

def admit_b12():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 fields={'prior_b12_map_success_run','prior_b12_map_success_trigger','b12_canonical_sha256','b12_wire_sha256','b12_index_sha1','b12_index_sha256'}
 z={k:x.pop(k) for k in fields}
 for k,v in z.items():
  pattern=r'[0-9]{6,20}' if k.endswith('_run') else r'[a-f0-9]{40}' if k.endswith(('_trigger','_sha1')) else r'[a-f0-9]{64}'
  req(type(v)is str and re.fullmatch(pattern,v));print('::add-mask::'+v,flush=True)
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(s):
  url='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['prior_b12_map_success_run']+s
  request=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-b12-toast-r2'},method='GET')
  with op.open(request,timeout=15) as f:
   raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);return json.loads(raw)
 r=get('');path='.github/workflows/ez-demo-b12-compiled-map-diagnostic-20261229-r1.yml';ref='refs/heads/ci/ez-demo-b12-compiled-map-diagnostic-20261229-r1'
 req(r['id']==int(z['prior_b12_map_success_run']) and r['head_sha']==z['prior_b12_map_success_trigger'] and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='success' and r['path'] in (path,path+'@'+ref) and r['head_branch']==ref[len('refs/heads/'):])
 j=get('/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {v['name']:v['conclusion'] for v in j['jobs']}=={'native_ch':'success','native_wk':'success','verdict':'success'})
 req(all(v['status']=='completed' and v['run_id']==int(z['prior_b12_map_success_run']) and any(s['name']=='Compile corrected exact private source and record local wire commitment' and s['conclusion']=='success' for s in v['steps']) for v in j['jobs'] if v['name']!='verdict'))
 os.environ['INPUT_JSON']=b.canon(x);m.admit();n.put(scope,z)
 print('EZ_B12_TOAST_R2_PRIOR exact_map_compile2=1 verdict=1 native_vote=0 no_values=1',flush=True)

def previous_toast(z):
 req(re.fullmatch('[0-9]{6,20}',z['prior_b13_toast_run']) and all(re.fullmatch('[a-f0-9]{40}',z[k]) for k in ('prior_b13_toast_control','prior_b13_toast_trigger')))
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect());repo=os.environ['GITHUB_REPOSITORY']
 def get(s):
  request=urllib.request.Request('https://api.github.com/repos/'+repo+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-b13-toast-diagnostic-prior'},method='GET')
  with op.open(request,timeout=15) as f:
   raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);return json.loads(raw)
 rid=int(z['prior_b13_toast_run']);tr=z['prior_b13_toast_trigger'];ct=z['prior_b13_toast_control'];suffix='ez-demo-b13-toast-hidden-exit-20261230-r1';r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['head_sha']==tr and r['head_branch']=='ci/'+suffix and r['path'].split('@')[0]=='.github/workflows/'+suffix+'.yml' and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='failure')
 rr=get('/actions/runs?head_sha='+tr+'&per_page=100');req(rr['total_count']==1 and rr['workflow_runs'][0]['id']==rid)
 jj=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100');req(jj['total_count']==3 and {v['name']:v['conclusion'] for v in jj['jobs']}=={'native_ch':'success','native_wk':'failure','verdict':'failure'})
 req([a['sha'] for a in get('/git/commits/'+tr)['parents']]==[ct])
 c=get('/compare/'+ct+'...'+tr);req(c['ahead_by']==1 and c['behind_by']==0 and len(c['files'])==1 and c['files'][0]['filename']=='ci/'+suffix+'.request')
 print('EZ_B13_TOAST_PRIOR_RED exact=1 prior_vote_retained=1 no_values=1',flush=True)

current_b18_scope=b.P/'b18-toast-live-anchor.json'
protected_b19_scope=b.P/'b19-toast-protected-anchor.json'
protected_b20_scope=b.P/'b20-toast-protected-anchor.json'
def remote():
 x=n.read(b.cfg);z=n.read(n.extra);live=n.read(current_b18_scope);live19=n.read(protected_b19_scope);live20=n.read(protected_b20_scope);receipt=n.receipt;tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def call(path):
  url='https://api.vercel.com'+path+'?'+urllib.parse.urlencode({'teamId':x['team']})
  q=urllib.request.Request(url,headers={'Authorization':'Bearer '+tok,'Accept':'application/json','User-Agent':'ez-season-proof'},method='GET')
  with op.open(q,timeout=30) as r:
   raw=r.read(8388609);req(len(raw)<=8388608);return json.loads(raw,object_pairs_hook=b.unique)
 def ident(p):return p.get('id') or p.get('uid')
 def project(p):return p.get('projectId') or (p.get('project') or {}).get('id')
 def dep(n,id):
  p=call('/v13/deployments/'+n);req(ident(p)==id and project(p)==x['project'] and p.get('readyState')=='READY');return p
 def files(id,index_sha1):
  tree=call('/v6/deployments/'+id+'/files')
  if isinstance(tree,dict):tree=tree.get('files',tree.get('fileTree'))
  actual={}
  def walk(nodes,prefix=''):
   req(isinstance(nodes,list))
   for n in nodes:
    name=n['name'];req(isinstance(name,str) and name not in ('','.','..') and '/' not in name and not any(ord(c)<32 for c in name));k=prefix+name
    if n['type']=='directory':walk(n['children'],k+'/')
    else:
     req(n['type']=='file');k=k[4:] if k.startswith('src/') else k;v=n.get('uid')
     req(k not in actual and re.fullmatch('[a-f0-9]{40}',v) and not b.blocked(k));actual[k]=v
  walk(tree);req(len(actual)==409 and actual.get('index.html')==index_sha1 and len([k for k in actual if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)])==107);return actual
 p=call('/v9/projects/'+x['project']);req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and type(p.get('ssoProtection'))is dict and p['ssoProtection'].get('deploymentType')=='all_except_custom_domains' and ('enabled' not in p['ssoProtection'] or p['ssoProtection']['enabled'] is True))
 stage=dep(z['previous_stage_deployment'],z['previous_stage_deployment']);req(stage.get('target') in (None,'preview'))
 meta=stage.get('meta')or{};req(meta.get('ezDirectSource')==x['previous_source'] and meta.get('ezDirectIndex')==z['previous_index_sha256'] and re.fullmatch('[a-f0-9]{64}',meta.get('ezDirectWire','')))
 dep(x['previous_deployment'],x['previous_deployment'])
 actual=files(z['previous_stage_deployment'],z['previous_index_sha1']);req(actual==files(x['previous_deployment'],z['previous_index_sha1']))
 candidate=dep(z['candidate_stage_deployment'],z['candidate_stage_deployment']);req(candidate.get('target') in (None,'preview') and not candidate.get('alias'))
 cm=candidate.get('meta')or{};req(cm.get('ezDirectSource')==x['candidate_source'] and cm.get('ezDirectIndex')==z['candidate_index_sha256'] and cm.get('ezDirectWire')==z['candidate_wire_sha256'])
 candidate_files=files(z['candidate_stage_deployment'],z['candidate_index_sha1'])
 # Historical B6 fixed deployment remains immutable; the live fixed alias is now independently approved B18.
 dep(z['candidate_fixed_deployment'],z['candidate_fixed_deployment'])
 req(candidate_files==files(z['candidate_fixed_deployment'],z['candidate_index_sha1']))
 # Read actual historical raw B6 entry by content-addressed API, never label live alias B6.
 def raw_index(id,index1,index2):
  v=call('/v8/deployments/'+id+'/files/'+index1)
  req(isinstance(v,dict) and type(v.get('data'))is str and len(v['data'])<=131072)
  data=base64.b64decode(v['data'],validate=True);req(hashlib.sha1(data).hexdigest()==index1 and b.h(data)==index2)
 raw_index(z['candidate_fixed_deployment'],z['candidate_index_sha1'],z['candidate_index_sha256'])
 cur=live['deployment']
 def fixed_alias():
  q=dep(x['alias'],cur);req(q.get('target') is None)
  aa=call('/v2/deployments/'+cur+'/aliases');req(type(aa)is dict and type(aa.get('aliases'))is list and len(aa['aliases'])==1 and aa['aliases'][0].get('alias')==x['alias'] and aa['aliases'][0].get('redirect') is None)
  v=call('/v4/aliases/'+x['alias']);req(v.get('alias')==x['alias'] and v.get('deploymentId')==cur and v.get('projectId')==x['project'] and v.get('deletedAt') is None and v.get('redirect') is None and (v.get('deployment') is None or v['deployment'].get('id')==cur))
  return q
 q=fixed_alias()
 cm=q.get('meta')or{};stage=live['stage_provenance'];e=live['expected'];release=b.h((b.h((stage['control']+stage['trigger']).encode())+str(stage['run_id'])).encode())
 req(cm.get('ezDirectSource')==live['source'] and cm.get('ezDirectWire')==e['wire'] and cm.get('ezDirectIndex')==e['index2'] and cm.get('ezDirectRelease')==release)
 current_files=files(cur,e['index1']);raw_index(cur,e['index1'],e['index2']);dep(live['other_alias'],live['other_deployment'])
 for suffix in ('?christmas=1','?christmas=1&proof='+str(time.time_ns())):
  r=urllib.request.Request('https://'+x['alias']+'/'+suffix,headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'ez-season-proof'},method='GET')
  with op.open(r,timeout=30) as a:
   data=a.read(1048577);req(a.status==200 and len(data)<=1048576 and b.h(data)==e['index2'] and hashlib.sha1(data).hexdigest()==e['index1'])
 fixed_alias();dep(live['other_alias'],live['other_deployment'])
 protected=live19['deployment'];pd=dep(protected,protected);req(pd.get('target') is None and protected!=cur)
 pa=call('/v2/deployments/'+protected+'/aliases');req(type(pa)is dict and pa.get('aliases')==[])
 pm=pd.get('meta')or{};pstage=live19['stage_provenance'];pe=live19['expected'];prelease=b.h((b.h((pstage['control']+pstage['trigger']).encode())+str(pstage['run_id'])).encode())
 req(pm.get('ezDirectSource')==live19['source'] and pm.get('ezDirectWire')==pe['wire'] and pm.get('ezDirectIndex')==pe['index2'] and pm.get('ezDirectRelease')==prelease)
 protected_files=files(protected,pe['index1']);raw_index(protected,pe['index1'],pe['index2'])
 req(call('/v2/deployments/'+protected+'/aliases').get('aliases')==[])
 fixed_alias();dep(live['other_alias'],live['other_deployment'])
 protected=live20['deployment'];pd=dep(protected,protected);req(pd.get('target') is None and protected not in (cur,live19['deployment']))
 pa=call('/v2/deployments/'+protected+'/aliases');req(type(pa)is dict and pa.get('aliases')==[])
 pm=pd.get('meta')or{};pstage=live20['stage_provenance'];pe=live20['expected'];prelease=b.h((b.h((pstage['control']+pstage['trigger']).encode())+str(pstage['run_id'])).encode())
 req(pm.get('ezDirectSource')==live20['source'] and pm.get('ezDirectWire')==pe['wire'] and pm.get('ezDirectIndex')==pe['index2'] and pm.get('ezDirectRelease')==prelease)
 protected20_files=files(protected,pe['index1']);raw_index(protected,pe['index1'],pe['index2'])
 req(call('/v2/deployments/'+protected+'/aliases').get('aliases')==[])
 fixed_alias();dep(live['other_alias'],live['other_deployment'])
 v={'wire':meta['ezDirectWire'],'index':meta['ezDirectIndex'],'files':actual,'candidate_files':candidate_files,'candidate_fixed_verified':True,'current_b18_files':current_files,'current_b18_verified':True,'protected_b19_files':protected_files,'protected_b19_verified':True,'protected_b20_files':protected20_files,'protected_b20_verified':True}
 if receipt.exists():req(n.read(receipt)==v)
 else:n.put(receipt,v)
 print('EZ_A2_DESKTOP_REMOTE pass readonly=1 original_immutable_equal409=1 tutorials107=1 historical_B6_fixed_equal409=1 historical_B6_index_raw=1 current_B18_fixed409=1 current_B18_index_public_exact=1 other_alias_unchanged=1 alias_readonly=1 authoritative_alias_pair=1 current_remote_only=1 protected_B19_exact409=1 protected_B19_alias_empty=1 protected_B20_exact409=1 protected_B20_alias_empty=1 no_values=1 production=0',flush=True)

SCOPE_KEYS_A=frozenset('accumulation_blob alias approved_control approved_trigger b10_actual_run b10_actual_trigger b10_candidate_source b10_canonical_sha256 b10_hop_numstat_sha256 b10_index_sha1 b10_index_sha256 b10_new_reset_blob b10_old_reset_blob b10_union_numstat_sha256 b10_wire_sha256 b11_actual_run b11_actual_trigger b11_canonical_sha256 b11_hop_numstat_sha256 b11_index_sha1 b11_index_sha256 b11_new_fixture_blob b11_new_index_blob b11_new_landing_blob b11_new_pointer_blob b11_new_scene_blob b11_old_fixture_blob b11_old_index_blob b11_old_landing_blob b11_old_pointer_blob b11_old_scene_blob b11_source b11_union_numstat_sha256 b11_wire_sha256 b12_canonical_sha256 b12_hop_numstat_sha256 b12_index_sha1 b12_index_sha256 b12_new_toast_blob b12_old_toast_blob b12_source b12_union_numstat_sha256 b12_wire_sha256 b13_canonical_sha256 b13_hop_numstat_sha256 b13_index_sha1 b13_index_sha256 b13_source b13_union_numstat_sha256 b13_wire_sha256 b14_expected_digests b14_map_provenance b15_expected_digests b15_map_provenance b16_expected_digests b16_map_provenance b17_expected_digests b17_map_provenance b18_expected_digests b18_map_provenance b18_map_scope b19_expected_digests b19_map_provenance b19_map_scope b20_expected_digests b20_map_provenance b20_map_scope b8_canonical_sha256 b8_index_sha1 b8_index_sha256 b8_wire_sha256 before_evidence_ch before_evidence_wk before_receipt_ch before_receipt_wk before_run cabin_sha256 candidate_fixed_deployment candidate_index_sha1 candidate_index_sha256 candidate_parent candidate_source candidate_stage_deployment candidate_wire_sha256 clock_numstat_sha256 component_blob continuity_wire_sha256 css_blob current_b18_fixed historical_fixture_sha256 historical_ref hop_numstat_sha256 intermediate_accumulation_blob intermediate_source legacy_date_codec_blob legacy_date_fixture_blob nonce old_cabin_sha256 ordinary_fixture_harness_sha256 ordinary_popup_capability_run ordinary_popup_capability_trigger packing_numstat_sha256 packing_source pointer_blob pre_clock_accumulation_blob pre_clock_union_numstat_sha256 pre_deadline_accumulation_blob pre_deadline_union_numstat_sha256 pre_shorttap_pointer_blob previous_deployment previous_index_sha1 previous_index_sha256 previous_source previous_stage_deployment prior_b12_map_failed_run prior_b12_map_failed_trigger prior_b12_map_success_run prior_b12_map_success_trigger prior_b13_map_control prior_b13_map_run prior_b13_map_trigger prior_b13_toast_control prior_b13_toast_diag_control prior_b13_toast_diag_run prior_b13_toast_diag_trigger prior_b13_toast_run prior_b13_toast_trigger prior_b14_animation prior_b14_full prior_b14_opacity prior_b18_fresh_dual prior_b18_toast_r1 prior_b18_toast_r2 prior_b18_toast_r3 prior_b18_toast_r4 prior_b19_toast prior_b8_run prior_b8_trigger prior_continuity_run prior_continuity_trigger prior_desktop_post_run prior_desktop_post_trigger prior_exit_diag_run prior_exit_diag_trigger prior_native_run prior_native_trigger prior_ordinary_r2_run prior_ordinary_r2_trigger prior_ordinary_r3_run prior_ordinary_r3_trigger prior_ordinary_r4_run prior_ordinary_r4_trigger prior_ordinary_r5_run prior_ordinary_r5_trigger prior_ordinary_r6_run prior_ordinary_r6_trigger prior_ordinary_r7_run prior_ordinary_r7_trigger prior_ordinary_r8_run prior_ordinary_r8_trigger prior_ordinary_run prior_ordinary_trigger prior_shed_diag_run prior_shed_diag_trigger prior_status_diag_run prior_status_diag_trigger prior_target_run prior_target_trigger prior_theme_diag_run prior_theme_diag_trigger prior_toast_full_run prior_toast_full_trigger prior_toast_lifecycle_run prior_toast_lifecycle_trigger project project_name proof_ref protected_b19_stage protected_b20_stage reduced_candidate_source reduced_hop_numstat_sha256 reduced_new_blob reduced_union_numstat_sha256 response_numstat_sha256 response_source scene_blob shorttap_numstat_sha256 shorttap_pointer_blob shorttap_source source_repository team theme_candidate_source theme_hop_numstat_sha256 theme_new_blob theme_old_blob theme_union_numstat_sha256 toast_app_new_blob toast_app_old_blob toast_candidate_source toast_canonical_sha256 toast_compiled_token1 toast_compiled_token2 toast_hop_numstat_sha256 toast_index_sha1 toast_index_sha256 toast_union_numstat_sha256 toast_view_new_blob toast_view_old_blob toast_wire_sha256 union_numstat_sha256'.split())
SCOPE_KEYS_B=frozenset('b14_map_scope b15_map_scope b16_map_scope b17_map_scope'.split())
def rejoin_scope():
 ra=os.environ.pop('INPUT_JSON_A');rb=os.environ.pop('INPUT_JSON_B')
 req(len(ra.encode('utf-8'))<=49152 and len(rb.encode('utf-8'))<=49152)
 a=json.loads(ra,object_pairs_hook=b.unique);c=json.loads(rb,object_pairs_hook=b.unique)
 req(type(a)is dict and type(c)is dict and set(a)==set(c)=={'scope','sha256'})
 req(type(a['scope'])is dict and type(c['scope'])is dict and set(a['scope'])==SCOPE_KEYS_A and set(c['scope'])==SCOPE_KEYS_B)
 req(len(SCOPE_KEYS_A)==210 and len(SCOPE_KEYS_B)==4 and not(SCOPE_KEYS_A&SCOPE_KEYS_B))
 req(type(a['sha256'])is str and type(c['sha256'])is str and re.fullmatch(r'[a-f0-9]{64}',a['sha256']) and a['sha256']==c['sha256'])
 x=dict(a['scope']);x.update(c['scope']);req(len(x)==214)
 data=json.dumps(x,sort_keys=True,separators=(',',':'));req(hashlib.sha256(data.encode()).hexdigest()==a['sha256'])
 os.environ['INPUT_JSON']=data
 print('EZ_B20_TOAST_SCOPE_TRANSPORT exact214=1 disjoint=1 reconstructed_hash=1 no_values=1',flush=True)

def admit():
 rejoin_scope()
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 fresh=x.pop('prior_b18_fresh_dual');h18.provenance(fresh,'ez-b18-fresh-dual-map-20261230-r1',{'compile_a':'success','compile_b':'success','verdict':'success'},b'operation=one-shot-demo-preview\n')
 prior_red=x.pop('prior_b18_toast_r1');h18.provenance(prior_red,'ez-demo-b18-toast-full-strict-20261230-r1',{'native_ch':'failure','native_wk':'failure','verdict':'failure'},b'operation=one-shot-demo-preview\n')
 prior_alias_red=x.pop('prior_b18_toast_r3');h18.provenance(prior_alias_red,'ez-demo-b18-toast-full-strict-20261230-r3',{'native_ch':'failure','native_wk':'failure','verdict':'failure'},b'operation=one-shot-demo-preview\n')
 prior_toast=x.pop('prior_b18_toast_r2');h18.provenance(prior_toast,'ez-demo-b18-toast-full-strict-20261230-r2',{'native_ch':'success','native_wk':'success','verdict':'success'},b'operation=one-shot-demo-preview\n')
 live=x.pop('current_b18_fixed');req(type(live)is dict and set(live)=={'deployment','other_alias','other_deployment','stage_provenance'})
 req(all(type(live[k])is str and re.fullmatch(r'dpl_[A-Za-z0-9]+',live[k]) for k in ('deployment','other_deployment')) and live['deployment']!=live['other_deployment'] and live['deployment']!=x['candidate_fixed_deployment'])
 req(type(live['other_alias'])is str and re.fullmatch(r'[a-z0-9-]+\.vercel\.app',live['other_alias']) and live['other_alias']!=x['alias'] and live['other_alias'].startswith(x['project_name']+'-'))
 h18.provenance(live['stage_provenance'],'ez-b18-fixed-demo-stage-20261230-r1',{'stage':'success'},b'operation=one-shot-demo-preview\n')
 live.update(source=x['b18_map_scope']['candidate_source'],expected=x['b18_expected_digests'])
 for k in ('deployment','other_alias','other_deployment','source'):print('::add-mask::'+live[k],flush=True)
 n.put(current_b18_scope,live)
 prior_b18_r4=x.pop('prior_b18_toast_r4');h18.provenance(prior_b18_r4,'ez-demo-b18-toast-full-strict-20261230-r4',{'native_ch':'success','native_wk':'success','verdict':'success'},b'operation=one-shot-demo-preview\n')
 live19=x.pop('protected_b19_stage');req(type(live19)is dict and set(live19)=={'deployment','stage_provenance'})
 req(type(live19['deployment'])is str and re.fullmatch(r'dpl_[A-Za-z0-9]+',live19['deployment']) and live19['deployment'] not in (live['deployment'],live['other_deployment'],x['candidate_fixed_deployment']))
 h18.provenance(live19['stage_provenance'],'ez-b19-fixed-demo-stage-20261230-r1',{'stage':'success'},b'run\n')
 live19.update(source=x['b19_map_scope']['candidate_source'],expected=x['b19_expected_digests'])
 for k in ('deployment','source'):print('::add-mask::'+live19[k],flush=True)
 n.put(protected_b19_scope,live19)
 req(x['b19_map_scope']['prior_b18_map']==x['b18_map_provenance'] and x['b19_map_scope']['prior_b18_fresh_map']==fresh)
 req(x['b19_map_scope']['chain'][:-1]==x['b18_map_scope']['chain'])
 prior19=x.pop('prior_b19_toast');h18.provenance(prior19,'ez-demo-b19-toast-full-strict-20261230-r1',{'native_ch':'success','native_wk':'success','verdict':'success'},b'operation=one-shot-demo-preview\n')
 live20=x.pop('protected_b20_stage');req(type(live20)is dict and set(live20)=={'deployment','stage_provenance'})
 req(type(live20['deployment'])is str and re.fullmatch(r'dpl_[A-Za-z0-9]+',live20['deployment']) and live20['deployment'] not in (live['deployment'],live['other_deployment'],x['candidate_fixed_deployment'],live19['deployment']))
 h18.provenance(live20['stage_provenance'],'ez-b20-fixed-demo-stage-20261230-r1',{'stage':'success'},b'run\n')
 live20.update(source=x['b20_map_scope']['candidate_source'],expected=x['b20_expected_digests'])
 for k in ('deployment','source'):print('::add-mask::'+live20[k],flush=True)
 n.put(protected_b20_scope,live20)
 req(x['b20_map_scope']['prior_b18_map']==x['b19_map_scope']['prior_b18_map'] and x['b20_map_scope']['prior_b18_fresh_map']==fresh)
 req(x['b20_map_scope']['prior_b19_map']==x['b19_map_provenance'] and x['b20_map_scope']['prior_b18_digests']==x['b18_expected_digests'])
 req(x['b20_map_scope']['chain'][:-1]==x['b19_map_scope']['chain'] and x['b20_map_scope']['prior_b19_r1_failure']==x['b19_map_scope']['prior_b19_r1_failure'])
 h20.admit(x,x['b19_map_scope']['candidate_source'],x['b19_expected_digests'],h18.provenance)
 h19.admit(x,x['b18_map_scope']['candidate_source'],x['b18_expected_digests'],h18.provenance)
 prior={k:x.pop(k) for k in ('prior_b13_toast_run','prior_b13_toast_control','prior_b13_toast_trigger')}
 previous_toast(prior)
 diag={k:x.pop(k) for k in ('prior_b13_toast_diag_run','prior_b13_toast_diag_control','prior_b13_toast_diag_trigger')}
 h14.provenance({'run_id':int(diag['prior_b13_toast_diag_run']),'control':diag['prior_b13_toast_diag_control'],'trigger':diag['prior_b13_toast_diag_trigger']},'ez-demo-b13-toast-two-arm-diagnostic-20261230-r1',{'native_wk':'success','verdict':'success'},b'operation=one-shot-demo-preview\n')
 for field,suffix,jobs in (
  ('prior_b14_full','ez-demo-b14-toast-full-strict-20261230-r1',{'native_ch':'success','native_wk':'failure','verdict':'failure'}),
  ('prior_b14_opacity','ez-demo-b14-toast-opacity-diagnostic-20261230-r1',{'native_wk':'success','verdict':'success'}),
  ('prior_b14_animation','ez-demo-b14-toast-animation-object-20261230-r1',{'native_wk':'success','verdict':'success'})):
  h15.provenance(x.pop(field),suffix,jobs,b'operation=one-shot-demo-preview\n')
 print('EZ_B18_TOAST_PRIOR_RED full_red_retained=1 diagnostics_not_votes=1 no_values=1',flush=True)
 prior13={k:x['b13_'+q] for k,q in (('canonical','canonical_sha256'),('wire','wire_sha256'),('index1','index_sha1'),('index2','index_sha256'))};prior13.update(canonical_count=413,wire_count=409)
 h18.admit(x,x['b17_map_scope']['candidate_source'],x['b17_expected_digests']);h17.admit(x,x['b16_map_scope']['candidate_source'],x['b16_expected_digests']);h16.admit(x,x['b15_map_scope']['candidate_source'],x['b15_expected_digests']);h15.admit(x,x['b14_map_scope']['candidate_source'],x['b14_expected_digests']);h14.admit(x,x['b13_source'],prior13)
 fields={'b13_source','b13_hop_numstat_sha256','b13_union_numstat_sha256','prior_b13_map_run','prior_b13_map_control','prior_b13_map_trigger','b13_canonical_sha256','b13_wire_sha256','b13_index_sha1','b13_index_sha256'}
 z={k:x.pop(k) for k in fields};z['anchor']=x['previous_source']
 for k,v in z.items():
  pattern=r'[0-9]{6,20}' if k.endswith('_run') else r'[a-f0-9]{64}' if k.endswith('_sha256') else r'[a-f0-9]{40}'
  req(type(v)is str and re.fullmatch(pattern,v));print('::add-mask::'+v,flush=True)
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 repo=os.environ['GITHUB_REPOSITORY'];suffix='ez-b13-exact-compiled-map-20261229-r1';path='.github/workflows/'+suffix+'.yml';branch='ci/'+suffix;marker='ci/'+suffix+'.request'
 def get(s):
  request=urllib.request.Request('https://api.github.com/repos/'+repo+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-b13-toast-provenance'},method='GET')
  with op.open(request,timeout=15) as f:
   raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);return json.loads(raw)
 rid=int(z['prior_b13_map_run']);tr=z['prior_b13_map_trigger'];c=z['prior_b13_map_control'];r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['head_sha']==tr and r['head_branch']==branch and r['path'] in (path,path+'@refs/heads/'+branch) and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='success')
 rr=get('/actions/runs?head_sha='+tr+'&per_page=100');req(rr['total_count']==1 and len(rr['workflow_runs'])==1 and rr['workflow_runs'][0]['id']==rid)
 j=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {v['name']:v['conclusion'] for v in j['jobs']}=={'compile_a':'success','compile_b':'success','verdict':'success'} and all(v['status']=='completed' and v['run_id']==rid for v in j['jobs']))
 f=get('/contents/'+marker+'?ref='+tr);req(base64.b64decode(f['content'])==b'run\n')
 ct=get('/compare/'+c+'...'+tr);req(ct['ahead_by']==1 and ct['behind_by']==0 and len(ct['files'])==1 and ct['files'][0]['filename']==marker)
 req([a['sha'] for a in get('/git/commits/'+tr)['parents']]==[c])
 os.environ['INPUT_JSON']=b.canon(x);admit_b12();n.put(newscope,z)
 print('EZ_B13_TOAST_PRIOR exact_dual_map=1 native_vote=0 no_values=1',flush=True)

def b13wire():
 z=n.read(newscope);expected={'canonical':z['b13_canonical_sha256'],'wire':z['b13_wire_sha256'],'index1':z['b13_index_sha1'],'index2':z['b13_index_sha256']}
 req(t.wire()==expected);return expected

def b13prepare():
 m.prepare();wire()
 z=n.read(newscope);x=n.read(t.scope);old=x['b12_source'];new=z['b13_source'];src=b.W/'b13-source';mm.checkout(src,new)
 req(mm.git(src,'show','-s','--format=%P',new)==old and mm.git(src,'merge-base',old,new)==old)
 delta=mm.git(src,'diff','--numstat','--no-renames',old,new);req(delta=='1\t1\tsrc/views/layout/MainBoard.vue' and mm.h(delta.encode())==z['b13_hop_numstat_sha256'])
 union=mm.git(src,'diff','--numstat','--no-renames',z['anchor'],new);req(len(union.splitlines())==12 and mm.h(union.encode())==z['b13_union_numstat_sha256'] and mm.git(src,'rev-list','--count',z['anchor']+'..'+new)=='13')
 a,c=mm.tree(src,old),mm.tree(src,new);req(set(a)==set(c) and [k for k in a if a[k]!=c[k]]==['src/views/layout/MainBoard.vue'])
 expected={'canonical':z['b13_canonical_sha256'],'wire':z['b13_wire_sha256'],'index1':z['b13_index_sha1'],'index2':z['b13_index_sha256'],'canonical_count':413,'wire_count':409}
 dest=b.P/'b13-toast-wire';result,excluded=mm.build(src,dest,new,'toast-native');req(result==expected and len(excluded)==4)
 shutil.rmtree(src);shutil.rmtree(b.wire);dest.rename(b.wire)
 req(t.summary.is_file() and not t.summary.is_symlink());t.summary.unlink();n.put(t.summary,{k:result[k] for k in ('canonical','wire','index1','index2')});b13wire()
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('prior_b13_exact=1\n')
 print('EZ_B13_TOAST_PIN exact_expected=1 fresh4=1 canonical413=1 wire409=1 tutorial107=1 exclusions4=1 native_vote=0 production=0',flush=True)

def wire():
 z=n.read(scope);expected={'canonical':z['b12_canonical_sha256'],'wire':z['b12_wire_sha256'],'index1':z['b12_index_sha1'],'index2':z['b12_index_sha256']}
 req(t.wire()==expected);return expected

def prepare():
 m.prepare();wire()
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('exact_expected=1\n')
 print('EZ_B12_TOAST_R2_PIN exact_expected=1 canonical413=1 wire409=1 index_dual=1 tutorials107=1 exclusions4=1 no_values=1 production=0',flush=True)

def b14prepare():
 b13prepare();b13wire();shutil.rmtree(b.wire);h18.compile(b.wire)
 req({k:hashlib.sha1(p.read_bytes()).hexdigest() for k,p in b.mapfiles(b.wire).items()}==n.read(n.receipt)['current_b18_files'])
 print('EZ_B18_TOAST_FIXED_WIRE exact_current409=1 candidate_local_bytes=1 previous_votes0=1 no_values=1',flush=True)
 shutil.rmtree(b.wire);h19.compile(b.wire,h18.login_contract)
 req({k:hashlib.sha1(p.read_bytes()).hexdigest() for k,p in b.mapfiles(b.wire).items()}==n.read(n.receipt)['protected_b19_files'])
 print('EZ_B19_TOAST_PROTECTED_WIRE exact_current409=1 candidate_local_bytes=1 previous_votes0=1 no_values=1',flush=True)
 shutil.rmtree(b.wire);h20.compile(b.wire,h18.login_contract)
 req({k:hashlib.sha1(p.read_bytes()).hexdigest() for k,p in b.mapfiles(b.wire).items()}==n.read(n.receipt)['protected_b20_files'])
 print('EZ_B20_TOAST_PROTECTED_WIRE exact_current409=1 candidate_local_bytes=1 previous_votes0=1 no_values=1',flush=True)
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('exact_expected=1\n')
 print('EZ_B20_TOAST_PIN exact_expected=1 fresh4=1 prior_vote0=1 no_values=1 production=0',flush=True)

def project_route(q):
 times={'attach','seenPre','seenAuth','firstComplete','lastComplete','firstVisiblePre','firstVisibleAuth','show'}
 counts={'preComplete','authComplete','preHidden','authHidden','preSkip','authSkip','total','skipped'}
 masks={'preMissingMask','authMissingMask'};reasonmasks={'preShownReasonMask','authShownReasonMask'};reasoncounts={'preShownReasonCounts','authShownReasonCounts'}
 flags={'overflow','groupOverflow'}
 req(set(q)==times|counts|masks|reasonmasks|reasoncounts|flags|{'retained'})
 req(all(v is None or type(v) in (int,float) and math.isfinite(v) and 0<=v<=120000 for v in (q[k] for k in times)))
 req(all(type(q[k]) is int and 0<=q[k]<=4096 for k in counts) and all(type(q[k]) is int and 0<=q[k]<=15 for k in masks))
 req(all(type(q[k]) is bool for k in flags) and type(q['retained'])is int and 0<=q['retained']<=260)
 req(q['preHidden']<=q['preComplete'] and q['authHidden']<=q['authComplete'])
 for k in ('pre','auth'):
  rows=q[k+'ShownReasonCounts'];mask=q[k+'ShownReasonMask'];req(type(mask)is int and 0<=mask<=31 and type(rows)is list and len(rows)<=32)
  req(all(set(v)=={'mask','count'} and type(v['mask'])is int and 0<=v['mask']<=31 and type(v['count'])is int and 1<=v['count']<=4096 for v in rows) and len({v['mask'] for v in rows})==len(rows))
  merged=0
  for v in rows:merged|=v['mask']
  req(merged==mask and sum(v['count'] for v in rows)<=q[k+'Hidden'])
 return q
def project_language(q):
 req(set(q)=={'stage','errorClass','readAvailable','armed','languageClicks','mount','show','hide','removed'})
 req(q['stage'] in ('fixtureOpenReturn','firstEligibleAuthHit','firstClick','openVisible','secondHit','secondClick','closeHidden','removed','evidence') and q['errorClass'] in ('none','timeout','assertion','type','other'))
 req(all(type(q[k])is bool for k in ('readAvailable','armed','mount','show','hide','removed')) and type(q['languageClicks']) is int and 0<=q['languageClicks']<=40)
 if not q['readAvailable']:req(q['languageClicks']==0 and not any(q[k] for k in ('mount','show','hide','removed')))
 return q
def witness():
 t.witness();dest=t.proof/'ez-snowcap-native-b6-r1.cjs';src=b.W/'control'/'ci'/'ez-toast-b14-full-strict-observer-r1.cjs'
 req(b.h(dest.read_bytes())=='0f7deaaf5504707da3522190d0a02c2da4911f67f2c4efe2897966d863bc6cd9')
 req(src.is_file() and not src.is_symlink() and b.h(src.read_bytes())=='60cca03bb0d5a47b9615420e0fac4bdc20ba1a74b8c814ce8bddea40648bdf12')
 dest.write_bytes(src.read_bytes())
 print('EZ_B18_TOAST_OBSERVER original_prearm_exact=1 passive_reason_stage=1 no_values=1',flush=True)

def run():
 lane=os.environ['TOAST_LANE'];req(lane=='candidate');h20.wire(b.wire);engine=n.engine;proof=t.proof
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 candidate_wire=b.wire
 for p in (candidate_wire,proof,b.P/'ez-faq-playwright'):req(p.is_dir() and not p.is_symlink() and ',' not in str(p))
 io=b.P/('ez-toast-io-'+lane);io.mkdir(mode=0o700)
 for p in ('dist','proof','ez-faq-playwright','captures','diagnostic','accumulation'):(io/p).mkdir()
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 env={'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','CI':'true','GITHUB_ACTIONS':'true','RUNNER_TEMP':'/hark-run','NOTICE_ONLINE':'0','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','HARK_PARITY_ENGINE':engine,'NOTICE_DEPLOY_WORKFLOW':'/hark-run/proof/notice-fixture.readonly','WINTER_MATRIX_VERSION':'candidate','HARK_ACCUM_ONLY':'1','HARK_TOAST_LANE':lane,'HARK_ACCUM_CAPTURE':'/hark-run/accumulation','HARK_WINTER_DIAGNOSTIC_FILE':'/hark-run/diagnostic/toast.txt'}
 for k,v in env.items():cmd+=['--env',k+'='+v]
 for src,dst,ro in [(io,'/hark-run',True),(io/'captures','/hark-run/captures',False),(io/'diagnostic','/hark-run/diagnostic',False),(io/'accumulation','/hark-run/accumulation',False),(candidate_wire,'/hark-run/dist',True),(proof,'/hark-run/proof',True),(b.P/'ez-faq-playwright','/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)]:
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if ro else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL','1500','/hark/node','/hark-run/proof/smoke-hark-winter-composition.cjs']
 log=b.P/('ez-toast-'+lane+'.log')
 with log.open('xb') as f:
  os.fchmod(f.fileno(),0o600)
  try:rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=1530).returncode
  except subprocess.TimeoutExpired:rc=124
 req(log.stat().st_size<=8388608);lines=log.read_text(errors='replace').splitlines()
 def rows(label):return [json.loads(v.split(' ',1)[1]) for v in lines if v.startswith(label+' ')]
 good=rows('HARK_TOAST_NATIVE');bad=rows('HARK_TOAST_NATIVE_FAIL');obs=rows('HARK_TOAST_NATIVE_OBS');req(len(obs)<=12)
 expected={(w,t) for w in (320,390,577,768,820,1440) for t in ('light','dark')}
 req(len(good)+len(bad)<=12 and len({(v['width'],v['theme']) for v in good+bad})==len(good)+len(bad))
 def finite(v,lo,hi):return type(v) in (int,float) and math.isfinite(v) and lo<=v<=hi
 def identity(v):req(v['engine']==engine and v['lane']==lane and (v['width'],v['theme']) in expected)
 for v in obs:
  req(set(v)=={'width','theme','lane','loginSamples','authSamples','toolbarHit','nav','cta','closeHit','blocked','blockedGroups','safe','engine','duration','leave','physicalInsets'} and v['physicalInsets'] is False);identity(v)
  req(set(v['blockedGroups'])=={'theme','language','avatar','nav','cta'} and all(type(x)is int and 0<=x<=1000000 for x in v['blockedGroups'].values()) and sum(v['blockedGroups'].values())==v['blocked'])
  req(all(type(v[k])is int and 0<=v[k]<=1000000 for k in ('loginSamples','authSamples','toolbarHit','nav','cta','closeHit','blocked')) and finite(v['duration'],0,20000) and finite(v['leave'],0,20000) and type(v['safe'])is list and len(v['safe'])<=8 and all(finite(x,-200,200) for x in v['safe']))
  print('EZ_TOAST_NATIVE_OBS '+b.canon(v)+' no_values=1 physical_acceptance=0',flush=True)
 for v in good:
  req(set(v)=={'width','theme','lane','loginSamples','authSamples','toolbarHit','nav','cta','closeHit','blocked','blockedGroups','safe','engine','duration','leave','physicalInsets','pass'} and v['pass'] is True and v['physicalInsets'] is False);identity(v)
  req(all(type(v[k])is int and 0<=v[k]<=1000000 for k in ('loginSamples','authSamples','toolbarHit','nav','cta','closeHit','blocked')) and v['loginSamples']>0 and v['authSamples']>0 and v['nav']>0 and v['cta']>0 and finite(v['duration'],2900,3500) and finite(v['leave'],350,850))
  req(type(v['safe'])is list and len(v['safe'])<=8 and all(finite(x,0,200) for x in v['safe']))
  req(set(v['blockedGroups'])=={'theme','language','avatar','nav','cta'} and all(type(x)is int and 0<=x<=1000000 for x in v['blockedGroups'].values()) and sum(v['blockedGroups'].values())==v['blocked'])
  if lane=='candidate':req(v['toolbarHit']>0 and v['closeHit']>0 and v['blocked']==0 and (v['width']>768 or len(v['safe'])>=1))
  print('EZ_TOAST_NATIVE '+b.canon(v)+' no_values=1 physical_acceptance=0 production=0',flush=True)
 for v in bad:
  req(set(v)=={'engine','width','theme','lane','code'});identity(v);req(re.fullmatch('[a-z0-9_]{1,48}',v['code']));print('EZ_TOAST_NATIVE_RED '+b.canon(v)+' no_values=1',flush=True)
 progress=rows('HARK_TOAST_PROGRESS_IDENTITY');req(len(progress)<=12 and len({(v['width'],v['theme']) for v in progress})==len(progress))
 for v in progress:
  req(set(v)=={'engine','width','theme','lane','observed','freeze','animationId','progressId','starts','cancels','actualShrink','originalRetained','total','pass'});identity(v)
  req(v['pass'] is True and v['starts']==1 and v['cancels']==0 and all(type(v[k])is int and 1<=v[k]<=4096 for k in ('observed','freeze','animationId','progressId','originalRetained','total')) and v['freeze']<=v['observed']<=v['total'] and v['originalRetained']==min(v['total'],260) and finite(v['actualShrink'],0,5000) and v['actualShrink']>0)
  print('EZ_TOAST_PROGRESS_IDENTITY '+b.canon(v)+' no_values=1 production=0',flush=True)
 req({(v['width'],v['theme']) for v in progress}=={(v['width'],v['theme']) for v in good})
 diagnostics=rows('HARK_TOAST_STATUS_DIAG');req(len(diagnostics)<=12 and len({(v['width'],v['theme']) for v in diagnostics})==len(diagnostics))
 for d0 in diagnostics:
  identity(d0);req(set(d0)=={'engine','width','theme','lane','mount','show','hide','removed','total','skipped','cap','originalRetained','overflow','groups','events'} and type(d0['total'])is int and 0<=d0['total']<=4096 and type(d0['overflow'])is bool and d0['cap']==260 and d0['originalRetained']==min(d0['total'],260))
  req(type(d0['groups'])is list and len(d0['groups'])<=256 and type(d0['events'])is list and len(d0['events'])<=64)
  # Only finite counts and closed enum projection. Never print child raw diagnostic records or text.
  starts=sum(e.get('kind')=='animationstart' for e in d0['events']);cancels=sum(e.get('kind')=='animationcancel' for e in d0['events'])
  auth=pre=freeze=durationBad=0;ids=set();progressNodes=set()
  for g in d0['groups']:
   q=g['state'];req(type(g['count'])is int and 0<=g['count']<=4096 and type(q['auth'])is bool and type(q['show'])is bool and type(q['visible'])is bool and type(q['switching'])is bool and type(q['progressId'])is int and 1<=q['progressId']<=4096 and type(q['animations'])is list and len(q['animations'])<=4)
   if q['show'] and q['visible']:
    auth+=g['count'] if q['auth'] else 0;pre+=g['count'] if not q['auth'] else 0;freeze+=g['count'] if q['switching'] else 0
    durationBad+=g['count'] if q['duration'] not in ('3s','3000ms') else 0;progressNodes.add(q['progressId'])
    for a in q['animations']:req(type(a['id'])is int and 1<=a['id']<=4096);ids.add(a['id'])
  print('EZ_TOAST_PROGRESS_COUNTS '+b.canon({'engine':engine,'width':d0['width'],'theme':d0['theme'],'preauth':pre,'auth':auth,'switching':freeze,'durationBad':durationBad,'animationObjectCount':len(ids),'progressNodeCount':len(progressNodes),'starts':starts,'cancels':cancels,'originalRetained':d0['originalRetained'],'total':d0['total'],'overflow':d0['overflow']})+' no_values=1',flush=True)
 phases=rows('HARK_B12_EXIT_PHASE');phase_expected={(1440,'light')} if engine=='chromium' else {(577,'light'),(577,'dark'),(768,'light'),(768,'dark'),(820,'light'),(1440,'light'),(1440,'dark')}
 req(len(phases)<=len(phase_expected) and len({(v['width'],v['theme']) for v in phases})==len(phases))
 for v in phases:
  req(set(v)=={'engine','width','theme','lane','hide','active','removed','first400','opacityAtActive','transitionNone','secondNewTracks','visibleNative','sawTo','removedIdentity','wall','pass'});identity(v)
  req((v['width'],v['theme']) in phase_expected and v['pass'] is True and v['removedIdentity'] is True and type(v['sawTo'])is bool and v['first400']==v['transitionNone']==1 and v['secondNewTracks']==0 and type(v['visibleNative'])is int and 2<=v['visibleNative']<=64)
  req(finite(v['hide'],0,120000) and finite(v['active'],v['hide']+350,120000) and finite(v['removed'],v['active'],120000) and finite(v['opacityAtActive'],0,.02) and finite(v['wall'],350,850) and abs(v['wall']-(v['removed']-v['hide']))<=.01)
  print('EZ_B12_EXIT_PHASE '+b.canon(v)+' no_values=1 production=0',flush=True)
 req({(v['width'],v['theme']) for v in phases}==({(v['width'],v['theme']) for v in good}&phase_expected))
 exitrows=rows('HARK_TOAST_EXIT_DIAG');req(len(exitrows)<=12 and len({(v['width'],v['theme']) for v in exitrows})==len(exitrows))
 for q0 in exitrows:
  identity(q0);k=(q0['width'],q0['theme'])
  if k not in phase_expected:continue
  req(set(q0)=={'engine','width','theme','lane','mount','show','hide','removed','stages','events','classBefore','removedIdentity','overflow'} and type(q0['removedIdentity'])is bool and type(q0['overflow'])is bool and type(q0['stages'])is list and len(q0['stages'])<=64 and type(q0['events'])is list and len(q0['events'])<=64 and type(q0['classBefore'])is list and len(q0['classBefore'])<=64)
  for field in ('mount','show','hide','removed'):req(q0[field] is None or finite(q0[field],0,120000))
  for kind in ('stages','events'):
   for v in q0[kind]:
    req(set(v)=={'t','connected','show','from','active','to','opacity','position','transform','width','animations','event','transitionDuration','transitionProperty'} and finite(v['t'],0,120000) and all(type(v[f])is bool for f in ('connected','show','from','active','to')) and (v['opacity'] is None or finite(v['opacity'],0,1)) and type(v['animations'])is list and len(v['animations'])<=16)
    for a in v['animations']:req(type(a['id'])is int and 1<=a['id']<=8192)
  for v in q0['classBefore']:req(set(v)=={'batch','show','active','from','to'} and finite(v['batch'],0,120000) and all(type(v[f])is bool for f in ('show','active','from','to')))
  active=next((v for v in q0['stages'] if v['active'] and v['connected']),None);to=next((v for v in q0['stages'] if v['to'] and v['connected']),None)
  result={'engine':engine,'width':k[0],'theme':k[1],'hide':q0['hide'],'active':None if active is None else active['t'],'to':None if to is None else to['t'],'removed':q0['removed'],'opacityAtActive':None if active is None else active['opacity'],'durationZeroAtActive':active is not None and active['transitionDuration'] in ('0s','0ms'),'nativeEvents':len(q0['events']),'classMutationCount':len(q0['classBefore']),'sawToClass':any(v['to'] for v in q0['classBefore']),'removedIdentity':q0['removedIdentity'],'overflow':q0['overflow']}
  print('EZ_B12_EXIT_OBS '+b.canon(result)+' no_values=1 production=0',flush=True)
 goodlife=rows('HARK_TOAST_LIFECYCLE');badlife=rows('HARK_TOAST_LIFECYCLE_FAIL')
 life={(1440,'light','close'),(390,'dark','close'),(820,'dark','card'),(320,'light','card'),(1440,'dark','hover'),(1440,'light','language'),(577,'dark','language'),(1440,'dark','avatar'),(390,'light','avatar')} if lane=='candidate' else set()
 req(len(goodlife)+len(badlife)<=len(life) and len({(v['width'],v['theme'],v['kind']) for v in goodlife+badlife})==len(goodlife)+len(badlife))
 for v in goodlife:
  req(set(v)=={'engine','width','theme','kind','pass','wall','native'} and v['engine']==engine and (v['width'],v['theme'],v['kind']) in life and v['pass'] is True and finite(v['wall'],0,8000) and type(v['native'])is int and 1<=v['native']<=40)
  print('EZ_TOAST_LIFECYCLE '+b.canon(v)+' no_values=1',flush=True)
 for v in badlife:
  req(set(v)=={'engine','width','theme','kind','code'} and v['engine']==engine and (v['width'],v['theme'],v['kind']) in life and re.fullmatch('[a-z0-9_]{1,48}',v['code']))
  print('EZ_TOAST_LIFECYCLE_RED '+b.canon(v)+' no_values=1',flush=True)
 print('EZ_TOAST_COUNTS lane='+lane+' natural_green='+str(len(good))+'/12 lifecycle_green='+str(len(goodlife))+'/'+str(len(life))+' physical_safe47_59=unmeasured stack_multiline=separate no_values=1 production=0',flush=True)
 route=rows('HARK_TOAST_ROUTE_WITNESS');language=rows('HARK_TOAST_LANGUAGE_WITNESS')
 if engine=='webkit':
  req(len(route)<=1 and len(language)<=1)
  for v in route:print('EZ_B18_TOAST_ROUTE_REASON '+b.canon(project_route(v))+' no_values=1',flush=True)
  for v in language:print('EZ_B18_TOAST_LANGUAGE_STAGE '+b.canon(project_language(v))+' no_values=1',flush=True)
  if not route or not language:print('EZ_B18_TOAST_DIAG_PARTIAL route_present='+str(int(bool(route)))+' language_present='+str(int(bool(language)))+' no_values=1',flush=True)
 else:req(not route and not language)
 h20.wire(b.wire)
 req(rc==0 and len(good)==12 and len(progress)==12 and len(diagnostics)==12 and len(phases)==len(phase_expected) and len(exitrows)==12 and len(goodlife)==len(life) and not bad and not badlife and rows('HARK_TOAST_MATRIX_PASS')==[{'engine':engine,'lane':lane,'natural':12,'lifecycle':len(life),'physicalInsets':False}])
 print('EZ_TOAST_MATRIX_PASS lane='+lane+' engine='+engine+' physical_acceptance=0 stack_multiline=separate no_values=1 production=0',flush=True)

if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','witness','remote','run'));{'admit':admit,'prepare':b14prepare,'remote':remote,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:
  print('EZ_B12_TOAST_R2_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
