import json,math,os,re,sys,hashlib,subprocess,shutil,urllib.request,urllib.parse,urllib.error
from pathlib import Path
P=Path(os.environ['RUNNER_TEMP']); W=Path(os.environ['GITHUB_WORKSPACE']); C=W/'control'; R=W/'runtime'; D=P/'ez-geometry-private'; cfg=D/'config.json'; remote=D/'remote.json'
FIELDS='source_repository candidate_source snowbank_source v3_initial_source v3_css_source v3_shorttap_source v3_response_source v3_shared_source v3_deadline_hop_numstat_sha256 v3_deadline_union_numstat_sha256 v3_deadline_accum_blob v3_shed_hop_numstat_sha256 v3_shed_union_numstat_sha256 v3_shed_accum_blob v3_initial_accum_blob v3_style_blob v3_hop_numstat_sha256 v3_union_numstat_sha256 v3_shorttap_hop_numstat_sha256 v3_final_union_numstat_sha256 v3_response_hop_numstat_sha256 v3_response_union_numstat_sha256 v3_css_pointer_blob v3_shorttap_pointer_blob v3_pointer_blob v3_snow_blob v3_accum_blob v3_scene_blob a4_source a4_scene_blob a4_snow_blob a4_style_blob final_scene_blob final_style_blob a1_source merged_source a1_blob candidate_parent merge_base prior_source previous_source geometry_old_source geometry_old_dist geometry_old_manifest geometry_old_index geometry_old_wire proof_ref historical_ref historical_fixture_sha256 project_name project team alias stage_deployment deployment index_sha1 index_sha256 fixed_index_sha1 fixed_index_sha256 baseline_deployment baseline_stage_deployment baseline_index_sha1 baseline_index_sha256 baseline_wire_sha256 stage_wire_sha256 approved_control approved_trigger'.split()
MARKER='ci/ez-demo-direct-geometry-snowcap-v3-b6-geometry-20261229-r8.request'
BRANCH='refs/heads/ci/ez-demo-direct-geometry-snowcap-v3-b6-geometry-20261229-r8'
EXCLUDED={'Wxqq123/pass.php','theme/Wxqq123/password.php','theme/metron/img/tutorial.tar.gz','theme/metron/img/tutorial/img.zip'}
CHANGES=sorted(['index.html','public/landing01.html','public/seasonal-pointer-20261210-demo-overlap-r7.js','src/assets/winter-paper/B-cabin.webp','src/components/common/WinterCardSnow.vue','src/components/common/winterPaperScene.js','src/views/dashboard/Dashboard.vue','src/views/dashboard/noticeTactileRelease.js','src/views/docs/DocDetail.vue','src/views/layout/MainBoard.vue','src/views/shop/Shop.vue'])
FINAL=['src/components/common/WinterCardSnow.vue','src/views/dashboard/Dashboard.vue','src/views/dashboard/noticeTactileRelease.js','src/views/layout/MainBoard.vue','src/views/shop/Shop.vue']
SEASONAL=['src/assets/winter-paper/B-cabin.webp','src/components/common/winterPaperScene.js']
MERGED=sorted(FINAL+SEASONAL)
SCSS='src/assets/styles/components/_winter-snow.scss'; SCENE='src/components/common/winterPaperScene.js'; SNOW='src/components/common/WinterCardSnow.vue'
A4_DELTA=sorted([SCSS,SCENE,SNOW]); SNOWBANK_DELTA=sorted([SCSS,SCENE])
POINTER='public/seasonal-pointer-20261210-demo-overlap-r7.js'; ACCUM='src/components/common/WinterSnowAccumulation.vue'; V3_INITIAL_DELTA=sorted([POINTER,SNOW,ACCUM,SCENE]); V3_DELTA=sorted(V3_INITIAL_DELTA+[SCSS]); V3_HOP=sorted([SCSS,ACCUM])
LANE=os.environ.get('GEOMETRY_LANE',''); ENGINE=os.environ.get('GEOMETRY_ENGINE',''); MODE=os.environ.get('GEOMETRY_MODE','')
PHASES=set(["config","runtime-head","runtime-clean","render-templates","old-source-stamp","old-build-stamp","oldproof","old-map-stamps","old-map-count","old-manifest","old-index","old-wire","historical-fixture","historical-fixture-copy","old-unused-candidate","history-depth","history-boundary","v3-final-parent","v3-shorttap-parent","v3-css-parent","v3-initial-parent","snowbank-parent","a4-ancestor","a4-commit-count","a4-no-merges","a1-parent","merged-parent","seasonal-parent","base-parent","initial-stats","css-hop-stats","css-hop-digest","v3-union-stats","v3-union-digest","shorttap-hop-stats","shorttap-hop-digest","shorttap-union-stats","shorttap-union-digest","response-hop-stats","response-hop-digest","response-union-stats","response-union-digest","v3-response-parent","shed-hop-stats","shed-hop-digest","shed-union-stats","shed-union-digest","shed-hop-ancestor","shed-hop-paths","shed-union-ancestor","shed-union-paths","response-accum","shed-final-accum","shed-template-exact","v3-shared-parent","deadline-hop-ancestor","deadline-hop-paths","deadline-hop-stats","deadline-hop-digest","deadline-union-ancestor","deadline-union-paths","deadline-union-stats","deadline-union-digest","deadline-final-accum","deadline-template-exact","shorttap-pointer","shorttap-snow","shorttap-accum","shorttap-scene","shorttap-style","css-pointer","css-snow","css-accum","css-scene","css-style","final-pointer","final-snow","final-accum","final-scene","final-style","initial-pointer","initial-snow","initial-accum","initial-scene","initial-style","accum-raw","style-block-count","template-script-prefix","no-style-block","stylesheet-raw","initial-style-prefix","global-style-prefix","style-declarations","snowbank-stats","snowbank-style","snowbank-scene","snowbank-snow","a4-stats","a4-style","a4-scene","a4-snow","a1-scene","a1-stats","node-version","npm-version","build-env","npm-install","npm-build","candidate-map","candidate-identity","pointer-bytes","stable-bytes","cabin-path","cabin-bytes","seasonal-entry","tutorial-count","tutorial-bytes","carousel-fixture","carousel-bytes","stage-byte-match","candidate-manifest","source-cleanup","prepare-complete","initial-delta-ancestor","initial-delta-paths","css-hop-ancestor","css-hop-paths","v3-union-ancestor","v3-union-paths","shorttap-hop-ancestor","shorttap-hop-paths","shorttap-union-ancestor","shorttap-union-paths","response-hop-ancestor","response-hop-paths","response-union-ancestor","response-union-paths","snowbank-delta-ancestor","snowbank-delta-paths","a4-delta-ancestor","a4-delta-paths","a1-delta-ancestor","a1-delta-paths","merged-delta-ancestor","merged-delta-paths","seasonal-delta-ancestor","seasonal-delta-paths","base-final-ancestor","base-final-paths","prior-final-ancestor","prior-final-paths","previous-final-ancestor","previous-final-paths","old-dist-path","old-dist-head","old-dist-clean","old-dist-ssh","old-dist-headers","proof-path","proof-head","proof-clean","proof-ssh","proof-headers","historic-path","historic-head","historic-clean","historic-ssh","historic-headers","candidate-path","candidate-head","candidate-clean","candidate-ssh","candidate-headers"])
PF='outside'
def req(x):
 if not x:
  f=sys._getframe(1);p=f.f_back
  if PF!='outside':print('EZ_PREFLIGHT_ASSERT_FAIL phase='+PF+' line='+str(f.f_lineno)+' caller='+str(p.f_lineno if p and p.f_code.co_filename==f.f_code.co_filename else 0)+' no_values=1',flush=True)
  raise RuntimeError()
