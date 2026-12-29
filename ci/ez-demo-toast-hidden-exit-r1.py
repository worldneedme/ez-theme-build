"""Exact private hidden notification exit hop, dual byte and original native gates."""
import math,hashlib,importlib.util,json,os,re,shutil,subprocess,sys,tempfile,urllib.error,urllib.parse,urllib.request,time
from pathlib import Path
spec=importlib.util.spec_from_file_location('date',Path(__file__).with_name('ez-demo-b11-date-boundary-r1.py'))
q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
p=q.p;d=q.d;n=q.n;b=q.b;req=b.req;engine=n.engine;proof=n.proof
MARKER='ci/ez-demo-snowcap-toast-hidden-exit-20261229-r1.request'
b.MARKER=n.MARKER=d.MARKER=p.MARKER=q.MARKER=MARKER
scope=b.P/'b12-toast-extra.json';summary=b.P/'b12-toast-summary.json'
oldwire=b.P/'b12-b11-wire'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-toast-hidden-exit-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-toast-hidden-exit-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 fields={'b12_source','b12_old_toast_blob','b12_new_toast_blob','b12_hop_numstat_sha256','b12_union_numstat_sha256','b11_actual_run','b11_actual_trigger','b11_canonical_sha256','b11_wire_sha256','b11_index_sha1','b11_index_sha256','prior_exit_diag_run','prior_exit_diag_trigger'}
 z={k:x.pop(k) for k in fields}
 for k,v in z.items():
  req(type(v)is str and re.fullmatch(r'[0-9]{6,20}' if k.endswith('_run') else r'[a-f0-9]{64}' if k.endswith('sha256') else r'[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 req(z['b12_source']!=x['b11_source'] and z['b12_old_toast_blob']==x['toast_view_new_blob'] and z['b12_new_toast_blob']!=z['b12_old_toast_blob'])
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(run,s):
  url='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+run+s
  r=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-b12-toast'},method='GET')
  with op.open(r,timeout=15) as f:
   raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);return json.loads(raw)
 def prior(f,h,name):
  r=get(z[f],'');path='.github/workflows/'+name+'.yml'
  req(r['head_sha']==z[h] and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion'] in ('success','failure') and r['path'] in (path,path+'@refs/heads/ci/'+name))
  j=get(z[f],'/jobs?filter=latest&per_page=100');req(j['total_count']==len(j['jobs'])==3 and set(v['name'] for v in j['jobs'])=={'native_ch','native_wk','verdict'} and all(v['status']=='completed' and v['run_id']==int(z[f]) for v in j['jobs']))
  req(all(any(s['name']=='Compile corrected exact private source and record local wire commitment' and s['conclusion']=='success' for s in v['steps']) for v in j['jobs'] if v['name']!='verdict'))
  return r,j
 r,j=prior('prior_exit_diag_run','prior_exit_diag_trigger','ez-demo-snowcap-toast-exit-diagnostic-20261229-r1');req(r['conclusion']=='success' and all(v['conclusion']=='success' for v in j['jobs']))
 r,j=prior('b11_actual_run','b11_actual_trigger','ez-demo-b11-date-boundary-20261229-r1')
 req(r['conclusion']=='success' and all(v['conclusion']=='success' for v in j['jobs']) and all(any(s['name']=='Original strict native date matrix and standalone landing' and s['conclusion']=='success' for s in v['steps']) and any(s['name']=='Native foreground natural midnight across year boundary' and s['conclusion']=='success' for s in v['steps']) for v in j['jobs'] if v['name']!='verdict'))
 os.environ['INPUT_JSON']=b.canon(x);q.admit();n.put(scope,z)
 print('EZ_B12_PRIOR_EVIDENCE b11_dual_compile_green=1 exit_diagnostic_complete=1 old_votes_not_transferred=1 no_values=1 production=0',flush=True)

def prove(s,x):
 z=n.read(scope);prev=n.read(q.scope)['b11_source'];v=z['b12_source'];path='src/components/common/Toast.vue'
 req(b.git(s,'rev-parse','HEAD')==v and not b.git(s,'status','--porcelain') and b.git(s,'show','-s','--format=%P',v)==prev and b.git(s,'merge-base',prev,v)==prev)
 req(b.git(s,'diff','--name-status','--no-renames',prev,v).splitlines()==['M\t'+path])
 hop=b.git(s,'diff','--numstat','--no-renames',prev,v);req(hop.splitlines()==['4\t0\t'+path] and b.h(hop.encode())==z['b12_hop_numstat_sha256'])
 union=b.git(s,'diff','--numstat','--no-renames',x['previous_source'],v);req(len(union.splitlines())==11 and b.h(union.encode())==z['b12_union_numstat_sha256'] and b.git(s,'rev-list','--count',x['previous_source']+'..'+v)=='12')
 req(b.git(s,'rev-parse',prev+':'+path)==z['b12_old_toast_blob'] and b.git(s,'rev-parse',v+':'+path)==z['b12_new_toast_blob'] and b.git(s,'hash-object',str(s/path))==z['b12_new_toast_blob'])
 original=q.raw_at(s,prev,path);actual=(s/path).read_bytes()
 anchor=b'\r\r\n.toast-list-enter-from {';insert=b'\r\r\n.toast-list-leave-active:not(.toast-show) {\r\r\n  transition: none;\r\r\n}\r\r\n\r\r\n.toast-list-enter-from {'
 req(original.count(anchor)==1 and actual.count(insert)==1 and original.replace(anchor,insert,1)==actual and actual.replace(insert,anchor,1)==original and original.startswith(bytes([239,187,191])) and actual.startswith(bytes([239,187,191])))
 with tempfile.TemporaryDirectory(prefix='ez-b12-reverse-',dir=b.P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',v);patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',prev,v);req(bool(patch));idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--no-ext-diff','--exit-code',prev))
 print('EZ_B12_SOURCE one_file=1 exact_inverse=1 union11_hop12=1 bom_crcrlf=1 original_template_script_unchanged=1 production=0 no_values=1',flush=True)

def compare_wire():
 a=b.mapfiles(oldwire);c=b.mapfiles(b.wire);req(len(a)==len(c)==409)
 def key(k):return re.sub(r'^(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)$',r'\1.@.\2',k)
 def groups(x):
  g={}
  for k in x:g.setdefault(key(k),[]).append(k)
  return g
 ga,gc=groups(a),groups(c);req(set(ga)==set(gc) and all(len(ga[k])==len(gc[k]) for k in ga))
 selector=re.compile(rb'\.toast-list-leave-active\[data-v-([a-f0-9]{8})\]\s*\{')
 def locate(x):
  out=[]
  for k,v in x.items():
   if k.startswith('static/css/'):
    for m in selector.finditer(v.read_bytes()):out.append((k,m.group(1)))
  req(len(out)==1);return out[0]
 ok,oid=locate(a);nk,nid=locate(c);req(key(ok)==key(nk))
 css=c[nk].read_bytes()
 extra=re.compile(rb'\.toast-list-leave-active(?:\[data-v-'+nid+rb'\]:not\(\.toast-show\)|:not\(\.toast-show\)\[data-v-'+nid+rb'\])\s*\{\s*transition\s*:\s*none\s*;?\s*\}')
 matches=list(extra.finditer(css));req(len(matches)==1);m=matches[0];req(not css[:m.start()].rstrip() or css[:m.start()].rstrip().endswith(b'}'));stripped={}
 # Only the discovered component scope identifier and its known progress keyframe may change.
 # Nothing else is normalized beyond precise generated filename references.
 ids={} if oid==nid else {b'data-v-'+nid:b'data-v-'+oid,b'progress-bar-shrink-'+nid:b'progress-bar-shrink-'+oid}
 changed_scope=[]
 for k,v in c.items():
  data=v.read_bytes()
  if k==nk:data=data[:m.start()]+data[m.end():]
  if ids and any(t in data for t in ids):
   req(k.startswith(('static/css/','static/js/')));changed_scope.append(k)
   for u,w in ids.items():data=data.replace(u,w)
  stripped[k]=data
 req(not ids or nk in changed_scope and any(k.startswith('static/js/') for k in changed_scope) and len(changed_scope)<=4)
 def normal(raw,mapping):
  if not mapping:return raw
  return re.sub(b'|'.join(re.escape(v) for v in sorted(mapping,key=len,reverse=True)),lambda m:mapping[m.group()],raw)
 def names(g):return {Path(k).name.encode():key(k).encode() for k in g if key(k)!=k}
 na,nc=names(a),names(c);pairs={}
 for k in ga:
  x,y=ga[k],gc[k]
  if len(x)==1:pairs[y[0]]=x[0];continue
  aa={hashlib.sha256(normal(a[v].read_bytes(),na)).hexdigest():v for v in x};cc={hashlib.sha256(normal(stripped[v],nc)).hexdigest():v for v in y};req(len(aa)==len(x)==len(cc) and set(aa)==set(cc));pairs.update({cc[h]:aa[h] for h in aa})
 req(len(pairs)==409 and len(set(pairs.values()))==409);repl={Path(k).name.encode():Path(v).name.encode() for k,v in pairs.items() if k!=v};req(len(repl)==sum(k!=v for k,v in pairs.items()))
 tuts=refs=0
 for k,v in pairs.items():
  raw=c[k].read_bytes();old=a[v].read_bytes()
  if k.startswith(('static/js/','static/css/')) or k=='index.html':req(normal(stripped[k],repl)==old)
  else:req(k==v and raw==old)
  refs+=int(k!=v or raw!=old)
  if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k):tuts+=1;req(k==v and raw==old)
 req(tuts==107 and refs>0)
 print('EZ_B12_BUILD_COMPARE normalized409=1 tutorials107=1 exact_scoped_css_rule_reverse=1 scoped_refs='+str(len(changed_scope))+' all_other_explained=1 changed_files='+str(refs)+' production=0 no_values=1',flush=True)

def prepare():
 z=n.read(scope);out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink());before=out.read_bytes()
 q.prepare();added=out.read_bytes()[len(before):].decode();kv=dict(line.split('=',1) for line in added.splitlines() if '=' in line)
 req(kv.get('b11_exact')=='1' and (kv.get('b11_canonical'),kv.get('b11_wire'),kv.get('b11_index1'),kv.get('b11_index2'))==(z['b11_canonical_sha256'],z['b11_wire_sha256'],z['b11_index_sha1'],z['b11_index_sha256']))
 req(q.wire()=={'canonical':z['b11_canonical_sha256'],'wire':z['b11_wire_sha256'],'index1':z['b11_index_sha1'],'index2':z['b11_index_sha256']})
 req(not oldwire.exists());b.wire.rename(oldwire);src=b.W/'exit-source';req(src.is_dir() and not (b.W/'source').exists());src.rename(b.W/'source');q.prove=prove
 canonical=q.build_b11();compare_wire();wire=q.manifest(b.wire);idx=b.wire/'index.html';i1=hashlib.sha1(idx.read_bytes()).hexdigest();i2=b.h(idx.read_bytes());req(all(a!=c for a,c in zip((canonical,wire,i1,i2),(z['b11_canonical_sha256'],z['b11_wire_sha256'],z['b11_index_sha1'],z['b11_index_sha256']))))
 n.put(summary,{'canonical':canonical,'wire':wire,'index1':i1,'index2':i2})
 with out.open('a') as f:f.write('b12_exact=1\nb12_canonical='+canonical+'\nb12_wire='+wire+'\nb12_index1='+i1+'\nb12_index2='+i2+'\n')
 print('EZ_B12_BYTES canonical413='+canonical+' wire409='+wire+' index_sha1='+i1+' index_sha256='+i2+' prior_B11_exact4=1 tutorials107=1 exclusions4=1 no_values=1 production=0',flush=True)

