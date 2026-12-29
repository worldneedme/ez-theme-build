"""Build and native-check exact private theme continuity candidate, no deploy."""
import ast,hashlib,importlib.util,json,math,os,re,shutil,subprocess,sys,tempfile,urllib.error,urllib.parse,urllib.request,time
from pathlib import Path
spec=importlib.util.spec_from_file_location('diag',Path(__file__).with_name('ez-demo-snowcap-desktop-theme-r1.py'))
d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
n=d.n;b=d.b;req=b.req;proof=n.proof;engine=n.engine;lane=n.lane;theme=os.environ.get('POST_THEME','light');kind=os.environ.get('TEST_KIND','warm')
MARKER='ci/ez-demo-snowcap-wk-shed-internal-20261229-r1.request'
b.MARKER=n.MARKER=d.MARKER=MARKER
extra=b.P/'theme-continuity-extra.json';oldwire=b.P/'theme-continuity-old-wire'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-wk-shed-internal-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-wk-shed-internal-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 fields={'theme_candidate_source','theme_old_blob','theme_new_blob','theme_hop_numstat_sha256','theme_union_numstat_sha256','prior_theme_diag_run','prior_theme_diag_trigger','continuity_wire_sha256','prior_continuity_run','prior_continuity_trigger','prior_target_run','prior_target_trigger','reduced_candidate_source','reduced_new_blob','reduced_hop_numstat_sha256','reduced_union_numstat_sha256','prior_b8_run','prior_b8_trigger','b8_wire_sha256','b8_canonical_sha256','b8_index_sha1','b8_index_sha256','prior_shed_early_run','prior_shed_early_trigger','trace_anchor_sha256'}
 z={k:x.pop(k) for k in fields}
 for k,v in z.items():req(type(v)is str and re.fullmatch('[0-9]{6,20}' if k.endswith('_run') else '[a-f0-9]{64}' if k.endswith('sha256') else '[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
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
 def previous_diag(s):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['prior_shed_early_run']+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-shed-internal'})
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 m=previous_diag('');path='.github/workflows/ez-demo-snowcap-theme-shed-early-diagnostic-20261229-r1.yml'
 req(m['head_sha']==z['prior_shed_early_trigger'] and m['status']=='completed' and m['conclusion']=='failure' and m['event']=='push' and m['run_attempt']==1 and m['path'] in (path,path+'@refs/heads/ci/ez-demo-snowcap-theme-shed-early-diagnostic-20261229-r1'))
 j=previous_diag('/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {a['name']:a['conclusion'] for a in j['jobs']}=={'native_ch':'failure','native_wk':'failure','verdict':'failure'})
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
# Instrument only the disposable runner checkout after proving the original
# byte identity. Source anchor rows are derived privately by the caller.
TRACE_ROWS=(156,209,212,216,218,220,222,223,239,257,281,283,284,288,289,290,293,297)
def instrument(s,x):
 prove(s,x)
 z=n.read(extra);path='src/components/common/WinterSnowAccumulation.vue';f=s/path
 native_meta=n.read(n.extra);req(f.is_file() and not f.is_symlink() and b.git(s,'hash-object',str(f))==native_meta['accumulation_blob'])
 original=f.read_bytes();rows=original.decode('utf-8').splitlines(keepends=True)
 req(len(rows)>=297 and b.h(''.join(str(i)+':'+rows[i-1] for i in TRACE_ROWS).encode())==z['trace_anchor_sha256'])
 helper="""// Disposable diagnostic: bounded actual native time observations only.
const ezTraceMark = (kind, clock = null, detail = null) => {
  try {
    const trace = globalThis.__ezSnowcapInternalTrace || (globalThis.__ezSnowcapInternalTrace = []);
    if (trace.length >= 96) return;
    const now = performance.now();
    const finite = v => typeof v === 'number' && Number.isFinite(v) ? v : null;
    trace.push({kind, t:now, detail:finite(detail), visibleSince:finite(clock?.visibleSince), elapsed:finite(clock?.elapsed),
      duration:finite(clock?.duration), visibleElapsed:clock?finite(clock.elapsed+(clock.visibleSince===null?0:Math.max(0,now-clock.visibleSince))):null,
      suspended:!!suspended.value, hidden:!!document.hidden, visibility:document.visibilityState,
      propPaused:!!props.paused, reduced:!!props.reduced, inViewport:!!inViewport.value, phase:phase.value});
  } catch {}
};
"""
 before={216:"  if (clock) ezTraceMark('arm_enter', clock);\n",
 220:"  ezTraceMark('timer_arm', clock, Math.ceil(remaining));\n",
 222:"    ezTraceMark('callback_guard', clock, Number(shedDeadline===clock && clock.token===version && mounted && !props.reduced));\n",
 223:"    ezTraceMark('callback_visible', clock, Number(!suspended.value && !document.hidden));\n",
 281:"    if (name==='shedding') ezTraceMark('finish_enter', shedDeadline, Number(mounted && token===version && !props.reduced));\n",
 283:"      ezTraceMark('finish_visible', shedDeadline, Number(!suspended.value && !document.hidden));\n",
 288:"    if (name==='shedding') ezTraceMark('apply_enter', shedDeadline);\n",
 289:"    if (name==='shedding') ezTraceMark('apply_done', shedDeadline);\n",
 290:"    if (name==='shedding') ezTraceMark('cancel_done', null);\n"}
 after={156:helper,209:"  ezTraceMark('pause_enter', clock);\n",212:"  ezTraceMark('pause_done', clock);\n",
 218:"  ezTraceMark('arm_remaining', clock, remaining);\n",
 220:"    ezTraceMark('timer_callback', clock);\n",
 239:"        ezTraceMark('resume', shedDeadline);\n",
 257:"  if (name==='shedding') ezTraceMark('shared_start', null, sharedStart);\n",
 290:"    if (name==='shedding') ezTraceMark('rest_enter', null);\n",
 293:"    ezTraceMark('clock_created', shedDeadline, sharedStart);\n"}
 # Only two original lines altered: same single comparator evaluation and
 # same promise reaction, with synchronous time-only trace.
 eq='deadlineElapsed(shedDeadline) < duration';promise='then(finish)'
 req(rows[283].count(eq)==1 and rows[296].count(promise)==1)
 replace={284:rows[283].replace(eq,'ezTraceElapsed < duration'),297:rows[296].replace(promise,"then(name==='shedding'?()=>{ezTraceMark('native_finished',shedDeadline);finish();}:finish)")}
 before[284]="      const ezTraceElapsed = deadlineElapsed(shedDeadline);\n      ezTraceMark('finish_compare', shedDeadline, ezTraceElapsed);\n"
 after[284]="      ezTraceMark('finish_compare_pass', shedDeadline, ezTraceElapsed);\n"
 assembled=[];recovered=[]
 for i,row in enumerate(rows,1):
  if i in before:assembled.append(before[i])
  changed=replace.get(i,row);assembled.append(changed)
  if i in after:assembled.append(after[i])
  if i==284:recovered.append(changed.replace('ezTraceElapsed < duration',eq))
  elif i==297:recovered.append(changed.replace("then(name==='shedding'?()=>{ezTraceMark('native_finished',shedDeadline);finish();}:finish)",promise))
  else:recovered.append(changed)
 req(''.join(recovered).encode()==original)
 f.write_bytes(''.join(assembled).encode())
 req(b.git(s,'diff','--name-status','--no-renames')=='M\t'+path)
 with tempfile.TemporaryDirectory(prefix='ez-shed-trace-reverse-',dir=b.P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',z['reduced_candidate_source']);idx('add','--',path)
  patch=idx('diff','--cached','--binary','--full-index','--no-ext-diff','--no-renames',z['reduced_candidate_source'])
  req(bool(patch));idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',z['reduced_candidate_source']))
 print('EZ_SHED_TRACE_SOURCE exact_original=1 one_file=1 anchors18=1 bounded96=1 reverse_index=1 ephemeral_only=1 no_values=1',flush=True)
def prepare():
 n.prepare();req(not oldwire.exists());b.wire.rename(oldwire)
 src=b.W/'theme-source';req(src.is_dir() and not (b.W/'source').exists());trace_src=b.W/'trace-source';req(not trace_src.exists());shutil.copytree(src,trace_src,symlinks=True);src.rename(b.W/'source')
 b.prove_chain=prove
 original_map=b.mapfiles;canonical=[]
 def capture_map(root):
  z=original_map(root)
  if len(z)==413:
   rows=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(z.items())]
   canonical.append(b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii')))
  return z
 b.mapfiles=capture_map
 try:b.build()
 finally:b.mapfiles=original_map
 req(len(canonical)==1);compare_wire()
 data=b.mapfiles(b.wire);rows=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(data.items())];wh=b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))
 i1=hashlib.sha1(data['index.html'].read_bytes()).hexdigest();i2=b.h(data['index.html'].read_bytes())
 z=n.read(extra);req((wh,canonical[0],i1,i2)==(z['b8_wire_sha256'],z['b8_canonical_sha256'],z['b8_index_sha1'],z['b8_index_sha256']))
 print('EZ_THEME_NEW_LOCAL exact413_409_107=1 source_bound=1 no_stage=1 wire_commitment='+wh+' canonical_commitment='+canonical[0]+' index_sha1='+i1+' index_sha256='+i2+' production=0',flush=True)
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('exact_expected=1\n')
 base_wire=b.P/'trace-base-wire';req(not base_wire.exists());b.wire.rename(base_wire);trace_src.rename(b.W/'source')
 b.prove_chain=instrument;b.build()
 original=b.mapfiles(base_wire);diagnostic=b.mapfiles(b.wire);req(len(original)==len(diagnostic)==409)
 def normalized(k):return re.sub(r'^(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)$',r'\1.@.\2',k)
 from collections import Counter
 req(Counter(map(normalized,original))==Counter(map(normalized,diagnostic)))
 stable=[k for k in original if not k.startswith(('static/js/','static/css/')) and k!='index.html']
 req(all(k in diagnostic and diagnostic[k].read_bytes()==original[k].read_bytes() for k in stable))
 req(len([k for k in stable if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)])==107)
 req(any(k not in original or diagnostic[k].read_bytes()!=original[k].read_bytes() for k in diagnostic))
 manifest=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(diagnostic.items())]
 print('EZ_SHED_TRACE_BUILD canonical413=1 wire409=1 tutorials107=1 static_bytes_exact=1 exact_base_expected=1 diagnostic_only=1 wire='+b.h(json.dumps(manifest,ensure_ascii=True,separators=(',',':')).encode('ascii'))+' production=0',flush=True)