def mark(x):
 global PF
 req(x in PHASES)
 PF=x
 print('EZ_PREFLIGHT_PHASE phase='+x+' result=enter no_values=1',flush=True)
def uniq(p):
 d={}
 for k,v in p:req(k not in d);d[k]=v
 return d
def J(x):return json.dumps(x,separators=(',',':'),ensure_ascii=True,sort_keys=True)
def H(b):return hashlib.sha256(b).hexdigest()
def S(b):return hashlib.sha1(b).hexdigest()
def git(p,*args):return subprocess.check_output(['git','-C',str(p),*args],stderr=subprocess.DEVNULL,text=True).strip()
def read(p):return json.loads(p.read_text(),object_pairs_hook=uniq)
def put(p,x):
 fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(J(x))
def cfgread():return read(cfg)
def masked(x):
 for v in x.values(): print('::add-mask::'+v,flush=True)
def maps(p):
 req(p.is_dir() and not p.is_symlink())
 a=list(p.rglob('*'));req(all(not x.is_symlink() and (x.is_file() or x.is_dir()) for x in a))
 z={x.relative_to(p).as_posix():x for x in a if x.is_file()}
 req(all(not any(ord(c)<32 for c in k) and '..' not in k.split('/') for k in z));return z
def blocked(k):return bool(re.search(r'(?:^|/)(?:\.env(?:\.[^/]*)?|\.git)(?:/|$)|\.(?:php|zip|rar|7z|tar\.gz|map)$',k,re.I))
def canonical(z):
 vals={k:H(v.read_bytes()) for k,v in z.items()}
 return H(''.join(v+'  ./'+k+'\n' for k,v in sorted(vals.items())).encode())
def wire(z):
 a=[[k,H(v.read_bytes()),v.stat().st_size] for k,v in sorted(z.items()) if k not in EXCLUDED]
 req(len(a)==409);return H(json.dumps(a,ensure_ascii=True,separators=(',',':')).encode('ascii'))
def checkrepo(p,ref,label):
 mark(label+'-path');req(p.is_dir() and not p.is_symlink())
 mark(label+'-head');req(git(p,'rev-parse','HEAD')==ref)
 mark(label+'-clean');req(not git(p,'status','--porcelain'))
 for name,a in [('ssh',('--get','core.sshCommand')),('headers',('--get-regexp',r'^http\..*\.extraheader$'))]:
  mark(label+'-'+name)
  q=subprocess.run(['git','-C',str(p),'config','--local',*a],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)
def envsafe():
 keys=set('PATH HOME LANG LC_ALL TZ CI GITHUB_ACTIONS RUNNER_ENVIRONMENT RUNNER_TEMP NODE_PATH GITHUB_RUN_ID GITHUB_RUN_ATTEMPT GITHUB_REPOSITORY GITHUB_WORKSPACE GITHUB_OUTPUT'.split())
 return {k:v for k,v in os.environ.items() if k in keys}
def capt(cmd,label,cwd=R,env=None,timeout=600,required=True):
 p=D/(label+'.log')
 with p.open('xb') as f:os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,cwd=cwd,env=env or envsafe(),stdout=f,stderr=subprocess.STDOUT,timeout=timeout).returncode
 print('EZ_GEOMETRY_STEP step='+label+' exit='+str(rc),flush=True)
 if required:req(rc==0)
 return p,rc
