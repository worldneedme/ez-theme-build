"""B20 original four-arm geometry; historical B6 and current fixed B18 distinct from local B20 candidate."""
import hashlib,importlib.util,os,re,json,sys,shutil,subprocess,urllib.request,urllib.parse,urllib.error
from pathlib import Path
W=Path(os.environ['GITHUB_WORKSPACE']);C=W/'control';S=W/'strict-reference';HERE=C/'ci/review/theme-wk-cold'
STRICT_REF='c9f07209709926cf7df9c73652a810dbd74a1751'
STRICT_FILE='ci/ez-demo-direct-geometry-snowcap-v3-b6-geometry-r8.py'
STRICT_SHA='bfc8af603ceb3743eb377c2c62fef11edd4e5544d3ca46e9725ec7d183728263'
FUTURE_BRANCH='refs/heads/ci/ez-demo-b20-wk-reduced-gtk-20261231-r1'
FUTURE_MARKER='ci/ez-demo-b20-wk-reduced-gtk-20261231-r1.request'
EXTRA='theme_candidate_source theme_old_blob theme_new_blob theme_hop_numstat_sha256 theme_union_numstat_sha256 theme_wire_sha256 prior_dual_run prior_dual_trigger prior_theme_run prior_theme_trigger reduced_candidate_source reduced_new_blob reduced_hop_numstat_sha256 reduced_union_numstat_sha256 prior_b8_run prior_b8_trigger b8_canonical_sha256 b8_index_sha1 b8_index_sha256 toast_candidate_source toast_app_old_blob toast_app_new_blob toast_view_old_blob toast_view_new_blob toast_hop_numstat_sha256 toast_union_numstat_sha256 toast_compiled_token1 toast_compiled_token2 prior_b8_cold_run prior_b8_cold_trigger prior_b9_run prior_b9_trigger b9_wire_sha256 b9_canonical_sha256 b9_index_sha1 b9_index_sha256 b10_candidate_source b10_old_blob b10_new_blob b10_hop_numstat_sha256 b10_union_numstat_sha256 b11_source b11_hop_numstat_sha256 b11_union_numstat_sha256 b11_old_index_blob b11_new_index_blob b11_old_landing_blob b11_new_landing_blob b11_old_pointer_blob b11_new_pointer_blob b11_old_fixture_blob b11_new_fixture_blob b11_old_scene_blob b11_new_scene_blob b12_source b12_old_toast_blob b12_new_toast_blob b12_hop_numstat_sha256 b12_union_numstat_sha256 prior_b9_cold_run prior_b9_cold_trigger prior_b11_run prior_b11_trigger prior_b12_run prior_b12_trigger b12_canonical_sha256 b12_wire_sha256 b12_index_sha1 b12_index_sha256 prior_b12_cold_run prior_b12_cold_trigger prior_stage_run prior_stage_trigger prior_passive_run prior_passive_trigger b13_source b13_old_mainboard_blob b13_new_mainboard_blob b13_hop_numstat_sha256 b13_union_numstat_sha256 b13_canonical_sha256 b13_wire_sha256 b13_index_sha1 b13_index_sha256 prior_b13_map_run prior_b13_map_trigger prior_b12_wk_pass_run prior_b12_wk_pass_trigger prior_b12_geo3_run prior_b12_geo3_trigger prior_old_geometry_run prior_old_geometry_trigger prior_b13_geometry_run prior_b13_geometry_trigger b14_source b14_hop_numstat_sha256 b14_union_numstat_sha256 b14_old_style_blob b14_new_style_blob b14_old_snow_blob b14_new_snow_blob b14_old_board_blob b14_new_board_blob b14_canonical_sha256 b14_wire_sha256 b14_index_sha1 b14_index_sha256 prior_b14_map_run prior_b14_map_trigger prior_b13_lifecycle_run prior_b13_lifecycle_trigger prior_b14_geometry_run prior_b14_geometry_trigger prior_b14_split_run prior_b14_split_trigger b15_source b15_hop_numstat_sha256 b15_union_numstat_sha256 b15_patch_sha256 b15_old_app_blob b15_new_app_blob b15_old_toast_blob b15_new_toast_blob b15_canonical_sha256 b15_wire_sha256 b15_index_sha1 b15_index_sha256 prior_b15_map_run prior_b15_map_trigger prior_b15_geometry_run prior_b15_geometry_trigger prior_blank_run prior_blank_trigger b16_source b16_hop_numstat_sha256 b16_union_numstat_sha256 b16_patch_sha256 b16_old_style_blob b16_new_style_blob b16_canonical_sha256 b16_wire_sha256 b16_index_sha1 b16_index_sha256 prior_b16_map_run prior_b16_map_trigger prior_b16_geometry_run prior_b16_geometry_trigger prior_b16_event_run prior_b16_event_trigger b17_source b17_hop_numstat_sha256 b17_union_numstat_sha256 b17_patch_sha256 b17_old_style_blob b17_new_style_blob b17_old_snow_blob b17_new_snow_blob b17_canonical_sha256 b17_wire_sha256 b17_index_sha1 b17_index_sha256 prior_b17_map_run prior_b17_map_trigger prior_b17_geometry_run prior_b17_geometry_trigger b18_cold_source b18_source b18_cold_hop_numstat_sha256 b18_theme_hop_numstat_sha256 b18_hop_numstat_sha256 b18_union_numstat_sha256 b18_cold_patch_sha256 b18_theme_patch_sha256 b18_patch_sha256 b18_old_style_blob b18_new_style_blob b18_old_snow_blob b18_new_snow_blob b18_canonical_sha256 b18_wire_sha256 b18_index_sha1 b18_index_sha256 prior_b18_map_run prior_b18_map_trigger prior_b18_geometry_run prior_b18_geometry_trigger prior_b18_missing_run prior_b18_missing_trigger prior_b18_loop_run prior_b18_loop_trigger prior_b18_gtk_run prior_b18_gtk_trigger prior_b18_gtk_receipt_run prior_b18_gtk_receipt_trigger current_b18_deployment prior_b18_fixed_stage_run prior_b18_fixed_stage_trigger prior_b18_fixed_stage_control prior_b18_gtk_receipt_r2_run prior_b18_gtk_receipt_r2_trigger fresh_b18_map_run fresh_b18_map_trigger prior_b18_fresh_geometry_run prior_b18_fresh_geometry_trigger prior_b19_map_run prior_b19_map_trigger b19_source b19_parent_tree b19_tree b19_hop_numstat_sha256 b19_union_numstat_sha256 b19_patch_sha256 b19_old_style_blob b19_new_style_blob b19_old_snow_blob b19_new_snow_blob b19_old_board_blob b19_new_board_blob b19_style_patch_sha256 b19_snow_patch_sha256 b19_board_patch_sha256 b19_canonical_sha256 b19_wire_sha256 b19_index_sha1 b19_index_sha256 prior_b19_geometry_r1_run prior_b19_geometry_r1_trigger prior_b19_geometry_r2_run prior_b19_geometry_r2_trigger prior_b20_map_run prior_b20_map_trigger b20_source b20_parent_tree b20_tree b20_hop_numstat_sha256 b20_union_numstat_sha256 b20_patch_sha256 b20_old_board_blob b20_new_board_blob b20_canonical_sha256 b20_wire_sha256 b20_index_sha1 b20_index_sha256 prior_b20_geometry_run prior_b20_geometry_trigger'.split()
ARM=os.environ.get('DUAL_ARM')
spec=importlib.util.spec_from_file_location('strict_native',S/STRICT_FILE)
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
BASE_D=b.D;BASE_P=b.P
def req(v):
 if not v:raise RuntimeError()
def readsha(p,want):
 req(p.is_file() and not p.is_symlink() and b.H(p.read_bytes())==want)
def public_reference():
 req(b.git(S,'rev-parse','HEAD')==STRICT_REF and not b.git(S,'status','--porcelain'))
 readsha(S/STRICT_FILE,STRICT_SHA)
