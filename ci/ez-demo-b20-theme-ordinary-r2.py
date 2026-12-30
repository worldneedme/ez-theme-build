"""B20 original six native theme arms; historical B18 fixed and B19/B20 protected stages."""
import importlib.util,os,sys,re,json,shutil,base64,urllib.request,urllib.parse,urllib.error,time,hashlib,subprocess
from pathlib import Path
def module(name,file):
 spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(file))
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
w=module('theme17','ez-demo-b17-theme-ordinary-r1.py');v=w.v;p=w.p;s=w.s;r=w.r;u=w.u;t=w.t;b=w.b;n=w.n;old=w.old;engine=w.engine;req=w.req;proof=s.proof;kind=s.kind;theme=s.theme
g=module('map18','ez-b18-theme-map-r1.py');g19=module('map19','ez-b19-theme-map-r1.py');g19.W=b.W/'b19-map';g19.INPUT=b.P/'exact-map-b19-input.json';g20=module('map20','ez-b20-theme-map-r1.py');g20.W=b.W/'b20-map';g20.INPUT=b.P/'exact-map-b20-input.json'
MARKER='ci/ez-demo-b20-theme-ordinary-20261230-r2.request'
w.MARKER=w.g.MARKER=v.MARKER=v.g.MARKER=p.MARKER=p.g.MARKER=s.MARKER=s.g.MARKER=r.MARKER=u.MARKER=u.g.MARKER=t.MARKER=t.g.MARKER=t.z.MARKER=t.z.q.MARKER=t.z.p.MARKER=t.z.d.MARKER=n.MARKER=b.MARKER=g.MARKER=g19.MARKER=g20.MARKER=MARKER
extra=b.P/'b18-theme-extra.json';current_extra=b.P/'b18-theme-current-extra.json';current_receipt=b.P/'b18-theme-current-receipt.json';new_extra=b.P/'b19-theme-stage-extra.json';new_receipt=b.P/'b19-theme-stage-receipt.json';b20_extra=b.P/'b20-theme-stage-extra.json';b20_receipt=b.P/'b20-theme-stage-receipt.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b20-theme-ordinary-20261230-r2';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b20-theme-ordinary-20261230-r2.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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



b.admit_actual_run=u.g.admit_actual_run=s.g.admit_actual_run=p.g.admit_actual_run=v.g.admit_actual_run=w.g.admit_actual_run=g.admit_actual_run=g19.admit_actual_run=g20.admit_actual_run=admit_actual_run
def prior_diagnostic(p,suffix,jobs,marker):
 # Exact existing Theme prior predicates, plus bounded HTTP outcome classification only.
 req(set(p)=={'run_id','control','trigger'} and type(p['run_id'])is int and p['run_id']>0 and g.dig(p['control'],40) and g.dig(p['trigger'],40))
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(resource,phase):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+resource,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-theme-b14'})
  try:
   with op.open(q,timeout=15) as r:
    raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
  except urllib.error.HTTPError as e:
   # Never emit URL, headers, body or exception text. Only safe numeric rate fields.
   req(re.fullmatch(r'ez-[a-z0-9-]+',suffix) and phase in {'run','jobs','unique','compare','marker'})
   remaining=e.headers.get('X-RateLimit-Remaining','') if e.headers else '';retry=e.headers.get('Retry-After','') if e.headers else ''
   remaining=remaining if re.fullmatch(r'[0-9]{1,10}',remaining) else 'unavailable';retry=retry if re.fullmatch(r'[0-9]{1,10}',retry) else 'unavailable'
   print('EZ_THEME_PROVENANCE_HTTP proof='+suffix+' phase='+phase+' status='+str(int(e.code))+' remaining='+remaining+' retry_seconds='+retry+' no_values=1',flush=True)
   raise
 rid=str(p['run_id']);run=get('/actions/runs/'+rid,'run');path='.github/workflows/'+suffix+'.yml';branch='ci/'+suffix
 req(run['head_sha']==p['trigger'] and run['event']=='push' and run['run_attempt']==1 and run['status']=='completed' and run['conclusion']==('success' if all(v=='success' for v in jobs.values()) else 'failure') and run['path'] in (path,path+'@refs/heads/'+branch))
 j=get('/actions/runs/'+rid+'/jobs?filter=latest&per_page=100','jobs');req(j['total_count']==len(jobs) and {v['name']:v['conclusion'] for v in j['jobs']}==jobs)
 one=get('/actions/runs?head_sha='+p['trigger']+'&per_page=100','unique');req(one['total_count']==1 and one['workflow_runs'][0]['id']==p['run_id'])
 cmp=get('/compare/'+p['control']+'...'+p['trigger'],'compare');req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==branch+'.request')
 req(base64.b64decode(get('/contents/'+branch+'.request?ref='+p['trigger'],'marker')['content'])==marker)
 print('EZ_THEME_PROVENANCE_OK proof='+suffix+' no_values=1',flush=True)
