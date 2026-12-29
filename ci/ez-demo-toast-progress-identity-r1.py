"""Build and native-check exact private theme continuity candidate, no deploy."""
import ast,hashlib,importlib.util,json,math,os,re,shutil,subprocess,sys,tempfile,urllib.error,urllib.parse,urllib.request,time
from pathlib import Path
spec=importlib.util.spec_from_file_location('diag',Path(__file__).with_name('ez-demo-snowcap-desktop-theme-r1.py'))
d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
n=d.n;b=d.b;req=b.req;proof=n.proof;engine=n.engine;lane=n.lane;theme=os.environ.get('POST_THEME','light');kind=os.environ.get('TEST_KIND','warm')
MARKER='ci/ez-demo-snowcap-toast-progress-identity-20261229-r1.request'
b.MARKER=n.MARKER=d.MARKER=MARKER
extra=b.P/'theme-continuity-extra.json';oldwire=b.P/'theme-continuity-old-wire'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-toast-progress-identity-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-toast-progress-identity-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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

def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 fields={'theme_candidate_source','theme_old_blob','theme_new_blob','theme_hop_numstat_sha256','theme_union_numstat_sha256','prior_theme_diag_run','prior_theme_diag_trigger','continuity_wire_sha256','prior_continuity_run','prior_continuity_trigger','prior_target_run','prior_target_trigger','reduced_candidate_source','reduced_new_blob','reduced_hop_numstat_sha256','reduced_union_numstat_sha256','prior_b8_run','prior_b8_trigger','b8_wire_sha256','b8_canonical_sha256','b8_index_sha1','b8_index_sha256','toast_candidate_source','toast_app_old_blob','toast_app_new_blob','toast_view_old_blob','toast_view_new_blob','toast_hop_numstat_sha256','toast_union_numstat_sha256','prior_shed_diag_run','prior_shed_diag_trigger','toast_compiled_token1','toast_compiled_token2','prior_toast_full_run','prior_toast_full_trigger','toast_canonical_sha256','toast_wire_sha256','toast_index_sha1','toast_index_sha256','prior_toast_lifecycle_run','prior_toast_lifecycle_trigger','prior_status_diag_run','prior_status_diag_trigger','b10_candidate_source','b10_old_reset_blob','b10_new_reset_blob','b10_hop_numstat_sha256','b10_union_numstat_sha256'}
 z={k:x.pop(k) for k in fields}
 for k,v in z.items():
  req(type(v)is str and re.fullmatch('[A-Za-z][A-Za-z0-9-]{5,48}' if k.startswith('toast_compiled_token') else '[0-9]{6,20}' if k.endswith('_run') else '[a-f0-9]{64}' if k.endswith('sha256') else '[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 req(z['toast_compiled_token1']!=z['toast_compiled_token2'])
 req(z['theme_candidate_source']!=x['candidate_source'] and z['theme_old_blob']!=z['theme_new_blob'])
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(s):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['prior_theme_diag_run']+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-theme-continuity'})
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 m=get('');path='.github/workflows/ez-demo-snowcap-desktop-theme-20261229-r1.yml'
 req(m['head_sha']==z['prior_theme_diag_trigger'] and m['conclusion']=='failure' and m['status']=='completed' and m['event']=='push' and m['run_attempt']==1 and m['path'] in (path,path+'@refs/heads/ci/ez-demo-snowcap-desktop-theme-20261229-r1'))
 j=get('/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {a['name']:a['conclusion'] for a in j['jobs']}=={'native (candidate, chromium, light)':'failure','native (candidate, webkit, light)':'failure','verdict':'failure'})
 for field,head,workflow in [('prior_continuity_run','prior_continuity_trigger','ez-demo-snowcap-theme-continuity-20261229-r1'),('prior_target_run','prior_target_trigger','ez-demo-snowcap-theme-diagnostic-20261229-r1')]:
  def prior(s):
   q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z[field]+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-theme-continuity'})
   with op.open(q,timeout=15) as r:
    raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
  m=prior('');path='.github/workflows/'+workflow+'.yml'
  req(m['head_sha']==z[head] and m['status']=='completed' and m['conclusion']=='failure' and m['event']=='push' and m['run_attempt']==1 and m['path'] in (path,path+'@refs/heads/ci/'+workflow))
  j=prior('/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {a['name']:a['conclusion'] for a in j['jobs']}=={'native (candidate, chromium)':'failure','native (candidate, webkit)':'failure','verdict':'failure'})
 def b8prior(s):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['prior_b8_run']+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-theme-diagnostic'})
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 m=b8prior('');oldpath='.github/workflows/ez-demo-snowcap-theme-continuity-20261229-r2.yml'
 req(m['head_sha']==z['prior_b8_trigger'] and m['status']=='completed' and m['conclusion']=='failure' and m['event']=='push' and m['run_attempt']==1 and m['path'] in (oldpath,oldpath+'@refs/heads/ci/ez-demo-snowcap-theme-continuity-20261229-r2'))
 j=b8prior('/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {a['name']:a['conclusion'] for a in j['jobs']}=={'native_ch':'failure','native_wk':'failure','verdict':'failure'})
 def prior_shed(s):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['prior_shed_diag_run']+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-theme-diagnostic'})
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 m=prior_shed('');priorpath='.github/workflows/ez-demo-snowcap-theme-shed-early-diagnostic-20261229-r1.yml'
 req(m['head_sha']==z['prior_shed_diag_trigger'] and m['status']=='completed' and m['conclusion']=='failure' and m['event']=='push' and m['run_attempt']==1 and m['path'] in (priorpath,priorpath+'@refs/heads/ci/ez-demo-snowcap-theme-shed-early-diagnostic-20261229-r1'))
 j=prior_shed('/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {a['name']:a['conclusion'] for a in j['jobs']}=={'native_ch':'failure','native_wk':'failure','verdict':'failure'})
 def prior_toast_full(s):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['prior_toast_full_run']+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-toast-lifecycle'})
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 m=prior_toast_full('');priorpath='.github/workflows/ez-demo-snowcap-theme-toast-continuity-20261229-r1.yml'
 req(m['head_sha']==z['prior_toast_full_trigger'] and m['status']=='completed' and m['conclusion']=='failure' and m['event']=='push' and m['run_attempt']==1 and m['path'] in (priorpath,priorpath+'@refs/heads/ci/ez-demo-snowcap-theme-toast-continuity-20261229-r1'))
 j=prior_toast_full('/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {a['name']:a['conclusion'] for a in j['jobs']}=={'native_ch':'success','native_wk':'failure','verdict':'failure'})
 def prior_toast_lifecycle(s):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['prior_toast_lifecycle_run']+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-toast-status-diagnostic'})
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 m=prior_toast_lifecycle('');priorpath='.github/workflows/ez-demo-snowcap-toast-native-lifecycle-20261229-r1.yml'
 req(m['head_sha']==z['prior_toast_lifecycle_trigger'] and m['status']=='completed' and m['conclusion']=='failure' and m['event']=='push' and m['run_attempt']==1 and m['path'] in (priorpath,priorpath+'@refs/heads/ci/ez-demo-snowcap-toast-native-lifecycle-20261229-r1'))
 j=prior_toast_lifecycle('/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {a['name']:a['conclusion'] for a in j['jobs']}=={'native_ch':'failure','native_wk':'failure','verdict':'failure'})
 def prior_status(s):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['prior_status_diag_run']+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-toast-progress-identity'})
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 m=prior_status('');priorpath='.github/workflows/ez-demo-snowcap-toast-status-diagnostic-20261229-r1.yml'
 req(m['head_sha']==z['prior_status_diag_trigger'] and m['status']=='completed' and m['conclusion']=='failure' and m['event']=='push' and m['run_attempt']==1 and m['path'] in (priorpath,priorpath+'@refs/heads/ci/ez-demo-snowcap-toast-status-diagnostic-20261229-r1'))
 j=prior_status('/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {a['name']:a['conclusion'] for a in j['jobs']}=={'native_ch':'success','native_wk':'failure','verdict':'failure'})
 req(z['b10_candidate_source'] not in (z['toast_candidate_source'],z['reduced_candidate_source'],z['theme_candidate_source'],x['candidate_source']) and z['b10_old_reset_blob']==z['reduced_new_blob'] and z['b10_new_reset_blob']!=z['b10_old_reset_blob'])
 req(z['toast_candidate_source'] not in (z['reduced_candidate_source'],z['theme_candidate_source'],x['candidate_source']))
 req(z['reduced_candidate_source'] not in (z['theme_candidate_source'],x['candidate_source']) and z['reduced_new_blob'] not in (z['theme_old_blob'],z['theme_new_blob']))
 os.environ['INPUT_JSON']=b.canon(x);d.admit();n.put(extra,z)
def prove(s,x):
 z=n.read(extra);a=x['candidate_source'];m=z['theme_candidate_source'];v=z['reduced_candidate_source'];k='src/assets/styles/base/reset.scss'
 req(b.git(s,'rev-parse','HEAD')==v and not b.git(s,'status','--porcelain') and b.git(s,'show','-s','--format=%P',m)==a and b.git(s,'merge-base',a,m)==a)
 req(b.git(s,'diff','--name-status','--no-renames',a,m)=='M\t'+k and b.git(s,'diff','--numstat','--no-renames',a,m)=='8\t0\t'+k and b.h(b.git(s,'diff','--numstat','--no-renames',a,m).encode())==z['theme_hop_numstat_sha256'])
 req(b.git(s,'rev-parse',a+':'+k)==z['theme_old_blob'] and b.git(s,'rev-parse',m+':'+k)==z['theme_new_blob'])
 union=b.git(s,'diff','--numstat','--no-renames',x['previous_source'],m)
 req(len(union.splitlines())==6 and b.h(union.encode())==z['theme_union_numstat_sha256'] and b.git(s,'rev-list','--count',x['previous_source']+'..'+m)=='7')
 old=subprocess.check_output(['git','-C',str(s),'show',a+':'+k],stderr=subprocess.DEVNULL);new=subprocess.check_output(['git','-C',str(s),'show',m+':'+k],stderr=subprocess.DEVNULL)
 insert=b"// Keep the welcome card's existing entrance identity through a theme commit.\n// Its scoped fill mode is backwards; all other theme animation resets remain.\n@media (prefers-reduced-motion: no-preference) {\n  body.theme-switching .dashboard-container .welcome-card.card-animate {\n    animation: cardFadeUp .35s ease backwards !important;\n  }\n}\n\n"
 req(new.count(insert)==1 and insert not in old and new.replace(insert,b'',1)==old)
 req(b.git(s,'show','-s','--format=%P',v)==m and b.git(s,'merge-base',m,v)==m and b.git(s,'diff','--name-status','--no-renames',m,v)=='M\t'+k and b.git(s,'diff','--numstat','--no-renames',m,v)=='7\t0\t'+k and b.h(b.git(s,'diff','--numstat','--no-renames',m,v).encode())==z['reduced_hop_numstat_sha256'])
 req(b.git(s,'rev-parse',v+':'+k)==z['reduced_new_blob'])
 union2=b.git(s,'diff','--numstat','--no-renames',x['previous_source'],v)
 req(len(union2.splitlines())==6 and b.h(union2.encode())==z['reduced_union_numstat_sha256'] and b.git(s,'rev-list','--count',x['previous_source']+'..'+v)=='8')
 final=(s/k).read_bytes();req(b.git(s,'hash-object',str(s/k))==z['reduced_new_blob'] and final!=new)
 with tempfile.TemporaryDirectory(prefix='ez-theme-reverse-',dir=b.P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v)
  for prev,next_ref in ((m,v),(a,m)):
   patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',prev,next_ref);idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',prev))
 print('EZ_THEME_PRIVATE_CHAIN exact_new_hops=2 union6=1 reverse_index=1 original_B6_proved=1 no_values=1',flush=True)
def compare_wire():
 a=b.mapfiles(oldwire);c=b.mapfiles(b.wire);req(len(a)==len(c)==409)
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
 req(tuts==107 and changed>0)
 print('EZ_THEME_BUILD_COMPARE normalized409=1 tutorials107=1 strict_css_additions=2 all_changed_explained=1 changed_files='+str(changed)+' production=0',flush=True)
def prepare():
 n.prepare();req(not oldwire.exists());b.wire.rename(oldwire)
 src=b.W/'theme-source';req(src.is_dir() and not (b.W/'source').exists());src.rename(b.W/'source')
 b.prove_chain=prove
 original_map=b.mapfiles;canonical=[];excluded_base=[]
 def capture_map(root):
  z=original_map(root)
  if len(z)==413:
   rows=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(z.items())]
   canonical.append(b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii')))
   excluded_base.append({k:b.h(v.read_bytes()) for k,v in z.items() if b.blocked(k)})
  return z
 b.mapfiles=capture_map
 try:b.build()
 finally:b.mapfiles=original_map
 req(len(canonical)==1 and len(excluded_base)==1 and len(excluded_base[0])==4);compare_wire()
 data=b.mapfiles(b.wire);rows=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(data.items())];wh=b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))
 i1=hashlib.sha1(data['index.html'].read_bytes()).hexdigest();i2=b.h(data['index.html'].read_bytes())
 z=n.read(extra);req((wh,canonical[0],i1,i2)==(z['b8_wire_sha256'],z['b8_canonical_sha256'],z['b8_index_sha1'],z['b8_index_sha256']))
 print('EZ_THEME_B8_BASELINE exact413_409_107=1 expected_digest4=1 no_values=1 production=0',flush=True)
 bw=b.P/'theme-b8-baseline-wire';req(not bw.exists());b.wire.rename(bw)
 toast=b.W/'toast-source';req(toast.is_dir() and not (b.W/'source').exists());toast.rename(b.W/'source')
 b.prove_chain=prove_toast
 canonical=[];excluded=[]
 def capture_toast(root):
  v=original_map(root)
  if len(v)==413:
   rows=[[k,b.h(p.read_bytes()),p.stat().st_size] for k,p in sorted(v.items())]
   canonical.append(b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii')))
   excluded.append({k:b.h(p.read_bytes()) for k,p in v.items() if b.blocked(k)})
  return v
 b.mapfiles=capture_toast
 try:b.build()
 finally:b.mapfiles=original_map
 req(len(canonical)==1 and excluded==excluded_base);compare_toast_wire(bw,z)
 data=b.mapfiles(b.wire);rows=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(data.items())];wh=b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))
 i1=hashlib.sha1(data['index.html'].read_bytes()).hexdigest();i2=b.h(data['index.html'].read_bytes())
 req(wh!=z['b8_wire_sha256'] and canonical[0]!=z['b8_canonical_sha256'] and i1!=z['b8_index_sha1'] and i2!=z['b8_index_sha256'])
 req((wh,canonical[0],i1,i2)==(z['toast_wire_sha256'],z['toast_canonical_sha256'],z['toast_index_sha1'],z['toast_index_sha256']))
 print('EZ_TOAST_PINNED_BYTES exact_expected4=1 canonical413=1 wire409=1 tutorials107=1 exclusions4=1 no_values=1 production=0',flush=True)
 b9wire=b.P/'theme-b9-baseline-wire';req(not b9wire.exists());b.wire.rename(b9wire)
 src=b.W/'progress-source';req(src.is_dir() and not (b.W/'source').exists());src.rename(b.W/'source')
 b.prove_chain=prove_progress
 canonical=[];excluded=[]
 b.mapfiles=capture_toast
 try:b.build()
 finally:b.mapfiles=original_map
 req(len(canonical)==1 and excluded==excluded_base)
 compare_progress_wire(b9wire)
 data=b.mapfiles(b.wire);rows=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(data.items())]
 w=b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'));i1=hashlib.sha1(data['index.html'].read_bytes()).hexdigest();i2=b.h(data['index.html'].read_bytes())
 req((w,canonical[0],i1,i2)!=(z['toast_wire_sha256'],z['toast_canonical_sha256'],z['toast_index_sha1'],z['toast_index_sha256']) and all(a!=c for a,c in zip((w,canonical[0],i1,i2),(z['toast_wire_sha256'],z['toast_canonical_sha256'],z['toast_index_sha1'],z['toast_index_sha256']))))
 print('EZ_TOAST_PROGRESS_BYTES canonical413='+canonical[0]+' wire409='+w+' index_sha1='+i1+' index_sha256='+i2+' tutorials107=1 exclusions4=1 prior_exact4=1 no_values=1 production=0',flush=True)
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('exact_expected=1\ncanonical='+canonical[0]+'\nwire='+w+'\nindex1='+i1+'\nindex2='+i2+'\n')

def prove_toast(s,x):
 z=n.read(extra);prev=z['reduced_candidate_source'];v=z['toast_candidate_source']
 paths={'src/App.vue':('1','1','toast_app_old_blob','toast_app_new_blob'),'src/components/common/Toast.vue':('15','1','toast_view_old_blob','toast_view_new_blob')}
 req(b.git(s,'rev-parse','HEAD')==v and not b.git(s,'status','--porcelain') and b.git(s,'show','-s','--format=%P',v)==prev and b.git(s,'merge-base',prev,v)==prev)
 req(b.git(s,'diff','--name-status','--no-renames',prev,v).splitlines()==['M\t'+k for k in sorted(paths)])
 hop=b.git(s,'diff','--numstat','--no-renames',prev,v)
 req(hop.splitlines()==[p[0]+'\t'+p[1]+'\t'+k for k,p in sorted(paths.items())] and b.h(hop.encode())==z['toast_hop_numstat_sha256'])
 union=b.git(s,'diff','--numstat','--no-renames',x['previous_source'],v)
 req(len(union.splitlines())==8 and b.h(union.encode())==z['toast_union_numstat_sha256'] and b.git(s,'rev-list','--count',x['previous_source']+'..'+v)=='9')
 for k,(_,_,old,new) in paths.items():
  req(z[old]!=z[new] and b.git(s,'rev-parse',prev+':'+k)==z[old] and b.git(s,'rev-parse',v+':'+k)==z[new] and b.git(s,'hash-object',str(s/k))==z[new])
 with tempfile.TemporaryDirectory(prefix='ez-toast-reverse-',dir=b.P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v)
  patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',prev,v);req(bool(patch))
  idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch)
  req(not idx('diff','--cached','--no-ext-diff','--exit-code',prev))
 print('EZ_TOAST_PRIVATE_CHAIN exact_two_paths=1 union8=1 reverse_index=1 original_B8_proved=1 no_values=1 production=0',flush=True)