def current_run(scope):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER']
 branch=FUTURE_BRANCH.removeprefix('refs/heads/');path='.github/workflows/ez-demo-b20-wk-reduced-gtk-20261231-r1.yml'
 req(e['GITHUB_WORKFLOW_REF']==repo+'/'+path+'@'+FUTURE_BRANCH and e['GITHUB_RUN_ATTEMPT']=='1')
 token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kw):raise RuntimeError()
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def get(suffix):
  r=urllib.request.Request('https://api.github.com/repos/'+repo+suffix,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-dual-cold-admission'},method='GET')
  with op.open(r,timeout=15) as f:
   z=f.read(2*1024*1024+1);req(f.status==200 and len(z)<=2*1024*1024);return json.loads(z,object_pairs_hook=b.uniq)
 run=int(e['GITHUB_RUN_ID']);head=scope['approved_trigger']
 def exact(q):
  req(q['id']==run and q['head_sha']==head and q['head_branch']==branch and q['run_attempt']==1 and q['event']=='push' and q['path'].split('@')[0]==path and q['repository']['full_name']==repo and q['head_repository']['full_name']==repo and q['actor']['login']==owner and q['triggering_actor']['login']==owner and type(q['workflow_id']) is int and q['workflow_id']>0 and q['conclusion'] is None and q['status'] in ('queued','requested','pending','in_progress'))
 for k in range(6):
  try:
   q=get('/actions/runs/'+str(run));exact(q)
   z=get('/actions/runs?'+urllib.parse.urlencode({'head_sha':head,'per_page':100}));req(0<=z['total_count']<=1 and len(z['workflow_runs'])==z['total_count'])
   if z['total_count']==1:
    v=z['workflow_runs'][0];exact(v);req(v['workflow_id']==q['workflow_id'])
    w=get('/actions/workflows/'+str(q['workflow_id']));req(w['id']==q['workflow_id'] and w['path']==path)
    if q['status']==v['status']=='in_progress':
     print('EZ_DUAL_COLD_RUN exact_owner=1 unique_head=1 attempt=1 readonly=1 production=0',flush=True);return
  except urllib.error.HTTPError as ex:
   if ex.code not in (404,500,502,503,504):raise
  except (TimeoutError,urllib.error.URLError):pass
  if k<5:__import__('time').sleep(3*(k+1))
 raise RuntimeError()
def proof_run(scope,run_key,trigger_key,branch,path,conclusion,jobs):
 token=os.environ['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kw):raise RuntimeError()
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 repo=os.environ['GITHUB_REPOSITORY'];run=int(scope[run_key])
 def get(suffix):
  q=urllib.request.Request('https://api.github.com/repos/'+repo+suffix,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-ordinary-cold-proof'},method='GET')
  with opener.open(q,timeout=30) as r:
   raw=r.read(4*1024*1024+1);req(r.status==200 and len(raw)<=4*1024*1024);return json.loads(raw,object_pairs_hook=b.uniq)
 q=get('/actions/runs/'+str(run))
 req(q['id']==run and q['run_attempt']==1 and q['head_sha']==scope[trigger_key] and q['head_branch']==branch and q['event']=='push' and q['status']=='completed' and q['conclusion']==conclusion and q['path'].split('@')[0]==path and q['repository']['full_name']==repo and q['head_repository']['full_name']==repo and q['actor']['login']==os.environ['GITHUB_REPOSITORY_OWNER'] and q['triggering_actor']['login']==os.environ['GITHUB_REPOSITORY_OWNER'])
 z=get('/actions/runs/'+str(run)+'/jobs?filter=all&per_page=100')
 req(z['total_count']==len(jobs)==len(z['jobs']) and {i['name']:i['conclusion'] for i in z['jobs']}==jobs and all(i['status']=='completed' and i['run_id']==run for i in z['jobs']))
def admit():
 public_reference();req(ARM=='strict' and b.LANE=='candidate' and (b.ENGINE,b.MODE)==('webkit','cold-reduced'))
 raw=os.environ['INPUT_JSON'];q=json.loads(raw,object_pairs_hook=b.uniq)
 req(set(q)==set(b.FIELDS)|set(EXTRA) and all(type(v)is str for v in q.values()))
 extra={k:q[k] for k in EXTRA};base={k:q[k] for k in b.FIELDS}
 for k,v in extra.items():req(re.fullmatch('dpl_[A-Za-z0-9]+' if k=='current_b18_deployment' else '[A-Za-z][A-Za-z0-9-]{5,48}' if k.startswith('toast_compiled_token') else '[1-9][0-9]{0,18}' if k.endswith('_run') else '[a-f0-9]{64}' if k.endswith('_sha256') else '[a-f0-9]{40}',v))
 req(extra['theme_candidate_source']!=base['candidate_source'] and extra['theme_wire_sha256']!=base['stage_wire_sha256'])
 b.masked(extra);b.MARKER=FUTURE_MARKER;b.BRANCH=FUTURE_BRANCH;b.C=C
 try:os.environ['INPUT_JSON']=json.dumps(base,separators=(',',':'));b.admit()
 finally:os.environ['INPUT_JSON']=raw
 b.put(BASE_D/'theme-extra.json',extra);current_run(base)
 proof_run(extra,'prior_dual_run','prior_dual_trigger','ci/ez-demo-b6-wk-cold-dual-20261229-r1','.github/workflows/ez-demo-b6-wk-cold-dual-20261229-r1.yml','failure',{'cold (strict)':'failure','cold (ordinary)':'failure'})
 proof_run(extra,'prior_theme_run','prior_theme_trigger','ci/ez-demo-snowcap-theme-continuity-20261229-r1','.github/workflows/ez-demo-snowcap-theme-continuity-20261229-r1.yml','failure',{'native (candidate, webkit)':'failure','native (candidate, chromium)':'failure','verdict':'failure'})
 proof_run(extra,'prior_b8_run','prior_b8_trigger','ci/ez-demo-snowcap-theme-continuity-20261229-r2','.github/workflows/ez-demo-snowcap-theme-continuity-20261229-r2.yml','failure',{'native_ch':'failure','native_wk':'failure','verdict':'failure'})
 proof_run(extra,'prior_b8_cold_run','prior_b8_cold_trigger','ci/ez-demo-theme-wk-cold-20261229-r3','.github/workflows/ez-demo-theme-wk-cold-20261229-r3.yml','failure',{'cold (strict)':'failure'})
 proof_run(extra,'prior_b9_run','prior_b9_trigger','ci/ez-demo-snowcap-theme-toast-continuity-20261229-r1','.github/workflows/ez-demo-snowcap-theme-toast-continuity-20261229-r1.yml','failure',{'native_ch':'success','native_wk':'failure','verdict':'failure'})
 req(extra['toast_compiled_token1']!=extra['toast_compiled_token2'])
 proof_run(extra,'prior_b9_cold_run','prior_b9_cold_trigger','ci/ez-demo-theme-wk-cold-20261229-r4','.github/workflows/ez-demo-theme-wk-cold-20261229-r4.yml','failure',{'cold (strict)':'failure'})
 proof_run(extra,'prior_b11_run','prior_b11_trigger','ci/ez-demo-b11-date-boundary-20261229-r1','.github/workflows/ez-demo-b11-date-boundary-20261229-r1.yml','success',{'native_ch':'success','native_wk':'success','verdict':'success'})
 proof_run(extra,'prior_b12_run','prior_b12_trigger','ci/ez-demo-b12-compiled-map-diagnostic-20261229-r1','.github/workflows/ez-demo-b12-compiled-map-diagnostic-20261229-r1.yml','success',{'native_ch':'success','native_wk':'success','verdict':'success'})
 proof_run(extra,'prior_b12_cold_run','prior_b12_cold_trigger','ci/ez-demo-theme-wk-cold-20261229-r6','.github/workflows/ez-demo-theme-wk-cold-20261229-r6.yml','failure',{'cold (strict)':'failure'})
 proof_run(extra,'prior_stage_run','prior_stage_trigger','ci/ez-demo-theme-wk-cold-stage-20261229-r1','.github/workflows/ez-demo-theme-wk-cold-stage-20261229-r1.yml','failure',{'cold (strict)':'failure'})
 proof_run(extra,'prior_passive_run','prior_passive_trigger','ci/ez-demo-b12-wk-passive-mount-20261229-r1','.github/workflows/ez-demo-b12-wk-passive-mount-20261229-r1.yml','failure',{'cold (strict)':'failure'})
 proof_run(extra,'prior_b13_map_run','prior_b13_map_trigger','ci/ez-b13-exact-compiled-map-20261229-r1','.github/workflows/ez-b13-exact-compiled-map-20261229-r1.yml','success',{'compile_a':'success','compile_b':'success','verdict':'success'})
 proof_run(extra,'prior_b12_wk_pass_run','prior_b12_wk_pass_trigger','ci/ez-demo-b12-wk-cold-host-projection-20261229-r1','.github/workflows/ez-demo-b12-wk-cold-host-projection-20261229-r1.yml','success',{'cold (strict)':'success'})
 proof_run(extra,'prior_b12_geo3_run','prior_b12_geo3_trigger','ci/ez-demo-theme-geometry-three-20261229-r2','.github/workflows/ez-demo-theme-geometry-three-20261229-r2.yml','success',{'cold (strict, webkit, cold-reduced)':'success','cold (strict, chromium, normal)':'success','cold (strict, chromium, cold-reduced)':'success'})
 proof_run(extra,'prior_old_geometry_run','prior_old_geometry_trigger','ci/ez-demo-direct-geometry-snowbank-a-20261229-r2','.github/workflows/ez-demo-direct-geometry-snowbank-a-r2.yml','failure',{'candidate_chromium_normal / arm':'success','old_chromium_normal / arm':'success','candidate_webkit_normal / arm':'success','old_webkit_cold_reduced / arm':'success','old_chromium_cold_reduced / arm':'success','candidate_webkit_cold_reduced / arm':'failure','candidate_chromium_cold_reduced / arm':'success','old_webkit_normal / arm':'success','verdict':'failure'})
 proof_run(extra,'prior_b13_geometry_run','prior_b13_geometry_trigger','ci/ez-demo-b13-geometry-four-20261229-r1','.github/workflows/ez-demo-b13-geometry-four-20261229-r1.yml','failure',{'cold (strict, chromium, normal)':'success','cold (strict, chromium, cold-reduced)':'success','cold (strict, webkit, cold-reduced)':'success','cold (strict, webkit, normal)':'failure'})
 proof_run(extra,'prior_b14_map_run','prior_b14_map_trigger','ci/ez-b14-exact-compiled-map-20261229-r1','.github/workflows/ez-b14-exact-compiled-map-20261229-r1.yml','success',{'compile_a':'success','compile_b':'success','verdict':'success'})
 proof_run(extra,'prior_b13_lifecycle_run','prior_b13_lifecycle_trigger','ci/ez-demo-b13-wk-lifecycle-20261229-r1','.github/workflows/ez-demo-b13-wk-lifecycle-20261229-r1.yml','failure',{'cold (strict, webkit, normal)':'failure'})
 proof_run(extra,'prior_b14_geometry_run','prior_b14_geometry_trigger','ci/ez-demo-b14-geometry-four-20261229-r1','.github/workflows/ez-demo-b14-geometry-four-20261229-r1.yml','failure',{'cold (strict, chromium, normal)':'success','cold (strict, chromium, cold-reduced)':'success','cold (strict, webkit, cold-reduced)':'failure','cold (strict, webkit, normal)':'failure'})
 proof_run(extra,'prior_b14_split_run','prior_b14_split_trigger','ci/ez-demo-b14-wk-split-native-20261229-r1','.github/workflows/ez-demo-b14-wk-split-native-20261229-r1.yml','failure',{'compile':'success','native (cold-reduced)':'failure','native (normal)':'failure','ciphertext_cleanup':'success'})
 proof_run(extra,'prior_b15_map_run','prior_b15_map_trigger','ci/ez-b15-exact-compiled-map-20261230-r1','.github/workflows/ez-b15-exact-compiled-map-20261230-r1.yml','success',{'compile_a':'success','compile_b':'success','verdict':'success'})
 proof_run(extra,'prior_b15_geometry_run','prior_b15_geometry_trigger','ci/ez-demo-b15-geometry-four-20261230-r1','.github/workflows/ez-demo-b15-geometry-four-20261230-r1.yml','failure',{'cold (strict, chromium, normal)':'success','cold (strict, chromium, cold-reduced)':'success','cold (strict, webkit, cold-reduced)':'success','cold (strict, webkit, normal)':'failure'})
 proof_run(extra,'prior_blank_run','prior_blank_trigger','ci/ez-demo-wk-blank-factor-20261230-r1','.github/workflows/ez-demo-wk-blank-factor-20261230-r1.yml','failure',{'blank (ABDC)':'failure','blank (BCAD)':'failure','blank (CDBA)':'failure','blank (DACB)':'failure'})
 proof_run(extra,'prior_b16_map_run','prior_b16_map_trigger','ci/ez-b16-exact-compiled-map-20261230-r1','.github/workflows/ez-b16-exact-compiled-map-20261230-r1.yml','success',{'compile_a':'success','compile_b':'success','verdict':'success'})
 proof_run(extra,'prior_b16_geometry_run','prior_b16_geometry_trigger','ci/ez-demo-b16-geometry-four-20261230-r1','.github/workflows/ez-demo-b16-geometry-four-20261230-r1.yml','failure',{'cold (strict, chromium, normal)':'success','cold (strict, chromium, cold-reduced)':'success','cold (strict, webkit, cold-reduced)':'success','cold (strict, webkit, normal)':'failure'})
 proof_run(extra,'prior_b16_event_run','prior_b16_event_trigger','ci/ez-demo-b16-wk-cold-event-20261230-r1','.github/workflows/ez-demo-b16-wk-cold-event-20261230-r1.yml','success',{'cold (strict, webkit, normal)':'success'})
 proof_run(extra,'prior_b17_map_run','prior_b17_map_trigger','ci/ez-b17-exact-compiled-map-20261230-r2','.github/workflows/ez-b17-exact-compiled-map-20261230-r2.yml','success',{'compile_a':'success','compile_b':'success','verdict':'success'})
 proof_run(extra,'prior_b17_geometry_run','prior_b17_geometry_trigger','ci/ez-demo-b17-geometry-four-20261230-r1','.github/workflows/ez-demo-b17-geometry-four-20261230-r1.yml','failure',{'cold (strict, chromium, normal)':'success','cold (strict, chromium, cold-reduced)':'success','cold (strict, webkit, cold-reduced)':'failure','cold (strict, webkit, normal)':'failure'})
 proof_run(extra,'prior_b18_map_run','prior_b18_map_trigger','ci/ez-b18-exact-compiled-map-20261230-r1','.github/workflows/ez-b18-exact-compiled-map-20261230-r1.yml','success',{'compile_a':'success','compile_b':'success','verdict':'success'})
 proof_run(extra,'prior_b18_geometry_run','prior_b18_geometry_trigger','ci/ez-demo-b18-geometry-four-20261230-r1','.github/workflows/ez-demo-b18-geometry-four-20261230-r1.yml','failure',{'cold (strict, chromium, normal)':'success','cold (strict, chromium, cold-reduced)':'success','cold (strict, webkit, cold-reduced)':'success','cold (strict, webkit, normal)':'failure'})
 proof_run(extra,'prior_b18_missing_run','prior_b18_missing_trigger','ci/ez-demo-b18-wk-normal-missing-20261230-r1','.github/workflows/ez-demo-b18-wk-normal-missing-20261230-r1.yml','failure',{'cold (strict, webkit, normal)':'failure'})
 proof_run(extra,'prior_b18_loop_run','prior_b18_loop_trigger','ci/ez-demo-b18-wk-loop-split-20261230-r1','.github/workflows/ez-demo-b18-wk-loop-split-20261230-r1.yml','failure',{'cold (strict, webkit, normal)':'failure'})
 proof_run(extra,'prior_b18_gtk_run','prior_b18_gtk_trigger','ci/ez-demo-b18-wk-gtk-20261230-r1','.github/workflows/ez-demo-b18-wk-gtk-20261230-r1.yml','failure',{'cold (strict, webkit, normal)':'failure'})
 proof_run(extra,'prior_b18_gtk_receipt_run','prior_b18_gtk_receipt_trigger','ci/ez-demo-b18-wk-gtk-receipt-20261230-r1','.github/workflows/ez-demo-b18-wk-gtk-receipt-20261230-r1.yml','failure',{'cold (strict, webkit, normal)':'failure'})
 proof_run(extra,'prior_b18_fixed_stage_run','prior_b18_fixed_stage_trigger','ci/ez-b18-fixed-demo-stage-20261230-r1','.github/workflows/ez-b18-fixed-demo-stage-20261230-r1.yml','success',{'stage':'success'})
 proof_run(extra,'prior_b18_gtk_receipt_r2_run','prior_b18_gtk_receipt_r2_trigger','ci/ez-demo-b18-wk-gtk-receipt-20261230-r2','.github/workflows/ez-demo-b18-wk-gtk-receipt-20261230-r2.yml','success',{'cold (strict, webkit, normal)':'success'})
 proof_run(extra,'fresh_b18_map_run','fresh_b18_map_trigger','ci/ez-b18-fresh-dual-map-20261230-r1','.github/workflows/ez-b18-fresh-dual-map-20261230-r1.yml','success',{'compile_a':'success','compile_b':'success','verdict':'success'})
 proof_run(extra,'prior_b18_fresh_geometry_run','prior_b18_fresh_geometry_trigger','ci/ez-demo-b18-fresh-geometry-four-20261230-r1','.github/workflows/ez-demo-b18-fresh-geometry-four-20261230-r1.yml','success',{'cold (strict, chromium, normal)':'success','cold (strict, chromium, cold-reduced)':'success','cold (strict, webkit, normal)':'success','cold (strict, webkit, cold-reduced)':'success'})
 proof_run(extra,'prior_b19_map_run','prior_b19_map_trigger','ci/ez-b19-exact-compiled-map-20261230-r2','.github/workflows/ez-b19-exact-compiled-map-20261230-r2.yml','success',{'compile_a':'success','compile_b':'success','verdict':'success'})
 proof_run(extra,'prior_b19_geometry_r1_run','prior_b19_geometry_r1_trigger','ci/ez-demo-b19-geometry-four-20261230-r1','.github/workflows/ez-demo-b19-geometry-four-20261230-r1.yml','failure',{'cold (strict, chromium, normal)':'failure','cold (strict, chromium, cold-reduced)':'failure','cold (strict, webkit, normal)':'failure','cold (strict, webkit, cold-reduced)':'failure'})
 proof_run(extra,'prior_b19_geometry_r2_run','prior_b19_geometry_r2_trigger','ci/ez-demo-b19-geometry-four-20261230-r2','.github/workflows/ez-demo-b19-geometry-four-20261230-r2.yml','failure',{'cold (strict, chromium, normal)':'success','cold (strict, chromium, cold-reduced)':'success','cold (strict, webkit, normal)':'success','cold (strict, webkit, cold-reduced)':'failure'})
 proof_run(extra,'prior_b20_map_run','prior_b20_map_trigger','ci/ez-b20-exact-compiled-map-20261230-r1','.github/workflows/ez-b20-exact-compiled-map-20261230-r1.yml','success',{'compile_a':'success','compile_b':'success','verdict':'success'})
 proof_run(extra,'prior_b20_geometry_run','prior_b20_geometry_trigger','ci/ez-demo-b20-geometry-four-20261230-r1','.github/workflows/ez-demo-b20-geometry-four-20261230-r1.yml','failure',{'cold (strict, chromium, normal)':'success','cold (strict, chromium, cold-reduced)':'success','cold (strict, webkit, normal)':'success','cold (strict, webkit, cold-reduced)':'failure'})
 print('EZ_B20_GEOMETRY_ADMIT prior_formal_red_preserved=1 prior_votes_transferred=0 independent_reduced_gtk=1 fresh_dual_map_verified=1 production=0',flush=True)
 print('EZ_B18_MAP_ADMIT independent_compiles=2 prior_votes_transferred=0 native_vote=0 production=0',flush=True)
 print('EZ_B17_MAP_ADMIT independent_compiles=2 prior_votes_transferred=0 native_vote=0 production=0',flush=True)
 print('EZ_B16_MAP_ADMIT independent_compiles=2 prior_votes_transferred=0 native_vote=0 production=0',flush=True)
 print('EZ_B15_MAP_ADMIT independent_compiles=2 prior_votes_transferred=0 native_vote=0 production=0',flush=True)
 print('EZ_B14_MAP_ADMIT independent_compiles=2 prior_votes_transferred=0 native_vote=0 production=0',flush=True)
 print('EZ_B13_MAP_ADMIT independent_compiles=2 historical_B12_votes_transferred=0 old4_reference_exact=1 native_vote=0 production=0',flush=True)
 print('EZ_B12_PRIOR_DUAL_MAP exact_actual_success=1 native_vote=0 candidate_timing_vote=0 production=0',flush=True)
 print('EZ_THEME_COLD_ADMIT exact_original=1 prior_red_preserved=1 new_local_only=1 production=0',flush=True)
def remote_split(_b=b):
 cfgread=_b.cfgread;req=_b.req;NoRedirect=_b.NoRedirect;uniq=_b.uniq;blocked=_b.blocked;H=_b.H;S=_b.S;remote=_b.remote;read=_b.read;put=_b.put
 z=read(BASE_D/'theme-extra.json');current=z['current_b18_deployment'];req(current not in (cfgread()['deployment'],cfgread()['stage_deployment'],cfgread()['baseline_deployment'],cfgread()['baseline_stage_deployment']))
 x=cfgread();tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def call(path,tag):
  req(tag in ('project','stage','fixed','alias','stage-files','fixed-files','baseline-stage','baseline','baseline-stage-files','baseline-files','historical-index','current-index'))
  url='https://api.vercel.com'+path+'?'+urllib.parse.urlencode({'teamId':x['team']})
  q=urllib.request.Request(url,headers={'Authorization':'Bearer '+tok,'Accept':'application/json','User-Agent':'ez-demo-geometry-ci'},method='GET')
  try:
   with opener.open(q,timeout=30) as r:
    b=r.read(8*1024*1024+1);req(len(b)<=8*1024*1024);return json.loads(b,object_pairs_hook=uniq)
  except urllib.error.HTTPError as e:
   print('EZ_MERGED_REMOTE_HTTP stage='+tag+' status='+str(e.code)+' no_values=1',flush=True);raise
 def ident(t):return t.get('id') or t.get('uid')
 def project(t):return t.get('projectId') or (t.get('project') or {}).get('id')
 def dep(n,id,tag):
  t=call('/v13/deployments/'+n,tag);req(ident(t)==id and project(t)==x['project'] and t.get('readyState')=='READY');return t
 def files(id,tag,index):
  t=call('/v6/deployments/'+id+'/files',tag)
  if isinstance(t,dict):t=t.get('files',t.get('fileTree'))
  actual={}
  def walk(nodes,prefix=''):
   req(isinstance(nodes,list))
   for n in nodes:
    name=n['name'];req(isinstance(name,str) and name not in ('','.','..') and '/' not in name and not any(ord(c)<32 for c in name));k=prefix+name
    if n['type']=='directory':walk(n['children'],k+'/')
    else:
     req(n['type']=='file');k=k[4:] if k.startswith('src/') else k;v=n.get('uid');req(k not in actual and re.fullmatch('[a-f0-9]{40}',v) and not blocked(k));actual[k]=v
  walk(t);req(len(actual)==409 and actual.get('index.html')==index);return actual
 p=call('/v9/projects/'+x['project'],'project');req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and (p.get('ssoProtection')or{}).get('deploymentType')=='all_except_custom_domains')
 stage=dep(x['stage_deployment'],x['stage_deployment'],'stage');req(stage.get('target') in (None,'preview'))
 settings=stage.get('projectSettings')
 if isinstance(settings,dict) and 'outputDirectory' in settings:req(settings['outputDirectory']=='.')
 meta=stage.get('meta') or {};req(meta.get('ezDirectSource')==x['candidate_source'] and meta.get('ezDirectIndex')==x['index_sha256'] and meta.get('ezDirectWire')==x['stage_wire_sha256'])
 dep(x['alias'],current,'alias')
 dep(x['deployment'],x['deployment'],'fixed')
 prior_stage=dep(x['baseline_stage_deployment'],x['baseline_stage_deployment'],'baseline-stage');req(prior_stage.get('target') in (None,'preview'))
 prior_settings=prior_stage.get('projectSettings')
 if isinstance(prior_settings,dict) and 'outputDirectory' in prior_settings:req(prior_settings['outputDirectory']=='.')
 prior_meta=prior_stage.get('meta') or {};req(prior_meta.get('ezDirectSource')==x['snowbank_source'] and prior_meta.get('ezDirectIndex')==x['baseline_index_sha256'] and prior_meta.get('ezDirectWire')==x['baseline_wire_sha256'])
 dep(x['baseline_deployment'],x['baseline_deployment'],'baseline')
 a=files(x['stage_deployment'],'stage-files',x['index_sha1']);b=files(x['deployment'],'fixed-files',x['fixed_index_sha1'])
 c=files(x['baseline_stage_deployment'],'baseline-stage-files',x['baseline_index_sha1']);d=files(x['baseline_deployment'],'baseline-files',x['baseline_index_sha1'])
 req(a==b and c==d and a!=c);dep(x['alias'],current,'alias')
 # Keep historical B6 immutable pair and separately bind live B18 alias.
 import base64
 def raw_index(did,index1,index2,tag):
  q=call('/v8/deployments/'+did+'/files/'+index1,tag)
  req(isinstance(q,dict) and isinstance(q.get('data'),str) and len(q['data'])<=131072)
  raw=base64.b64decode(q['data'],validate=True);req(S(raw)==index1 and H(raw)==index2)
  return raw
 raw_index(x['deployment'],x['fixed_index_sha1'],x['fixed_index_sha256'],'historical-index')
 cur=dep(current,current,'fixed');req(cur.get('target') in (None,'preview'))
 settings=cur.get('projectSettings')
 if isinstance(settings,dict) and 'outputDirectory' in settings:req(settings['outputDirectory']=='.')
 cm=cur.get('meta') or {}
 release=H((H((z['prior_b18_fixed_stage_control']+z['prior_b18_fixed_stage_trigger']).encode())+z['prior_b18_fixed_stage_run']).encode())
 req(cm.get('ezDirectSource')==z['b18_source'] and cm.get('ezDirectIndex')==z['b18_index_sha256'] and cm.get('ezDirectWire')==z['b18_wire_sha256'] and cm.get('ezDirectRelease')==release)
 current_files=files(current,'fixed-files',z['b18_index_sha1'])
 req(len([k for k in current_files if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)])==107 and current_files!=b)
 current_raw=raw_index(current,z['b18_index_sha1'],z['b18_index_sha256'],'current-index')
 current_proof={'deployment':current,'files':current_files,'source':cm['ezDirectSource'],'wire':cm['ezDirectWire'],'index':cm['ezDirectIndex'],'release':release}
 current_path=BASE_D/'remote-current-b18.json'
 if current_path.exists():req(read(current_path)==current_proof)
 else:put(current_path,current_proof)

 # Unauthenticated fixed public index GET; authorization only ever sent to API.
 import time
 q=urllib.request.Request('https://'+x['alias']+'/?geometry_ci='+str(time.time_ns()),headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'ez-demo-geometry-ci'},method='GET')
 try:
  with opener.open(q,timeout=30) as r:
   raw=r.read(1024*1024+1);req(r.status==200 and len(raw)<=1024*1024 and raw==current_raw and H(raw)==z['b18_index_sha256'] and S(raw)==z['b18_index_sha1'])
 except urllib.error.HTTPError as e:
  print('EZ_MERGED_REMOTE_HTTP stage=public-index status='+str(e.code)+' no_values=1',flush=True);raise
 v={'wire':meta['ezDirectWire'],'index':x['index_sha256'],'files':a,'fixed_files':b,'fixed_index':x['fixed_index_sha256'],'baseline_files':c,'baseline_index':x['baseline_index_sha256'],'baseline_wire':x['baseline_wire_sha256']}
 if remote.exists():req(read(remote)==v)
 else:put(remote,v)
 print('EZ_B18_SPLIT_REMOTE historical_B6_pair=409 snowbank_pair=409 live_B18_map=409 tutorial107=1 alias_exact=1 index_exact=1 source_bound=1 release_exact=1 no_values=1 production=0',flush=True)

