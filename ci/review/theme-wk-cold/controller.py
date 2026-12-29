"""Strict WK normal, new local theme identity; fixed B6 remains unchanged."""
import hashlib,importlib.util,os,re,json,sys,shutil,subprocess,urllib.request,urllib.parse,urllib.error
from pathlib import Path
W=Path(os.environ['GITHUB_WORKSPACE']);C=W/'control';S=W/'strict-reference';HERE=C/'ci/review/theme-wk-cold'
STRICT_REF='c9f07209709926cf7df9c73652a810dbd74a1751'
STRICT_FILE='ci/ez-demo-direct-geometry-snowcap-v3-b6-geometry-r8.py'
STRICT_SHA='bfc8af603ceb3743eb377c2c62fef11edd4e5544d3ca46e9725ec7d183728263'
FUTURE_BRANCH='refs/heads/ci/ez-demo-theme-wk-cold-passive-20261229-r2'
FUTURE_MARKER='ci/ez-demo-theme-wk-cold-passive-20261229-r2.request'
EXTRA='theme_candidate_source theme_old_blob theme_new_blob theme_hop_numstat_sha256 theme_union_numstat_sha256 theme_wire_sha256 prior_dual_run prior_dual_trigger prior_theme_run prior_theme_trigger reduced_candidate_source reduced_new_blob reduced_hop_numstat_sha256 reduced_union_numstat_sha256 prior_b8_run prior_b8_trigger b8_canonical_sha256 b8_index_sha1 b8_index_sha256 toast_candidate_source toast_app_old_blob toast_app_new_blob toast_view_old_blob toast_view_new_blob toast_hop_numstat_sha256 toast_union_numstat_sha256 toast_compiled_token1 toast_compiled_token2 prior_b8_cold_run prior_b8_cold_trigger prior_b9_run prior_b9_trigger b9_wire_sha256 b9_canonical_sha256 b9_index_sha1 b9_index_sha256 prior_b9_cold_run prior_b9_cold_trigger'.split()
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
 branch=FUTURE_BRANCH.removeprefix('refs/heads/');path='.github/workflows/ez-demo-theme-wk-cold-passive-20261229-r2.yml'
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
 public_reference();req(ARM=='strict' and b.LANE=='candidate' and b.MODE=='normal' and b.ENGINE=='webkit')
 raw=os.environ['INPUT_JSON'];q=json.loads(raw,object_pairs_hook=b.uniq)
 req(set(q)==set(b.FIELDS)|set(EXTRA) and all(type(v)is str for v in q.values()))
 extra={k:q[k] for k in EXTRA};base={k:q[k] for k in b.FIELDS}
 for k,v in extra.items():req(re.fullmatch('[A-Za-z][A-Za-z0-9-]{5,48}' if k.startswith('toast_compiled_token') else '[1-9][0-9]{0,18}' if k.endswith('_run') else '[a-f0-9]{64}' if k.endswith('_sha256') else '[a-f0-9]{40}',v))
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
 print('EZ_THEME_COLD_ADMIT exact_original=1 prior_red_preserved=1 new_local_only=1 production=0',flush=True)