def compare_toast_wire(prior,z):
 a=b.mapfiles(prior);c=b.mapfiles(b.wire);req(len(a)==len(c)==409)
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
 req(tuts==107 and changed_js>0 and changed_css>0 and seen=={0,1})
 print('EZ_TOAST_BUILD_COMPARE normalized_paths409=1 tutorials107=1 unchanged_noncode=1 changed_js_groups='+str(changed_js)+' changed_css_groups='+str(changed_css)+' deterministic_refs='+str(refs)+' exact_two_source_files=1 no_values=1 production=0',flush=True)


def prove_progress(s,x):
 z=n.read(extra);prev=z['toast_candidate_source'];v=z['b10_candidate_source'];path='src/assets/styles/base/reset.scss'
 req(b.git(s,'rev-parse','HEAD')==v and not b.git(s,'status','--porcelain') and b.git(s,'show','-s','--format=%P',v)==prev and b.git(s,'merge-base',prev,v)==prev)
 req(b.git(s,'diff','--name-status','--no-renames',prev,v).splitlines()==['M\t'+path])
 hop=b.git(s,'diff','--numstat','--no-renames',prev,v);req(hop.splitlines()==['5\t0\t'+path] and b.h(hop.encode())==z['b10_hop_numstat_sha256'])
 union=b.git(s,'diff','--numstat','--no-renames',x['previous_source'],v);req(len(union.splitlines())==8 and b.h(union.encode())==z['b10_union_numstat_sha256'] and b.git(s,'rev-list','--count',x['previous_source']+'..'+v)=='10')
 req(b.git(s,'rev-parse',prev+':'+path)==z['b10_old_reset_blob'] and b.git(s,'rev-parse',v+':'+path)==z['b10_new_reset_blob'] and b.git(s,'hash-object',str(s/path))==z['b10_new_reset_blob'])
 old=b"body.theme-switching *,\nbody.theme-switching *::before,\nbody.theme-switching *::after {\n  transition: none !important;\n  animation: none !important;\n}"
 new=b"body.theme-switching *,\nbody.theme-switching *::before,\nbody.theme-switching *::after {\n  transition: none !important;\n}\n\nbody.theme-switching :where(*:not(.toast-progress-bar)),\nbody.theme-switching *::before,\nbody.theme-switching *::after {\n  animation: none !important;\n}"
 original=subprocess.check_output(['git','-C',str(s),'show',prev+':'+path]);actual=(s/path).read_bytes();req(original.count(old)==1 and actual.count(new)==1 and actual.replace(new,old,1)==original and original.replace(old,new,1)==actual)
 with tempfile.TemporaryDirectory(prefix='ez-progress-reverse-',dir=b.P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v);patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',prev,v);req(bool(patch));idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--no-ext-diff','--exit-code',prev))
 print('EZ_TOAST_PROGRESS_SOURCE one_file=1 exact_inverse=1 union8_hop10=1 unchanged_transition=1 unchanged_pseudo=1 zero_specificity=1 no_values=1 production=0',flush=True)

