"""Read-only B6 startup diagnostic on private instrumented source; never release vote."""
import importlib.util,os,sys,json,math,re,shutil,subprocess
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('strict_b6',HERE/'ez-demo-direct-geometry-snowcap-v3-b6-geometry-r8.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
b.MARKER='ci/ez-demo-b6-startup-module-graph-20261229-r5.request'
b.BRANCH='refs/heads/ci/ez-demo-b6-startup-module-graph-20261229-r5'
BASE_D=b.D;BASE_P=b.P
gspec=importlib.util.spec_from_file_location('graph_pair',HERE/'ez-b6-startup-module-graph.py')
graph=importlib.util.module_from_spec(gspec);gspec.loader.exec_module(graph)
EXTRA='diagnostic_source diagnostic_hop_numstat_sha256 diag_auth_blob diag_app_blob diag_i18n_blob diag_router_blob diag_authutils_blob diag_observer_blob diag_dashboard_blob'.split()
PATHS=(
 ('src/api/auth.js','diag_auth_blob',7,2,'M'),
 ('src/appInit.js','diag_app_blob',12,4,'M'),
 ('src/i18n/index.js','diag_i18n_blob',35,14,'M'),
 ('src/router/index.js','diag_router_blob',4,2,'M'),
 ('src/utils/authUtils.js','diag_authutils_blob',5,3,'M'),
 ('src/utils/ezStartupObservation.js','diag_observer_blob',32,0,'A'),
 ('src/views/dashboard/Dashboard.vue','diag_dashboard_blob',18,1,'M'),
)
DIST=BASE_P/'ez-b6-startup-diagnostic-dist'
ORDER=os.environ.get('STARTUP_ORDER','')
def req(v):
 if not v:raise RuntimeError()
def j(x):return json.dumps(x,separators=(',',':'),allow_nan=False)
def admit():
 q=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.uniq)
 req(set(q)==set(b.FIELDS)|set(EXTRA) and all(type(v)is str for v in q.values()))
 obs={k:q[k] for k in EXTRA};base={k:q[k] for k in b.FIELDS}
 for k,v in obs.items():req(re.fullmatch('[a-f0-9]{64}' if k=='diagnostic_hop_numstat_sha256' else '[a-f0-9]{40}',v))
 req(obs['diagnostic_source']!=base['candidate_source'])
 b.masked(obs);raw=os.environ['INPUT_JSON']
 try:os.environ['INPUT_JSON']=j(base);b.admit()
 finally:os.environ['INPUT_JSON']=raw
 b.put(BASE_D/'diagnostic-scope.json',obs)
 print('EZ_STARTUP_DIAG_ADMIT exact_private_scope=1 release_eligible=0 production=0',flush=True)
