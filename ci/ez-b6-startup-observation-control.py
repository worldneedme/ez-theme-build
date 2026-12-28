"""Read-only B6 startup diagnostic on private instrumented source; never release vote."""
import importlib.util,os,sys,json,math,re,shutil,subprocess
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('strict_b6',HERE/'ez-demo-direct-geometry-snowcap-v3-b6-geometry-r8.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
b.MARKER='ci/ez-demo-b6-startup-observation-20261229-r1.request'
b.BRANCH='refs/heads/ci/ez-demo-b6-startup-observation-20261229-r1'
BASE_D=b.D;BASE_P=b.P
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
 print('EZ_STARTUP_DIAG_SOURCE pass hop_exact=1 paths=7 blobs=7 template_style_exact=1 existing_work_counts_exact=1 diagnostic_only=1',flush=True)
 return x,d,old_id,new_id
def identity(k):
 m=re.fullmatch(r'(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)',k)
 return ('compiled',m[1],m[2]) if m else ('stable',k)
def normalized_index(m):
 raw=m['index.html'].read_bytes()
 for k in sorted(m,key=len,reverse=True):
  ident=identity(k)
  if ident[0]=='compiled':raw=raw.replace(k.encode(),(ident[1]+'.HASH.'+ident[2]).encode())
 return raw
def prepare():
 src=b.R/'.ez-startup-diagnostic';dst=b.R/'.ez-period-candidate';req(not dst.exists())
 x,d,old_id,new_id=verify_diag(src)
 shutil.copytree(src,dst,symlinks=True)
 subprocess.run(['git','-C',str(dst),'-c','core.hooksPath=/dev/null','checkout','-q','--detach',x['candidate_source']],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 b.prepare() # exact B6 baseline source build, stage/fixed and old proof
 req(not dst.exists())
 base=b.maps(BASE_P/'shop-period-after')
 req(len(base)==413)
 # Separate local diagnostic build, same original fixed package shape required.
 req(verify_diag(src)==(x,d,old_id,new_id));req(not DIST.exists())
 env=b.envsafe();home=BASE_D/'diagnostic-home';home.mkdir(mode=0o700);env['HOME']=str(home);cache=BASE_D/'diagnostic-cache';env['npm_config_cache']=str(cache)
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'diagnostic-npm',src,env,480)
 b.capt(['npm','run','build','--','--outDir',str(DIST)],'diagnostic-build',src,env,480)
 z=b.maps(DIST);a=Counter(map(identity,base));c=Counter(map(identity,z))
 add=sum((c-a).values());missing=sum((a-c).values())
 print('EZ_STARTUP_DIAG_SHAPE raw='+str(len(z))+' expected=413 normalized_add='+str(add)+' normalized_missing='+str(missing)+' diagnostic_only=1',flush=True)
 req(len(z)==413 and {k for k in z if b.blocked(k)}==b.EXCLUDED and a==c)
 aidx={identity(k):v for k,v in base.items()};cidx={identity(k):v for k,v in z.items()};req(len(aidx)==len(base) and len(cidx)==len(z))
 req(normalized_index(base)==normalized_index(z))
 old_token=('data-v-'+old_id).encode();new_token=('data-v-'+new_id).encode();token_count=0
 for k,v in aidx.items():
  if k[0]=='stable' and k[1]!='index.html':req(b.H(v.read_bytes())==b.H(cidx[k].read_bytes()))
  elif k[0]=='compiled' and k[2]=='css':
   old_css=v.read_bytes();new_css=cidx[k].read_bytes()
   req(new_token not in old_css and old_token not in new_css and old_css.count(old_token)==new_css.count(new_token))
   token_count+=old_css.count(old_token)
   req(old_css.replace(old_token,b'data-v-DIAGNOSTIC-SCOPE')==new_css.replace(new_token,b'data-v-DIAGNOSTIC-SCOPE'))
 req(token_count>0)
 t=[k for k in z if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)]
 req(len(t)==107 and all(z[k].read_bytes()==(src/'public'/k).read_bytes() for k in t))
 diag={'manifest':b.canonical(z),'index':b.H(z['index.html'].read_bytes()),'wire':b.wire(z)}
 orig=b.read(BASE_D/'candidate.json');req(diag['manifest']!=orig['manifest'] and diag['index']!=orig['index'] and diag['wire']!=orig['wire'])
 b.put(BASE_D/'diagnostic-manifest.json',diag)
 # Render only isolated runner templates for the diagnostic artifact's own exact identity.
 xx=dict(x);xx['candidate_source']=d['diagnostic_source'];xx['index_sha256']=diag['index'];b.render(xx)
 shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(cache,ignore_errors=True)
 print('EZ_STARTUP_DIAG_BUILD pass local_413_wire409=1 stable_exact=1 css_exact_after_only_dashboard_scope_id_normalization=1 normalized_index_exact=1 tutorials107=1 manifest_sha256='+diag['manifest']+' index_sha256='+diag['index']+' wire_sha256='+diag['wire']+' not_stage_bytes=1 diagnostic_only=1 release_eligible=0 production=0',flush=True)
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