def admit():
 req((LANE,ENGINE,MODE) in [('candidate',e,m) for e in ('chromium','webkit') for m in ('normal','cold-reduced')])
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=uniq);req(set(x)==set(FIELDS) and all(type(v)is str for v in x.values()))
 for k,v in x.items():
  pat={'source_repository':r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+','project_name':r'[a-z0-9-]+','project':r'prj_[A-Za-z0-9]+','team':r'team_[A-Za-z0-9]+','alias':r'[a-z0-9-]+\.vercel\.app','stage_deployment':r'dpl_[A-Za-z0-9]+','deployment':r'dpl_[A-Za-z0-9]+','baseline_deployment':r'dpl_[A-Za-z0-9]+','baseline_stage_deployment':r'dpl_[A-Za-z0-9]+'}.get(k, r'[a-f0-9]{64}' if k in ('geometry_old_manifest','geometry_old_index','geometry_old_wire','historical_fixture_sha256','index_sha256','fixed_index_sha256','v3_hop_numstat_sha256','v3_union_numstat_sha256','v3_shorttap_hop_numstat_sha256','v3_final_union_numstat_sha256','v3_response_hop_numstat_sha256','v3_response_union_numstat_sha256','v3_shed_hop_numstat_sha256','v3_shed_union_numstat_sha256','v3_deadline_hop_numstat_sha256','v3_deadline_union_numstat_sha256','baseline_index_sha256','baseline_wire_sha256','stage_wire_sha256') else r'[a-f0-9]{40}')
  req(re.fullmatch(pat,v))
 masked(x)
 req(x['alias']==x['project_name']+'.vercel.app' and 'demo' in x['project_name'] and len({x['stage_deployment'],x['deployment'],x['baseline_deployment'],x['baseline_stage_deployment']})==4)
 req(x['index_sha1']==x['fixed_index_sha1'] and x['index_sha256']==x['fixed_index_sha256'] and x['baseline_index_sha1']!=x['index_sha1'] and x['baseline_index_sha256']!=x['index_sha256'] and x['baseline_wire_sha256']!=x['stage_wire_sha256'])
 e=read(Path(os.environ['GITHUB_EVENT_PATH']))
 req(os.environ['GITHUB_RUN_ATTEMPT']==os.environ['GITHUB_RUN_NUMBER']=='1' and os.environ['GITHUB_EVENT_NAME']=='push' and os.environ['RUNNER_ENVIRONMENT']=='github-hosted')
 req(os.environ['GITHUB_ACTOR']==os.environ['GITHUB_REPOSITORY_OWNER'] and os.environ['GITHUB_TRIGGERING_ACTOR']==os.environ['GITHUB_REPOSITORY_OWNER'])
 req(e['repository']['full_name']==os.environ['GITHUB_REPOSITORY'] and os.environ['GITHUB_REF']==BRANCH and e['before']==x['approved_control']==os.environ['APPROVED_CONTROL'] and not e['created'] and not e['forced'] and e['after']==x['approved_trigger']==os.environ['APPROVED_TRIGGER']==os.environ['GITHUB_SHA'])
 req(git(C,'rev-parse','HEAD')==x['approved_trigger'] and git(C,'show','-s','--format=%P','HEAD')==x['approved_control'])
 req(git(C,'diff','--name-status',x['approved_control'],'HEAD')=='A\t'+MARKER and (C/MARKER).read_bytes()==b'operation=one-shot-demo-geometry-readonly\n')
 D.mkdir(mode=0o700);put(cfg,x)
 print('EZ_GEOMETRY_ADMIT pass first_attempt=1 no_values=1 production=0',flush=True)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kw):return None
def remotecheck():
 x=cfgread();tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def call(path,tag):
  req(tag in ('project','stage','fixed','alias','stage-files','fixed-files','baseline-stage','baseline','baseline-stage-files','baseline-files'))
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
 dep(x['alias'],x['deployment'],'alias')
 dep(x['deployment'],x['deployment'],'fixed')
 prior_stage=dep(x['baseline_stage_deployment'],x['baseline_stage_deployment'],'baseline-stage');req(prior_stage.get('target') in (None,'preview'))
 prior_settings=prior_stage.get('projectSettings')
 if isinstance(prior_settings,dict) and 'outputDirectory' in prior_settings:req(prior_settings['outputDirectory']=='.')
 prior_meta=prior_stage.get('meta') or {};req(prior_meta.get('ezDirectSource')==x['snowbank_source'] and prior_meta.get('ezDirectIndex')==x['baseline_index_sha256'] and prior_meta.get('ezDirectWire')==x['baseline_wire_sha256'])
 dep(x['baseline_deployment'],x['baseline_deployment'],'baseline')
 a=files(x['stage_deployment'],'stage-files',x['index_sha1']);b=files(x['deployment'],'fixed-files',x['fixed_index_sha1'])
 c=files(x['baseline_stage_deployment'],'baseline-stage-files',x['baseline_index_sha1']);d=files(x['baseline_deployment'],'baseline-files',x['baseline_index_sha1'])
 req(a==b and c==d and a!=c);dep(x['alias'],x['deployment'],'alias')
 # Unauthenticated fixed public index GET; authorization only ever sent to API.
 import time
 q=urllib.request.Request('https://'+x['alias']+'/?geometry_ci='+str(time.time_ns()),headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'ez-demo-geometry-ci'},method='GET')
 try:
  with opener.open(q,timeout=30) as r:
   raw=r.read(1024*1024+1);req(r.status==200 and len(raw)<=1024*1024 and H(raw)==x['fixed_index_sha256'] and S(raw)==x['fixed_index_sha1'])
 except urllib.error.HTTPError as e:
  print('EZ_MERGED_REMOTE_HTTP stage=public-index status='+str(e.code)+' no_values=1',flush=True);raise
 v={'wire':meta['ezDirectWire'],'index':x['index_sha256'],'files':a,'fixed_files':b,'fixed_index':x['fixed_index_sha256'],'baseline_files':c,'baseline_index':x['baseline_index_sha256'],'baseline_wire':x['baseline_wire_sha256']}
 if remote.exists():req(read(remote)==v)
 else:put(remote,v)
 print('EZ_SNOWCAP_GEOMETRY_REMOTE pass stage_fixed_equal=409 snowbank_baseline_equal=409 alias_exact=1 index_exact=1 source_bound=1 no_values=1 production=0',flush=True)