def remote():b.remotecheck()
def verify_diag(src):
 x=b.cfgread();d=b.read(BASE_D/'diagnostic-scope.json')
 b.checkrepo(src,d['diagnostic_source'],'candidate')
 req(b.git(src,'show','-s','--format=%P','HEAD')==x['candidate_source'])
 req(b.git(src,'merge-base',x['candidate_source'],'HEAD')==x['candidate_source'])
 req(b.git(src,'diff','--name-status','--no-renames',x['candidate_source'],'HEAD').splitlines()==[st+'\t'+path for path,k,add,delete,st in PATHS])
 numstat=b.git(src,'diff','--numstat',x['candidate_source'],'HEAD')
 req(numstat.splitlines()==[str(add)+'\t'+str(delete)+'\t'+path for path,k,add,delete,st in PATHS] and b.H(numstat.encode())==d['diagnostic_hop_numstat_sha256'])
 for path,k,add,delete,st in PATHS:req(b.git(src,'rev-parse','HEAD:'+path)==d[k])
 def raw(ref,path):return subprocess.check_output(['git','-C',str(src),'show',ref+':'+path],stderr=subprocess.DEVNULL)
 old=raw(x['candidate_source'],'src/views/dashboard/Dashboard.vue');new=raw('HEAD','src/views/dashboard/Dashboard.vue')
 req(old.count(b'<script>')==new.count(b'<script>')==old.count(b'</script>')==new.count(b'</script>')==1)
 req(old.split(b'<script>',1)[0]==new.split(b'<script>',1)[0] and old.rsplit(b'</script>',1)[1]==new.rsplit(b'</script>',1)[1])
 # Exact existing source work counts are observational guards, not release vote.
 for path,k,add,delete,st in PATHS:
  if st=='A':continue
  a=raw(x['candidate_source'],path);z=raw('HEAD',path)
  for pat in (rb'\bsetTimeout\s*\(',rb'\brequestAnimationFrame\s*\(',rb'\brequestIdleCallback\s*\(',rb'\bawait\b',rb'\bfetch\s*\(',rb'\brequest\s*\(',rb'\bimport\s*\(',rb'\brouter\.push\s*\('):req(len(re.findall(pat,a))==len(re.findall(pat,z)))
 # Pinned Vue plugin 6.0.11 default production descriptor ID: SHA256(relative path + exact SFC source)[:8].
 old_id=b.H(b'src/views/dashboard/Dashboard.vue'+old)[:8];new_id=b.H(b'src/views/dashboard/Dashboard.vue'+new)[:8];req(old_id!=new_id)
 # Observational keyframe candidate set derived only from the unchanged private scoped style.
 scoped=re.findall(rb'<style\b[^>]*\bscoped\b[^>]*>(.*?)</style>',old,re.S)
 keyframe_names=sorted(set(re.findall(rb'@(?:-webkit-)?keyframes\s+([-\w]+)',scoped[0]))) if len(scoped)==1 else []
 print('EZ_STARTUP_DIAG_SOURCE pass hop_exact=1 paths=7 blobs=7 template_style_exact=1 existing_work_counts_exact=1 diagnostic_only=1',flush=True)
 return x,d,old_id,new_id,keyframe_names
def identity(k):
 m=re.fullmatch(r'(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)',k)
 return ('compiled',m[1],m[2]) if m else ('stable',k)
def normalized_index(m,preserve=()):
 raw=m['index.html'].read_bytes()
 for k in sorted(m,key=len,reverse=True):
  ident=identity(k)
  if ident[0]=='compiled' and k not in preserve:raw=raw.replace(k.encode(),(ident[1]+'.HASH.'+ident[2]).encode())
 return raw
def exact_collision_partition(base,diag):
 def group(m):
  out={}
  for path in m:out.setdefault(identity(path),[]).append(path)
  return out
 ga,gc=group(base),group(diag)
 multiplicities=Counter({k:len(v) for k,v in ga.items()})==Counter({k:len(v) for k,v in gc.items()})
 dup={k:sorted(v) for k,v in ga.items() if len(v)>1}
 other={k:sorted(v) for k,v in gc.items() if len(v)>1}
 roles=Counter(k[2] if k[0]=='compiled' else 'other' for k in dup)
 known_shape=(multiplicities and len(dup)==15 and roles==Counter({'js':12,'css':3}) and all(len(v)==2 and all(not b.blocked(path) for path in v) for v in dup.values()) and set(dup)==set(other))
 exact_paths=known_shape and dup==other
 paths={path for v in dup.values() for path in v}
 exact_bytes=sum(base[path].read_bytes()==diag[path].read_bytes() for path in sorted(paths)) if exact_paths else 0
 single_a={k:base[v[0]] for k,v in ga.items() if len(v)==1}
 single_c={k:diag[v[0]] for k,v in gc.items() if len(v)==1}
 singleton_exact=len(single_a)==len(single_c)==383 and set(single_a)==set(single_c)
 ok=bool(known_shape and exact_paths and len(paths)==30 and exact_bytes==30 and singleton_exact)
 report={'multiplicities_exact':multiplicities,'known_shape':known_shape,'groups':len(dup),'members':len(paths),'roles':dict(roles),'full_paths_exact':exact_paths,'bytes_exact':exact_bytes,'singleton_count':len(single_a),'singleton_identity_exact':singleton_exact,'pass':ok}
 return ok,paths,single_a,single_c,report