def remote():
 public_reference();remote_split()
def prove(s,x,z):
 a=x['candidate_source'];m=z['theme_candidate_source'];v=z['reduced_candidate_source'];k='src/assets/styles/base/reset.scss'
 b.checkrepo(s,v,'theme-candidate')
 req(b.git(s,'rev-parse','HEAD')==v and not b.git(s,'status','--porcelain') and b.git(s,'show','-s','--format=%P',m)==a and b.git(s,'merge-base',a,m)==a)
 req(b.git(s,'diff','--name-status','--no-renames',a,m)=='M\t'+k and b.git(s,'diff','--numstat','--no-renames',a,m)=='8\t0\t'+k and b.H(b.git(s,'diff','--numstat','--no-renames',a,m).encode())==z['theme_hop_numstat_sha256'])
 req(b.git(s,'rev-parse',a+':'+k)==z['theme_old_blob'] and b.git(s,'rev-parse',m+':'+k)==z['theme_new_blob'])
 union=b.git(s,'diff','--numstat','--no-renames',x['snowbank_source'],m)
 req(len(union.splitlines())==6 and b.H(union.encode())==z['theme_union_numstat_sha256'] and b.git(s,'rev-list','--count',x['snowbank_source']+'..'+m)=='7')
 old=subprocess.check_output(['git','-C',str(s),'show',a+':'+k],stderr=subprocess.DEVNULL);new=subprocess.check_output(['git','-C',str(s),'show',m+':'+k],stderr=subprocess.DEVNULL)
 insert=b"// Keep the welcome card's existing entrance identity through a theme commit.\n// Its scoped fill mode is backwards; all other theme animation resets remain.\n@media (prefers-reduced-motion: no-preference) {\n  body.theme-switching .dashboard-container .welcome-card.card-animate {\n    animation: cardFadeUp .35s ease backwards !important;\n  }\n}\n\n"
 req(new.count(insert)==1 and insert not in old and new.replace(insert,b'',1)==old)
 req(b.git(s,'show','-s','--format=%P',v)==m and b.git(s,'merge-base',m,v)==m and b.git(s,'diff','--name-status','--no-renames',m,v)=='M\t'+k and b.git(s,'diff','--numstat','--no-renames',m,v)=='7\t0\t'+k and b.H(b.git(s,'diff','--numstat','--no-renames',m,v).encode())==z['reduced_hop_numstat_sha256'])
 req(b.git(s,'rev-parse',v+':'+k)==z['reduced_new_blob'])
 union2=b.git(s,'diff','--numstat','--no-renames',x['snowbank_source'],v)
 req(len(union2.splitlines())==6 and b.H(union2.encode())==z['reduced_union_numstat_sha256'] and b.git(s,'rev-list','--count',x['snowbank_source']+'..'+v)=='8')
 final=(s/k).read_bytes();req(b.git(s,'hash-object',str(s/k))==z['reduced_new_blob'] and final!=new)
 reduced=b"// Retain the original reduced-motion entrance identity during theme commit.\n@media (prefers-reduced-motion: reduce) {\n  body.theme-switching .dashboard-container .welcome-card.card-animate {\n    animation: cardFadeUp .01ms ease backwards !important;\n  }\n}\n\n"
 req(final.count(reduced)==1 and reduced not in new and final.replace(reduced,b'',1)==new)
 req(b.git(s,'rev-list','--count',x['previous_source']+'..'+v)=='20')
 import tempfile
 with tempfile.TemporaryDirectory(prefix='ez-theme-reverse-',dir=BASE_D) as tmp:
  env=dict(b.envsafe());env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v)
  for prev,next_ref in ((m,v),(a,m)):
   patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',prev,next_ref);idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',prev))
 print('EZ_THEME_PRIVATE_CHAIN exact_new_hops=2 union6=1 reverse_index=1 original_B6_proved=1 no_values=1',flush=True)
def compare_wire(old,new):
 a={k:v for k,v in b.maps(old).items() if k not in b.EXCLUDED};c={k:v for k,v in b.maps(new).items() if k not in b.EXCLUDED};req(len(a)==len(c)==409)
 def key(k):return re.sub(r'^(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)$',r'\1.@.\2',k)
 def groups(x):
  g={}
  for k in x:g.setdefault(key(k),[]).append(k)
  return g
 ga,gc=groups(a),groups(c);req(set(ga)==set(gc) and all(len(ga[k])==len(gc[k]) for k in ga))
 rule=re.compile(rb'@media\s*\(prefers-reduced-motion:\s*no-preference\)\s*\{\s*body\.theme-switching\s+\.dashboard-container\s+\.welcome-card\.card-animate\s*\{\s*animation:\s*([^{};!]+)\s*!important;?\s*\}\s*\}')
 reduced_rule=re.compile(rule.pattern.replace(b'no-preference',b'reduce'))
 stripped={};count=0;reduced_count=0
 for k,v in c.items():
  data=v.read_bytes()
  if k.startswith('static/css/') and k.endswith('.css'):
   def exact_rule(m):
    tokens=m.group(1).split();req(len(tokens) in (3,4) and tokens.count(b'cardFadeUp')==1 and tokens.count(b'backwards')==1 and sum(t in (b'.35s',b'0.35s',b'350ms') for t in tokens)==1 and all(t in (b'cardFadeUp',b'backwards',b'.35s',b'0.35s',b'350ms',b'ease') for t in tokens) and tokens.count(b'ease')==(len(tokens)-3));return b''
   data,num=rule.subn(exact_rule,data);count+=num
   def exact_reduced(m):
    tokens=m.group(1).split();req(len(tokens) in (3,4) and tokens.count(b'cardFadeUp')==1 and tokens.count(b'backwards')==1 and sum(t in (b'.01ms',b'0.01ms',b'.00001s',b'0.00001s',b'1e-05s',b'1e-5s') for t in tokens)==1 and all(t in (b'cardFadeUp',b'backwards',b'.01ms',b'0.01ms',b'.00001s',b'0.00001s',b'1e-05s',b'1e-5s',b'ease') for t in tokens) and tokens.count(b'ease')==(len(tokens)-3));return b''
   data,num=reduced_rule.subn(exact_reduced,data);reduced_count+=num
  stripped[k]=data
 req(count==1 and reduced_count==1)
 def normalize(raw,mapping):
  if not mapping:return raw
  pat=re.compile(b'|'.join(re.escape(v) for v in sorted(mapping,key=len,reverse=True)))
  return pat.sub(lambda m:mapping[m.group()],raw)
 def names(g):return {Path(k).name.encode():key(k).encode() for k in g if key(k)!=k}
 na,nc=names(a),names(c);pairs={}
 for k in ga:
  x,y=ga[k],gc[k]
  if len(x)==1:pairs[y[0]]=x[0];continue
  aa={hashlib.sha256(normalize(a[v].read_bytes(),na)).hexdigest():v for v in x};cc={hashlib.sha256(normalize(stripped[v],nc)).hexdigest():v for v in y};req(len(aa)==len(x)==len(cc) and set(aa)==set(cc));pairs.update({cc[z]:aa[z] for z in aa})
 req(len(pairs)==409 and len(set(pairs.values()))==409)
 repl={Path(k).name.encode():Path(v).name.encode() for k,v in pairs.items() if k!=v}
 req(len(repl)==sum(k!=v for k,v in pairs.items()))
 changed=0;tuts=0
 for k,v in pairs.items():
  data=c[k].read_bytes();prior=a[v].read_bytes()
  if k.startswith(('static/js/','static/css/')) or k=='index.html':req(normalize(stripped[k],repl)==prior)
  else:req(k==v and data==prior)
  changed+=int(k!=v or data!=prior)
  if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k):tuts+=1;req(k==v and data==prior)
 req(tuts==107 and changed==68)
 print('EZ_THEME_BUILD_COMPARE normalized409=1 tutorials107=1 strict_css_additions=2 all_changed_explained=1 changed_files='+str(changed)+' production=0',flush=True)
def prove_toast(s,x,z):
 prev=z['reduced_candidate_source'];v=z['toast_candidate_source']
 paths={'src/App.vue':('1','1','toast_app_old_blob','toast_app_new_blob'),'src/components/common/Toast.vue':('15','1','toast_view_old_blob','toast_view_new_blob')}
 b.checkrepo(s,v,'toast-candidate')
 req(b.git(s,'rev-parse','HEAD')==v and not b.git(s,'status','--porcelain') and b.git(s,'show','-s','--format=%P',v)==prev and b.git(s,'merge-base',prev,v)==prev)
 req(b.git(s,'diff','--name-status','--no-renames',prev,v).splitlines()==['M\t'+k for k in sorted(paths)])
 hop=b.git(s,'diff','--numstat','--no-renames',prev,v)
 req(hop.splitlines()==[p[0]+'\t'+p[1]+'\t'+k for k,p in sorted(paths.items())] and b.H(hop.encode())==z['toast_hop_numstat_sha256'])
 union=b.git(s,'diff','--numstat','--no-renames',x['snowbank_source'],v)
 req(len(union.splitlines())==8 and b.H(union.encode())==z['toast_union_numstat_sha256'] and b.git(s,'rev-list','--count',x['snowbank_source']+'..'+v)=='9')
 req(b.git(s,'rev-list','--count',x['previous_source']+'..'+v)=='21')
 for k,(_,_,old,new) in paths.items():
  req(z[old]!=z[new] and b.git(s,'rev-parse',prev+':'+k)==z[old] and b.git(s,'rev-parse',v+':'+k)==z[new] and b.git(s,'hash-object',str(s/k))==z[new])
 import tempfile
 with tempfile.TemporaryDirectory(prefix='ez-toast-reverse-',dir=BASE_D) as tmp:
  env=dict(b.envsafe());env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v)
  patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',prev,v);req(bool(patch))
  idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch)
  req(not idx('diff','--cached','--no-ext-diff','--exit-code',prev))
 print('EZ_TOAST_PRIVATE_CHAIN exact_two_paths=1 union8=1 reverse_index=1 original_B8_proved=1 no_values=1 production=0',flush=True)