def render(x):
 # No runner-private values in committed templates. Render in isolated checkout only.
 repl={'GEOMETRY_OLD_DIST':x['geometry_old_dist'],'GEOMETRY_OLD_SOURCE':x['geometry_old_source'],'GEOMETRY_OLD_SOURCE_SHORT':x['geometry_old_source'][:8],'CANDIDATE_SOURCE':x['candidate_source'],'CANDIDATE_SOURCE_SHORT':x['candidate_source'][:8],'GEOMETRY_OLD_INDEX':x['geometry_old_index'],'GEOMETRY_OLD_MANIFEST':x['geometry_old_manifest'],'GEOMETRY_OLD_WIRE':x['geometry_old_wire'],'CANDIDATE_INDEX':x['index_sha256'],'PROOF_REF':x['proof_ref'],'HISTORICAL_FIXTURE':x['historical_ref'],'HISTORICAL_FIXTURE_SHA256':x['historical_fixture_sha256']}
 names=['hark-date-geometry-candidate-oci.sh','hark-date-geometry-candidate-proof.py','hark-geometry-regression-oci-webkit-diagnostic.sh','hark-geometry-regression-receipt-webkit-split.py','hark-geometry-regression-tail-webkit-split.cjs','hark-geometry-host-snapshot.py','hark-full-aggregate-observer.py','hark-webkit-infra-prewarm-r4.sh','hark-webkit-infra-prewarm-r4.cjs']
 for n in names:
  f=C/'ci/full-templates'/(n+'.template');req(f.is_file() and not f.is_symlink());s=f.read_text()
  for k in set(re.findall(r'@@([A-Z0-9_]+)@@',s)):req(k in repl);s=s.replace('@@'+k+'@@',repl[k])
  p=R/'ci'/n;req(not p.is_symlink());p.write_text(s);p.chmod(0o600)
 # Candidate-only placement oracle; no product source or old witness changes.
 if LANE=='candidate':
  p=R/'ci/ez-demo-geometry-a1-placement.py';f=C/'ci/ez-demo-geometry-a1-placement.py';req(f.is_file() and not f.is_symlink() and not p.is_symlink());shutil.copyfile(f,p);p.chmod(0o600)
 # Exact old prior proof is inherited public code at control base, not a secret.
 for n in ('hark-geometry-prior-proof.py',):
  src=C/'ci'/n;dest=R/'ci'/n;req(src.is_file() and not src.is_symlink() and not dest.is_symlink());shutil.copyfile(src,dest)