def wire():
 z=n.read(summary);req(q.manifest(b.wire)==z['wire'] and len(b.mapfiles(b.wire))==409);idx=b.wire/'index.html';req(hashlib.sha1(idx.read_bytes()).hexdigest()==z['index1'] and b.h(idx.read_bytes())==z['index2']);return z

def witness():
 n.witness()
 f=proof/'ez-snowcap-native-b6-r1.cjs';req(b.h(f.read_bytes())=='59ac4910ccb22851965328d77b35b0eef111341b26adc9a05433555598615928')
 replacement=b.W/'control'/'ci'/'ez-toast-hidden-exit-r1.cjs';req(replacement.is_file() and not replacement.is_symlink() and b.h(replacement.read_bytes())=='0f7deaaf5504707da3522190d0a02c2da4911f67f2c4efe2897966d863bc6cd9')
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
 lane=os.environ['TOAST_LANE'];req(lane=='candidate');wire()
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
 req(rc==0 and len(good)==12 and len(progress)==12 and len(diagnostics)==12 and len(phases)==len(phase_expected) and len(exitrows)==12 and len(goodlife)==len(life) and not bad and not badlife and rows('HARK_TOAST_MATRIX_PASS')==[{'engine':engine,'lane':lane,'natural':12,'lifecycle':len(life),'physicalInsets':False}])
 print('EZ_TOAST_MATRIX_PASS lane='+lane+' engine='+engine+' physical_acceptance=0 stack_multiline=separate no_values=1 production=0',flush=True)

if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','witness','remote','run'));{'admit':admit,'prepare':prepare,'remote':n.remote,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_B12_TOAST_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