def compare_toast_wire(prior,new,z):
 a={k:v for k,v in b.maps(prior).items() if k not in b.EXCLUDED};c={k:v for k,v in b.maps(new).items() if k not in b.EXCLUDED};req(len(a)==len(c)==409)
 def key(k):return re.sub(r'^(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)$',r'\1.@.\2',k)
 def groups(x):
  g={}
  for k in x:g.setdefault(key(k),[]).append(k)
  return g
 ga,gc=groups(a),groups(c);req(set(ga)==set(gc) and all(len(ga[k])==len(gc[k]) for k in ga))
 def normalize(raw,mapping):
  if not mapping:return raw
  pat=re.compile(b'|'.join(re.escape(v) for v in sorted(mapping,key=len,reverse=True)))
  return pat.sub(lambda m:mapping[m.group()],raw)
 def names(g):return {Path(k).name.encode():key(k).encode() for k in g if key(k)!=k}
 na,nc=names(a),names(c);pairs={}
 for k in ga:
  x,y=ga[k],gc[k]
  if len(x)==1:pairs[y[0]]=x[0];continue
  aa={hashlib.sha256(normalize(a[v].read_bytes(),na)).hexdigest():v for v in x};cc={hashlib.sha256(normalize(c[v].read_bytes(),nc)).hexdigest():v for v in y};req(len(aa)==len(x)==len(cc) and set(aa)==set(cc));pairs.update({cc[q]:aa[q] for q in aa})
 req(len(pairs)==409 and len(set(pairs.values()))==409)
 repl={Path(k).name.encode():Path(v).name.encode() for k,v in pairs.items() if k!=v}
 req(len(repl)==sum(k!=v for k,v in pairs.items()))
 tokens=[z['toast_compiled_token1'].encode(),z['toast_compiled_token2'].encode()]
 changed_js=changed_css=refs=tuts=0;seen=set()
 for k,v in pairs.items():
  data=c[k].read_bytes();old=a[v].read_bytes()
  if k.startswith(('static/js/','static/css/')) or k=='index.html':
   normal=normalize(data,repl)
   if normal!=old:
    req(k.startswith(('static/js/','static/css/')))
    added=[i for i,t in enumerate(tokens) if normal.count(t)>old.count(t)]
    req(bool(added));seen.update(added)
    changed_js+=int(k.startswith('static/js/'));changed_css+=int(k.startswith('static/css/'))
   else:refs+=int(k!=v or data!=old)
  else:req(k==v and data==old)
  if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k):tuts+=1;req(k==v and data==old)
 req(tuts==107 and changed_js==1 and changed_css==1 and refs==66 and seen=={0,1})
 print('EZ_TOAST_BUILD_COMPARE normalized_paths409=1 tutorials107=1 unchanged_noncode=1 changed_js_groups='+str(changed_js)+' changed_css_groups='+str(changed_css)+' deterministic_refs='+str(refs)+' exact_two_source_files=1 no_values=1 production=0',flush=True)

def prepare_b8():
 public_reference();b.C=S;b.prepare()
 labels={'theme-candidate-'+suffix for suffix in ('path','head','clean','ssh','headers')}
 req(len(labels)==5 and not (labels & b.PHASES));b.PHASES.update(labels)
 x=b.cfgread();z=b.read(BASE_D/'theme-extra.json');src=b.R/'.theme-candidate'
 prove(src,x,z)
 old=BASE_P/'shop-period-after';new=BASE_P/'shop-period-theme-new'
 req(not new.exists());home=BASE_D/'theme-home';home.mkdir(mode=0o700);env=b.envsafe();env['HOME']=str(home);env['npm_config_cache']=str(BASE_D/'theme-cache')
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'theme-npm',src,env,480)
 b.capt(['npm','run','build','--','--outDir',str(new)],'theme-build',src,env,480)
 a=b.maps(old);c=b.maps(new)
 req(len(a)==len(c)==413 and {k for k in c if b.blocked(k)}==b.EXCLUDED and all(a[k].read_bytes()==c[k].read_bytes() for k in b.EXCLUDED))
 compare_wire(old,new)
 rows=[[k,b.H(v.read_bytes()),v.stat().st_size] for k,v in sorted(c.items())]
 req(b.wire(c)==z['theme_wire_sha256'] and b.H(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['b8_canonical_sha256'] and b.S(c['index.html'].read_bytes())==z['b8_index_sha1'] and b.H(c['index.html'].read_bytes())==z['b8_index_sha256'])
 # Exact new identity loaded by original native receipt. Remote config remains B6.
 stamp=dict(x,candidate_source=z['reduced_candidate_source'],index_sha256=b.H(c['index.html'].read_bytes()))
 b.render(stamp)
 req(not (BASE_D/'candidate-b6.json').exists());(BASE_D/'candidate.json').rename(BASE_D/'candidate-b6.json')
 b.put(BASE_D/'candidate.json',{'manifest':b.canonical(c),'index':stamp['index_sha256'],'wire':b.wire(c)})
 shutil.rmtree(old);new.rename(old);shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(BASE_D/'theme-cache',ignore_errors=True)
 print('EZ_THEME_COLD_LOCAL exact413=1 normalized409=1 tutorial107=1 wire_bound=1 old_fixed_unchanged=1 deployment=0 production=0',flush=True)
def prepare_b9():
 prepare_b8()
 x=b.cfgread();z=b.read(BASE_D/'theme-extra.json');src=b.R/'.toast-candidate'
 labels={'toast-candidate-'+suffix for suffix in ('path','head','clean','ssh','headers')}
 req(len(labels)==5 and not (labels & b.PHASES));b.PHASES.update(labels)
 prove_toast(src,x,z)
 old=BASE_P/'shop-period-after';new=BASE_P/'shop-period-toast-new'
 req(not new.exists());home=BASE_D/'toast-home';home.mkdir(mode=0o700);env=b.envsafe();env['HOME']=str(home);env['npm_config_cache']=str(BASE_D/'toast-cache')
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'toast-npm',src,env,480)
 b.capt(['npm','run','build','--','--outDir',str(new)],'toast-build',src,env,480)
 a=b.maps(old);c=b.maps(new)
 req(len(a)==len(c)==413 and {k for k in c if b.blocked(k)}==b.EXCLUDED and all(a[k].read_bytes()==c[k].read_bytes() for k in b.EXCLUDED))
 compare_toast_wire(old,new,z)
 rows=[[k,b.H(v.read_bytes()),v.stat().st_size] for k,v in sorted(c.items())]
 req(b.wire(c)==z['b9_wire_sha256'] and b.H(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['b9_canonical_sha256'] and b.S(c['index.html'].read_bytes())==z['b9_index_sha1'] and b.H(c['index.html'].read_bytes())==z['b9_index_sha256'])
 stamp=dict(x,candidate_source=z['toast_candidate_source'],index_sha256=b.H(c['index.html'].read_bytes()))
 b.render(stamp)
 req(not (BASE_D/'candidate-b8.json').exists());(BASE_D/'candidate.json').rename(BASE_D/'candidate-b8.json')
 b.put(BASE_D/'candidate.json',{'manifest':b.canonical(c),'index':stamp['index_sha256'],'wire':b.wire(c)})
 shutil.rmtree(old);new.rename(old);shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(BASE_D/'toast-cache',ignore_errors=True)
 print('EZ_TOAST_COLD_LOCAL exact413=1 normalized409=1 tutorial107=1 wire_bound=1 old_fixed_unchanged=1 deployment=0 production=0',flush=True)
def prove_b12(src,x,z):
 labels={'b12-candidate-'+suffix for suffix in ('path','head','clean','ssh','headers')}
 req(len(labels)==5 and not(labels & b.PHASES));b.PHASES.update(labels)
 b.checkrepo(src,z['b12_source'],'b12-candidate')
 def raw(ref,path):return subprocess.check_output(['git','-C',str(src),'show',ref+':'+path],stderr=subprocess.DEVNULL)
 def exact(a,v,paths,hop,union,count):
  req(b.git(src,'show','-s','--format=%P',v)==a and b.git(src,'merge-base',a,v)==a)
  req(b.git(src,'diff','--name-status','--no-renames',a,v).splitlines()==['M\t'+k for k in sorted(paths)])
  stats=b.git(src,'diff','--numstat','--no-renames',a,v);req(stats.splitlines()==['\t'.join((p[0],p[1],k)) for k,p in sorted(paths.items())] and b.H(stats.encode())==z[hop])
  u=b.git(src,'diff','--numstat','--no-renames',x['snowbank_source'],v)
  req(b.H(u.encode())==z[union] and b.git(src,'rev-list','--count',x['snowbank_source']+'..'+v)==str(count))
  for k,p in paths.items():
   req(b.git(src,'rev-parse',a+':'+k)==z[p[2]] and b.git(src,'rev-parse',v+':'+k)==z[p[3]] and z[p[2]]!=z[p[3]])
  import tempfile
  with tempfile.TemporaryDirectory(prefix='b12-reverse-',dir=BASE_D) as tmp:
   env=dict(b.envsafe());env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
   def idx(*args,payload=None):
    r=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
   idx('read-tree',v);patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,v);req(bool(patch));idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',a))
 b9=z['toast_candidate_source'];b10=z['b10_candidate_source'];b11=z['b11_source'];b12=z['b12_source']
 exact(b9,b10,{'src/assets/styles/base/reset.scss':('5','0','b10_old_blob','b10_new_blob')},'b10_hop_numstat_sha256','b10_union_numstat_sha256',10)
 date={'index.html':('1','1','index'),'public/landing01.html':('1','1','landing'),'public/seasonal-pointer-20261210-demo-overlap-r7.js':('5','1','pointer'),'scripts/smoke-hark-christmas-boundary.cjs':('40','15','fixture'),'src/components/common/WinterCardSnow.vue':('7','3','scene')}
 exact(b10,b11,{k:(a,c,'b11_old_'+n+'_blob','b11_new_'+n+'_blob') for k,(a,c,n) in date.items()},'b11_hop_numstat_sha256','b11_union_numstat_sha256',11)
 for k in ('index.html','public/landing01.html'):
  orig=raw(b10,k);cur=raw(b11,k);a=b'seasonal-pointer-20261210-demo-overlap-r7.js?v=20261230';v=a.replace(b'20261230',b'20270115');req(orig.count(a)==1 and cur.count(v)==1 and orig.replace(a,v,1)==cur)
 path='src/components/common/Toast.vue'
 exact(b11,b12,{path:('4','0','b12_old_toast_blob','b12_new_toast_blob')},'b12_hop_numstat_sha256','b12_union_numstat_sha256',12)
 original=raw(b11,path);actual=raw(b12,path);anchor=b'\r\r\n.toast-list-enter-from {';insert=b'\r\r\n.toast-list-leave-active:not(.toast-show) {\r\r\n  transition: none;\r\r\n}\r\r\n\r\r\n.toast-list-enter-from {'
 req(original.count(anchor)==1 and actual.count(insert)==1 and original.replace(anchor,insert,1)==actual and actual.replace(insert,anchor,1)==original and original.startswith(bytes([239,187,191])) and actual.startswith(bytes([239,187,191])))
 req(b.git(src,'rev-list','--count',x['previous_source']+'..'+b12)=='24')
 print('EZ_B12_COLD_SOURCE exact_three_hops=1 reverse_index=1 date_20270115=1 toast_inverse=1 original_B9_proved=1 production=0',flush=True)
def prepare_b12():
 prepare_b9()
 x=b.cfgread();z=b.read(BASE_D/'theme-extra.json');src=b.R/'.b12-candidate'
 prove_b12(src,x,z)
 old=BASE_P/'shop-period-after';new=BASE_P/'shop-period-b12-new'
 req(not new.exists());home=BASE_D/'b12-home';home.mkdir(mode=0o700);env=b.envsafe();env['HOME']=str(home);env['npm_config_cache']=str(BASE_D/'b12-cache')
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'b12-npm',src,env,480)
 for i,tz in enumerate(('Asia/Singapore','Asia/Shanghai','UTC')):
  log,rc=b.capt(['node','scripts/smoke-hark-christmas-boundary.cjs'],'b12-date-'+str(i),src,{**env,'TZ':tz},60)
  req(rc==0 and log.stat().st_size<=65536 and log.read_text().strip()=='PASS 94 boundary assertions; TZ='+tz+'; seasonal-pointer-20261210-demo-overlap-r7.js')
 b.capt(['npm','run','build','--','--outDir',str(new)],'b12-build',src,env,480)
 a=b.maps(old);c=b.maps(new)
 req(len(a)==len(c)==413 and {k for k in c if b.blocked(k)}==b.EXCLUDED and all(a[k].read_bytes()==c[k].read_bytes() for k in b.EXCLUDED))
 tuts=[k for k in c if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tuts)==107 and all(k in a and a[k].read_bytes()==c[k].read_bytes()==(src/'public'/k).read_bytes() for k in tuts))
 rows=[[k,b.H(v.read_bytes()),v.stat().st_size] for k,v in sorted(c.items())]
 req(b.wire(c)==z['b12_wire_sha256'] and b.H(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['b12_canonical_sha256'] and b.S(c['index.html'].read_bytes())==z['b12_index_sha1'] and b.H(c['index.html'].read_bytes())==z['b12_index_sha256'])
 stamp=dict(x,candidate_source=z['b12_source'],index_sha256=b.H(c['index.html'].read_bytes()))
 b.render(stamp);req(not (BASE_D/'candidate-b9.json').exists());(BASE_D/'candidate.json').rename(BASE_D/'candidate-b9.json')
 b.put(BASE_D/'candidate.json',{'manifest':b.canonical(c),'index':stamp['index_sha256'],'wire':b.wire(c)})
 shutil.rmtree(old);new.rename(old);shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(BASE_D/'b12-cache',ignore_errors=True)
 print('EZ_B12_COLD_LOCAL exact413=1 wire409=1 tutorial107=1 exact_independent_digest4=1 old_fixed_unchanged=1 deployment=0 production=0',flush=True)


def prove_b13(src,x,z):
 labels={'b13-candidate-'+suffix for suffix in ('path','head','clean','ssh','headers')}
 req(len(labels)==5 and not(labels & b.PHASES));b.PHASES.update(labels)
 a=z['b12_source'];v=z['b13_source'];k='src/views/layout/MainBoard.vue'
 b.checkrepo(src,v,'b13-candidate')
 req(b.git(src,'show','-s','--format=%P',v)==a and b.git(src,'merge-base',a,v)==a)
 req(b.git(src,'diff','--name-status','--no-renames',a,v)=='M\t'+k)
 stats=b.git(src,'diff','--numstat','--no-renames',a,v);req(stats=='1\t1\t'+k and b.H(stats.encode())==z['b13_hop_numstat_sha256'])
 union=b.git(src,'diff','--numstat','--no-renames',x['snowbank_source'],v)
 req(len(union.splitlines())==12 and b.H(union.encode())==z['b13_union_numstat_sha256'] and b.git(src,'rev-list','--count',x['snowbank_source']+'..'+v)=='13' and b.git(src,'rev-list','--count',x['previous_source']+'..'+v)=='25')
 req(b.git(src,'rev-parse',a+':'+k)==z['b13_old_mainboard_blob'] and b.git(src,'rev-parse',v+':'+k)==z['b13_new_mainboard_blob'] and z['b13_old_mainboard_blob']!=z['b13_new_mainboard_blob'])
 old=subprocess.check_output(['git','-C',str(src),'show',a+':'+k],stderr=subprocess.DEVNULL);new=subprocess.check_output(['git','-C',str(src),'show',v+':'+k],stderr=subprocess.DEVNULL)
 req(len(old)==len(new) and old.count(b'.035')==1 and new.count(b'.062')==1 and old.replace(b'.035',b'.062',1)==new and new.replace(b'.062',b'.035',1)==old)
 import tempfile
 with tempfile.TemporaryDirectory(prefix='b13-reverse-',dir=BASE_D) as tmp:
  env=dict(b.envsafe());env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v);patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,v);req(bool(patch));idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',a))
 print('EZ_B13_GEOMETRY_SOURCE exact_direct=1 sole_path=1 union12=1 reverse_index=1 byte_inverse=1 production=0',flush=True)