def witness():
 n.witness()
 f=proof/'ez-snowcap-native-b6-r1.cjs';req(b.h(f.read_bytes())=='59ac4910ccb22851965328d77b35b0eef111341b26adc9a05433555598615928')
 replacement=b.W/'control'/'ci'/'ez-snowcap-wk-shed-internal-r1.cjs';req(replacement.is_file() and not replacement.is_symlink() and b.h(replacement.read_bytes())=='ba82d957d0e6236b4c5935895e4fef348a5454861776560a4a41ab50e1753882')
 f.write_bytes(replacement.read_bytes())
 original=proof/'smoke-hark-winter-composition.cjs';text=original.read_text()
 changes=[
 ('fixtureArticleLong, fixtureAccumulationObserver, ...browserOptions','fixtureArticleLong, fixtureAccumulationObserver, fixtureEarlyArm, ...browserOptions'),
 ("    winterDiag.substage('auth_submit');\n    await page.locator('button[type=submit]').click();","    winterDiag.substage('auth_submit');\n    const earlyTask=fixtureEarlyArm?Promise.resolve().then(()=>fixtureEarlyArm(page)).then(()=>({ok:true}),error=>({ok:false,error})):null;\n    await page.locator('button[type=submit]').click();"),
 ('    return [ctx,page];','    if(earlyTask){const result=await earlyTask;if(!result.ok)throw result.error;}\n    return [ctx,page];')]
 for a,c in changes:req(text.count(a)==1);text=text.replace(a,c,1)
 original.write_text(text)
 print('EZ_TARGET_PREARM exact_private_fixture_anchors=3 real_driver_only=1',flush=True)