def prepare():
 mark('config');x=cfgread();r=read(remote);old=R/'.geom-prior-dist/dist';historic=R/'.ez-period-historic';proof=R/'.geom-proof';src=R/'.ez-period-candidate'
 mark('runtime-head');req(git(R,'rev-parse','HEAD')=='ab5c09d7b85709d64a33d937cdacc6100909954f')
 mark('runtime-clean');req(not git(R,'status','--porcelain','--untracked-files=no'))
 for p,ref,label in [(old.parent,x['geometry_old_dist'],'old-dist'),(proof,x['proof_ref'],'proof'),(historic,x['historical_ref'],'historic')]:checkrepo(p,ref,label)
 mark('render-templates');render(x)
 mark('old-source-stamp');req((old/'SOURCE_COMMIT').read_text().strip()==x['geometry_old_source'])
 mark('old-build-stamp');req((old/'BUILD_RUN_ID').read_text().strip()=='51944505187')
 mark('oldproof');capt(['python3','ci/hark-geometry-prior-proof.py',str(old),str(proof/'FILE_SHA256SUMS'),'stamped'],'oldproof')
 mark('old-map-stamps');a=maps(old);req({'SOURCE_COMMIT','BUILD_RUN_ID','SMOKE_RESULT.txt'}.issubset(a))
 a={k:p for k,p in a.items() if k not in ('SOURCE_COMMIT','BUILD_RUN_ID','SMOKE_RESULT.txt')}
 mark('old-map-count');req(len(a)==413)
 mark('old-manifest');req(canonical(a)==x['geometry_old_manifest'])
 mark('old-index');req(H(a['index.html'].read_bytes())==x['geometry_old_index'])
 mark('old-wire');req(wire(a)==x['geometry_old_wire'])
 mark('historical-fixture');f=historic/'harness/notice-fixture.readonly';req(f.is_file() and not f.is_symlink() and H(f.read_bytes())==x['historical_fixture_sha256'])
 mark('historical-fixture-copy');dest=P/'notice-deploy-workflow.yml';req(not dest.exists());shutil.copyfile(f,dest);dest.chmod(0o600)
 if LANE=='old':
  mark('old-unused-candidate');req(not src.exists() and not (P/'shop-period-after').exists())
  print('EZ_GEOMETRY_PREPARE pass role=old exact=413 wire=409 production=0',flush=True);return
 checkrepo(src,x['candidate_source'],'candidate')
 mark('history-depth');req(git(src,'rev-list','--count',x['previous_source']+'..HEAD')=='18')
 mark('history-boundary');req(re.fullmatch('[a-f0-9]{40}',git(src,'rev-parse',x['previous_source']+'^')))
 mark('v3-final-parent');req(git(src,'show','-s','--format=%P','HEAD')==x['v3_shared_source'])
 mark('v3-shared-parent');req(git(src,'show','-s','--format=%P',x['v3_shared_source'])==x['v3_response_source'])
 mark('v3-response-parent');req(git(src,'show','-s','--format=%P',x['v3_response_source'])==x['v3_shorttap_source'])
 mark('v3-shorttap-parent');req(git(src,'show','-s','--format=%P',x['v3_shorttap_source'])==x['v3_css_source'])
 mark('v3-css-parent');req(git(src,'show','-s','--format=%P',x['v3_css_source'])==x['v3_initial_source'])
 mark('v3-initial-parent');req(git(src,'show','-s','--format=%P',x['v3_initial_source'])==x['snowbank_source'])
 mark('snowbank-parent');req(git(src,'show','-s','--format=%P',x['snowbank_source'])==x['a4_source'])
 mark('a4-ancestor');req(git(src,'merge-base',x['a4_source'],x['a1_source'])==x['a1_source'])
 mark('a4-commit-count');req(git(src,'rev-list','--count',x['a1_source']+'..'+x['a4_source'])=='4')
 mark('a4-no-merges');req(len(git(src,'rev-list','--merges',x['a1_source']+'..'+x['a4_source']))==0)
 mark('a1-parent');req(git(src,'show','-s','--format=%P',x['a1_source'])==x['merged_source'])
 mark('merged-parent');req(git(src,'show','-s','--format=%P',x['merged_source'])==x['candidate_parent'])
 mark('seasonal-parent');req(git(src,'show','-s','--format=%P',x['candidate_parent'])==x['merge_base'])
 mark('base-parent');req(git(src,'show','-s','--format=%P',x['merge_base'])==x['prior_source'])
 def delta(label,a,c,paths,added=()):
  mark(label+'-ancestor');req(git(src,'merge-base',a,c)==git(src,'rev-parse',a))
  mark(label+'-paths');req(git(src,'diff','--name-status','--no-renames',a,c).splitlines()==[('A\t' if k in added else 'M\t')+k for k in paths])
 def stats(a,b):
  return sorted(git(src,'diff','--numstat',a,b).splitlines())
 def blob(label,ref,path,key):
  mark(label);req(git(src,'rev-parse',ref+':'+path)==x[key])
 delta('initial-delta',x['snowbank_source'],x['v3_initial_source'],V3_INITIAL_DELTA,(ACCUM,))
 mark('initial-stats');req(stats(x['snowbank_source'],x['v3_initial_source'])==sorted(['22\t0\t'+POINTER,'21\t2\t'+SNOW,'324\t0\t'+ACCUM,'4\t1\t'+SCENE]))
 delta('css-hop',x['v3_initial_source'],x['v3_css_source'],V3_HOP)
 mark('css-hop-stats');req(stats(x['v3_initial_source'],x['v3_css_source'])==sorted(['41\t0\t'+SCSS,'0\t40\t'+ACCUM]))
 mark('css-hop-digest');req(H(git(src,'diff','--numstat',x['v3_initial_source'],x['v3_css_source']).encode())==x['v3_hop_numstat_sha256'])
 delta('v3-union',x['snowbank_source'],x['v3_css_source'],V3_DELTA,(ACCUM,))
 mark('v3-union-stats');req(stats(x['snowbank_source'],x['v3_css_source'])==sorted(['22\t0\t'+POINTER,'41\t0\t'+SCSS,'21\t2\t'+SNOW,'284\t0\t'+ACCUM,'4\t1\t'+SCENE]))
 mark('v3-union-digest');req(H(git(src,'diff','--numstat',x['snowbank_source'],x['v3_css_source']).encode())==x['v3_union_numstat_sha256'])
 delta('shorttap-hop',x['v3_css_source'],x['v3_shorttap_source'],[POINTER])
 mark('shorttap-hop-stats');req(stats(x['v3_css_source'],x['v3_shorttap_source'])==['2\t2\t'+POINTER])
 mark('shorttap-hop-digest');req(H(git(src,'diff','--numstat',x['v3_css_source'],x['v3_shorttap_source']).encode())==x['v3_shorttap_hop_numstat_sha256'])
 delta('shorttap-union',x['snowbank_source'],x['v3_shorttap_source'],V3_DELTA,(ACCUM,))
 mark('shorttap-union-stats');req(stats(x['snowbank_source'],x['v3_shorttap_source'])==sorted(['23\t1\t'+POINTER,'41\t0\t'+SCSS,'21\t2\t'+SNOW,'284\t0\t'+ACCUM,'4\t1\t'+SCENE]))
 mark('shorttap-union-digest');req(H(git(src,'diff','--numstat',x['snowbank_source'],x['v3_shorttap_source']).encode())==x['v3_final_union_numstat_sha256'])
 delta('response-hop',x['v3_shorttap_source'],x['v3_response_source'],[POINTER])
 mark('response-hop-stats');req(stats(x['v3_shorttap_source'],x['v3_response_source'])==['31\t10\t'+POINTER])
 mark('response-hop-digest');req(H(git(src,'diff','--numstat',x['v3_shorttap_source'],x['v3_response_source']).encode())==x['v3_response_hop_numstat_sha256'])
 delta('response-union',x['snowbank_source'],x['v3_response_source'],V3_DELTA,(ACCUM,))
 mark('response-union-stats');req(stats(x['snowbank_source'],x['v3_response_source'])==sorted(['44\t1\t'+POINTER,'41\t0\t'+SCSS,'21\t2\t'+SNOW,'284\t0\t'+ACCUM,'4\t1\t'+SCENE]))
 mark('response-union-digest');req(H(git(src,'diff','--numstat',x['snowbank_source'],x['v3_response_source']).encode())==x['v3_response_union_numstat_sha256'])
 delta('shed-hop',x['v3_response_source'],x['v3_shared_source'],[ACCUM])
 mark('shed-hop-stats');req(stats(x['v3_response_source'],x['v3_shared_source'])==['11\t0\t'+ACCUM])
 mark('shed-hop-digest');req(H(git(src,'diff','--numstat',x['v3_response_source'],x['v3_shared_source']).encode())==x['v3_shed_hop_numstat_sha256'])
 delta('shed-union',x['snowbank_source'],x['v3_shared_source'],V3_DELTA,(ACCUM,))
 mark('shed-union-stats');req(stats(x['snowbank_source'],x['v3_shared_source'])==sorted(['44\t1\t'+POINTER,'41\t0\t'+SCSS,'21\t2\t'+SNOW,'295\t0\t'+ACCUM,'4\t1\t'+SCENE]))
 mark('shed-union-digest');req(H(git(src,'diff','--numstat',x['snowbank_source'],x['v3_shared_source']).encode())==x['v3_shed_union_numstat_sha256'])
 delta('deadline-hop',x['v3_shared_source'],'HEAD',[ACCUM])
 mark('deadline-hop-stats');req(stats(x['v3_shared_source'],'HEAD')==['64\t4\t'+ACCUM])
 mark('deadline-hop-digest');req(H(git(src,'diff','--numstat',x['v3_shared_source'],'HEAD').encode())==x['v3_deadline_hop_numstat_sha256'])
 delta('deadline-union',x['snowbank_source'],'HEAD',V3_DELTA,(ACCUM,))
 mark('deadline-union-stats');req(stats(x['snowbank_source'],'HEAD')==sorted(['44\t1\t'+POINTER,'41\t0\t'+SCSS,'21\t2\t'+SNOW,'355\t0\t'+ACCUM,'4\t1\t'+SCENE]))
 mark('deadline-union-digest');req(H(git(src,'diff','--numstat',x['snowbank_source'],'HEAD').encode())==x['v3_deadline_union_numstat_sha256'])
 blob('shorttap-pointer',x['v3_shorttap_source'],POINTER,'v3_shorttap_pointer_blob')
 blob('shorttap-snow',x['v3_shorttap_source'],SNOW,'v3_snow_blob')
 blob('shorttap-accum',x['v3_shorttap_source'],ACCUM,'v3_accum_blob')
 blob('shorttap-scene',x['v3_shorttap_source'],SCENE,'v3_scene_blob')
 blob('shorttap-style',x['v3_shorttap_source'],SCSS,'v3_style_blob')
 blob('css-pointer',x['v3_css_source'],POINTER,'v3_css_pointer_blob')
 blob('css-snow',x['v3_css_source'],SNOW,'v3_snow_blob')
 blob('css-accum',x['v3_css_source'],ACCUM,'v3_accum_blob')
 blob('css-scene',x['v3_css_source'],SCENE,'v3_scene_blob')
 blob('css-style',x['v3_css_source'],SCSS,'v3_style_blob')
 blob('final-pointer','HEAD',POINTER,'v3_pointer_blob')
 blob('final-snow','HEAD',SNOW,'v3_snow_blob')
 blob('response-accum',x['v3_response_source'],ACCUM,'v3_accum_blob')
 blob('shed-final-accum',x['v3_shared_source'],ACCUM,'v3_shed_accum_blob')
 blob('deadline-final-accum','HEAD',ACCUM,'v3_deadline_accum_blob')
 blob('final-scene','HEAD',SCENE,'v3_scene_blob')
 blob('final-style','HEAD',SCSS,'v3_style_blob')
 blob('initial-pointer',x['v3_initial_source'],POINTER,'v3_css_pointer_blob')
 blob('initial-snow',x['v3_initial_source'],SNOW,'v3_snow_blob')
 blob('initial-accum',x['v3_initial_source'],ACCUM,'v3_initial_accum_blob')
 blob('initial-scene',x['v3_initial_source'],SCENE,'v3_scene_blob')
 blob('initial-style',x['v3_initial_source'],SCSS,'final_style_blob')
 def rawblob(ref,path):return subprocess.check_output(['git','-C',str(src),'show',ref+':'+path],stderr=subprocess.DEVNULL)
 mark('accum-raw');first=rawblob(x['v3_initial_source'],ACCUM);last=rawblob(x['v3_response_source'],ACCUM);shed=rawblob(x['v3_shared_source'],ACCUM);deadline=rawblob('HEAD',ACCUM)
 mark('style-block-count');req(first.count(b'<style scoped>')==1 and first.count(b'</style>')==1)
 mark('template-script-prefix');req(last==first.split(b'<style scoped>',1)[0])
 mark('no-style-block');req(b'<style' not in last and b'<style' not in shed and b'<style' not in deadline)
 mark('shed-template-exact');req(last.count(b'</template>')==shed.count(b'</template>')==2 and last.rsplit(b'</template>',1)[0]==shed.rsplit(b'</template>',1)[0] and last.count(b'<script')==shed.count(b'<script')==1 and last.split(b'<script',1)[0]==shed.split(b'<script',1)[0])
 mark('deadline-template-exact');req(shed.count(b'</template>')==deadline.count(b'</template>')==2 and shed.rsplit(b'</template>',1)[0]==deadline.rsplit(b'</template>',1)[0] and shed.count(b'<script')==deadline.count(b'<script')==1 and shed.split(b'<script',1)[0]==deadline.split(b'<script',1)[0])
 mark('stylesheet-raw');basecss=rawblob(x['snowbank_source'],SCSS);firstcss=rawblob(x['v3_initial_source'],SCSS);newcss=rawblob('HEAD',SCSS)
 mark('initial-style-prefix');req(firstcss==basecss)
 mark('global-style-prefix');req(newcss.startswith(basecss) and len(newcss)>len(basecss))
 def declarations(raw):
  return [(k,v.strip()) for k,v in re.findall(rb'([-\w]+)\s*:\s*([^;{}]+);',raw)]
 mark('style-declarations');olddecl=declarations(first.split(b'<style scoped>',1)[1].split(b'</style>',1)[0]);newdecl=declarations(newcss[len(basecss):]);req(bool(olddecl) and olddecl==newdecl)
 delta('snowbank-delta',x['a4_source'],x['snowbank_source'],SNOWBANK_DELTA)
 mark('snowbank-stats');req(stats(x['a4_source'],x['snowbank_source'])==sorted(['3\t0\t'+SCSS,'61\t4\t'+SCENE]))
 blob('snowbank-style',x['snowbank_source'],SCSS,'final_style_blob')
 blob('snowbank-scene',x['snowbank_source'],SCENE,'final_scene_blob')
 blob('snowbank-snow',x['snowbank_source'],SNOW,'a4_snow_blob')
 delta('a4-delta',x['a1_source'],x['a4_source'],A4_DELTA)
 mark('a4-stats');req(stats(x['a1_source'],x['a4_source'])==sorted(['12\t0\t'+SCSS,'1\t1\t'+SNOW,'4\t3\t'+SCENE]))
 blob('a4-style',x['a4_source'],SCSS,'a4_style_blob')
 blob('a4-scene',x['a4_source'],SCENE,'a4_scene_blob')
 blob('a4-snow',x['a4_source'],SNOW,'a4_snow_blob')
 delta('a1-delta',x['merged_source'],x['a1_source'],[SCENE])
 blob('a1-scene',x['a1_source'],SCENE,'a1_blob')
 mark('a1-stats');req(git(src,'diff','--numstat',x['merged_source'],x['a1_source'])=='18\t7\t'+SCENE)
 delta('merged-delta',x['candidate_parent'],x['merged_source'],FINAL)
 delta('seasonal-delta',x['merge_base'],x['candidate_parent'],SEASONAL)
 delta('base-final',x['merge_base'],'HEAD',sorted(set(MERGED+[SCSS,POINTER,ACCUM])),(ACCUM,))
 delta('prior-final',x['prior_source'],'HEAD',sorted(set(MERGED+[SCSS,POINTER,ACCUM])),(ACCUM,))
 delta('previous-final',x['previous_source'],'HEAD',sorted(set(CHANGES+[SCSS,POINTER,ACCUM])),(ACCUM,))
 mark('node-version');req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2')
 mark('npm-version');req(subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 mark('build-env');env=envsafe();home=D/'home';home.mkdir(mode=0o700);env['HOME']=str(home);env['npm_config_cache']=str(D/'cache');out=P/'shop-period-after'
 mark('npm-install');capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'npm',src,env,480)
 mark('npm-build');capt(['npm','run','build','--','--outDir',str(out)],'build',src,env,480)
 mark('candidate-map');z=maps(out);req(len(z)==413 and {k for k in z if blocked(k)}==EXCLUDED)
 def identity(k):
  if re.fullmatch(r'static/img/B-cabin\.[A-Za-z0-9_-]{8}\.webp',k):return ('approved-cabin','B-cabin.webp')
  m=re.fullmatch(r'(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)',k);return ('compiled',m[1],m[2]) if m else ('stable',k)
 from collections import Counter
 mark('candidate-identity');req(Counter(map(identity,a))==Counter(map(identity,z)))
 mark('pointer-bytes');pointer=POINTER.removeprefix('public/');req(pointer in a and pointer in z and z[pointer].read_bytes()==(src/POINTER).read_bytes() and z[pointer].read_bytes()!=a[pointer].read_bytes())
 mark('stable-bytes');req(all(H(a[k].read_bytes())==H(z[k].read_bytes()) for k in a if identity(k)[0]=='stable' and k not in ('index.html',pointer)))
 mark('cabin-path');old_cabin=[k for k in a if identity(k)[0]=='approved-cabin'];new_cabin=[k for k in z if identity(k)[0]=='approved-cabin']
 req(len(old_cabin)==len(new_cabin)==1 and old_cabin[0]!=new_cabin[0])
 mark('cabin-bytes');cabin=z[new_cabin[0]].read_bytes();req(cabin[:4]==b'RIFF' and cabin[8:12]==b'WEBP' and cabin==(src/'src/assets/winter-paper/B-cabin.webp').read_bytes() and cabin!=a[old_cabin[0]].read_bytes())
 mark('seasonal-entry');
 for name in ('landing01.html','index.html'):req(b'seasonal-pointer-20261210-demo-overlap-r7.js?v=20261230' in z[name].read_bytes())
 mark('tutorial-count');tutorials=[k for k in z if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tutorials)==107)
 mark('tutorial-bytes');
 for k in tutorials:
  b=z[k].read_bytes();req(b[:4]==b'RIFF' and b[8:12]==b'WEBP' and b==(src/'public'/k).read_bytes())
 mark('carousel-fixture');fixture=read(R/'ci/hark-doc-carousel-fixture-r4.json');assets=fixture['assets'];req(len(assets)==18 and len({v['path'] for v in assets})==18)
 mark('carousel-bytes');
 for o in assets:
  k=o['path'].lstrip('/');req(k in a and k in z)
  for t in (a,z):
   b=t[k].read_bytes();req(b[:4]==b'RIFF' and b[8:12]==b'WEBP' and len(b)==o['size'] and S(b'blob '+str(len(b)).encode()+b'\0'+b)==o['git'])
 mark('stage-byte-match');req({k:S(v.read_bytes()) for k,v in z.items() if k not in EXCLUDED}==r['files'] and H(z['index.html'].read_bytes())==r['index'] and wire(z)==r['wire'])
 mark('candidate-manifest');m=canonical(z);req(m!=x['geometry_old_manifest']);put(D/'candidate.json',{'manifest':m,'index':r['index'],'wire':r['wire']})
 mark('source-cleanup');shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(D/'cache',ignore_errors=True)
 mark('prepare-complete');print('EZ_GEOMETRY_PREPARE pass role=candidate exact=413 stage_fixed_byte_equal=409 snowbank_baseline_equal=409 tutorials=107 source_removed=1 approved_cabin_exact=1 production=0',flush=True)