def compare_progress_wire(prior):
 a=b.mapfiles(prior);c=b.mapfiles(b.wire);req(len(a)==len(c)==409)
 def key(k):return re.sub(r'^(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)$',r'\1.@.\2',k)
 def groups(x):
  g={}
  for k in x:g.setdefault(key(k),[]).append(k)
  return g
 ga,gc=groups(a),groups(c);req(set(ga)==set(gc) and all(len(ga[k])==len(gc[k]) for k in ga))
 pattern=re.compile(rb'(?P<selectors>body\.theme-switching[^{}]*?)\{(?P<declarations>[^{}]*)\}')
 base_selectors={b'body.theme-switching *',b'body.theme-switching *::before',b'body.theme-switching *::after'}
 progress_selectors=(base_selectors-{b'body.theme-switching *'})|{b'body.theme-switching :where(*:not(.toast-progress-bar))'}
 def sels(raw):
  vals=[re.sub(rb'\s+',b' ',v.strip()).replace(b' *:before',b' *::before').replace(b' *:after',b' *::after').replace(b':where(:not(',b':where(*:not(') for v in raw.split(b',')]
  return set(vals) if len(vals)==len(set(vals))==3 else set()
 def decl(raw):return {re.sub(rb'\s+',b'',v) for v in raw.strip().rstrip(b';').split(b';')}
 trans=b'transition:none!important';anim=b'animation:none!important'
 def full(data,m):return not data[:m.start()].rstrip() or data[:m.start()].rstrip().endswith(b'}')
 olds=[]
 for k,v in a.items():
  if k.startswith('static/css/'):
   data=v.read_bytes()
   for m in pattern.finditer(data):
    if full(data,m) and sels(m.group('selectors'))==base_selectors and decl(m.group('declarations'))=={trans,anim}: olds.append((k,m.group()))
 req(len(olds)==1)
 stripped={};changed=0
 for k,v in c.items():
  data=v.read_bytes()
  if k.startswith('static/css/'):
   matches=[m for m in pattern.finditer(data) if full(data,m) and sels(m.group('selectors'))==base_selectors and decl(m.group('declarations'))=={trans}]
   other=[m for m in pattern.finditer(data) if full(data,m) and sels(m.group('selectors'))==progress_selectors and decl(m.group('declarations'))=={anim}]
   if matches or other:
    req(len(matches)==len(other)==1 and key(k)==key(olds[0][0]));x,y=sorted((matches[0],other[0]),key=lambda m:m.start());req(x.end()<=y.start() and not data[x.end():y.start()].strip());data=data[:x.start()]+olds[0][1]+data[y.end():];changed+=1
  stripped[k]=data
 req(changed==1)
 def normal(raw,mapping):
  if not mapping:return raw
  return re.sub(b'|'.join(re.escape(v) for v in sorted(mapping,key=len,reverse=True)),lambda m:mapping[m.group()],raw)
 def names(g):return {Path(k).name.encode():key(k).encode() for k in g if key(k)!=k}
 na,nc=names(a),names(c);pairs={}
 for k in ga:
  x,y=ga[k],gc[k]
  if len(x)==1:pairs[y[0]]=x[0];continue
  aa={hashlib.sha256(normal(a[v].read_bytes(),na)).hexdigest():v for v in x};cc={hashlib.sha256(normal(stripped[v],nc)).hexdigest():v for v in y};req(len(aa)==len(x)==len(cc) and set(aa)==set(cc));pairs.update({cc[q]:aa[q] for q in aa})
 req(len(pairs)==409 and len(set(pairs.values()))==409);repl={Path(k).name.encode():Path(v).name.encode() for k,v in pairs.items() if k!=v};req(len(repl)==sum(k!=v for k,v in pairs.items()))
 tuts=refs=0
 for k,v in pairs.items():
  raw=c[k].read_bytes();old=a[v].read_bytes()
  if k.startswith(('static/js/','static/css/')) or k=='index.html':req(normal(stripped[k],repl)==old)
  else:req(k==v and raw==old)
  refs+=int(k!=v or raw!=old)
  if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k):tuts+=1;req(k==v and raw==old)
 req(tuts==107 and refs>0)
 print('EZ_TOAST_PROGRESS_BUILD_COMPARE normalized409=1 tutorials107=1 exact_css_pair_reverse=1 all_other_explained=1 changed_files='+str(refs)+' production=0 no_values=1',flush=True)