def entry_project(lines):
 rows=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ENTRY_CONTINUITY ')]
 req(len(rows)<=4)
 def finite(x):return type(x) in (float,int) and math.isfinite(x) and -1000000<=x<=1000000
 def sample(s):
  if s is None:return
  req(set(s)=={'t','card','dark','switching','reduce','css','active','a','otherCount','otherNone','pseudoNone','transitionNone'} and finite(s['t']) and type(s['card'])is int and 0<s['card']<1000 and all(type(s[k])is bool for k in ('dark','switching','reduce','otherNone','pseudoNone','transitionNone')))
  c=s['css'];req(type(c)is list and len(c)==9 and c[0] in ('cardFadeUp','none','other') and all(type(v)is str and len(v)<=32 and re.fullmatch('[a-zA-Z0-9. -]+',v) for v in c[:8]) and (c[8] is None or c[8] in ('auto','none')))
  req(type(s['active'])is list and len(s['active'])<=8 and all(type(v)is int and 0<v<1000 for v in s['active']) and type(s['otherCount'])is int and 0<=s['otherCount']<=20)
  a=s['a']
  if a is not None:req(set(a)=={'id','start','current','state','pending','timeline','timelineTime','duration'} and type(a['id'])is int and 0<a['id']<1000 and a['state'] in ('idle','running','paused','finished','pending') and all(type(a[k])is bool for k in ('pending','timeline')) and all(a[k] is None or finite(a[k]) for k in ('start','current','timelineTime','duration')))
 def state(v):
  req(set(v)=={'sample','events','switches'} and len(v['events'])<=48 and len(v['switches'])<=24);sample(v['sample'])
  for e in v['events']:
   req(set(e)=={'kind','t','trusted','elapsed','card','sample'} and e['kind'] in ('animationstart','animationend','animationcancel') and finite(e['t']) and finite(e['elapsed']) and type(e['trusted'])is bool and type(e['card'])is int);sample(e['sample'])
  for sw in v['switches']:req(set(sw)=={'kind','sample'} and sw['kind'] in ('on','off'));sample(sw['sample'])
 for r in rows:
  req(set(r)=={'engine','theme','kind','before','after','dark'} and r['engine']==engine and r['theme']==theme and r['kind'] in ('warm','early','reentry','reduced') and type(r['dark'])is bool);state(r['before']);state(r['after'])
  # Only finite whitelisted animation metadata, no source/data/path/CSS payload.
  print('EZ_THEME_ENTRY_CONTINUITY '+b.canon(r)+' no_values=1',flush=True)
 return rows