def observe_existing_cold(a):
 # Failure detail already produced by the original native witness; no page hooks,
 # additional work, clocks or observations during the measured window.
 try:
  num=lambda v,limit=600000: type(v) in (int,float) and math.isfinite(v) and 0<=v<=limit
  signed=lambda v: type(v) in (int,float) and math.isfinite(v) and abs(v)<=30000
  fs=a.get('frameStates');g=a.get('rafGaps');r=a.get('resourceSummary')
  if fs is None or g is None or r is None:
   print('EZ_GEOMETRY_PHASE_OBS_UNAVAILABLE reason=existing_detail_absent observational_only=1',flush=True);return
  if type(fs)is not list or not 1<=len(fs)<=512 or type(g)is not list or len(g)>512 or not all(num(v,30000) for v in g) or type(r)is not dict or not num(r.get('now')):raise ValueError()
  rows=[]
  for z in fs:
   if type(z)is not dict or not num(z.get('ms'),30000) or type(z.get('count'))is not int or not 0<=z['count']<=512 or any(type(z.get(k))is not bool for k in ('eligible','cardOK')):raise ValueError()
   card=z.get('card');art=z.get('art')
   if type(card)is not dict:raise ValueError()
   o={'ms':z['ms'],'active_count':z['count'],'eligible':z['eligible'],'cardOK':z['cardOK'],'art_present':type(art)is dict}
   for k in ('loaded','fadeDone','identity','portal','aligned'):
    if type(card.get(k))is bool:o[k]=card[k]
   opacity=card.get('opacity')
   if num(opacity,1):o['opacity']=opacity
   delta=card.get('delta')
   if type(delta)is list and len(delta)==3 and all(signed(v) for v in delta):o['dy']=delta[1]
   if type(art)is dict:
    for k in ('complete','connected'):
     if type(art.get(k))is bool:o['art_'+k]=art[k]
    nat=art.get('natural')
    if type(nat)is list and len(nat)==2 and all(type(v)is int and 0<=v<=32768 for v in nat):o['art_natural']=nat
   rows.append(o)
  groups={};kinds={'script','css','img','fetch','xmlhttprequest','link','other'}
  if type(r.get('groups'))is not dict or not set(r['groups'])<=kinds:raise ValueError()
  for k,v in r['groups'].items():
   if type(v)is not dict or type(v.get('count'))is not int or not 0<=v['count']<=10000 or not all(num(v.get(t)) for t in ('lastEnd','maxDuration')):raise ValueError()
   groups[k]={'count':v['count'],'last_end_page_ms':round(v['lastEnd'],3),'max_duration_ms':round(v['maxDuration'],3)}
  sg=sorted(g);stat={'count':len(sg),'max':sg[-1] if sg else None,'p50':sg[math.ceil(.5*len(sg))-1] if sg else None,'p90':sg[math.ceil(.9*len(sg))-1] if sg else None}
  print('EZ_GEOMETRY_PHASE_OBS '+J({'frames':rows,'raf_gaps':stat,'resource_groups':groups,'resource_snapshot_page_ms':round(r['now'],3),'observational_only':True,'strict_gate_vote':False}),flush=True)
 except Exception:print('EZ_GEOMETRY_PHASE_OBS_UNAVAILABLE reason=existing_detail_schema observational_only=1',flush=True)