def graph_build(src,out,receipt,label,env,scope):
 log,rc=b.capt(['node',str(HERE/'ez-b6-startup-module-graph.mjs'),str(out),str(receipt),scope],label,src,env,480,required=False)
 if rc:
  safe={'invalid-target','invalid-scope','unknown-scoped-query','unexpected-scope-id','unexpected-version','invalid-id','unbound-id','invalid-name','multiple-bundles','invalid-file','module-set','unknown-module','duplicate-module','unknown-output','too-large','missing-receipt','build-or-plugin'}
  rows=[m.group(1) for m in re.finditer(r'^EZ_STARTUP_GRAPH_COLLECTOR_FAIL phase=([a-z-]+)$',log.read_text(errors='replace'),re.M) if m.group(1) in safe] if log.stat().st_size<=8*1024*1024 else []
  print('EZ_STARTUP_GRAPH_COLLECTOR_STATUS phase='+(rows[0] if len(rows)==1 else 'unclassified')+' exit='+str(rc),flush=True)
 req(rc==0)
def prepare():
 src=b.R/'.ez-startup-diagnostic';dst=b.R/'.ez-period-candidate';req(not dst.exists())
 x,d,old_id,new_id,keyframe_names=verify_diag(src)
 shutil.copytree(src,dst,symlinks=True)
 subprocess.run(['git','-C',str(dst),'-c','core.hooksPath=/dev/null','checkout','-q','--detach',x['candidate_source']],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 b.prepare() # exact B6 baseline source build, stage/fixed and old proof
 req(not dst.exists())
 base=b.maps(BASE_P/'shop-period-after')
 req(len(base)==413)
 # Baseline observation build is independent, verifies observer plugin cannot change output.
 graph_src=b.R/'.ez-startup-graph-baseline';graph_dist=BASE_D/'graph-baseline-dist';graph_file=BASE_D/'baseline-graph.json';diag_file=BASE_D/'diagnostic-graph.json'
 req(not graph_src.exists() and not graph_dist.exists() and not graph_file.exists() and not diag_file.exists())
 shutil.copytree(src,graph_src,symlinks=True)
 subprocess.run(['git','-C',str(graph_src),'-c','core.hooksPath=/dev/null','checkout','-q','--detach',x['candidate_source']],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 b.checkrepo(graph_src,x['candidate_source'],'candidate')
 genv=b.envsafe();ghome=BASE_D/'graph-home';ghome.mkdir(mode=0o700);genv['HOME']=str(ghome);genv['npm_config_cache']=str(BASE_D/'graph-cache')
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'graph-baseline-npm',graph_src,genv,480)
 graph_build(graph_src,graph_dist,graph_file,'graph-baseline-build',genv,old_id)
 gb=b.maps(graph_dist);same=set(gb)==set(base) and all(gb[k].read_bytes()==base[k].read_bytes() for k in base)
 print('EZ_STARTUP_GRAPH_BASELINE '+j({'packed':len(gb),'byte_exact':same,'live_409_already_bound':True,'tutorial107_already_bound':True}),flush=True);req(same and len(gb)==413)
 ag=graph.read_graph(graph_file)
 shutil.rmtree(graph_src);shutil.rmtree(graph_dist);shutil.rmtree(ghome);shutil.rmtree(BASE_D/'graph-cache',ignore_errors=True)
 # Separate local diagnostic build, local graph only; no JS-byte equality claim.
 req(verify_diag(src)==(x,d,old_id,new_id,keyframe_names));req(not DIST.exists())
 env=b.envsafe();home=BASE_D/'diagnostic-home';home.mkdir(mode=0o700);env['HOME']=str(home);cache=BASE_D/'diagnostic-cache';env['npm_config_cache']=str(cache)
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'diagnostic-npm',src,env,480)
 graph_build(src,DIST,diag_file,'diagnostic-build',env,new_id)
 cg=graph.read_graph(diag_file)
 z=b.maps(DIST);a=Counter(map(identity,base));c=Counter(map(identity,z))
 add=sum((c-a).values());missing=sum((a-c).values())
 print('EZ_STARTUP_DIAG_SHAPE raw='+str(len(z))+' expected=413 normalized_add='+str(add)+' normalized_missing='+str(missing)+' diagnostic_only=1',flush=True)
 shape_ok=len(z)==413 and {k for k in z if b.blocked(k)}==b.EXCLUDED and a==c
 print('EZ_STARTUP_IDENTITY_SHAPE '+j({'raw':len(z),'excluded_exact':{k for k in z if b.blocked(k)}==b.EXCLUDED,'normalized_equal':a==c,'pass':shape_ok}),flush=True)
 req(shape_ok)
 aidx={identity(k):v for k,v in base.items()};cidx={identity(k):v for k,v in z.items()}
 unique=len(aidx)==len(base) and len(cidx)==len(z)
 print('EZ_STARTUP_IDENTITY_UNIQUE '+j({'baseline_entries':len(base),'diagnostic_entries':len(z),'baseline_identities':len(aidx),'diagnostic_identities':len(cidx),'pass':unique}),flush=True)
 collision_ok,collision_paths,_,_,collision_report=exact_collision_partition(base,z)
 print('EZ_STARTUP_IDENTITY_COLLISION_PRIOR '+j(collision_report),flush=True) # old guard reported, not replaced retrospectively
 changed=tuple('$ROOT/'+path for path,k,add,delete,st in PATHS if st=='M')
 aidx,cidx,ap,cp=graph.pairing(ag,cg,base,z,changed)
 graph_file.unlink();diag_file.unlink()
 old_index=normalized_index(base);new_index=normalized_index(z);index_ok=old_index==new_index
 mapped_a=graph.mapped_index(base,ap);mapped_c=graph.mapped_index(z,cp);graph_index_ok=mapped_a==mapped_c
 print('EZ_STARTUP_GRAPH_INDEX '+j({'baseline_sha256':b.H(mapped_a),'diagnostic_sha256':b.H(mapped_c),'mapped_paths':len(ap),'pass':graph_index_ok}),flush=True)
 from html.parser import HTMLParser
 class IndexCounts(HTMLParser):
  def __init__(self):
   super().__init__(convert_charrefs=True);self.counts=Counter();self.order=[]
  def handle_starttag(self,tag,attrs):
   d=dict(attrs)
   if tag not in ('link','script'):return
   if tag=='script':k='script'
   else:
    rel=d.get('rel','');asv=d.get('as','')
    known={'modulepreload','preload','stylesheet','prefetch','icon','shortcut icon','apple-touch-icon','apple-touch-icon-precomposed'}
    k=rel if rel in known else 'other-link'
    if rel=='preload':k+=':'+ (asv if asv in ('style','script','font','image','fetch') else 'other')
   self.counts[k]+=1;self.order.append(k)
 def index_counts(raw):
  p=IndexCounts();p.feed(raw.decode('utf-8'));return {'counts':dict(p.counts),'order_sha256':b.H(j(p.order).encode()),'bytes':len(raw),'normalized_sha256':b.H(raw)}
 try:oi=index_counts(old_index);ni=index_counts(new_index)
 except Exception:oi={'bytes':len(old_index),'normalized_sha256':b.H(old_index)};ni={'bytes':len(new_index),'normalized_sha256':b.H(new_index)}
 prefix=0
 for x1,x2 in zip(old_index,new_index):
  if x1!=x2:break
  prefix+=1
 suffix=0
 for x1,x2 in zip(reversed(old_index[prefix:]),reversed(new_index[prefix:])):
  if x1!=x2:break
  suffix+=1
 print('EZ_STARTUP_IDENTITY_INDEX '+j({'baseline':oi,'diagnostic':ni,'equal_prefix_bytes':prefix,'equal_suffix_bytes':suffix,'pass':index_ok}),flush=True)
 old_token=('data-v-'+old_id).encode();new_token=('data-v-'+new_id).encode();token_count=0;new_count=0
 stable_total=stable_mismatch=css_total=css_raw_equal=css_normalized_mismatch=css_token_conflicts=css_count_mismatch=0
 stable_kind=Counter();css_diff_digests=[]
 keyframe_old_total=keyframe_new_total=keyframe_count_mismatch=css_after_keyframe_mismatch=remaining_old_suffix=remaining_new_suffix=0
 keyframe_old_defs=keyframe_new_defs=keyframe_old_refs=keyframe_new_refs=keyframe_unclassified=keyframe_class_count_mismatch=0
 def diagnostic_keyframes(raw,scope_id):
  counts=[];defs=[];refs=[]
  declarations=re.findall(rb'(?:^|[;{])\s*(?:-\w+-)?animation(?:-name)?\s*:\s*([^;}]+)',raw)
  for name in keyframe_names:
   token=re.escape(name+b'-'+scope_id.encode())
   pattern=rb'(?<![-\w])'+token+rb'(?![-\w])'
   definitions=len(re.findall(rb'@(?:-\w+-)?keyframes\s+'+token+rb'(?![-\w])',raw))
   references=sum(len(re.findall(pattern,value)) for value in declarations)
   raw,n=re.subn(pattern,name+b'-DIAGNOSTIC-KEYFRAME-SCOPE',raw);counts.append(n);defs.append(definitions);refs.append(references)
  return raw,counts,defs,refs
 def category(path):
  suffix=Path(path).suffix.lower()
  return suffix if suffix in ('.webp','.png','.jpg','.jpeg','.svg','.woff','.woff2','.ttf','.html','.js','.css','.zip','.gz','.ico','.php','.json') else 'other'
 for k,v in aidx.items():
  if k[0]=='stable' and k[1]!='index.html':
   stable_total+=1
   if b.H(v.read_bytes())!=b.H(cidx[k].read_bytes()):stable_mismatch+=1;stable_kind[category(k[1])]+=1
  elif k[0]=='compiled' and k[2]=='css':
   css_total+=1;old_css=v.read_bytes();new_css=cidx[k].read_bytes()
   conflict=new_token in old_css or old_token in new_css
   nold=old_css.count(old_token);nnew=new_css.count(new_token)
   css_token_conflicts+=int(conflict);css_count_mismatch+=int(nold!=nnew);token_count+=nold;new_count+=nnew
   ob=old_css.replace(old_token,b'data-v-DIAGNOSTIC-SCOPE');nb=new_css.replace(new_token,b'data-v-DIAGNOSTIC-SCOPE')
   css_raw_equal+=int(old_css==new_css)
   if ob!=nb:css_normalized_mismatch+=1;css_diff_digests.append([b.H(ob),b.H(nb)])
   # Never use alternate normalization for pass. This just tests the scoped compiler-suffix hypothesis.
   ka,ca,da,ra=diagnostic_keyframes(ob,old_id);kb,cb,db,rb=diagnostic_keyframes(nb,new_id)
   keyframe_old_total+=sum(ca);keyframe_new_total+=sum(cb);keyframe_count_mismatch+=int(ca!=cb);css_after_keyframe_mismatch+=int(ka!=kb)
   keyframe_old_defs+=sum(da);keyframe_new_defs+=sum(db);keyframe_old_refs+=sum(ra);keyframe_new_refs+=sum(rb)
   keyframe_unclassified+=sum(abs(n-d-r) for n,d,r in zip(ca,da,ra))+sum(abs(n-d-r) for n,d,r in zip(cb,db,rb))
   keyframe_class_count_mismatch+=int(da!=db or ra!=rb)
   remaining_old_suffix+=ka.count(b'-'+old_id.encode());remaining_new_suffix+=kb.count(b'-'+new_id.encode())
 stable_ok=stable_mismatch==0
 css_ok=css_token_conflicts==0 and css_count_mismatch==0 and css_normalized_mismatch==0 and token_count>0
 print('EZ_STARTUP_IDENTITY_STABLE '+j({'total':stable_total,'mismatch':stable_mismatch,'mismatch_categories':dict(stable_kind),'pass':stable_ok}),flush=True)
 print('EZ_STARTUP_IDENTITY_CSS '+j({'total':css_total,'raw_equal':css_raw_equal,'old_token_total':token_count,'new_token_total':new_count,'scope_conflicts':css_token_conflicts,'scope_count_mismatch':css_count_mismatch,'normalized_mismatch':css_normalized_mismatch,'normalized_diff_pair_commitment':b.H(j(sorted(css_diff_digests)).encode()),'pass':css_ok}),flush=True)
 corrected_css_ok=css_token_conflicts==0 and css_count_mismatch==0 and token_count>0 and keyframe_old_total>0 and keyframe_new_total==keyframe_old_total and keyframe_count_mismatch==0 and keyframe_class_count_mismatch==0 and keyframe_unclassified==0 and remaining_old_suffix==0 and remaining_new_suffix==0 and css_after_keyframe_mismatch==0
 print('EZ_STARTUP_IDENTITY_KEYFRAME_OBS '+j({'known_private_name_count':len(keyframe_names),'old_suffix_count':keyframe_old_total,'new_suffix_count':keyframe_new_total,'old_definitions':keyframe_old_defs,'new_definitions':keyframe_new_defs,'old_animation_references':keyframe_old_refs,'new_animation_references':keyframe_new_refs,'unclassified':keyframe_unclassified,'per_css_name_count_mismatch':keyframe_count_mismatch,'per_css_class_count_mismatch':keyframe_class_count_mismatch,'remaining_old_suffix':remaining_old_suffix,'remaining_new_suffix':remaining_new_suffix,'after_only_known_keyframe_suffix_normalization_mismatch':css_after_keyframe_mismatch,'corrected_diagnostic_css_identity':corrected_css_ok,'original_css_identity':css_ok,'release_gate_vote':False}),flush=True)
 t=[k for k in z if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)]
 mismatch=sum(z[k].read_bytes()!=(src/'public'/k).read_bytes() for k in t);tutorial_ok=len(t)==107 and mismatch==0
 print('EZ_STARTUP_IDENTITY_TUTORIAL '+j({'count':len(t),'mismatch':mismatch,'pass':tutorial_ok}),flush=True)
 diag={'manifest':b.canonical(z),'index':b.H(z['index.html'].read_bytes()),'wire':b.wire(z)}
 orig=b.read(BASE_D/'candidate.json');distinct={k:diag[k]!=orig[k] for k in ('manifest','index','wire')};distinct_ok=all(distinct.values())
 print('EZ_STARTUP_IDENTITY_MANIFEST '+j({'diagnostic_sha256':diag,'baseline_sha256':orig,'distinct':distinct,'pass':distinct_ok}),flush=True)
 results={'shape':True,'unique':unique,'index':index_ok,'stable':stable_ok,'css':css_ok,'tutorial':tutorial_ok,'manifest_distinct':distinct_ok}
 original_all=all(results.values())
 other_all=all(v for k,v in results.items() if k not in ('css','unique')) and graph_index_ok and len(aidx)==len(cidx)==413
 corrected_only=other_all and not css_ok and css_normalized_mismatch>0 and corrected_css_ok
 diagnostic_continue=other_all and (css_ok or corrected_only)
 print('EZ_STARTUP_IDENTITY_RESULT '+j({'checks':results,'original_all_pass':original_all,'prior_collision_guard_pass':collision_ok,'module_graph_bijection':True,'graph_index_exact':graph_index_ok,'corrected_only_known_css_suffix':corrected_only,'diagnostic_continue':diagnostic_continue,'compiled_js_bytes_equal_claimed':False,'native_started':False,'diagnostic_only':True,'release_eligible':False,'strict_gate_vote':False}),flush=True)
 if diagnostic_continue:
  b.put(BASE_D/'diagnostic-manifest.json',diag)
  xx=dict(x);xx['candidate_source']=d['diagnostic_source'];xx['index_sha256']=diag['index'];b.render(xx)
 shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(cache,ignore_errors=True)
 req(diagnostic_continue)
 print('EZ_STARTUP_DIAG_BUILD pass local_413_wire409=1 stable_exact=1 index_exact=1 graph_diagnostic_identity=1 compiled_js_bytes_equal_claimed=0 css_corrected_diagnostic_identity='+str(int(corrected_only))+' original_css_identity='+str(int(css_ok))+' manifest_sha256='+diag['manifest']+' index_sha256='+diag['index']+' wire_sha256='+diag['wire']+' not_stage_bytes=1 diagnostic_only=1 release_eligible=0 production=0',flush=True)