def prepare_b13():
 prepare_b12()
 x=b.cfgread();z=b.read(BASE_D/'theme-extra.json');src=b.R/'.b13-candidate'
 prove_b13(src,x,z)
 old=BASE_P/'shop-period-after';new=BASE_P/'shop-period-b13-new'
 req(not new.exists());home=BASE_D/'b13-home';home.mkdir(mode=0o700);env=b.envsafe();env['HOME']=str(home);env['npm_config_cache']=str(BASE_D/'b13-cache')
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'b13-npm',src,env,480)
 b.capt(['npm','run','build','--','--outDir',str(new)],'b13-build',src,env,480)
 a=b.maps(old);c=b.maps(new)
 req(len(a)==len(c)==413 and {k for k in c if b.blocked(k)}==b.EXCLUDED and all(a[k].read_bytes()==c[k].read_bytes() for k in b.EXCLUDED))
 tuts=[k for k in c if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tuts)==107 and all(k in a and a[k].read_bytes()==c[k].read_bytes()==(src/'public'/k).read_bytes() for k in tuts))
 rows=[[k,b.H(v.read_bytes()),v.stat().st_size] for k,v in sorted(c.items())]
 req(b.wire(c)==z['b13_wire_sha256'] and b.H(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['b13_canonical_sha256'] and b.S(c['index.html'].read_bytes())==z['b13_index_sha1'] and b.H(c['index.html'].read_bytes())==z['b13_index_sha256'])
 stamp=dict(x,candidate_source=z['b13_source'],index_sha256=b.H(c['index.html'].read_bytes()))
 b.render(stamp);req(not (BASE_D/'candidate-b12.json').exists());(BASE_D/'candidate.json').rename(BASE_D/'candidate-b12.json')
 b.put(BASE_D/'candidate.json',{'manifest':b.canonical(c),'index':stamp['index_sha256'],'wire':b.wire(c)})
 shutil.rmtree(old);new.rename(old);shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(BASE_D/'b13-cache',ignore_errors=True)
 print('EZ_B13_GEOMETRY_LOCAL exact413=1 wire409=1 tutorial107=1 exact_independent_digest4=1 old_fixed_unchanged=1 prior_votes_transferred=0 deployment=0 production=0',flush=True)


def prove_b14(src,x,z):
 labels={'b14-candidate-'+suffix for suffix in ('path','head','clean','ssh','headers')}
 req(len(labels)==5 and not(labels & b.PHASES));b.PHASES.update(labels)
 a=z['b13_source'];v=z['b14_source'];b.checkrepo(src,v,'b14-candidate')
 paths={'src/assets/styles/components/_winter-snow.scss':('4','0','style'),'src/components/common/WinterCardSnow.vue':('6','5','snow'),'src/views/layout/MainBoard.vue':('5','3','board')}
 req(b.git(src,'show','-s','--format=%P',v)==a and b.git(src,'merge-base',a,v)==a)
 req(b.git(src,'diff','--name-status','--no-renames',a,v).splitlines()==['M\t'+k for k in sorted(paths)])
 stats=b.git(src,'diff','--numstat','--no-renames',a,v)
 req(stats.splitlines()==['\t'.join((p[0],p[1],k)) for k,p in sorted(paths.items())] and b.H(stats.encode())==z['b14_hop_numstat_sha256'])
 u=b.git(src,'diff','--numstat','--no-renames',x['snowbank_source'],v)
 req(len(u.splitlines())==12 and b.H(u.encode())==z['b14_union_numstat_sha256'] and b.git(src,'rev-list','--count',x['snowbank_source']+'..'+v)=='14' and b.git(src,'rev-list','--count',x['previous_source']+'..'+v)=='26')
 for k,p in paths.items():
  req(b.git(src,'rev-parse',a+':'+k)==z['b14_old_'+p[2]+'_blob'] and b.git(src,'rev-parse',v+':'+k)==z['b14_new_'+p[2]+'_blob'] and z['b14_old_'+p[2]+'_blob']!=z['b14_new_'+p[2]+'_blob'])
 import tempfile
 with tempfile.TemporaryDirectory(prefix='b14-reverse-',dir=BASE_D) as tmp:
  env=dict(b.envsafe());env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v);patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,v);req(bool(patch));idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',a))
 print('EZ_B14_GEOMETRY_SOURCE exact_direct=1 paths3=1 union12=1 reverse_index=1 production=0',flush=True)
def prepare_b14():
 prepare_b13()
 x=b.cfgread();z=b.read(BASE_D/'theme-extra.json');src=b.R/'.b14-candidate';prove_b14(src,x,z)
 old=BASE_P/'shop-period-after';new=BASE_P/'shop-period-b14-new'
 req(not new.exists());home=BASE_D/'b14-home';home.mkdir(mode=0o700);env=b.envsafe();env['HOME']=str(home);env['npm_config_cache']=str(BASE_D/'b14-cache')
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'b14-npm',src,env,480)
 b.capt(['npm','run','build','--','--outDir',str(new)],'b14-build',src,env,480)
 a=b.maps(old);c=b.maps(new)
 req(len(a)==len(c)==413 and {k for k in c if b.blocked(k)}==b.EXCLUDED and all(a[k].read_bytes()==c[k].read_bytes() for k in b.EXCLUDED))
 tuts=[k for k in c if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tuts)==107 and all(k in a and a[k].read_bytes()==c[k].read_bytes()==(src/'public'/k).read_bytes() for k in tuts))
 rows=[[k,b.H(v.read_bytes()),v.stat().st_size] for k,v in sorted(c.items())]
 req(b.wire(c)==z['b14_wire_sha256'] and b.H(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['b14_canonical_sha256'] and b.S(c['index.html'].read_bytes())==z['b14_index_sha1'] and b.H(c['index.html'].read_bytes())==z['b14_index_sha256'])
 stamp=dict(x,candidate_source=z['b14_source'],index_sha256=b.H(c['index.html'].read_bytes()))
 b.render(stamp);req(not (BASE_D/'candidate-b13.json').exists());(BASE_D/'candidate.json').rename(BASE_D/'candidate-b13.json')
 b.put(BASE_D/'candidate.json',{'manifest':b.canonical(c),'index':stamp['index_sha256'],'wire':b.wire(c)})
 shutil.rmtree(old);new.rename(old);shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(BASE_D/'b14-cache',ignore_errors=True)
 print('EZ_B14_GEOMETRY_LOCAL exact413=1 wire409=1 tutorial107=1 exact_independent_digest4=1 prior_votes_transferred=0 historical_B6=1 production=0',flush=True)

def prove_b15(src,x,z):
 labels={'b15-candidate-'+suffix for suffix in ('path','head','clean','ssh','headers')}
 req(len(labels)==5 and not(labels & b.PHASES));b.PHASES.update(labels)
 a=z['b14_source'];v=z['b15_source'];b.checkrepo(src,v,'b15-candidate')
 paths={'src/App.vue':('1','1','app'),'src/components/common/Toast.vue':('14','2','toast')}
 req(b.git(src,'show','-s','--format=%P',v)==a and b.git(src,'merge-base',a,v)==a)
 req(b.git(src,'diff','--name-status','--no-renames',a,v).splitlines()==['M\t'+k for k in sorted(paths)])
 stats=b.git(src,'diff','--numstat','--no-renames',a,v)
 req(stats.splitlines()==['\t'.join((p[0],p[1],k)) for k,p in sorted(paths.items())] and b.H(stats.encode())==z['b15_hop_numstat_sha256'])
 u=b.git(src,'diff','--numstat','--no-renames',x['snowbank_source'],v)
 req(len(u.splitlines())==12 and b.H(u.encode())==z['b15_union_numstat_sha256'] and b.git(src,'rev-list','--count',x['snowbank_source']+'..'+v)=='15' and b.git(src,'rev-list','--count',x['previous_source']+'..'+v)=='27')
 for k,p in paths.items():
  req(b.git(src,'rev-parse',a+':'+k)==z['b15_old_'+p[2]+'_blob'] and b.git(src,'rev-parse',v+':'+k)==z['b15_new_'+p[2]+'_blob'] and z['b15_old_'+p[2]+'_blob']!=z['b15_new_'+p[2]+'_blob'])
 import tempfile
 with tempfile.TemporaryDirectory(prefix='b15-reverse-',dir=BASE_D) as tmp:
  env=dict(b.envsafe());env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v);patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,v);req(bool(patch) and b.H(patch)==z['b15_patch_sha256']);idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',a))
 print('EZ_B15_GEOMETRY_SOURCE exact_direct=1 paths2=1 union12=1 reverse_index=1 production=0',flush=True)
def prepare_b15():
 prepare_b14()
 x=b.cfgread();z=b.read(BASE_D/'theme-extra.json');src=b.R/'.b15-candidate';prove_b15(src,x,z)
 old=BASE_P/'shop-period-after';new=BASE_P/'shop-period-b15-new'
 req(not new.exists());home=BASE_D/'b15-home';home.mkdir(mode=0o700);env=b.envsafe();env['HOME']=str(home);env['npm_config_cache']=str(BASE_D/'b15-cache')
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'b15-npm',src,env,480)
 b.capt(['npm','run','build','--','--outDir',str(new)],'b15-build',src,env,480)
 a=b.maps(old);c=b.maps(new)
 req(len(a)==len(c)==413 and {k for k in c if b.blocked(k)}==b.EXCLUDED and all(a[k].read_bytes()==c[k].read_bytes() for k in b.EXCLUDED))
 tuts=[k for k in c if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tuts)==107 and all(k in a and a[k].read_bytes()==c[k].read_bytes()==(src/'public'/k).read_bytes() for k in tuts))
 rows=[[k,b.H(v.read_bytes()),v.stat().st_size] for k,v in sorted(c.items())]
 req(b.wire(c)==z['b15_wire_sha256'] and b.H(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['b15_canonical_sha256'] and b.S(c['index.html'].read_bytes())==z['b15_index_sha1'] and b.H(c['index.html'].read_bytes())==z['b15_index_sha256'])
 stamp=dict(x,candidate_source=z['b15_source'],index_sha256=b.H(c['index.html'].read_bytes()))
 b.render(stamp);req(not (BASE_D/'candidate-b14.json').exists());(BASE_D/'candidate.json').rename(BASE_D/'candidate-b14.json')
 b.put(BASE_D/'candidate.json',{'manifest':b.canonical(c),'index':stamp['index_sha256'],'wire':b.wire(c)})
 shutil.rmtree(old);new.rename(old);shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(BASE_D/'b15-cache',ignore_errors=True)
 print('EZ_B15_GEOMETRY_LOCAL exact413=1 wire409=1 tutorial107=1 exact_independent_digest4=1 prior_votes_transferred=0 historical_B6=1 production=0',flush=True)

def prove_b16(src,x,z):
 labels={'b16-candidate-'+suffix for suffix in ('path','head','clean','ssh','headers')}
 req(len(labels)==5 and not(labels & b.PHASES));b.PHASES.update(labels)
 a=z['b15_source'];v=z['b16_source'];b.checkrepo(src,v,'b16-candidate')
 paths={'src/assets/styles/components/_winter-snow.scss':('2','4','style')}
 req(b.git(src,'show','-s','--format=%P',v)==a and b.git(src,'merge-base',a,v)==a)
 req(b.git(src,'diff','--name-status','--no-renames',a,v).splitlines()==['M\t'+k for k in sorted(paths)])
 stats=b.git(src,'diff','--numstat','--no-renames',a,v)
 req(stats.splitlines()==['\t'.join((p[0],p[1],k)) for k,p in sorted(paths.items())] and b.H(stats.encode())==z['b16_hop_numstat_sha256'])
 u=b.git(src,'diff','--numstat','--no-renames',x['snowbank_source'],v)
 req(len(u.splitlines())==12 and b.H(u.encode())==z['b16_union_numstat_sha256'] and b.git(src,'rev-list','--count',x['snowbank_source']+'..'+v)=='16' and b.git(src,'rev-list','--count',x['previous_source']+'..'+v)=='28')
 for k,p in paths.items():
  req(b.git(src,'rev-parse',a+':'+k)==z['b16_old_'+p[2]+'_blob'] and b.git(src,'rev-parse',v+':'+k)==z['b16_new_'+p[2]+'_blob'] and z['b16_old_'+p[2]+'_blob']!=z['b16_new_'+p[2]+'_blob'])
 import tempfile
 with tempfile.TemporaryDirectory(prefix='b16-reverse-',dir=BASE_D) as tmp:
  env=dict(b.envsafe());env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v);patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,v);req(bool(patch) and b.H(patch)==z['b16_patch_sha256']);idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',a))
 print('EZ_B16_GEOMETRY_SOURCE exact_direct=1 paths1=1 union12=1 reverse_index=1 production=0',flush=True)