s.prior=prior_diagnostic
BASE_SCOPE_KEYS=frozenset(["accumulation_blob","alias","approved_control","approved_trigger","b10_actual_run","b10_actual_trigger","b10_candidate_source","b10_canonical_sha256","b10_hop_numstat_sha256","b10_index_sha1","b10_index_sha256","b10_new_reset_blob","b10_old_reset_blob","b10_union_numstat_sha256","b10_wire_sha256","b11_actual_run","b11_actual_trigger","b11_canonical_sha256","b11_hop_numstat_sha256","b11_index_sha1","b11_index_sha256","b11_new_fixture_blob","b11_new_index_blob","b11_new_landing_blob","b11_new_pointer_blob","b11_new_scene_blob","b11_old_fixture_blob","b11_old_index_blob","b11_old_landing_blob","b11_old_pointer_blob","b11_old_scene_blob","b11_source","b11_union_numstat_sha256","b11_wire_sha256","b12_actual_run","b12_actual_trigger","b12_canonical_sha256","b12_hop_numstat_sha256","b12_index_sha1","b12_index_sha256","b12_new_toast_blob","b12_old_toast_blob","b12_source","b12_union_numstat_sha256","b12_wire_sha256","b13_expected","b13_map_provenance","b13_route_provenance","b14_expected","b14_map_provenance","b14_theme_provenance","b15_expected","b15_map_provenance","b15_padding_provenance","b15_theme_provenance","b16_expected","b16_map_provenance","b16_padding_provenance","b16_theme_provenance","b17_expected","b17_map_provenance","b17_theme_provenance","b17_transition_provenance","b18_expected","b18_map_provenance","b19_expected","b19_map_provenance","b20_expected","b20_map_provenance","b8_canonical_sha256","b8_index_sha1","b8_index_sha256","b8_wire_sha256","before_evidence_ch","before_evidence_wk","before_receipt_ch","before_receipt_wk","before_run","cabin_sha256","candidate_fixed_deployment","candidate_index_sha1","candidate_index_sha256","candidate_parent","candidate_source","candidate_stage_deployment","candidate_wire_sha256","clock_numstat_sha256","component_blob","continuity_wire_sha256","css_blob","current_b18","fresh_b18_expected","fresh_b18_map_provenance","historical_fixture_sha256","historical_ref","hop_numstat_sha256","intermediate_accumulation_blob","intermediate_source","legacy_date_codec_blob","legacy_date_fixture_blob","nonce","old_cabin_sha256","ordinary_fixture_harness_sha256","ordinary_popup_capability_run","ordinary_popup_capability_trigger","packing_numstat_sha256","packing_source","pointer_blob","pre_clock_accumulation_blob","pre_clock_union_numstat_sha256","pre_deadline_accumulation_blob","pre_deadline_union_numstat_sha256","pre_shorttap_pointer_blob","previous_deployment","previous_index_sha1","previous_index_sha256","previous_source","previous_stage_deployment","prior_b10_six_run","prior_b10_six_trigger","prior_b12_map_failed_run","prior_b12_map_failed_trigger","prior_b13_theme_six_run","prior_b13_theme_six_trigger","prior_b18_fresh_theme","prior_b19_fresh_theme","prior_b19_theme_r1_admission","prior_b8_run","prior_b8_trigger","prior_continuity_run","prior_continuity_trigger","prior_desktop_post_run","prior_desktop_post_trigger","prior_exit_diag_run","prior_exit_diag_trigger","prior_native_run","prior_native_trigger","prior_ordinary_r2_run","prior_ordinary_r2_trigger","prior_ordinary_r3_run","prior_ordinary_r3_trigger","prior_ordinary_r4_run","prior_ordinary_r4_trigger","prior_ordinary_r5_run","prior_ordinary_r5_trigger","prior_ordinary_r6_run","prior_ordinary_r6_trigger","prior_ordinary_r7_run","prior_ordinary_r7_trigger","prior_ordinary_r8_run","prior_ordinary_r8_trigger","prior_ordinary_run","prior_ordinary_trigger","prior_shed_diag_run","prior_shed_diag_trigger","prior_status_diag_run","prior_status_diag_trigger","prior_target_run","prior_target_trigger","prior_theme_diag_run","prior_theme_diag_trigger","prior_toast_full_run","prior_toast_full_trigger","prior_toast_lifecycle_run","prior_toast_lifecycle_trigger","project","project_name","proof_ref","protected_b19","protected_b20","reduced_candidate_source","reduced_hop_numstat_sha256","reduced_new_blob","reduced_union_numstat_sha256","response_numstat_sha256","response_source","scene_blob","shorttap_numstat_sha256","shorttap_pointer_blob","shorttap_source","source_repository","team","theme_candidate_source","theme_hop_numstat_sha256","theme_new_blob","theme_old_blob","theme_union_numstat_sha256","toast_app_new_blob","toast_app_old_blob","toast_candidate_source","toast_canonical_sha256","toast_compiled_token1","toast_compiled_token2","toast_hop_numstat_sha256","toast_index_sha1","toast_index_sha256","toast_union_numstat_sha256","toast_view_new_blob","toast_view_old_blob","toast_wire_sha256","union_numstat_sha256"])
MAP_SCOPE_KEYS=frozenset(["b13_map","b14_map","b15_map","b16_map","b17_map","b18_map","b19_map","b20_map"])
def admit_split():
 # Two independently bounded transport parts; exact logical 209-key scope restored before private access.
 req(len(BASE_SCOPE_KEYS)==201 and len(MAP_SCOPE_KEYS)==8 and not BASE_SCOPE_KEYS&MAP_SCOPE_KEYS)
 def part(name,keys):
  raw=os.environ.pop(name);req(len(raw.encode('utf-8'))<=47000)
  p=json.loads(raw,object_pairs_hook=b.unique);req(type(p)is dict and set(p)=={'scope','scope_sha256'} and type(p['scope'])is dict and set(p['scope'])==keys and g20.dig(p['scope_sha256'],64))
  return p['scope'],p['scope_sha256']
 left,h1=part('INPUT_BASE_JSON',BASE_SCOPE_KEYS);right,h2=part('INPUT_MAP_JSON',MAP_SCOPE_KEYS)
 req(h1==h2 and not set(left)&set(right))
 x={**left,**right};req(len(x)==209 and set(x)==BASE_SCOPE_KEYS|MAP_SCOPE_KEYS)
 raw=json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii');req(g20.h(raw)==h1)
 os.environ['INPUT_JSON']=raw.decode('ascii')
 print('EZ_B20_THEME_SCOPE_SPLIT_CLOSED parts=2 base201=1 map8=1 exact209=1 canonical_sha256=1 no_values=1',flush=True)
 admit()