def install_observer():
 path=b.R/'ci'/'hark-date-geometry-candidate-oci.sh';s=path.read_text()
 a='python3 ci/hark-geometry-regression-adapt.py "$work/runner.cjs" ci/hark-geometry-regression-tail-webkit-split.cjs';req(s.count(a)==1);s=s.replace(a,a+'\npython3 ci/ez-b6-startup-observation-adapter.py "$work/runner.cjs"')
 a='  python3 ci/hark-geometry-regression-receipt-webkit-split.py "$raw"';req(s.count(a)==1);s=s.replace(a,'  python3 ci/ez-b6-startup-observation-projector.py "$raw" || true\n'+a)
 path.write_text(s)
 for n in ('ez-b6-startup-observation-adapter.py','ez-b6-startup-observation-projector.py'):shutil.copyfile(HERE/n,b.R/'ci'/n)
def sample(mode):
 req(mode in ('normal','cold-reduced'))
 root=BASE_P/('ez-b6-startup-observe-'+mode);root.mkdir(mode=0o700)
 private=root/'private';private.mkdir(mode=0o700)
 diag=b.read(BASE_D/'diagnostic-manifest.json');b.put(private/'candidate.json',diag)
 shutil.copytree(DIST,root/'shop-period-after')
 fixture=BASE_P/'notice-deploy-workflow.yml';shutil.copyfile(fixture,root/'notice-deploy-workflow.yml');(root/'notice-deploy-workflow.yml').chmod(0o600)
 old=(b.D,b.P,b.MODE,os.environ.get('RUNNER_TEMP'));b.D=private;b.P=root;b.MODE=mode;os.environ['RUNNER_TEMP']=str(root)
 native_ok=False
 try:
  try:b.native();native_ok=True
  except Exception:pass
  log=private/'native.log';rows=[]
  if log.is_file() and not log.is_symlink() and log.stat().st_size<=8*1024*1024:
   for line in log.read_text(errors='replace').splitlines():
    if line.startswith('EZ_B6_STARTUP_OBSERVATION '):rows.append(json.loads(line.split(' ',1)[1]))
  if len(rows)!=1:
   print('EZ_STARTUP_DIAG_SAMPLE_UNAVAILABLE mode='+mode+' original_native_pass='+str(int(native_ok))+' diagnostic_only=1 release_eligible=0',flush=True);return {'mode':mode,'complete':False,'original_native_pass':native_ok}
  row=rows[0];req(row.get('mode')==mode and row.get('diagnostic_only') is True and row.get('strict_gate_vote') is False and row.get('release_eligible') is False)
  print('EZ_STARTUP_DIAG_SAMPLE '+j({'mode':mode,'order':ORDER,'original_native_pass':native_ok,'observation':row,'diagnostic_only':True,'release_eligible':False,'strict_gate_vote':False}),flush=True)
  return {'mode':mode,'complete':True,'original_native_pass':native_ok}
 finally:
  b.D,b.P,b.MODE,prior=old
  if prior is None:os.environ.pop('RUNNER_TEMP',None)
  else:os.environ['RUNNER_TEMP']=prior