def prepare_b16():
 prepare_b15()
 x=b.cfgread();z=b.read(BASE_D/'theme-extra.json');src=b.R/'.b16-candidate';prove_b16(src,x,z)
 old=BASE_P/'shop-period-after';new=BASE_P/'shop-period-b16-new'
 req(not new.exists());home=BASE_D/'b16-home';home.mkdir(mode=0o700);env=b.envsafe();env['HOME']=str(home);env['npm_config_cache']=str(BASE_D/'b16-cache')
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'b16-npm',src,env,480)
 b.capt(['npm','run','build','--','--outDir',str(new)],'b16-build',src,env,480)
 a=b.maps(old);c=b.maps(new)
 req(len(a)==len(c)==413 and {k for k in c if b.blocked(k)}==b.EXCLUDED and all(a[k].read_bytes()==c[k].read_bytes() for k in b.EXCLUDED))
 tuts=[k for k in c if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tuts)==107 and all(k in a and a[k].read_bytes()==c[k].read_bytes()==(src/'public'/k).read_bytes() for k in tuts))
 rows=[[k,b.H(v.read_bytes()),v.stat().st_size] for k,v in sorted(c.items())]
 req(b.wire(c)==z['b16_wire_sha256'] and b.H(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['b16_canonical_sha256'] and b.S(c['index.html'].read_bytes())==z['b16_index_sha1'] and b.H(c['index.html'].read_bytes())==z['b16_index_sha256'])
 stamp=dict(x,candidate_source=z['b16_source'],index_sha256=b.H(c['index.html'].read_bytes()))
 b.render(stamp);req(not (BASE_D/'candidate-b15.json').exists());(BASE_D/'candidate.json').rename(BASE_D/'candidate-b15.json')
 b.put(BASE_D/'candidate.json',{'manifest':b.canonical(c),'index':stamp['index_sha256'],'wire':b.wire(c)})
 shutil.rmtree(old);new.rename(old);shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(BASE_D/'b16-cache',ignore_errors=True)
 print('EZ_B16_GEOMETRY_LOCAL exact413=1 wire409=1 tutorial107=1 exact_independent_digest4=1 prior_votes_transferred=0 historical_B6=1 production=0',flush=True)

def prove_b17(src,x,z):
 labels={'b17-candidate-'+suffix for suffix in ('path','head','clean','ssh','headers')}
 req(len(labels)==5 and not(labels & b.PHASES));b.PHASES.update(labels)
 a=z['b16_source'];v=z['b17_source'];b.checkrepo(src,v,'b17-candidate')
 paths={'src/assets/styles/components/_winter-snow.scss':('1','1','style'),'src/components/common/WinterCardSnow.vue':('31','1','snow')}
 req(b.git(src,'show','-s','--format=%P',v)==a and b.git(src,'merge-base',a,v)==a)
 req(b.git(src,'diff','--name-status','--no-renames',a,v).splitlines()==['M\t'+k for k in sorted(paths)])
 stats=b.git(src,'diff','--numstat','--no-renames',a,v)
 req(stats.splitlines()==['\t'.join((p[0],p[1],k)) for k,p in sorted(paths.items())] and b.H(stats.encode())==z['b17_hop_numstat_sha256'])
 u=b.git(src,'diff','--numstat','--no-renames',x['snowbank_source'],v)
 req(len(u.splitlines())==12 and b.H(u.encode())==z['b17_union_numstat_sha256'] and b.git(src,'rev-list','--count',x['snowbank_source']+'..'+v)=='17' and b.git(src,'rev-list','--count',x['previous_source']+'..'+v)=='29')
 for k,p in paths.items():
  req(b.git(src,'rev-parse',a+':'+k)==z['b17_old_'+p[2]+'_blob'] and b.git(src,'rev-parse',v+':'+k)==z['b17_new_'+p[2]+'_blob'] and z['b17_old_'+p[2]+'_blob']!=z['b17_new_'+p[2]+'_blob'])
 import tempfile
 with tempfile.TemporaryDirectory(prefix='b17-reverse-',dir=BASE_D) as tmp:
  env=dict(b.envsafe());env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v);patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,v);req(bool(patch) and b.H(patch)==z['b17_patch_sha256']);idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',a))
 print('EZ_B17_GEOMETRY_SOURCE exact_direct=1 paths2=1 union12=1 reverse_index=1 production=0',flush=True)
def prepare_b17():
 prepare_b16()
 x=b.cfgread();z=b.read(BASE_D/'theme-extra.json');src=b.R/'.b17-candidate';prove_b17(src,x,z)
 old=BASE_P/'shop-period-after';new=BASE_P/'shop-period-b17-new'
 req(not new.exists());home=BASE_D/'b17-home';home.mkdir(mode=0o700);env=b.envsafe();env['HOME']=str(home);env['npm_config_cache']=str(BASE_D/'b17-cache')
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'b17-npm',src,env,480)
 b.capt(['npm','run','build','--','--outDir',str(new)],'b17-build',src,env,480)
 a=b.maps(old);c=b.maps(new)
 req(len(a)==len(c)==413 and {k for k in c if b.blocked(k)}==b.EXCLUDED and all(a[k].read_bytes()==c[k].read_bytes() for k in b.EXCLUDED))
 tuts=[k for k in c if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tuts)==107 and all(k in a and a[k].read_bytes()==c[k].read_bytes()==(src/'public'/k).read_bytes() for k in tuts))
 rows=[[k,b.H(v.read_bytes()),v.stat().st_size] for k,v in sorted(c.items())]
 req(b.wire(c)==z['b17_wire_sha256'] and b.H(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['b17_canonical_sha256'] and b.S(c['index.html'].read_bytes())==z['b17_index_sha1'] and b.H(c['index.html'].read_bytes())==z['b17_index_sha256'])
 stamp=dict(x,candidate_source=z['b17_source'],index_sha256=b.H(c['index.html'].read_bytes()))
 b.render(stamp);req(not (BASE_D/'candidate-b16.json').exists());(BASE_D/'candidate.json').rename(BASE_D/'candidate-b16.json')
 b.put(BASE_D/'candidate.json',{'manifest':b.canonical(c),'index':stamp['index_sha256'],'wire':b.wire(c)})
 shutil.rmtree(old);new.rename(old);shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(BASE_D/'b17-cache',ignore_errors=True)
 print('EZ_B17_GEOMETRY_LOCAL exact413=1 wire409=1 tutorial107=1 exact_independent_digest4=1 prior_votes_transferred=0 historical_B6=1 production=0',flush=True)

def prove_b18(src,x,z):
 labels={'b18-candidate-'+suffix for suffix in ('path','head','clean','ssh','headers')}
 req(len(labels)==5 and not(labels & b.PHASES));b.PHASES.update(labels)
 a=z['b17_source'];m=z['b18_cold_source'];v=z['b18_source'];b.checkrepo(src,v,'b18-candidate')
 req(b.git(src,'show','-s','--format=%P',m)==a and b.git(src,'show','-s','--format=%P',v)==m and b.git(src,'merge-base',a,v)==a)
 style='src/assets/styles/components/_winter-snow.scss';snow='src/components/common/WinterCardSnow.vue'
 for p,k in ((style,'style'),(snow,'snow')):
  req(b.git(src,'rev-parse',a+':'+p)==z['b18_old_'+k+'_blob'] and b.git(src,'rev-parse',v+':'+p)==z['b18_new_'+k+'_blob'] and z['b18_old_'+k+'_blob']!=z['b18_new_'+k+'_blob'])
 req(b.git(src,'rev-parse',m+':'+style)==z['b18_old_style_blob'] and b.git(src,'rev-parse',m+':'+snow)==z['b18_new_snow_blob'])
 import tempfile
 for first,last,paths,stats_sha,patch_sha in ((a,m,{snow:('20','0')},z['b18_cold_hop_numstat_sha256'],z['b18_cold_patch_sha256']),(m,v,{style:('3','0')},z['b18_theme_hop_numstat_sha256'],z['b18_theme_patch_sha256']),(a,v,{style:('3','0'),snow:('20','0')},z['b18_hop_numstat_sha256'],z['b18_patch_sha256'])):
  req(b.git(src,'diff','--name-status','--no-renames',first,last).splitlines()==['M\t'+k for k in sorted(paths)])
  stats=b.git(src,'diff','--numstat','--no-renames',first,last)
  req(stats.splitlines()==['\t'.join((*p,k)) for k,p in sorted(paths.items())] and b.H(stats.encode())==stats_sha)
  with tempfile.TemporaryDirectory(prefix='b18-reverse-',dir=BASE_D) as tmp:
   env=dict(b.envsafe());env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
   def idx(*args,payload=None):
    r=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
   idx('read-tree',last);patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',first,last);req(bool(patch) and b.H(patch)==patch_sha);idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',first))
 u=b.git(src,'diff','--numstat','--no-renames',x['snowbank_source'],v)
 req(len(u.splitlines())==12 and b.H(u.encode())==z['b18_union_numstat_sha256'] and b.git(src,'rev-list','--count',x['snowbank_source']+'..'+v)=='19' and b.git(src,'rev-list','--count',x['previous_source']+'..'+v)=='31')
 print('EZ_B18_GEOMETRY_SOURCE exact_two_hops=1 paths2=1 union12=1 reverse_index3=1 production=0',flush=True)