def witness():
 n.witness()
 f=proof/'ez-snowcap-native-b6-r1.cjs';req(b.h(f.read_bytes())=='59ac4910ccb22851965328d77b35b0eef111341b26adc9a05433555598615928')
 replacement=b.W/'control'/'ci'/'ez-toast-progress-identity-r1.cjs';req(replacement.is_file() and not replacement.is_symlink() and b.h(replacement.read_bytes())=='418c27bff1c357a14458716eeedb1cc3ea68ebbc99a490e1aa3084241abe143b')
 f.write_bytes(replacement.read_bytes())
 original=proof/'smoke-hark-winter-composition.cjs';text=original.read_text()
 changes=[
 ('fixtureArticleLong, fixtureAccumulationObserver, ...browserOptions','fixtureArticleLong, fixtureAccumulationObserver, fixtureEarlyArm, ...browserOptions'),
 ("    winterDiag.substage('auth_submit');\n    await page.locator('button[type=submit]').click();","    winterDiag.substage('auth_submit');\n    const earlyTask=fixtureEarlyArm?Promise.resolve().then(()=>fixtureEarlyArm(page)).then(()=>({ok:true}),error=>({ok:false,error})):null;\n    await page.locator('button[type=submit]').click();"),
 ('    return [ctx,page];','    if(earlyTask){const result=await earlyTask;if(!result.ok)throw result.error;}\n    return [ctx,page];')]
 for a,c in changes:req(text.count(a)==1);text=text.replace(a,c,1)
 original.write_text(text)
 print('EZ_TOAST_PRIVATE_PREARM exact_fixture_anchors=3 real_driver_only=1',flush=True)