def native():
 install_observer();modes=['normal','cold-reduced'] if ORDER=='nr' else ['cold-reduced','normal']
 out=[]
 for m in modes:
  print('EZ_STARTUP_DIAG_NATIVE_BEGIN mode='+m+' order='+ORDER,flush=True)
  try:out.append(sample(m))
  except Exception as e:
   print('EZ_STARTUP_DIAG_SAMPLE_ERROR mode='+m+' class='+type(e).__name__+' diagnostic_only=1 release_eligible=0',flush=True);out.append({'mode':m,'complete':False,'original_native_pass':False})
 req([z['mode'] for z in out]==modes)
 ok=all(z['complete'] for z in out);print('EZ_STARTUP_DIAG_TERMINAL '+j({'order':ORDER,'samples':out,'complete':ok,'diagnostic_only':True,'release_eligible':False,'strict_gate_vote':False}),flush=True);req(ok)
if __name__=='__main__':
 try:
  os.umask(0o077);req(ORDER in ('nr','rn') and b.LANE=='candidate' and b.ENGINE=='webkit' and b.MODE=='normal')
  stage=sys.argv[1];{'admit':admit,'remote':remote,'prepare':prepare,'native':native}[stage]()
 except Exception as e:print('EZ_STARTUP_DIAG_FAIL class='+type(e).__name__+' diagnostic_only=1 release_eligible=0 production=0',flush=True);sys.exit(78)