def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique);m=x.pop('b18_map');expected=x.pop('b18_expected');prov=x.pop('b18_map_provenance');prev=x.pop('b17_theme_provenance');diag=x.pop('b17_transition_provenance');fresh=x.pop('fresh_b18_map_provenance');fresh_expected=x.pop('fresh_b18_expected');current=x.pop('current_b18');m19=x.pop('b19_map');e19=x.pop('b19_expected');p19=x.pop('b19_map_provenance');prior19=x.pop('prior_b18_fresh_theme');stage19=x.pop('protected_b19');red19=x.pop('prior_b19_theme_r1_admission');m20=x.pop('b20_map');e20=x.pop('b20_expected');p20=x.pop('b20_map_provenance');prior20=x.pop('prior_b19_fresh_theme');stage20=x.pop('protected_b20')
 req(m20['source_repository']==x['source_repository'] and m20['approved_control']==x['approved_control'] and m20['approved_trigger']==x['approved_trigger'] and m20['candidate_parent']==m19['candidate_source'] and m20['chain'][:-1]==m19['chain'] and m20['prior_b19_digests']==e19 and m20['prior_b19_map']==p19 and m20['prior_b18_map']==prov and m20['prior_b18_fresh_map']==fresh and m20['prior_b18_digests']==expected and m20['prior_b19_r1_failure']==m19['prior_b19_r1_failure'])
 req(set(e20)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and (e20['canonical_count'],e20['wire_count'])==(413,409) and all(g20.dig(e20[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')))
 s.prior(p20,'ez-b20-exact-compiled-map-20261230-r1',{'compile_a':'success','compile_b':'success','verdict':'success'},b'run\n')
 s.prior(prior20,'ez-demo-b19-theme-ordinary-20261230-r2',{'native_ch':'success','native_wk':'success','verdict':'success'},b'operation=one-shot-demo-preview\n')
 req(set(stage20)=={'deployment','immutable_host','stage_provenance'} and re.fullmatch(r'dpl_[A-Za-z0-9]+',stage20['deployment']) and re.fullmatch(r'[a-z0-9-]+\.vercel\.app',stage20['immutable_host']) and stage20['deployment'] not in {stage19['deployment'],current['deployment'],x['candidate_stage_deployment'],x['candidate_fixed_deployment'],x['previous_stage_deployment'],x['previous_deployment']} and stage20['immutable_host'] not in {stage19['immutable_host'],current['immutable_host'],x['alias']})
 stage20_prov=stage20.pop('stage_provenance')
 s.prior(stage20_prov,'ez-b20-fixed-demo-stage-20261230-r1',{'stage':'success'},b'run\n')
 stage20['source']=m20['candidate_source'];stage20['expected']=e20;stage20['release']=g.h((g.h((stage20_prov['control']+stage20_prov['trigger']).encode())+str(stage20_prov['run_id'])).encode())
 for k in ('deployment','immutable_host','source','release'):print('::add-mask::'+stage20[k],flush=True)
 for k in ('canonical','wire','index1','index2'):print('::add-mask::'+e20[k],flush=True)
 s.prior(red19,'ez-demo-b19-theme-ordinary-20261230-r1',{'native_ch':'failure','native_wk':'failure','verdict':'failure'},b'operation=one-shot-demo-preview\n')
 req(m19['source_repository']==x['source_repository'] and m19['approved_control']==x['approved_control'] and m19['approved_trigger']==x['approved_trigger'] and m19['candidate_parent']==m['candidate_source'] and m19['chain'][:-1]==m['chain'] and m19['prior_b18_digests']==expected and m19['prior_b18_map']==prov and m19['prior_b18_fresh_map']==fresh)
 req(set(e19)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and (e19['canonical_count'],e19['wire_count'])==(413,409) and all(g19.dig(e19[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')))
 s.prior(p19,'ez-b19-exact-compiled-map-20261230-r2',{'compile_a':'success','compile_b':'success','verdict':'success'},b'run\n')
 s.prior(prior19,'ez-demo-b18-theme-ordinary-20261230-r2',{'native_ch':'success','native_wk':'success','verdict':'success'},b'operation=one-shot-demo-preview\n')
 req(set(stage19)=={'deployment','immutable_host','stage_provenance'} and re.fullmatch(r'dpl_[A-Za-z0-9]+',stage19['deployment']) and re.fullmatch(r'[a-z0-9-]+\.vercel\.app',stage19['immutable_host']) and stage19['deployment'] not in {current['deployment'],x['candidate_stage_deployment'],x['candidate_fixed_deployment'],x['previous_stage_deployment'],x['previous_deployment']} and stage19['immutable_host'] not in {current['immutable_host'],x['alias']})
 stage19_prov=stage19.pop('stage_provenance')
 s.prior(stage19_prov,'ez-b19-fixed-demo-stage-20261230-r1',{'stage':'success'},b'run\n')
 stage19['source']=m19['candidate_source'];stage19['expected']=e19;stage19['release']=g.h((g.h((stage19_prov['control']+stage19_prov['trigger']).encode())+str(stage19_prov['run_id'])).encode())
 for k in ('deployment','immutable_host','source','release'):print('::add-mask::'+stage19[k],flush=True)
 for k in ('canonical','wire','index1','index2'):print('::add-mask::'+e19[k],flush=True)
 req(fresh_expected==expected and set(current)=={'deployment','immutable_host','stage_provenance'} and type(current['deployment'])is str and re.fullmatch(r'dpl_[A-Za-z0-9]+',current['deployment']) and type(current['immutable_host'])is str and re.fullmatch(r'[a-z0-9-]+\.vercel\.app',current['immutable_host']))
 req(current['deployment'] not in {x['candidate_stage_deployment'],x['candidate_fixed_deployment'],x['previous_stage_deployment'],x['previous_deployment']} and current['immutable_host']!=x['alias'])
 stage_prov=current.pop('stage_provenance');s.prior(stage_prov,'ez-b18-fixed-demo-stage-20261230-r1',{'stage':'success'},b'operation=one-shot-demo-preview\n')
 current['source']=m['candidate_source'];current['expected']=fresh_expected;current['release']=g.h((g.h((stage_prov['control']+stage_prov['trigger']).encode())+str(stage_prov['run_id'])).encode())
 for k in ('deployment','immutable_host','source','release'):print('::add-mask::'+current[k],flush=True)
 req(set(expected)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and (expected['canonical_count'],expected['wire_count'])==(413,409) and all(g.dig(expected[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')))
 req(m['approved_control']==x['approved_control'] and m['approved_trigger']==x['approved_trigger'] and m['source_repository']==x['source_repository'] and m['candidate_parent']==x['b17_map']['candidate_source'] and m['prior_b17_digests']==x['b17_expected'] and m['prior_b17_map']==x['b17_map_provenance'] and m['chain'][:-2]==x['b17_map']['chain'])
 s.prior(prov,'ez-b18-exact-compiled-map-20261230-r1',{'compile_a':'success','compile_b':'success','verdict':'success'},b'run\n')
 s.prior(fresh,'ez-b18-fresh-dual-map-20261230-r1',{'compile_a':'success','compile_b':'success','verdict':'success'},b'operation=one-shot-demo-preview\n')
 s.prior(prev,'ez-demo-b17-theme-ordinary-20261230-r1',{'native_ch':'success','native_wk':'failure','verdict':'failure'},b'operation=one-shot-demo-preview\n')
 s.prior(diag,'ez-demo-b17-theme-transition-diagnostic-20261230-r1',{'native_wk':'failure','verdict':'failure'},b'operation=one-shot-demo-preview\n')
 for k in ('canonical','wire','index1','index2'):print('::add-mask::'+expected[k],flush=True)
 os.environ['INPUT_JSON']=b.canon(x);w.admit()
 os.environ['INPUT_JSON']=b.canon(m);g.LANE='compile_a' if engine=='chromium' else 'compile_b';g.admit();n.put(extra,expected);n.put(current_extra,current)
 os.environ['INPUT_JSON']=b.canon(m19);g19.LANE='compile_a' if engine=='chromium' else 'compile_b';g19.admit();n.put(new_extra,stage19)
 os.environ['INPUT_JSON']=b.canon(m20);g20.LANE='compile_a' if engine=='chromium' else 'compile_b';g20.admit();n.put(b20_extra,stage20)
def remote():
 x=n.read(b.cfg);z=n.read(n.extra);current=n.read(current_extra);stage19=n.read(new_extra);stage20=n.read(b20_extra);tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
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
 p=call('/v9/projects/'+x['project']);req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and (p.get('ssoProtection')or{}).get('deploymentType')=='all_except_custom_domains')
 stage=dep(z['previous_stage_deployment'],z['previous_stage_deployment']);req(stage.get('target') in (None,'preview'))
 meta=stage.get('meta')or{};req(meta.get('ezDirectSource')==x['previous_source'] and meta.get('ezDirectIndex')==z['previous_index_sha256'] and re.fullmatch('[a-f0-9]{64}',meta.get('ezDirectWire','')))
 dep(x['previous_deployment'],x['previous_deployment'])
 actual=files(z['previous_stage_deployment'],z['previous_index_sha1']);req(actual==files(x['previous_deployment'],z['previous_index_sha1']))
 candidate=dep(z['candidate_stage_deployment'],z['candidate_stage_deployment']);req(candidate.get('target') in (None,'preview') and not candidate.get('alias'))
 cm=candidate.get('meta')or{};req(cm.get('ezDirectSource')==x['candidate_source'] and cm.get('ezDirectIndex')==z['candidate_index_sha256'] and cm.get('ezDirectWire')==z['candidate_wire_sha256'])
 candidate_files=files(z['candidate_stage_deployment'],z['candidate_index_sha1'])
 # Historical B6 stage and fixed deployments remain immutable; read the old exact index directly.
 dep(z['candidate_fixed_deployment'],z['candidate_fixed_deployment'])
 req(candidate_files==files(z['candidate_fixed_deployment'],z['candidate_index_sha1']))
 old_response=call('/v8/deployments/'+z['candidate_fixed_deployment']+'/files/'+z['candidate_index_sha1'])
 req(isinstance(old_response,dict) and isinstance(old_response.get('data'),str) and len(old_response['data'])<=131072)
 old_index=base64.b64decode(old_response['data'],validate=True)
 req(hashlib.sha1(old_index).hexdigest()==z['candidate_index_sha1'] and b.h(old_index)==z['candidate_index_sha256'])
 # B18 current alias is independent of both historical baseline pairs.
 expected=current['expected']
 cs=dep(current['deployment'],current['deployment']);req(cs.get('target') in (None,'preview') and cs.get('url')==current['immutable_host'])
 dep(current['immutable_host'],current['deployment'])
 dm=cs.get('meta')or{};req(dm.get('ezDirectSource')==current['source'] and dm.get('ezDirectIndex')==expected['index2'] and dm.get('ezDirectWire')==expected['wire'] and dm.get('ezDirectRelease')==current['release'])
 current_files=files(current['deployment'],expected['index1'])
 dep(x['alias'],current['deployment'])
 for suffix in ('/','/?clearance_native='+str(time.time_ns())):
  r=urllib.request.Request('https://'+x['alias']+suffix,headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'ez-season-proof'},method='GET')
  with op.open(r,timeout=30) as a:
   data=a.read(1048577);req(a.status==200 and len(data)==6407 and b.h(data)==expected['index2'] and hashlib.sha1(data).hexdigest()==expected['index1'])
 dep(x['alias'],current['deployment'])
 current_v={'wire':expected['wire'],'index':expected['index2'],'files':current_files,'current_fixed_verified':True}
 if current_receipt.exists():req(n.read(current_receipt)==current_v)
 else:n.put(current_receipt,current_v)
 v={'wire':meta['ezDirectWire'],'index':meta['ezDirectIndex'],'files':actual,'candidate_files':candidate_files,'candidate_fixed_verified':True}
 if n.receipt.exists():req(n.read(n.receipt)==v)
 else:n.put(n.receipt,v)
 # B19 protected stage is independent of the B18 fixed public alias.
 e19=stage19['expected'];ds=dep(stage19['deployment'],stage19['deployment']);req(ds.get('target') is None and ds.get('url')==stage19['immutable_host'] and not ds.get('alias'))
 dep(stage19['immutable_host'],stage19['deployment'])
 aliases=call('/v2/deployments/'+stage19['deployment']+'/aliases');req(isinstance(aliases,dict) and aliases.get('aliases')==[])
 m19=ds.get('meta')or{};req(m19.get('ezDirectSource')==stage19['source'] and m19.get('ezDirectIndex')==e19['index2'] and m19.get('ezDirectWire')==e19['wire'] and m19.get('ezDirectRelease')==stage19['release'])
 f19=files(stage19['deployment'],e19['index1'])
 r19=call('/v8/deployments/'+stage19['deployment']+'/files/'+e19['index1']);req(isinstance(r19,dict) and isinstance(r19.get('data'),str) and len(r19['data'])<=131072)
 index19=base64.b64decode(r19['data'],validate=True);req(hashlib.sha1(index19).hexdigest()==e19['index1'] and b.h(index19)==e19['index2'])
 v19={'wire':e19['wire'],'index':e19['index2'],'files':f19,'protected_stage_verified':True}
 if new_receipt.exists():req(n.read(new_receipt)==v19)
 else:n.put(new_receipt,v19)
 dep(x['alias'],current['deployment'])
 # New B20 protected stage, distinct from prior protected B19 and current B18 alias.
 e20=stage20['expected'];ds20=dep(stage20['deployment'],stage20['deployment']);req(ds20.get('target') is None and ds20.get('url')==stage20['immutable_host'] and not ds20.get('alias'))
 dep(stage20['immutable_host'],stage20['deployment'])
 aliases20=call('/v2/deployments/'+stage20['deployment']+'/aliases');req(isinstance(aliases20,dict) and aliases20.get('aliases')==[])
 m20=ds20.get('meta')or{};req(m20.get('ezDirectSource')==stage20['source'] and m20.get('ezDirectIndex')==e20['index2'] and m20.get('ezDirectWire')==e20['wire'] and m20.get('ezDirectRelease')==stage20['release'])
 f20=files(stage20['deployment'],e20['index1'])
 r20=call('/v8/deployments/'+stage20['deployment']+'/files/'+e20['index1']);req(isinstance(r20,dict) and isinstance(r20.get('data'),str) and len(r20['data'])<=131072)
 index20=base64.b64decode(r20['data'],validate=True);req(hashlib.sha1(index20).hexdigest()==e20['index1'] and b.h(index20)==e20['index2'])
 v20={'wire':e20['wire'],'index':e20['index2'],'files':f20,'protected_stage_verified':True}
 if b20_receipt.exists():req(n.read(b20_receipt)==v20)
 else:n.put(b20_receipt,v20)
 dep(x['alias'],current['deployment'])
 print('EZ_B20_THEME_STAGE_REMOTE pass protected_b20_exact409=1 raw_index_exact=1 alias_empty=1 prior_b19_protected_unchanged=1 current_b18_unchanged=1 readonly=1 no_values=1 production=0',flush=True)
 print('EZ_B19_THEME_STAGE_REMOTE pass protected_b19_exact409=1 raw_index_exact=1 alias_empty=1 current_b18_unchanged=1 readonly=1 no_values=1 production=0',flush=True)
 print('EZ_B18_THEME_REMOTE pass readonly=1 original_immutable_equal409=1 tutorials107=1 historical_b6_fixed_equal409=1 historical_b6_raw_index_exact=1 current_b18_remote409=1 current_b18_public_index_exact=1 alias_readonly=1 no_values=1 production=0',flush=True)
def prepare():
 # Original fixture/B12 baseline only; fresh B18 exact map/source proof.
 t.prepare();x=g.read();expected=n.read(extra);g.source_proof(x)
 dest=b.P/'exact-map-b18-after-wire';actual,excluded=g.build(b.W/'b18-source',dest,x['candidate_source'],'candidate')
 req(actual==expected and {row[0] for row in excluded}==g.EXCLUDE and len(excluded)==4)
 for k,digest,size in excluded:
  raw=g.git(b.W/'b18-before','show',x['candidate_parent']+':public/'+k,raw=True);req(len(raw)==size and g.h(raw)==digest)
 previous=b.P/'theme-b18-old-b12-wire';req(not previous.exists());b.wire.rename(previous);dest.rename(b.wire)
 verify_b18()
 # B18 bytes remain historical/current evidence, never transferred as B19 votes.
 m19=g19.read();e19=n.read(new_extra)['expected'];req(g19.source_proof(m19))
 d19=b.P/'exact-map-b19-after-wire';actual19,excluded19=g19.build(g19.W/'source',d19,m19['candidate_source'],'theme-b19')
 req(actual19==e19 and {row[0] for row in excluded19}==g19.EXCLUDE and len(excluded19)==4)
 for k,digest,size in excluded19:
  raw=g19.git(g19.W/'before','show',m19['candidate_parent']+':public/'+k,raw=True);req(len(raw)==size and g19.h(raw)==digest)
 p18=b.P/'theme-b19-prior-b18-wire';req(not p18.exists());b.wire.rename(p18);d19.rename(b.wire)
 verify_b19()
 # Prior B19 build closes its immutable protected stage; new B20 is the only native vote.
 m20=g20.read();e20=n.read(b20_extra)['expected'];req(g20.source_proof(m20))
 d20=b.P/'exact-map-b20-after-wire';actual20,excluded20=g20.build(g20.W/'source',d20,m20['candidate_source'],'theme-b20')
 req(actual20==e20 and {row[0] for row in excluded20}==g20.EXCLUDE and len(excluded20)==4)
 for k,digest,size in excluded20:
  raw=g20.git(g20.W/'before','show',m20['candidate_parent']+':public/'+k,raw=True);req(len(raw)==size and g20.h(raw)==digest)
 p19=b.P/'theme-b20-prior-b19-wire';req(not p19.exists());b.wire.rename(p19);d20.rename(b.wire)
 verify()
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('b20_theme_exact=1\n')
 print('EZ_B20_THEME_BYTES exact_expected4=1 canonical413=1 wire409=1 tutorials107=1 source_inverse=1 prior_map_closed=1 candidate_local_bytes=1 protected_b20_uid409_exact=1 protected_b19_uid409_exact=1 current_b18_uid409_exact=1 no_values=1 production=0',flush=True)
def verify_b18():
 x=n.read(extra);files=g.files(b.wire);rows=[[k,g.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(files.items())];req(len(rows)==409 and g.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==x['wire'])
 raw=files['index.html'].read_bytes();req(hashlib.sha1(raw).hexdigest()==x['index1'] and g.h(raw)==x['index2'])
 req({k:hashlib.sha1(v.read_bytes()).hexdigest() for k,v in files.items()}==n.read(current_receipt)['files'])
def verify_b19():
 x=n.read(new_extra)['expected'];files=g19.files(b.wire);rows=[[k,g19.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(files.items())];req(len(rows)==409 and g19.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==x['wire'])
 raw=files['index.html'].read_bytes();req(hashlib.sha1(raw).hexdigest()==x['index1'] and g19.h(raw)==x['index2'])
 req({k:hashlib.sha1(v.read_bytes()).hexdigest() for k,v in files.items()}==n.read(new_receipt)['files'])
def verify():
 x=n.read(b20_extra)['expected'];files=g20.files(b.wire);rows=[[k,g20.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(files.items())];req(len(rows)==409 and g20.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==x['wire'])
 raw=files['index.html'].read_bytes();req(hashlib.sha1(raw).hexdigest()==x['index1'] and g20.h(raw)==x['index2'])
 req({k:hashlib.sha1(v.read_bytes()).hexdigest() for k,v in files.items()}==n.read(b20_receipt)['files'])
def witness():s.witness()
def run():
 w.verify=verify
 w.run()
if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit_split,'remote':remote,'prepare':prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except urllib.error.HTTPError as e:
  rem=e.headers.get('X-RateLimit-Remaining','') if e.headers else '';rem=rem if re.fullmatch(r'[0-9]{1,10}',rem) else 'unavailable'
  print('EZ_THEME_HTTP_BLOCK stage='+sys.argv[1]+' status='+str(int(e.code))+' remaining='+rem+' no_values=1 production=0',flush=True);sys.exit(78)
 except Exception as e:print('EZ_B20_THEME_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