def observe_existing_route(line):
 try:
  x=json.loads(line.split(' ',1)[1]);m=x.get('mockCounts');stage=x.get('stage');allowed={'login','config','check','notice','other'}
  if stage not in ('goto','initial-login-route','login-input','post-login-dashboard') or type(m)is not dict or set(m)!=allowed or not all(type(v)is int and 0<=v<=10000 for v in m.values()):raise ValueError()
  print('EZ_GEOMETRY_ROUTE_OBS '+J({'stage':stage,'counts':m,'observational_only':True,'no_timestamps':True}),flush=True)
 except Exception:print('EZ_GEOMETRY_ROUTE_OBS_UNAVAILABLE observational_only=1',flush=True)
def native():
 x=cfgread();e=envsafe();e.update({'GITHUB_WORKSPACE':str(R),'HARK_DOC_ENGINE':ENGINE,'HARK_GEOMETRY_ENGINE':ENGINE,'HARK_GEOMETRY_LANE':LANE,'HARK_GEOMETRY_MODE':MODE,'HARK_FULL_LANE':'geometry_'+ENGINE+'_'+LANE+'_'+('reduced' if MODE=='cold-reduced' else 'normal')})
 values=read(D/'candidate.json') if LANE=='candidate' else {'manifest':x['geometry_old_manifest'],'index':x['geometry_old_index'],'wire':x['geometry_old_wire']}
 for k,v in values.items():e['HARK_GEOMETRY_CANDIDATE_'+k.upper()]=v
 out=D/'receipt.txt';out.touch(mode=0o600,exist_ok=False);e['GITHUB_OUTPUT']=str(out)
 capt(['bash','ci/hark-doc-carousel-oci-r4.sh','setup'],'setup',env=e,timeout=690)
 n='hark-date-geometry-candidate-oci.sh' if LANE=='candidate' else 'hark-geometry-regression-oci-webkit-diagnostic.sh'
 log,rc=capt(['bash','ci/'+n],'native',env=e,timeout=320,required=False)
 # Strict original native receipt checks run inside the exact template. Only project fixed cold numeric counters.
 req(log.stat().st_size<=8*1024*1024)
 for line in log.read_text(errors='replace').splitlines():
  if line.startswith(('HARK_STATIC_FRAME_ENV ','HARK_STATIC_COLD_FRAME_ENV ')):
   try:
    tag,raw=line.split(' ',1);q=json.loads(raw);g=q['gaps'];req(len(g)<=512 and all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=30000 for v in g))
    sterile_record={'scope':'global' if tag=='HARK_STATIC_FRAME_ENV' else 'profile','max_gap':max(g,default=0),'visible':q.get('visible') is True,'focused':q.get('focused') is True}
    for k in ('count','elapsed','firstSix'):
     v=q[k];req(type(v) in (int,float) and math.isfinite(v) and 0<=v<=30000);sterile_record[k]=v
    print('EZ_MERGED_GEOMETRY_STERILE '+J(sterile_record),flush=True)
   except Exception:print('EZ_MERGED_GEOMETRY_STERILE_UNAVAILABLE observational_only=1',flush=True)
  elif line.startswith('HARK_GEOMETRY_REGRESSION '):
   a=json.loads(line.split(' ',1)[1]);phase=a.get('phase')
   if phase=='cold':
    q={k:v for k,v in a.items() if k in ('passed','ready','readyMs','readyFrames','frames','maxCenterError','maxCenterWidthError','maxCenterShadowWidthError') and type(v) in (int,float,bool) and math.isfinite(v) and abs(v)<=10**9}
    reason=a.get('reason');safe={'other','parse','frame-deadline','deadline','route-or-search','foreground-lost','duplicate-active-sleigh','live-toggle-node-changed','missing-original-shadow','art-violated-static-contract-during-entry','art-drift-during-entry','live-toggle-inactive-or-card-unready'}
    if reason in safe:q['reason']=reason
    for k,keys in [('card',('loaded','fadeDone','identity','portal','aligned','opacity')),('lastCenter',('center','expected','centerError','widthError','shadowWidthError'))]:
     row=a.get(k);q[k]={f:v for f,v in row.items() if f in keys and type(v) in (int,float,bool) and math.isfinite(v) and abs(v)<=10**6} if type(row)is dict else {}
    print('EZ_GEOMETRY_COLD '+J(q),flush=True)
    if a.get('passed')==0:observe_existing_cold(a)
  elif line.startswith('HARK_STATIC_ROUTE_DIAG '):observe_existing_route(line)
  elif re.fullmatch(r'HARK_GEOMETRY_CONTROL result=fail stage=[a-z-]{1,32} kind=(cold|assertion|other)',line):print(line,flush=True)
 req(rc==0)
 if LANE=='old':
  s=out.read_text();req(s.startswith('geometry_aux=') and len(s.splitlines())==1)
  a=json.loads(s[len('geometry_aux='):],object_pairs_hook=uniq)
  req(set(a)=={'engine','mode','outcome','cold','controlled_kind','max_stale','stable','first_ready','cold_passed'} and a['engine']==ENGINE and a['mode']==MODE)
  req(a['outcome'] in ('reproduced','not_reproduced','transient_stale_recovered'))
  with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('old_outcome='+a['outcome']+'\n')
 else:req(not out.read_text())
 print('EZ_GEOMETRY_NATIVE pass strict_original=1 role='+LANE+' engine='+ENGINE+' mode='+MODE+' production=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);stage=sys.argv[1];req(stage in ('admit','remote','prepare','native'));{'admit':admit,'remote':remotecheck,'prepare':prepare,'native':native}[stage]()
 except Exception as ex:
  print('EZ_GEOMETRY_FAIL stage='+stage+' phase='+PF+' class='+('http_'+str(ex.code) if isinstance(ex,urllib.error.HTTPError) else type(ex).__name__)+' no_values=1 production=0',flush=True);sys.exit(78)