def run():
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 for p in (b.wire,proof,b.P/'ez-faq-playwright'):req(p.is_dir() and not p.is_symlink() and ',' not in str(p))
 io=b.P/('ez-season-io-'+kind+'-'+theme);io.mkdir(mode=0o700)
 for n in ('dist','proof','ez-faq-playwright','captures','diagnostic','accumulation'):(io/n).mkdir()
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 for k,v in {'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','CI':'true','GITHUB_ACTIONS':'true','RUNNER_TEMP':'/hark-run','NOTICE_ONLINE':'0','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','HARK_PARITY_ENGINE':engine,'NOTICE_DEPLOY_WORKFLOW':'/hark-run/proof/notice-fixture.readonly','WINTER_MATRIX_VERSION':'candidate','SEASON_COMPARE_CAPTURES':'/hark-run/captures','HARK_WINTER_DIAGNOSTIC_FILE':'/hark-run/diagnostic/result.txt'}.items():cmd+=['--env',k+'='+v]
 for src,dst,readonly in [(io,'/hark-run',True),(io/'captures','/hark-run/captures',False),(io/'diagnostic','/hark-run/diagnostic',False),(io/'accumulation','/hark-run/accumulation',False),(b.wire,'/hark-run/dist',True),(proof,'/hark-run/proof',True),(b.P/'ez-faq-playwright','/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)]:
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if readonly else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL','1000','/hark/node','/hark-run/proof/smoke-hark-winter-composition.cjs']
 native_accum(cmd,io)

def native_accum(cmd,io):
 # Independent missing post and pixel proof only; original classic gate is bound by evidence, not rerun.
 k=cmd.index('--entrypoint');base=cmd[:k];tail=cmd[k:]
 filtered=[];i=0
 while i<len(base):
  if base[i]=='--env' and (base[i+1].startswith('SEASON_COMPARE_CAPTURES=') or base[i+1].startswith('HARK_WINTER_DIAGNOSTIC_FILE=')):i+=2
  else:filtered.append(base[i]);i+=1
 tail=tail[:];tail[tail.index('1000')]='650'
 for key,value in {'HARK_THEME_KIND':kind,'HARK_POST_THEME':theme,'HARK_ACCUM_ONLY':'1','HARK_ACCUM_CAPTURE':'/hark-run/accumulation','HARK_WINTER_DIAGNOSTIC_FILE':'/hark-run/diagnostic/accumulation.txt'}.items():filtered+=['--env',key+'='+value]
 log=b.P/('ez-snowcap-native-'+kind+'-'+theme+'.log')
 with log.open('xb') as f:
  os.fchmod(f.fileno(),0o600)
  try:rc=subprocess.run(filtered+tail,stdout=f,stderr=subprocess.STDOUT,timeout=680).returncode
  except subprocess.TimeoutExpired:rc=124
 req(log.stat().st_size<=8388608)
 lines=log.read_text(errors='replace').splitlines()
 layout_rows=n.project_accum_layout(lines)
 n.project_accum_readiness_scroll(lines)
 n.project_strict_timing(lines)
 n.project_strict_route_missing(lines)
 theme_rows=entry_project(lines)
 if kind=='early':
  inputs=[json.loads(v.split(' ',1)[1]) for v in lines if v.startswith('HARK_B8_EARLY_INPUT ')]
  commits=[json.loads(v.split(' ',1)[1]) for v in lines if v.startswith('HARK_B8_THEME_COMMIT ')]
  phases=[json.loads(v.split(' ',1)[1]) for v in lines if v.startswith('HARK_TARGET_EARLY_PHASE ')]
  req(len(inputs)<=2 and len(commits)<=1 and len(phases)<=1)
  def fin(v):return type(v) in (int,float) and math.isfinite(v) and 0<=v<=1000000
  def identity(v):return v is None or type(v)is int and 0<v<1000
  for r in inputs:
   req(set(r)=={'engine','rows'} and r['engine']==engine and type(r['rows'])is list and len(r['rows'])<=48)
   for v in r['rows']:
    req(set(v)=={'kind','t','trusted','target','card','id','current','state','button','ptype','dark','switching'} and v['kind'] in ('pointerdown','pointerup','click') and fin(v['t']) and all(type(v[k])is bool for k in ('trusted','target','dark','switching')) and identity(v['card']) and identity(v['id']) and (v['current'] is None or fin(v['current'])) and v['state'] in (None,'running','idle','paused','finished','pending') and type(v['button'])is int and -1<=v['button']<=5 and v['ptype'] in ('','mouse','pen','touch'))
   print('EZ_B8_EARLY_INPUT '+b.canon(r)+' no_values=1',flush=True)
  for r in commits:
   req(set(r)=={'engine','actual'} and r['engine']==engine);v=r['actual'];req(set(v)=={'dark','switching','dataset','aria'} and v['dark'] is True and v['switching'] is False and v['dataset'] in (None,'dark','light','other') and v['aria'] in (None,'true','false','other'))
   print('EZ_B8_THEME_COMMIT '+b.canon(r)+' no_values=1',flush=True)
  for r in phases:
   req(set(r)=={'engine','phase','marks','code','arm'} and r['engine']==engine and r['phase'] in ('prearm','atomic_first_window','native_click','theme_commit','first_original_q','entry_end','reentry') and type(r['code'])is str and re.fullmatch('[a-z0-9_]{1,50}',r['code']) and len(r['marks'])<=10 and len(r['arm'])<=36)
   for m0 in r['marks']:req(set(m0)=={'phase','wall'} and m0['phase'] in ('atomic_first_window','native_click','theme_commit','first_original_q','entry_end','reentry') and type(m0['wall'])is int and 0<m0['wall']<10000000000000)
   for a0 in r['arm']:
    req(set(a0)=={'kind','frame','t','card','active','a'} and a0['kind'] in ('attach','raf') and type(a0['frame'])is int and 0<=a0['frame']<=24 and fin(a0['t']) and identity(a0['card']) and type(a0['active'])is int and 0<=a0['active']<=8)
    z0=a0['a']
    if z0 is not None:req(set(z0)=={'id','start','current','state'} and identity(z0['id']) and (z0['start'] is None or fin(z0['start'])) and (z0['current'] is None or fin(z0['current'])) and z0['state'] in ('running','idle','paused','finished','pending'))
   print('EZ_B8_EARLY_PHASE '+b.canon(r)+' no_values=1',flush=True)
  preds=[json.loads(v.split(' ',1)[1]) for v in lines if v.startswith('HARK_B8_EARLY_PREDICATES ')]
  req(len(preds)==1)
  def signed(v):return type(v) in (int,float) and math.isfinite(v) and -1000000<=v<=1000000
  def pred(v,frame):
   keys={'t','timeline','card','id','active','start','current','duration','state','pending','route','cardSame','same','running','age','startFinite','button','connected','enabled','visible','pe','shape','rect','toastOverlap','candidates','chosen'}
   req(set(v)==keys|({'kind','frame'} if frame else set()))
   if frame:req(v['kind'] in ('attach','raf') and type(v['frame'])is int and 0<=v['frame']<=24)
   req(fin(v['t']) and all(v[k] is None or signed(v[k]) for k in ('timeline','start','current','duration')) and identity(v['card']) and identity(v['id']) and type(v['active'])is int and 0<=v['active']<=8 and v['state'] in (None,'running','idle','paused','finished','pending') and (v['pending'] is None or type(v['pending'])is bool))
   req(all(type(v[k])is bool for k in ('route','cardSame','same','running','age','startFinite','button','connected','enabled','visible','pe','shape')))
   req(v['rect'] is None or (len(v['rect'])==4 and all(signed(q) for q in v['rect'])))
   req(type(v['toastOverlap'])is int and 0<=v['toastOverlap']<=20 and type(v['candidates'])is list and len(v['candidates']) in (0,9) and type(v['chosen'])is int and -1<=v['chosen']<len(v['candidates']))
   for q in v['candidates']:req(set(q)=={'x','y','inside','hit','toast'} and signed(q['x']) and signed(q['y']) and all(type(q[k])is bool for k in ('inside','hit','toast')))
  for r in preds:
   req(set(r)=={'engine','rows','chosen','terminal'} and r['engine']==engine and type(r['rows'])is list and len(r['rows'])<=25)
   for v in r['rows']:pred(v,True)
   req(type(r['terminal'])is list and len(r['terminal'])<=4)
   for t0 in r['terminal']:req(set(t0)=={'kind','t','trusted','elapsed','id','start','current'} and t0['kind'] in ('animationend','animationcancel') and fin(t0['t']) and type(t0['trusted'])is bool and signed(t0['elapsed']) and identity(t0['id']) and all(t0[k] is None or signed(t0[k]) for k in ('start','current')))
   if r['chosen'] is not None:pred(r['chosen'],False)
   print('EZ_B8_EARLY_PREDICATES '+b.canon(r)+' observation_only=1 no_values=1',flush=True)
  er=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_THEME_EARLY_FAIL ')]
  for v in er:req(set(v)=={'engine','code'} and v['engine']==engine and re.fullmatch('[a-z0-9_]{1,50}',v['code']));print('EZ_THEME_EARLY_FAIL '+b.canon(v),flush=True)
  ep=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_THEME_EARLY_PASS ')]
  req(rc==0 and not er and not phases and preds[0]['chosen'] is not None and len(inputs)==1 and len(commits)==1 and len(inputs[0]['rows'])==3 and ep==[{'engine':engine,'theme':'light','actualEarly':True,'firstPaint':True,'sameIdentity':True,'routeNewEntry':True,'original350':True}] and len(theme_rows)==2 and [r['kind'] for r in theme_rows]==['early','reentry']);print('EZ_THEME_EARLY_PASS actual=1 identity=1 route_new=1 no_values=1',flush=True);return
 def numeric(v,lo,hi): return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi
 stages={'mount','readiness','settle','initial','middle','full','hit','negative','tap','shed','regrowth','offscreen','background','theme','reduced','route'}
 phases={'thin','growing','shedding','rest','full','static'}
 qs=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_NATIVE ')]
 fs=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_FAIL ')]
 req(len(qs)<=1 and len(fs)<=1 and len({(q['width'],q['theme']) for q in qs})==len(qs))
 if fs:
  v=fs[0]
  req(set(v)=={'engine','width','theme','step','code','exception','phase','level','thickness','alpha','paused','visible','phases','inputs'})
  req(v['engine']==engine and v['width'] in (390,1440) and v['theme'] in ('light','dark') and v['step'] in stages and v['exception'] in ('Error','TimeoutError','AssertionError','TypeError','ReferenceError','other'))
  reasons={'theme_animation_identity','theme_replayed','reduced_theme_static','reduced_theme_exception','route_readiness','mount_readiness','offscreen_target','offscreen_scroll_observed','entrance_not_settled','layout_props_missing','layout_moved','layer_semantics','paint_path_set','paint_bounds','negative_pre_full','negative_unwanted_shed','protected_control_missing','offscreen_precondition','offscreen_pause','scroll_return','hidden_pause','theme_precondition','theme_control_missing','theme_reset','route_remount_static','reduced_static_thin','reduced_hit_missing','reduced_unwanted_shed','thin_mount','middle_shape','full_shape','full_phase_missing','grow_wall_time','paint_not_thickened','snow_hit_missing','trusted_pointer_missing','shed_timing','thin_no_return','hidden_precondition','clip_geometry','hidden_unavailable','unknown_exception'}|{v+'_deadline' for v in stages}
  req(v['code'] in reasons)
  req(v['phase'] is None or v['phase'] in phases)
  req(v['paused'] in (None,'true','false') and v['visible'] in (None,'visible','hidden','prerender'))
  for x in ('level','thickness','alpha'):req(v[x] is None or numeric(v[x],-10,20))
  req(type(v['phases']) is list and len(v['phases'])<=8)
  for r in v['phases']:req(set(r)=={'phase','level','time'} and r['phase'] in phases and numeric(r['level'],-10,20) and numeric(r['time'],0,1000000))
  req(type(v['inputs']) is list and len(v['inputs'])<=4)
  for r in v['inputs']:req(set(r)=={'kind','trusted','ptype','time','x','y'} and r['kind'] in ('pointerdown','pointerup','pointercancel') and type(r['trusted']) is bool and r['ptype'] in ('mouse','touch','pen','') and numeric(r['time'],0,1000000) and numeric(r['x'],-5000,5000) and numeric(r['y'],-5000,5000))
  print('EZ_SNOWCAP_FAILURE '+b.canon(v)+' no_values=1 production=0',flush=True)
 if kind=='shed':
  req(engine=='webkit' and theme=='dark')
  diag=[json.loads(z.split(' ',1)[1]) for z in lines if z.startswith('HARK_B8_SHED_DIAG ')]
  req(len(diag)==1 and set(diag[0])=={'engine','theme','rows'} and diag[0]['engine']==engine and diag[0]['theme']==theme and type(diag[0]['rows'])is list and len(diag[0]['rows'])<=40)
  for row in diag[0]['rows']:
   req(set(row)=={'kind','t','due','phase','paused','hidden','visibility','timeline','animation'} and row['kind'] in ('phase','mutation','visibility','raf','heartbeat') and numeric(row['t'],0,1000000) and (row['due'] is None or numeric(row['due'],0,1000000)) and row['phase'] in phases and row['paused'] in ('true','false') and type(row['hidden'])is bool and row['visibility'] in ('visible','hidden','prerender') and (row['timeline'] is None or numeric(row['timeline'],0,1000000)))
   a=row['animation']
   if a is not None:req(set(a)=={'id','start','current','duration','state','pending'} and type(a['id'])is int and 0<a['id']<1000 and all(a[k] is None or numeric(a[k],-1000000,1000000) for k in ('start','current','duration')) and a['state'] in ('running','idle','paused','finished','pending') and type(a['pending'])is bool)
  print('EZ_B8_SHED_DIAG '+b.canon(diag[0])+' observation_only=1 no_values=1',flush=True)
  traces=[json.loads(z.split(' ',1)[1]) for z in lines if z.startswith('HARK_SHED_INTERNAL_TRACE ')]
  req(len(traces)==1 and set(traces[0])=={'engine','theme','rows'} and traces[0]['engine']==engine and traces[0]['theme']==theme and type(traces[0]['rows'])is list and len(traces[0]['rows'])<=96)
  marks={'shared_start','clock_created','arm_enter','arm_remaining','timer_arm','timer_callback','callback_guard','callback_visible','pause_enter','pause_done','resume','native_finished','finish_enter','finish_visible','finish_compare','finish_compare_pass','apply_enter','apply_done','cancel_done','rest_enter'}
  data=traces[0]['rows']
  for v in data:
   req(set(v)=={'kind','t','detail','visibleSince','elapsed','duration','visibleElapsed','suspended','hidden','visibility','propPaused','reduced','inViewport','phase'} and v['kind'] in marks and numeric(v['t'],0,1000000) and all(v[k] is None or numeric(v[k],-1000000,1000000) for k in ('detail','visibleSince','elapsed','duration','visibleElapsed')) and all(type(v[k])is bool for k in ('suspended','hidden','propPaused','reduced','inViewport')) and v['visibility'] in ('visible','hidden','prerender') and v['phase'] in phases)
  req(all(a['t']<=b0['t'] for a,b0 in zip(data,data[1:])))
  print('EZ_SHED_INTERNAL_TRACE '+b.canon(traces[0])+' ephemeral_copy_only=1 observation_only=1 no_values=1',flush=True)
  if rc==0:req({'shared_start','clock_created','arm_enter','arm_remaining','finish_enter','finish_compare_pass','apply_enter','apply_done','cancel_done','rest_enter'}<={v['kind'] for v in data})
  passed=[json.loads(z.split(' ',1)[1]) for z in lines if z.startswith('HARK_B8_SHED_DIAG_PASS ')]
  req(len(passed)<=1)
  for row in passed:req(set(row)=={'engine','theme','actualGrow','response','shed','thin','strict'} and row['engine']==engine and row['theme']==theme and numeric(row['actualGrow'],20000,30000) and numeric(row['response'],0,100) and numeric(row['shed'],170,270) and numeric(row['thin'],1.32,1.48) and row['strict'] is True)
  req(rc==0 and not fs and len(passed)==1)
  print('EZ_B8_SHED_DIAG_PASS original270=1 no_full_product_vote=1 no_values=1',flush=True);return
 hidden=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_BACKGROUND_UNAVAILABLE ')]
 req(len(hidden)<=1)
 for r in hidden:
  req(set(r)=={'hidden','visibility'} and type(r['hidden']) is bool and r['visibility'] in ('visible','hidden','prerender'))
  print('EZ_SNOWCAP_BACKGROUND_UNAVAILABLE '+b.canon(r)+' no_values=1 production=0',flush=True)
 keys={'engine','width','theme','grow_ms','response_ms','shed_ms','initialLevel','fullLevel','thinLevel','regrowthLevel','initialThickness','middleThickness','fullThickness','thinThickness','initialAlpha','middleAlpha','fullAlpha','thinAlpha','initialHeight','fullHeight','thinHeight','clip','negative','offscreen','background','themeProof','route','reduced','layoutSame','realTrusted'}
 for q in qs:
  req(set(q)==keys and q['engine']==engine and q['width']==1440 and q['theme']==theme)
  req(numeric(q['grow_ms'],20000,30000) and numeric(q['response_ms'],0,100) and numeric(q['shed_ms'],170,270))
  for k0 in ('initialLevel','fullLevel','thinLevel','regrowthLevel'):req(numeric(q[k0],-.02,1.02))
  for k0 in ('initialThickness','middleThickness','fullThickness','thinThickness'):req(numeric(q[k0],1.35,5.25))
  for k0 in ('initialAlpha','middleAlpha','fullAlpha','thinAlpha'):req(numeric(q[k0],.46,.80))
  for k0 in ('initialHeight','fullHeight','thinHeight'):req(numeric(q[k0],0,10))
  req(abs(q['fullThickness']-5.2)<=.04 and abs(q['thinThickness']-1.4)<=.08 and .60<=q['middleAlpha']<=.70 and q['fullHeight']>q['initialHeight']+1 and q['fullHeight']>q['thinHeight']+1 and q['regrowthLevel']>q['thinLevel']+.015)
  req(q['negative']=='trusted-mouse' and q['layoutSame'] is True and q['realTrusted'] is True and q['route'] is True)
  off=q['offscreen'];bg=q['background']
  req(off is None and bg is None)
  th=q['themeProof'];req(set(th)=={'before','after','roundtrip'} and th['roundtrip'] is True and all(numeric(th[k0],-.02,1.02) for k0 in ('before','after')) and th['after']>=th['before']-.025)
  red=q['reduced'];req(set(red)=={'initial','final','static'} and red['static'] is True and all(numeric(red[k0],-.02,.02) for k0 in ('initial','final')))
  clip=q['clip'];req(set(clip)=={'x','y','width','height'} and all(type(v)is int for v in clip.values()) and clip['height']==15 and 40<=clip['width']<=q['width'] and 0<=clip['x']<=q['width']-clip['width'] and 0<=clip['y']<=200)
  print('EZ_SNOWCAP_DESKTOP_POST_ROW '+b.canon(q)+' no_values=1',flush=True)
 print('EZ_SNOWCAP_COUNTS rc='+str(rc)+' actual_rows='+str(len(qs))+' expected_rows=1 layout_observations='+str(layout_rows)+' no_values=1 production=0',flush=True)
 pixel_rows=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_DESKTOP_PIXEL_CLIP ')]
 req(len(pixel_rows)<=1)
 pixel_ok=False
 if pixel_rows:
  q=pixel_rows[0];req(set(q)=={'engine','width','theme','clip'} and q['engine']==engine and q['width']==1440 and q['theme']==theme)
  c=q['clip'];req(set(c)=={'x','y','width','height'} and all(type(v)is int for v in c.values()) and c['height']==15 and 40<=c['width']<=1440 and 0<=c['x']<=1440-c['width'] and 0<=c['y']<=200)
  try:
   captures=io/'accumulation'
   names={f'{engine}-{w}-{t}-{k0}.png' for w in (1440,) for t in (theme,) for k0 in ('initial','middle','full','thin')}
   req({v.name for v in captures.iterdir()}==names)
   for q in pixel_rows:
    w,t=q['width'],q['theme'];c=q['clip'];images={}
    for k0 in ('initial','middle','full','thin'):
     f=captures/f'{engine}-{w}-{t}-{k0}.png';req(f.is_file() and not f.is_symlink() and 24<f.stat().st_size<=1048576)
     req(n.accum_dims(f.read_bytes())==(c['width'],15));images[k0]=n.accum_decode(f)
    # Separate 1:1 raw pixel observation of the actual cap band. Same clip
    # each phase; no choosing best pixels, no manufactured improvement gate.
    for first,second in [('initial','middle'),('middle','full'),('full','thin'),('initial','thin')]:
     values=[max(abs(a-b0) for a,b0 in zip(images[first](x,y),images[second](x,y))) for x in range(c['width']) for y in range(4,12)]
     report={'engine':engine,'width':w,'theme':t,'from':first,'to':second,'pixels':len(values),'changed_gt2':sum(i>2 for i in values),'mean':sum(values)/len(values),'p95':sorted(values)[math.ceil(.95*len(values))-1],'max':max(values)}
     print('EZ_SNOWCAP_DESKTOP_REAL_PIXEL '+b.canon(report)+' observation_only=1 no_values=1',flush=True)
     if (first,second)==('full','thin'): req(any(values))
   pixel_ok=True
  except Exception:print('EZ_DESKTOP_THEME_PIXEL_RED original_any_or_png_admission=1 no_values=1',flush=True)
 print('EZ_DESKTOP_THEME_PIXEL_OUTCOME evaluated='+str(int(bool(pixel_rows)))+' pass='+str(int(pixel_ok))+' independent=1 no_full_product_vote=1',flush=True)
 req(rc==0 and len(qs)==1 and layout_rows==6 and not fs and not hidden and {(q['width'],q['theme']) for q in qs}=={(1440,theme)} and [r['kind'] for r in theme_rows]==['warm','warm','reduced','reduced'] and pixel_ok)
 print('EZ_THEME_WARM_PASS arms=1 wall_clock=1 trusted_tap=1 original_theme=1 original_pixel=1 reduced=1 route=1 identity=1 no_new_background_vote=1 no_values=1 production=0',flush=True)


if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'remote':n.remote,'prepare':prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_THEME_NEW_FAIL class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
