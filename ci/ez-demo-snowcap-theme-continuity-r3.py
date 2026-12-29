"""Exact independent build and six native gates, no deploy."""
import importlib.util,os,sys,re,json,hashlib,subprocess,tempfile,urllib.request
from pathlib import Path
def module(name,file):
 spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(file))
 mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
e=module('event','ez-demo-snowcap-wk-early-event-r1.py')
b=e.b;n=e.n;req=b.req
# Reuse prior independently proven native controllers; keep the original CH input path.
ch=module('chromium','ez-demo-snowcap-theme-toast-continuity-r1.py') if e.engine=='chromium' else None
MARKER='ci/ez-demo-snowcap-theme-continuity-20261229-r3.request'
e.MARKER=b.MARKER=n.MARKER=e.d.MARKER=MARKER
extra=b.P/'continuity-r3-extra.json'
FIELDS={'progress_candidate_source','progress_old_blob','progress_new_blob','progress_hop_numstat_sha256','progress_union_numstat_sha256','prior_wk_event_run','prior_wk_event_trigger'}
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-theme-continuity-20261229-r3';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-theme-continuity-20261229-r3.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique);z={k:x.pop(k) for k in FIELDS}
 for k,v in z.items():
  req(type(v)is str and re.fullmatch('[0-9]{6,20}' if k.endswith('_run') else '[a-f0-9]{64}' if k.endswith('sha256') else '[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 req(z['progress_candidate_source'] not in (x['toast_candidate_source'],x['reduced_candidate_source'],x['theme_candidate_source'],x['candidate_source']) and z['progress_old_blob']==x['reduced_new_blob'] and z['progress_new_blob']!=z['progress_old_blob'])
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(s):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['prior_wk_event_run']+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-theme-continuity'})
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 m=get('');path='.github/workflows/ez-demo-snowcap-wk-early-event-20261229-r1.yml'
 req(m['head_sha']==z['prior_wk_event_trigger'] and m['status']=='completed' and m['conclusion']=='success' and m['event']=='push' and m['run_attempt']==1 and m['path'] in (path,path+'@refs/heads/ci/ez-demo-snowcap-wk-early-event-20261229-r1'))
 j=get('/jobs?filter=latest&per_page=100');req(j['total_count']==2 and {a['name']:a['conclusion'] for a in j['jobs']}=={'native_wk':'success','verdict':'success'})
 os.environ['INPUT_JSON']=b.canon(x);e.admit();n.put(extra,z)
def prove_progress(s,x):
 z=n.read(extra);o=n.read(e.extra);prev=o['toast_candidate_source'];v=z['progress_candidate_source'];k='src/assets/styles/base/reset.scss'
 req(b.git(s,'rev-parse','HEAD')==v and not b.git(s,'status','--porcelain') and b.git(s,'show','-s','--format=%P',v)==prev and b.git(s,'merge-base',prev,v)==prev)
 hop=b.git(s,'diff','--numstat','--no-renames',prev,v);req(hop=='5\t0\t'+k and b.h(hop.encode())==z['progress_hop_numstat_sha256'] and b.git(s,'diff','--name-status','--no-renames',prev,v)=='M\t'+k)
 union=b.git(s,'diff','--numstat','--no-renames',x['previous_source'],v);req(len(union.splitlines())==8 and b.h(union.encode())==z['progress_union_numstat_sha256'] and b.git(s,'rev-list','--count',x['previous_source']+'..'+v)=='10')
 req(b.git(s,'rev-parse',prev+':'+k)==z['progress_old_blob'] and b.git(s,'rev-parse',v+':'+k)==z['progress_new_blob'] and b.git(s,'hash-object',str(s/k))==z['progress_new_blob'])
 # The source change is exactly one declaration-rule split; same selector set for transitions and both pseudos.
 old=subprocess.check_output(['git','-C',str(s),'show',prev+':'+k],stderr=subprocess.DEVNULL);new=(s/k).read_bytes()
 req(reverse_split(old,new,source=True))
 with tempfile.TemporaryDirectory(prefix='progress-reverse-',dir=b.P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v);patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',prev,v);req(bool(patch))
  idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',prev))
 print('EZ_PROGRESS_PRIVATE_CHAIN one_path_5_0=1 union8_hops10=1 reverse_index=1 exact_split=1 no_values=1',flush=True)
def rules(raw):
 pat=re.compile(rb'body\.theme-switching[^{}]*?\{[^{}]*?\}')
 for m in pat.finditer(raw):
  sel,decl=m.group().split(b'{',1)
  parts=[re.sub(rb'\s+',b' ',v.strip()).replace(b'::',b':').replace(b':where(:not(',b':where(*:not(') for v in sel.split(b',')];ss=frozenset(parts) if len(parts)==len(set(parts))==3 else frozenset()
  ds=frozenset(re.sub(rb'\s+',b'',v) for v in decl[:-1].split(b';') if v.strip())
  yield m,ss,ds
ALL=frozenset((b'body.theme-switching *',b'body.theme-switching *:before',b'body.theme-switching *:after'))
ANIM=(ALL-{b'body.theme-switching *'})|{b'body.theme-switching :where(*:not(.toast-progress-bar))'}
TR=b'transition:none!important';AN=b'animation:none!important'
def reverse_split(old,new,source=False):
 def full(data,m):return source or not data[:m.start()].rstrip() or data[:m.start()].rstrip().endswith(b'}')
 a=[m for m,s,d in rules(old) if full(old,m) and s==ALL and d=={TR,AN}]
 t=[m for m,s,d in rules(new) if full(new,m) and s==ALL and d=={TR}]
 q=[m for m,s,d in rules(new) if full(new,m) and s==ANIM and d=={AN}]
 if len(a)!=1 or len(t)!=1 or len(q)!=1:return None
 first,second=sorted([t[0],q[0]],key=lambda m:m.start())
 if new[first.end():second.start()].strip():return None
 restored=new[:first.start()]+a[0].group()+new[second.end():]
 if source:return restored==old
 return restored
def compare_progress(prior):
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
 na,nc=names(a),names(c);pairs={};fixed={};count=0
 for k in ga:
  x,y=ga[k],gc[k]
  for new in y:
   raw=c[new].read_bytes();fixed[new]=raw
   if not new.startswith('static/css/'):continue
   matches=[v for v in x if reverse_split(a[v].read_bytes(),raw) is not None]
   req(len(matches)<=1)
   if matches:fixed[new]=reverse_split(a[matches[0]].read_bytes(),raw);count+=1
  if len(x)==1:pairs[y[0]]=x[0];continue
  aa={hashlib.sha256(normalize(a[v].read_bytes(),na)).hexdigest():v for v in x};cc={hashlib.sha256(normalize(fixed[v],nc)).hexdigest():v for v in y};req(len(aa)==len(x)==len(cc) and set(aa)==set(cc));pairs.update({cc[z]:aa[z] for z in aa})
 req(count==1 and len(pairs)==409 and len(set(pairs.values()))==409)
 repl={Path(k).name.encode():Path(v).name.encode() for k,v in pairs.items() if k!=v};req(len(repl)==sum(k!=v for k,v in pairs.items()))
 tuts=0;changed=0
 for k,v in pairs.items():
  raw=c[k].read_bytes();old=a[v].read_bytes()
  if k.startswith(('static/js/','static/css/')) or k=='index.html':req(normalize(fixed[k],repl)==old)
  else:req(k==v and raw==old)
  changed+=int(raw!=old or k!=v)
  if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k):tuts+=1;req(k==v and raw==old)
 req(tuts==107 and changed>0)
 print('EZ_PROGRESS_BUILD_COMPARE normalized409=1 tutorials107=1 exact_compiled_split=1 all_changes_explained=1 changed_files='+str(changed)+' no_values=1 production=0',flush=True)
def prepare():
 original=b.mapfiles;captures=[]
 def observe(root):
  data=original(root)
  if len(data)==413:captures.append({k:b.h(v.read_bytes()) for k,v in data.items() if b.blocked(k)})
  return data
 b.mapfiles=observe
 try:e.prepare()
 finally:b.mapfiles=original
 req(captures and len(captures[-1])==4);prior=b.P/'theme-b9-baseline-wire';req(not prior.exists());b.wire.rename(prior)
 src=b.W/'progress-source';req(src.is_dir() and not (b.W/'source').exists());src.rename(b.W/'source')
 b.prove_chain=prove_progress;canonical=[];excluded=[]
 def capture(root):
  data=original(root)
  if len(data)==413:
   rows=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(data.items())];canonical.append(b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii')))
   excluded.append({k:b.h(v.read_bytes()) for k,v in data.items() if b.blocked(k)})
  return data
 b.mapfiles=capture
 try:b.build()
 finally:b.mapfiles=original
 req(len(canonical)==1 and excluded==[captures[-1]]);compare_progress(prior)
 data=b.mapfiles(b.wire);rows=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(data.items())];wire=b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'));i1=hashlib.sha1(data['index.html'].read_bytes()).hexdigest();i2=b.h(data['index.html'].read_bytes());z=n.read(e.extra)
 req(all(a!=v for a,v in zip((wire,canonical[0],i1,i2),(z['b9_wire_sha256'],z['b9_canonical_sha256'],z['b9_index_sha1'],z['b9_index_sha256']))))
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:
  for k,v in [('wire',wire),('canonical',canonical[0]),('index1',i1),('index2',i2)]:f.write(k+'='+v+'\n')
 print('EZ_PROGRESS_NEW_LOCAL exact413_409_107=1 source_bound=1 no_stage=1 wire_commitment='+wire+' canonical_commitment='+canonical[0]+' index_sha1='+i1+' index_sha256='+i2+' production=0',flush=True)
def witness():
 (ch if ch else e).witness()
def run():
 (ch if ch else e).run()
if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'remote':n.remote,'prepare':prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as exc:print('EZ_PROGRESS_FAIL class='+type(exc).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