def run():
 lane=os.environ['TOAST_LANE'];req(lane=='candidate')
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 wire=b.wire if lane=='candidate' else b.P/'theme-b8-baseline-wire'
 for p in (wire,proof,b.P/'ez-faq-playwright'):req(p.is_dir() and not p.is_symlink() and ',' not in str(p))
 io=b.P/('ez-toast-io-'+lane);io.mkdir(mode=0o700)
 for p in ('dist','proof','ez-faq-playwright','captures','diagnostic','accumulation'):(io/p).mkdir()
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 env={'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','CI':'true','GITHUB_ACTIONS':'true','RUNNER_TEMP':'/hark-run','NOTICE_ONLINE':'0','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','HARK_PARITY_ENGINE':engine,'NOTICE_DEPLOY_WORKFLOW':'/hark-run/proof/notice-fixture.readonly','WINTER_MATRIX_VERSION':'candidate','HARK_ACCUM_ONLY':'1','HARK_TOAST_LANE':lane,'HARK_ACCUM_CAPTURE':'/hark-run/accumulation','HARK_WINTER_DIAGNOSTIC_FILE':'/hark-run/diagnostic/toast.txt'}
 for k,v in env.items():cmd+=['--env',k+'='+v]
 for src,dst,ro in [(io,'/hark-run',True),(io/'captures','/hark-run/captures',False),(io/'diagnostic','/hark-run/diagnostic',False),(io/'accumulation','/hark-run/accumulation',False),(wire,'/hark-run/dist',True),(proof,'/hark-run/proof',True),(b.P/'ez-faq-playwright','/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)]:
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
 req(rc==0 and len(good)==12 and len(progress)==12 and len(diagnostics)==12 and len(goodlife)==len(life) and not bad and not badlife and rows('HARK_TOAST_MATRIX_PASS')==[{'engine':engine,'lane':lane,'natural':12,'lifecycle':len(life),'physicalInsets':False}])
 print('EZ_TOAST_MATRIX_PASS lane='+lane+' engine='+engine+' physical_acceptance=0 stack_multiline=separate no_values=1 production=0',flush=True)

if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'remote':n.remote,'prepare':prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_TOAST_NATIVE_FAIL class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