def prepare_b18():
 prepare_b17()
 x=b.cfgread();z=b.read(BASE_D/'theme-extra.json');src=b.R/'.b18-candidate';prove_b18(src,x,z)
 old=BASE_P/'shop-period-after';new=BASE_P/'shop-period-b18-new'
 req(not new.exists());home=BASE_D/'b18-home';home.mkdir(mode=0o700);env=b.envsafe();env['HOME']=str(home);env['npm_config_cache']=str(BASE_D/'b18-cache')
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'b18-npm',src,env,480)
 b.capt(['npm','run','build','--','--outDir',str(new)],'b18-build',src,env,480)
 a=b.maps(old);c=b.maps(new)
 req(len(a)==len(c)==413 and {k for k in c if b.blocked(k)}==b.EXCLUDED and all(a[k].read_bytes()==c[k].read_bytes() for k in b.EXCLUDED))
 tuts=[k for k in c if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tuts)==107 and all(k in a and a[k].read_bytes()==c[k].read_bytes()==(src/'public'/k).read_bytes() for k in tuts))
 rows=[[k,b.H(v.read_bytes()),v.stat().st_size] for k,v in sorted(c.items())]
 req(b.wire(c)==z['b18_wire_sha256'] and b.H(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['b18_canonical_sha256'] and b.S(c['index.html'].read_bytes())==z['b18_index_sha1'] and b.H(c['index.html'].read_bytes())==z['b18_index_sha256'])
 rnow=b.read(BASE_D/'remote-current-b18.json');req(rnow['deployment']==z['current_b18_deployment'] and rnow['files']=={k:b.S(v.read_bytes()) for k,v in c.items() if k not in b.EXCLUDED})
 stamp=dict(x,candidate_source=z['b18_source'],index_sha256=b.H(c['index.html'].read_bytes()))
 b.render(stamp);req(not (BASE_D/'candidate-b17.json').exists());(BASE_D/'candidate.json').rename(BASE_D/'candidate-b17.json')
 b.put(BASE_D/'candidate.json',{'manifest':b.canonical(c),'index':stamp['index_sha256'],'wire':b.wire(c)})
 shutil.rmtree(old);new.rename(old);shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(BASE_D/'b18-cache',ignore_errors=True)
 print('EZ_B18_GEOMETRY_LOCAL exact413=1 wire409=1 tutorial107=1 exact_independent_digest4=1 prior_votes_transferred=0 historical_B6=1 production=0',flush=True)

def prove_b19(src,x,z):
 labels={'b19-candidate-'+suffix for suffix in ('path','head','clean','ssh','headers')}
 req(len(labels)==5 and not(labels & b.PHASES));b.PHASES.update(labels)
 a=z['b18_source'];v=z['b19_source'];b.checkrepo(src,v,'b19-candidate')
 paths={'src/assets/styles/components/_winter-snow.scss':('12','0','style'),'src/components/common/WinterCardSnow.vue':('11','6','snow'),'src/views/layout/MainBoard.vue':('20','0','board')}
 req(b.git(src,'show','-s','--format=%P',v)==a and b.git(src,'merge-base',a,v)==a)
 req(b.git(src,'rev-parse',a+'^{tree}')==z['b19_parent_tree'] and b.git(src,'rev-parse',v+'^{tree}')==z['b19_tree'])
 req(b.git(src,'diff','--name-status','--no-renames',a,v).splitlines()==['M\t'+k for k in sorted(paths)])
 stats=b.git(src,'diff','--numstat','--no-renames',a,v)
 req(stats.splitlines()==['\t'.join((p[0],p[1],k)) for k,p in sorted(paths.items())] and b.H(stats.encode())==z['b19_hop_numstat_sha256'])
 u=b.git(src,'diff','--numstat','--no-renames',x['snowbank_source'],v)
 req(len(u.splitlines())==12 and b.H(u.encode())==z['b19_union_numstat_sha256'] and b.git(src,'rev-list','--count',x['snowbank_source']+'..'+v)=='20' and b.git(src,'rev-list','--count',x['previous_source']+'..'+v)=='32')
 for k,p in paths.items():
  req(b.git(src,'rev-parse',a+':'+k)==z['b19_old_'+p[2]+'_blob'] and b.git(src,'rev-parse',v+':'+k)==z['b19_new_'+p[2]+'_blob'] and z['b19_old_'+p[2]+'_blob']!=z['b19_new_'+p[2]+'_blob'])
 import tempfile
 with tempfile.TemporaryDirectory(prefix='b19-reverse-',dir=BASE_D) as tmp:
  env=dict(b.envsafe());env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v);opts=('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,v);patch=idx(*opts);req(bool(patch) and b.H(patch)==z['b19_patch_sha256'])
  for k,p in paths.items():req(b.H(idx(*opts,'--',k))==z['b19_'+p[2]+'_patch_sha256'])
  idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',a))
 print('EZ_B19_GEOMETRY_SOURCE exact_direct=1 paths3=1 union12=1 reverse_index=1 production=0',flush=True)

def prepare_b19():
 prepare_b18()
 x=b.cfgread();z=b.read(BASE_D/'theme-extra.json');src=b.R/'.b19-candidate';prove_b19(src,x,z)
 old=BASE_P/'shop-period-after';new=BASE_P/'shop-period-b19-new'
 req(not new.exists());home=BASE_D/'b19-home';home.mkdir(mode=0o700);env=b.envsafe();env['HOME']=str(home);env['npm_config_cache']=str(BASE_D/'b19-cache')
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'b19-npm',src,env,480)
 b.capt(['npm','run','build','--','--outDir',str(new)],'b19-build',src,env,480)
 a=b.maps(old);c=b.maps(new)
 req(len(a)==len(c)==413 and {k for k in c if b.blocked(k)}==b.EXCLUDED and all(a[k].read_bytes()==c[k].read_bytes() for k in b.EXCLUDED))
 tuts=[k for k in c if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tuts)==107 and all(k in a and a[k].read_bytes()==c[k].read_bytes()==(src/'public'/k).read_bytes() for k in tuts))
 rows=[[k,b.H(v.read_bytes()),v.stat().st_size] for k,v in sorted(c.items())]
 req(b.wire(c)==z['b19_wire_sha256'] and b.H(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['b19_canonical_sha256'] and b.S(c['index.html'].read_bytes())==z['b19_index_sha1'] and b.H(c['index.html'].read_bytes())==z['b19_index_sha256'])
 stamp=dict(x,candidate_source=z['b19_source'],index_sha256=b.H(c['index.html'].read_bytes()))
 b.render(stamp);req(not (BASE_D/'candidate-b18.json').exists());(BASE_D/'candidate.json').rename(BASE_D/'candidate-b18.json')
 b.put(BASE_D/'candidate.json',{'manifest':b.canonical(c),'index':stamp['index_sha256'],'wire':b.wire(c)})
 shutil.rmtree(old);new.rename(old);shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(BASE_D/'b19-cache',ignore_errors=True)
 print('EZ_B19_GEOMETRY_LOCAL exact413=1 wire409=1 tutorial107=1 exact_independent_digest4=1 prior_votes_transferred=0 candidate_local_B19=1 fixed_B18_historical_comparator=1 production=0',flush=True)

def prove_b20(src,x,z):
 labels={'b20-candidate-'+suffix for suffix in ('path','head','clean','ssh','headers')}
 req(len(labels)==5 and not(labels & b.PHASES));b.PHASES.update(labels)
 a=z['b19_source'];v=z['b20_source'];b.checkrepo(src,v,'b20-candidate')
 paths={'src/views/layout/MainBoard.vue':('2','2','board')}
 req(b.git(src,'show','-s','--format=%P',v)==a and b.git(src,'merge-base',a,v)==a)
 req(b.git(src,'rev-parse',a+'^{tree}')==z['b20_parent_tree'] and b.git(src,'rev-parse',v+'^{tree}')==z['b20_tree'])
 req(b.git(src,'diff','--name-status','--no-renames',a,v).splitlines()==['M\t'+k for k in sorted(paths)])
 stats=b.git(src,'diff','--numstat','--no-renames',a,v)
 req(stats.splitlines()==['\t'.join((p[0],p[1],k)) for k,p in sorted(paths.items())] and b.H(stats.encode())==z['b20_hop_numstat_sha256'])
 u=b.git(src,'diff','--numstat','--no-renames',x['snowbank_source'],v)
 req(len(u.splitlines())==12 and b.H(u.encode())==z['b20_union_numstat_sha256'] and b.git(src,'rev-list','--count',x['snowbank_source']+'..'+v)=='21' and b.git(src,'rev-list','--count',x['previous_source']+'..'+v)=='33')
 for k,p in paths.items():
  req(b.git(src,'rev-parse',a+':'+k)==z['b20_old_'+p[2]+'_blob'] and b.git(src,'rev-parse',v+':'+k)==z['b20_new_'+p[2]+'_blob'] and z['b20_old_'+p[2]+'_blob']!=z['b20_new_'+p[2]+'_blob'])
 import tempfile
 with tempfile.TemporaryDirectory(prefix='b20-reverse-',dir=BASE_D) as tmp:
  env=dict(b.envsafe());env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v);opts=('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,v);patch=idx(*opts);req(bool(patch) and b.H(patch)==z['b20_patch_sha256'])
  req(b.H(idx(*opts,'--','src/views/layout/MainBoard.vue'))==z['b20_patch_sha256'])
  idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',a))
 print('EZ_B20_GEOMETRY_SOURCE exact_direct=1 paths1=1 union12=1 reverse_index=1 production=0',flush=True)


def prepare():
 prepare_b19()
 x=b.cfgread();z=b.read(BASE_D/'theme-extra.json');src=b.R/'.b20-candidate';prove_b20(src,x,z)
 old=BASE_P/'shop-period-after';new=BASE_P/'shop-period-b20-new'
 req(not new.exists());home=BASE_D/'b20-home';home.mkdir(mode=0o700);env=b.envsafe();env['HOME']=str(home);env['npm_config_cache']=str(BASE_D/'b20-cache')
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'b20-npm',src,env,480)
 b.capt(['npm','run','build','--','--outDir',str(new)],'b20-build',src,env,480)
 a=b.maps(old);c=b.maps(new)
 req(len(a)==len(c)==413 and {k for k in c if b.blocked(k)}==b.EXCLUDED and all(a[k].read_bytes()==c[k].read_bytes() for k in b.EXCLUDED))
 tuts=[k for k in c if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tuts)==107 and all(k in a and a[k].read_bytes()==c[k].read_bytes()==(src/'public'/k).read_bytes() for k in tuts))
 rows=[[k,b.H(v.read_bytes()),v.stat().st_size] for k,v in sorted(c.items())]
 req(b.wire(c)==z['b20_wire_sha256'] and b.H(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['b20_canonical_sha256'] and b.S(c['index.html'].read_bytes())==z['b20_index_sha1'] and b.H(c['index.html'].read_bytes())==z['b20_index_sha256'])
 stamp=dict(x,candidate_source=z['b20_source'],index_sha256=b.H(c['index.html'].read_bytes()))
 b.render(stamp);req(not (BASE_D/'candidate-b19.json').exists());(BASE_D/'candidate.json').rename(BASE_D/'candidate-b19.json')
 b.put(BASE_D/'candidate.json',{'manifest':b.canonical(c),'index':stamp['index_sha256'],'wire':b.wire(c)})
 shutil.rmtree(old);new.rename(old);shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(BASE_D/'b20-cache',ignore_errors=True)
 print('EZ_B20_GEOMETRY_LOCAL exact413=1 wire409=1 tutorial107=1 exact_independent_digest4=1 prior_votes_transferred=0 candidate_local_B20=1 fixed_B18_historical_comparator=1 production=0',flush=True)

# Read already-produced host diagnostics only after native measurement terminates.
# No new scheduler calls, browser hooks, product warmup or witness changes.
def project_existing_host(p):
 import math
 if not p.is_file() or p.is_symlink() or p.stat().st_size>8*1024*1024:
  print('EZ_WK_HOST_PROJECTION_UNAVAILABLE reason=missing_or_size observational_only=1',flush=True);return
 lines=p.read_text(errors='replace').splitlines()
 def emit(kind,v):print('EZ_WK_HOST_'+kind+' '+json.dumps(dict(v,observational_only=True,strict_gate_vote=False),separators=(',',':'),sort_keys=True,allow_nan=False),flush=True)
 def exact(v,keys):req(type(v)is dict and set(v)==set(keys.split()));return v
 def num(v,limit=10**18):req(type(v) in (int,float) and math.isfinite(v) and 0<=v<=limit);return v
 def uint(v,limit=10**18):req(type(v)is int);return num(v,limit)
 def nums(v,keys,limit=10**18):return {k:num(x,limit) for k,x in exact(v,keys).items()}
 def tagged(tag):
  return [json.loads(l[len(tag)+1:],object_pairs_hook=b.uniq) for l in lines if l.startswith(tag+' ')]
 def host_ready():
  heads=tagged('HARK_HOST_READY');samples=tagged('HARK_HOST_READY_SAMPLE')
  req(1<=len(heads)<=2 and len(samples)<=18)
  for q in heads+samples:
   req(q.get('scope')=='geometry' and q.get('lane')=='candidate' and q.get('mode')==b.MODE);num(q.get('elapsed_s'),120)
  x=exact(heads[0],'scope lane mode elapsed_s result fixed_wait_s interval_s max_s threshold consecutive')
  req(x['result']=='begin' and (x['fixed_wait_s'],x['interval_s'],x['max_s'],x['consecutive'])==(30,5,90,3) and x['threshold']=={'cpu':10,'io':5,'memory':0.1})
  rows=[]
  for i,q in enumerate(samples,1):
   exact(q,'scope lane mode elapsed_s ordinal interval_s delta_us stall_pct avg10 throttle_delta valid streak')
   req(q['ordinal']==i and type(q['valid'])is bool);uint(q['streak'],18)
   rows.append({'ordinal':i,'interval_s':num(q['interval_s'],120),'stall_pct':nums(q['stall_pct'],'cpu io memory',100),'avg10':nums(q['avg10'],'cpu io memory',100),'throttle_delta':nums(q['throttle_delta'],'nr_throttled throttled_usec'),'valid':q['valid'],'streak':q['streak']});nums(q['delta_us'],'cpu io memory')
  terminal='incomplete'
  if len(heads)==2:
   v=heads[1];terminal=v.get('result')
   if terminal=='pass':exact(v,'scope lane mode elapsed_s result samples streak prebrowser');req(v['samples']==len(rows) and v['streak']==3 and v['prebrowser']==1)
   else:
    exact(v,'scope lane mode elapsed_s result reason');req(terminal=='fail' and v['reason'] in ('deadline','metric_unavailable','metric_nonmonotonic','deadline_no_ready_streak'));terminal=v['reason']
  emit('READY',{'available':True,'terminal':terminal,'rows':rows,'clock':'host_monotonic_relative_not_page'})
 def snapshots():
  rows=[]
  for q in tagged('HARK_GEOMETRY_HOST_SNAPSHOT'):
   exact(q,'lane mode engine phase cpu_count load memory_kb cgroup_cpu cpu_pressure memory_pressure io_pressure process_count')
   req(q['lane']=='candidate' and q['mode']==b.MODE and q['engine']==b.ENGINE and q['phase'] in ('before-container','after-container') and q['phase'] not in [v['phase'] for v in rows])
   req(type(q['load'])is list and len(q['load'])==3)
   def optmap(v,keys):
    req(type(v)is dict and set(v)<=set(keys.split()));return {k:num(x) for k,x in v.items()}
   rows.append({'phase':q['phase'],'cpu_count':uint(q['cpu_count'],4096),'load':[num(v,100000) for v in q['load']],'memory_kb':optmap(q['memory_kb'],'MemTotal MemAvailable SwapFree'),'cgroup_cpu':optmap(q['cgroup_cpu'],'usage_usec nr_periods nr_throttled throttled_usec'),'pressure':{k:optmap(q[k+'_pressure'],'avg10 avg60 avg300 total') for k in ('cpu','io','memory')},'process_count':uint(q['process_count'],1000000)})
  req(bool(rows) and [v['phase'] for v in rows]==['before-container','after-container'][:len(rows)])
  emit('SNAPSHOTS',{'available':True,'complete':len(rows)==2,'rows':rows,'clock':'snapshot_order_only_not_page'})
 def aggregates():
  name='hark-full-aggregate-observer.py';f=b.R/'ci'/name;template=S/'ci/full-templates'/(name+'.template')
  req(f.is_file() and not f.is_symlink() and template.is_file() and not template.is_symlink() and f.read_bytes()==template.read_bytes())
  spec=importlib.util.spec_from_file_location('exact_host_projector',f);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  d={}
  for l in lines:
   if l.startswith(('HARK_FULL_AGGREGATE_SAMPLE ','HARK_FULL_AGGREGATE_STATUS ')):req(m.project(l,d,'geometry_'+b.ENGINE+'_candidate_'+('reduced' if b.MODE=='cold-reduced' else 'normal')))
  rows=d.get('aggregate_scheduler_samples',[]);status=d.get('aggregate_scheduler_status')
  req(bool(rows) or status is not None)
  # The pinned projector has already validated every field and closed schema.
  # Numeric aggregate values remain nullable: no missing value becomes zero.
  def summarize(vals,delta=False):
   present=[num(v) for v in vals if v is not None];return {'available_count':len(present),'max':max(present) if present else None,'sum_delta':sum(present) if delta and present else None}
  def get(d,*keys):
   for k in keys:
    if d is None:return None
    d=d[k]
   return d
  fields={}
  for scope,kind,keys in [('host','runqueue',('procs_running','procs_blocked')),('host','cpu_ticks_delta',('user','nice','system','idle','iowait','irq','softirq','steal')),('container','cpu_delta',('usage_usec','user_usec','system_usec','nr_periods','nr_throttled','throttled_usec'))]:
   for k in keys:fields[scope+'_'+k]=summarize([get(q[scope],kind,k) for q in rows],kind!='runqueue')
  for scope in ('host','container'):
   for kind in ('cpu','io','memory'):
    for pressure in ('some','full'):
     for key in ('avg10','delta_us'):
      vals=[]
      for q in rows:
       z=get(q[scope],'pressure',kind)
       vals.append(z[pressure][key] if z is not None and pressure in z else None)
      fields[scope+'_'+kind+'_'+pressure+'_'+key]=summarize(vals,key=='delta_us')
  fields['host_context_switches_delta']=summarize([get(q['host'],'context_switches_delta') for q in rows],True)
  req(len(rows)<=110)
  emit('AGGREGATE',{'available':True,'recorded_samples':len(rows),'status':status,'fields':fields,'clock':'host_monotonic_aggregate_not_page','page_clock_domain_verified':False})
 for label,fn in [('ready',host_ready),('snapshots',snapshots),('aggregate',aggregates)]:
  if label=='ready' and b.ENGINE=='chromium':
   emit('UNAVAILABLE',{'available':False,'category':label,'reason':'original_not_applicable'});continue
  try:fn()
  except Exception:emit('UNAVAILABLE',{'available':False,'category':label,'reason':'absent_or_closed_schema'})
# Outer-shell diagnostics only. No modifications to the original native function,
# browser witness, commands, timeouts, predicates, fixture or product.
STAGES=('admission','image','node-version','fixture-paths','old-proof','candidate-proof','fixture-digest','adapters','node-parse','mount-staging','prewarm','host-quiescence','before-snapshot','container','observer-finalize','after-snapshot','receipt','cleanup','original-verdict')
RANGES=((2,8),(9,10),(11,12),(13,14),(15,21),(22,23),(24,24),(25,30),(31,31),(32,37),(41,41),(42,42),(44,44),(49,54),(55,59),(60,60),(61,61),(62,62),(64,65))
def render_stage_observer():
 x=b.cfgread();z=b.read(BASE_D/'theme-extra.json')
 x=dict(x,candidate_source=z['b20_source'],index_sha256=z['b20_index_sha256'])
 repl={'GEOMETRY_OLD_DIST':x['geometry_old_dist'],'GEOMETRY_OLD_SOURCE':x['geometry_old_source'],'GEOMETRY_OLD_SOURCE_SHORT':x['geometry_old_source'][:8],'CANDIDATE_SOURCE':x['candidate_source'],'CANDIDATE_SOURCE_SHORT':x['candidate_source'][:8],'GEOMETRY_OLD_INDEX':x['geometry_old_index'],'GEOMETRY_OLD_MANIFEST':x['geometry_old_manifest'],'GEOMETRY_OLD_WIRE':x['geometry_old_wire'],'CANDIDATE_INDEX':x['index_sha256'],'PROOF_REF':x['proof_ref'],'HISTORICAL_FIXTURE':x['historical_ref'],'HISTORICAL_FIXTURE_SHA256':x['historical_fixture_sha256']}
 n='hark-date-geometry-candidate-oci.sh'
 template=S/'ci/full-templates'/(n+'.template')
 p=b.R/'ci'/n
 req(template.is_file() and not template.is_symlink() and p.is_file() and not p.is_symlink())
 original=template.read_text()
 for k in set(re.findall(r'@@([A-Z0-9_]+)@@',original)):
  req(k in repl);original=original.replace('@@'+k+'@@',repl[k])
 req(p.read_text()==original and original.endswith('\n'))
 lines=original.splitlines(keepends=True);req(len(lines)==65)
 starts={a:k for k,(a,v) in zip(STAGES,RANGES)}
 ends={v:k for k,(a,v) in zip(STAGES,RANGES)}
 req(len(starts)==len(ends)==len(STAGES))
 # Never use external processes or change shell error/exit behavior. All markers
 # are built-in printf, and container/receipt preserve the existing rc variable.
 out=[];inserted=[]
 for i,line in enumerate(lines,1):
  if i in starts:
   k=starts[i];inserted.append(len(out));out.append("printf 'EZ_WK_OUTER_STAGE "+k+" begin\\n'\n")
  out.append(line)
  if i in ends:
   k=ends[i];inserted.append(len(out))
   if k in ('container','receipt'):
    out.append("printf 'EZ_WK_OUTER_STAGE "+k+" end %s\\n' \"$rc\"\n")
   else:out.append("printf 'EZ_WK_OUTER_STAGE "+k+" end 0\\n'\n")
 req(''.join(v for i,v in enumerate(out) if i not in set(inserted))==original and len(inserted)==2*len(STAGES))
 p.write_text(''.join(out));p.chmod(0o600)
 print('EZ_WK_OUTER_OBSERVER original_reversible=1 stage_count='+str(len(STAGES))+' diagnostic_vote=0 production=0',flush=True)
def project_stage_observer(p):
 # Capture file is private and retained only until original workflow cleanup.
 # No unknown content, paths, or raw output can cross this projection.
 if not p.is_file() or p.is_symlink() or p.stat().st_size>8*1024*1024:
  print('EZ_WK_OUTER_UNAVAILABLE reason=missing_or_size diagnostic_vote=0',flush=True);return
 expected=[(k,v) for k in STAGES for v in ('begin','end')]
 rows=[]
 for line in p.read_text(errors='replace').splitlines():
  if not line.startswith('EZ_WK_OUTER_STAGE '):continue
  m=re.fullmatch(r'EZ_WK_OUTER_STAGE ([a-z-]+) (begin|end)(?: ([0-9]{1,3}))?',line)
  req(m is not None and len(rows)<len(expected))
  k,v,rc=m.groups();req((k,v)==expected[len(rows)] and ((v=='begin' and rc is None) or (v=='end' and rc is not None and 0<=int(rc)<=255 and (k in ('container','receipt') or rc=='0'))))
  rows.append((k,v,None if rc is None else int(rc)))
 for k,v,rc in rows:
  print('EZ_WK_OUTER_PHASE stage='+k+' state='+v+(' rc='+str(rc) if rc is not None else '')+' diagnostic_vote=0',flush=True)
 nxt=expected[len(rows)] if len(rows)<len(expected) else ('complete','complete')
 print('EZ_WK_OUTER_SUMMARY markers='+str(len(rows))+' next_stage='+nxt[0]+' next_state='+nxt[1]+' diagnostic_vote=0 production=0',flush=True)

def project_lifecycle(p):
 import math
 if not p.is_file() or p.is_symlink() or p.stat().st_size>8*1024*1024:
  print('EZ_B13_LIFECYCLE_UNAVAILABLE reason=missing_or_size diagnostic_vote=0',flush=True);return False
 phases=('stage','cold','seed','transition-frame','transition-result','route-reentry','cleanup-reentry','lifecycle-reentry-1','lifecycle-reentry-2','listener-lifecycle','arm-pass','diagnostic-only')
 known={'aligned','deadline','bad_transition_start','setup_deadline','identity_or_art','missing_real_cancel','missing_real_end','redacted-enum','other'}
 counts={k:0 for k in phases};records=[];failure=None
 def number(v):return type(v) in (int,float) and math.isfinite(v) and abs(v)<=10**9
 def selected(q,keys):return {k:q[k] for k in keys if k in q and (type(q[k])is bool or number(q[k]))}
 for l in p.read_text(errors='replace').splitlines():
  if l.startswith('HARK_GEOMETRY_CONTROL result=fail'):
   m=re.fullmatch(r'HARK_GEOMETRY_CONTROL result=fail stage=([a-z-]{1,32}) kind=(cold|assertion|other)',l)
   req(m is not None and m[1] in ('launch','sterile-global','sterile-profile','open','admission','cold','controlled','diagnostic-cold-failed','route-reentry','listener-lifecycle','other') and failure is None)
   failure={'stage':m[1],'kind':m[2]}
  if not l.startswith('HARK_GEOMETRY_REGRESSION '):continue
  q=json.loads(l.split(' ',1)[1],object_pairs_hook=b.uniq);phase=q.get('phase');req(phase in phases and q.get('lane')=='candidate' and q.get('engine')==b.ENGINE and q.get('mode')==b.MODE)
  counts[phase]+=1;req(sum(counts.values())<=2000)
  if phase=='transition-frame':continue
  row={'phase':phase};row.update(selected(q,('passed','ready','readyMs','readyFrames','frames','stable','firstReady','maxStale','cancel','sawIntermediate','reverse','release','oldDetached','newCard','restored','errors','controlled','routeReentry','coldPassed','gateMs','consecutive','tolerance','maxCenterError','maxCenterWidthError','maxCenterShadowWidthError')))
  if phase=='stage':
   req(q.get('step') in ('launch','sterile-global','sterile-profile','open') and q.get('state') in ('begin','pass'));row.update(step=q['step'],state=q['state'])
  if phase=='transition-result':
   req(q.get('kind') in known);row['kind']=q['kind'];ev=q.get('events');req(type(ev)is list and len(ev)<=2000)
   req(all(type(x)is dict and x.get('kind') in ('transitionrun','transitionstart','transitionend','transitioncancel','redacted-enum') for x in ev));row['event_counts']={k:sum(x['kind']==k for x in ev) for k in ('transitionrun','transitionstart','transitionend','transitioncancel','redacted-enum')}
  if phase=='listener-lifecycle':
   pairs=q.get('pairs');rows=q.get('rows');req(type(pairs)is list and len(pairs)<=2 and type(rows)is list and len(rows)<=128)
   row['pair_count']=len(pairs);row['active_pair_count']=sum(type(x)is dict and x.get('active') is True for x in pairs)
   req(all(type(x)is dict and x.get('kind') in ('add','remove','redacted-enum') for x in rows));row['listener_counts']={k:sum(x['kind']==k for x in rows) for k in ('add','remove','redacted-enum')}
  records.append(row);req(len(records)<=64)
 print('EZ_B13_LIFECYCLE_PHASES '+json.dumps({'counts':counts,'records':records,'failure':failure,'diagnostic_vote':0,'strict_vote':0},separators=(',',':'),sort_keys=True,allow_nan=False),flush=True)
 return bool(records)

def apply_b14_candidate_portal():
 req(b.LANE=='candidate')
 src=C/'ci/review/theme-wk-cold/b14-candidate-portal.py';dst=b.R/'ci'/src.name
 req(src.is_file() and not src.is_symlink() and not dst.exists());shutil.copyfile(src,dst);dst.chmod(0o600)
 shell=b.R/'ci/hark-date-geometry-candidate-oci.sh';s=shell.read_text()
 anchor='python3 ci/hark-geometry-regression-adapt.py "$work/runner.cjs" ci/hark-geometry-regression-tail-webkit-split.cjs'
 insert='\npython3 -I -B ci/b14-candidate-portal.py "$work/runner.cjs"'
 req(s.count(anchor)==1 and insert not in s)
 patched=s.replace(anchor,anchor+insert,1)
 req(patched.replace(insert,'',1)==s);shell.write_text(patched);shell.chmod(0o600)
 print('EZ_B14_CANDIDATE_PORTAL desktop_parent_offsetParent_exact=1 old_unchanged=1 original_clocks=1 production=0',flush=True)
def apply_b15_wk_shm():
 req(b.LANE=='candidate' and b.ENGINE in ('webkit','chromium'))
 shell=b.R/'ci/hark-date-geometry-candidate-oci.sh'
 req(shell.is_file() and not shell.is_symlink())
 s=shell.read_bytes()
 anchor=b'--ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g'
 replacement=anchor.replace(b'--shm-size 1g',b'--shm-size 2g')
 req(s.count(anchor)==1 and replacement not in s)
 if b.ENGINE=='webkit':
  patched=s.replace(anchor,replacement,1)
  req(len(patched)==len(s) and patched.count(replacement)==1 and patched.replace(replacement,anchor,1)==s)
  shell.write_bytes(patched);shell.chmod(0o600)
def apply_b18_gtk_headed():
 req((b.LANE,b.ENGINE,b.MODE)==('candidate','webkit','cold-reduced'))
 shell=b.R/'ci/hark-date-geometry-candidate-oci.sh'
 req(shell.is_file() and not shell.is_symlink())
 s=shell.read_text()
 patches=[
  ('node --check "$work/runner.cjs"', 'python3 -I -B -c \'import sys;from pathlib import Path;p=Path(sys.argv[1]);s=p.read_bytes();a=b\'"\'"\'launch=()=>({chromium,webkit})[which].launch()\'"\'"\';z=b\'"\'"\'launch=()=>({chromium,webkit})[which].launch({headless:false})\'"\'"\';assert s.count(a)==1 and z not in s;t=s.replace(a,z,1);assert t.replace(z,a,1)==s;p.write_bytes(t)\' "$work/runner.cjs"\nnode --check "$work/runner.cjs"'),
  ('--signal=KILL 95 /hark/node /hark-run/runner.cjs', '--signal=KILL 95 /bin/bash -ec \'set -euo pipefail\n[[ -x /usr/bin/Xvfb && -x /usr/bin/xauth && -x /usr/bin/xvfb-run ]]\n[[ -x /ms-playwright/webkit-2215/pw_run.sh && -x /ms-playwright/webkit-2215/minibrowser-gtk/MiniBrowser ]]\n[[ "$(sha256sum /ms-playwright/webkit-2215/pw_run.sh | cut -d" " -f1)" == a85baad3d8c07173ac387a59b41500c382b21ed692afe0964d29aac247ccc63b ]]\n[[ -z "${DISPLAY:-}" && -z "${WAYLAND_DISPLAY:-}" ]]\nexport GDK_BACKEND=x11\nexec /usr/bin/xvfb-run -n 91 -s \'"\'"\'-screen 0 1920x1080x24 -nolisten tcp\'"\'"\' /bin/bash -ec \'"\'"\'[[ "$DISPLAY" == :91 && "$GDK_BACKEND" == x11 ]]; printf "%s\\n" "EZ_B18_NATIVE_GTK_RUNTIME capability=1 display=x11 revision=2215"; exec /hark/node /hark-run/runner.cjs\'"\'"\'\n\''),
  ('  rm -rf -- "$io";rm -f -- "$raw";arms=$((arms+1));if ((rc));then failed=$((failed+1));fi', '  if [[ "$(grep -Fxc \'EZ_B18_NATIVE_GTK_RUNTIME capability=1 display=x11 revision=2215\' "$raw" || true)" == 1 ]];then printf \'EZ_B18_GTK_RUNTIME proved=1 backend=gtk-x11 revision=2215\\n\';else rc=79;printf \'EZ_B18_GTK_RUNTIME proved=0 reason=capability_or_display_unavailable\\n\';fi\n  rm -rf -- "$io";rm -f -- "$raw";arms=$((arms+1));if ((rc));then failed=$((failed+1));fi'),
 ]
 p=s
 for a,z in patches:
  req(p.count(a)==1 and z not in p);p=p.replace(a,z,1)
 q=p
 for a,z in reversed(patches):
  req(q.count(z)==1);q=q.replace(z,a,1)
 req(q==s)
 shell.write_text(p);shell.chmod(0o600)
 print('EZ_B18_GTK_CONTROL exact_inverse=1 same_oci=1 original_witness_predicates=1 separate_infra_prewarm_unchanged=1 production=0',flush=True)
def apply_b18_receipt_observer():
 req((b.LANE,b.ENGINE,b.MODE)==('candidate','webkit','cold-reduced'))
 src=HERE/'receipt-observer.py';dst=b.R/'ci'/src.name
 req(src.is_file() and not src.is_symlink() and not dst.exists())
 readsha(src,'77febd82129b8ffb216bb47ebb836be09d9a9d804b684fa75edc5201042938de')
 shutil.copyfile(src,dst);dst.chmod(0o600)
 p=b.R/'ci/hark-date-geometry-candidate-oci.sh';req(p.is_file() and not p.is_symlink())
 s=p.read_text()
 a='python3 ci/hark-geometry-regression-receipt-webkit-split.py "$raw" "$HARK_GEOMETRY_ENGINE" "$lane" "$mode" "$rc"'
 z=a.replace('python3 ci/','python3 ci/receipt-observer.py ci/',1)
 req(s.count(a)==1 and z not in s)
 t=s.replace(a,z,1);req(t.replace(z,a,1)==s)
 p.write_text(t);p.chmod(0o600)
 print('EZ_B18_RECEIPT_OBSERVER_CONTROL exact_inverse=1 original_predicates_immutable=1 postmeasure_only=1 production=0',flush=True)
def project_receipt_observer(p):
 req(p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024*1024)
 ids={4,5,8,11,15,17,22,33,34,35,37,38,39,40,42,43,46,47,49,51,53,54,55,57,58,59,61,62,65,66,67,69,77,79,80,82,83,85,87,88,90,96,97,98,99,102,103,104,105,106,107,108,111,113,117,121,122,123}
 rows=[l for l in p.read_text(errors='replace').splitlines() if l.startswith('EZ_B18_RECEIPT_OBSERVER ')]
 req(len(rows)==1)
 m=re.fullmatch(r'EZ_B18_RECEIPT_OBSERVER kind=(assertion|admission|identity|other|pass) id=([0-9]{1,3})',rows[0])
 req(m is not None)
 k,i=m.groups();i=int(i)
 req((k=='assertion' and i in ids|{0}) or (k!='assertion' and i==0))
 print('EZ_B18_RECEIPT_CLOSED kind='+k+' id='+str(i)+' original_predicates_unchanged=1 observation_vote=0',flush=True)
def native():
 public_reference();b.C=S;render_stage_observer();apply_b14_candidate_portal();apply_b15_wk_shm()
 gtk=(b.ENGINE,b.MODE)==('webkit','cold-reduced')
 if gtk:apply_b18_gtk_headed();apply_b18_receipt_observer()
 try:b.native()
 finally:
  print('EZ_B18_SHM_ENV requested_gib='+('2' if b.ENGINE=='webkit' else '1')+' actual_usage=unmeasured prewarm_unchanged=1 old_unchanged=1 observational_only=1 strict_gate_vote=0',flush=True)
  if gtk:
   try:
    p=BASE_D/'native.log';req(p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024*1024)
    rows=p.read_text(errors='replace').splitlines()
    good=rows.count('EZ_B18_GTK_RUNTIME proved=1 backend=gtk-x11 revision=2215')
    bad=rows.count('EZ_B18_GTK_RUNTIME proved=0 reason=capability_or_display_unavailable')
    print('EZ_B18_GTK_ACTUAL backend_proved='+str(int(good==1 and bad==0))+' original_gate_unchanged=1',flush=True)
   except Exception:print('EZ_B18_GTK_ACTUAL backend_proved=0 evidence_unavailable=1',flush=True)
  for fn in (project_existing_host,project_stage_observer,project_lifecycle)+((project_receipt_observer,) if gtk else ()):
   try:fn(BASE_D/'native.log')
   except Exception:print('EZ_B14_POSTMEASURE_UNAVAILABLE reason=closed_schema observational_only=1 strict_gate_vote=0',flush=True)
 b.put(BASE_D/'theme-native.json',{'strict_original':True})
def final():
 public_reference();remote_split()
 p=BASE_D/'theme-native.json';ok=p.is_file() and not p.is_symlink() and b.read(p)=={'strict_original':True}
 print('EZ_B20_GEOMETRY_FINAL strict_vote='+str(int(ok))+' prior_red_preserved=1 candidate_local=1 historical_B6=1 fixed_B18=1 prior_votes_transferred=0 production=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);req(ARM=='strict');{'admit':admit,'remote':remote,'prepare':prepare,'native':native,'final':final}[sys.argv[1]]()
 except Exception as e:
  print('EZ_THEME_COLD_FAIL stage='+sys.argv[1]+' class='+type(e).__name__+' strict_vote=0 production=0',flush=True);sys.exit(78)