def remote():
 public_reference();b.remotecheck()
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
def prepare():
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
def native():
 public_reference();b.C=S
 # Preserve original prefix, witness, template and adapter byte checks. Add the
 # diagnostic adapter only to the isolated generated runner after original adaptation.
 src=C/'ci/review/theme-wk-cold/passive-adapt.py';observer=C/'ci/review/theme-wk-cold/passive-observer.js'
 for p in (src,observer):req(p.is_file() and not p.is_symlink());dest=b.R/'ci'/p.name;req(not dest.exists());shutil.copyfile(p,dest);dest.chmod(0o600)
 shell=b.R/'ci/hark-date-geometry-candidate-oci.sh'
 text=shell.read_text()
 anchor='python3 ci/hark-geometry-regression-adapt.py "$work/runner.cjs" ci/hark-geometry-regression-tail-webkit-split.cjs'
 req(text.count(anchor)==1);shell.write_text(text.replace(anchor,anchor+'\npython3 -I -B ci/passive-adapt.py "$work/runner.cjs" ci/passive-observer.js',1))
 # Existing native path and actual witness result preserved, but no release vote.
 print('EZ_B9_PASSIVE_ORIGINAL_RESULT_ONLY diagnostic_vote=0 strict_vote=0',flush=True)
 ok=False
 try:b.native();ok=True
 except Exception:pass
 p=BASE_D/'native.log';req(p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024*1024)
 rows=[]
 for line in p.read_text(errors='replace').splitlines():
  if not line.startswith('HARK_GEOMETRY_REGRESSION '):continue
  q=json.loads(line.split(' ',1)[1]);t=q.get('diagTimeline')
  if q.get('phase')!='cold' or t is None:continue
  def checked(stage,value):
   if not value:
    print('EZ_B9_PASSIVE_RECEIPT_FAIL reason='+stage+' strict_vote=0 diagnostic_vote=0',flush=True);raise RuntimeError()
  checked('schema',type(t)is dict and set(t)=={'readyStart','stop','rows','supported','entries','mutations','overflow','visible','focused'} and type(t['rows'])is list and len(t['rows'])<=64 and type(t['entries'])is list and len(t['entries'])<=64)
  finite=lambda x:type(x) in (int,float) and 0<=x<=1000000
  checked('time_and_caps',finite(t['readyStart']) and finite(t['stop']) and t['stop']>=t['readyStart'] and type(t['mutations'])is int and 0<=t['mutations']<=512 and all(type(t[k])is bool for k in ('overflow','visible','focused')))
  events=["login-route","dashboard-route","login-submit","card","card-loaded","portal","portal-active","art","art-ready-at-observation","art-load","art-error","card-start","card-end","card-cancel","wrapper-start","wrapper-end","wrapper-cancel","visibility","focus","blur"];entries=["longtask","paint"]
  checked('event_codes',all(type(v)is list and len(v)==3 and type(v[0])is int and 0<=v[0]<len(events) and finite(v[1]) and v[1]<=t['stop'] and type(v[2])is bool for v in t['rows']))
  checked('support',type(t['supported'])is dict and set(t['supported'])=={'longtask','paint'} and all(type(v)is bool for v in t['supported'].values()))
  checked('entry_codes',all(type(v)is list and len(v)==3 and type(v[0])is int and 0<=v[0]<len(entries) and finite(v[1]) and v[1]<=t['stop'] and finite(v[2]) and t['supported'][entries[v[0]]] for v in t['entries']))
  decoded=dict(t,rows=[[events[k],tm,trust] for k,tm,trust in t['rows']],entries=[[entries[k],tm,duration] for k,tm,duration in t['entries']])
  rows.append(decoded);print('EZ_B9_PASSIVE_TIMELINE '+json.dumps(decoded,separators=(',',':'),sort_keys=True),flush=True)
 if len(rows)!=1:print('EZ_B9_PASSIVE_RECEIPT_FAIL reason='+('timeline_absent' if not rows else 'duplicate')+' strict_vote=0 diagnostic_vote=0',flush=True)
 req(len(rows)<=1)
 b.put(BASE_D/'theme-native.json',{'original_native_pass':ok,'timeline_sample':len(rows)==1})
 print('EZ_B9_PASSIVE_OUTCOME original_native_result='+('pass' if ok else 'fail')+' timeline_sample='+str(int(bool(rows)))+' strict_vote=0 diagnostic_vote=0 production=0',flush=True)
 req(bool(rows))
def final():
 public_reference();b.remotecheck()
 p=BASE_D/'theme-native.json';q=b.read(p) if p.is_file() and not p.is_symlink() else {}
 print('EZ_B9_PASSIVE_FINAL timeline_sample='+str(int(q.get('timeline_sample') is True))+' original_native_result='+('pass' if q.get('original_native_pass') is True else 'fail')+' strict_vote=0 diagnostic_vote=0 prior_red_preserved=1 production=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);req(ARM=='strict');{'admit':admit,'remote':remote,'prepare':prepare,'native':native,'final':final}[sys.argv[1]]()
 except Exception as e:
  print('EZ_B9_PASSIVE_FAIL stage='+sys.argv[1]+' class='+type(e).__name__+' strict_vote=0 diagnostic_vote=0 production=0',flush=True);sys.exit(78)
