"""Build and native-check exact private theme continuity candidate, no deploy."""
import ast,hashlib,importlib.util,json,math,os,re,shutil,subprocess,sys,tempfile,urllib.error,urllib.parse,urllib.request,time
from pathlib import Path
spec=importlib.util.spec_from_file_location('diag',Path(__file__).with_name('ez-demo-snowcap-desktop-theme-r1.py'))
d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
n=d.n;b=d.b;req=b.req;proof=n.proof;engine=n.engine;lane=n.lane;theme=os.environ.get('POST_THEME','light');kind=os.environ.get('TEST_KIND','warm')
MARKER='ci/ez-demo-snowcap-theme-diagnostic-20261229-r1.request'
b.MARKER=n.MARKER=d.MARKER=MARKER
extra=b.P/'theme-continuity-extra.json';oldwire=b.P/'theme-continuity-old-wire'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-theme-diagnostic-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-theme-diagnostic-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 fields={'theme_candidate_source','theme_old_blob','theme_new_blob','theme_hop_numstat_sha256','theme_union_numstat_sha256','prior_theme_diag_run','prior_theme_diag_trigger','continuity_wire_sha256','prior_continuity_run','prior_continuity_trigger'}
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
 run=z['prior_continuity_run'];head=z['prior_continuity_trigger']
 def prior_get(s):
  q=urllib.request.Request('https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+run+s,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-theme-target'})
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 p0=prior_get('');pp='.github/workflows/ez-demo-snowcap-theme-continuity-20261229-r1.yml'
 req(p0['head_sha']==head and p0['conclusion']=='failure' and p0['status']=='completed' and p0['run_attempt']==1 and p0['event']=='push' and p0['path'] in (pp,pp+'@refs/heads/ci/ez-demo-snowcap-theme-continuity-20261229-r1'))
 pj=prior_get('/jobs?filter=latest&per_page=100');req(pj['total_count']==3 and {j['name']:j['conclusion'] for j in pj['jobs']}=={'native (candidate, chromium)':'failure','native (candidate, webkit)':'failure','verdict':'failure'})
 os.environ['INPUT_JSON']=b.canon(x);d.admit();n.put(extra,z)
def prove(s,x):
 z=n.read(extra);a=x['candidate_source'];m=z['theme_candidate_source'];k='src/assets/styles/base/reset.scss'
 req(b.git(s,'rev-parse','HEAD')==m and not b.git(s,'status','--porcelain') and b.git(s,'show','-s','--format=%P',m)==a and b.git(s,'merge-base',a,m)==a)
 req(b.git(s,'diff','--name-status','--no-renames',a,m)=='M\t'+k and b.git(s,'diff','--numstat','--no-renames',a,m)=='8\t0\t'+k and b.h(b.git(s,'diff','--numstat','--no-renames',a,m).encode())==z['theme_hop_numstat_sha256'])
 req(b.git(s,'rev-parse',a+':'+k)==z['theme_old_blob'] and b.git(s,'rev-parse',m+':'+k)==z['theme_new_blob'])
 union=b.git(s,'diff','--numstat','--no-renames',x['previous_source'],m)
 req(len(union.splitlines())==6 and b.h(union.encode())==z['theme_union_numstat_sha256'] and b.git(s,'rev-list','--count',x['previous_source']+'..'+m)=='7')
 old=subprocess.check_output(['git','-C',str(s),'show',a+':'+k],stderr=subprocess.DEVNULL);new=(s/k).read_bytes()
 insert=b"// Keep the welcome card's existing entrance identity through a theme commit.\n// Its scoped fill mode is backwards; all other theme animation resets remain.\n@media (prefers-reduced-motion: no-preference) {\n  body.theme-switching .dashboard-container .welcome-card.card-animate {\n    animation: cardFadeUp .35s ease backwards !important;\n  }\n}\n\n"
 req(new.count(insert)==1 and insert not in old and new.replace(insert,b'',1)==old)
 with tempfile.TemporaryDirectory(prefix='ez-theme-reverse-',dir=b.P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',m);patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,m);idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',a))
 print('EZ_THEME_PRIVATE_CHAIN exact_new_hop=1 union6=1 reverse_index=1 original_B6_proved=1 no_values=1',flush=True)
def compare_wire():
 a=b.mapfiles(oldwire);c=b.mapfiles(b.wire);req(len(a)==len(c)==409)
 def key(k):return re.sub(r'^(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)$',r'\1.@.\2',k)
 def groups(x):
  g={}
  for k in x:g.setdefault(key(k),[]).append(k)
  return g
 ga,gc=groups(a),groups(c);req(set(ga)==set(gc) and all(len(ga[k])==len(gc[k]) for k in ga))
 rule=re.compile(rb'@media\s*\(prefers-reduced-motion:\s*no-preference\)\s*\{\s*body\.theme-switching\s+\.dashboard-container\s+\.welcome-card\.card-animate\s*\{\s*animation:\s*([^{};!]+)\s*!important;?\s*\}\s*\}')
 stripped={};count=0
 for k,v in c.items():
  data=v.read_bytes()
  if k.startswith('static/css/') and k.endswith('.css'):
   def exact_rule(m):
    tokens=m.group(1).split();req(len(tokens) in (3,4) and tokens.count(b'cardFadeUp')==1 and tokens.count(b'backwards')==1 and sum(t in (b'.35s',b'0.35s',b'350ms') for t in tokens)==1 and all(t in (b'cardFadeUp',b'backwards',b'.35s',b'0.35s',b'350ms',b'ease') for t in tokens) and tokens.count(b'ease')==(len(tokens)-3));return b''
   data,num=rule.subn(exact_rule,data);count+=num
  stripped[k]=data
 req(count==1)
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
 print('EZ_THEME_BUILD_COMPARE normalized409=1 tutorials107=1 strict_css_addition=1 all_changed_explained=1 changed_files='+str(changed)+' production=0',flush=True)
def prepare():
 n.prepare();req(not oldwire.exists());b.wire.rename(oldwire)
 src=b.W/'theme-source';req(src.is_dir() and not (b.W/'source').exists());src.rename(b.W/'source')
 b.prove_chain=prove;b.build();compare_wire()
 data=b.mapfiles(b.wire);rows=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(data.items())];wh=b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))
 req(wh==n.read(extra)['continuity_wire_sha256'])
 print('EZ_THEME_NEW_LOCAL exact413_409_107=1 source_bound=1 no_stage=1 wire_commitment='+wh+' production=0',flush=True)

def witness():
 n.witness()
 f=proof/'ez-snowcap-native-b6-r1.cjs';req(b.h(f.read_bytes())=='59ac4910ccb22851965328d77b35b0eef111341b26adc9a05433555598615928')
 replacement=b.W/'control'/'ci'/'ez-snowcap-theme-diagnostic-r1.cjs';req(replacement.is_file() and not replacement.is_symlink() and b.h(replacement.read_bytes())=='dd41b5c0bf755ba1e02c180581a3d1c26b1a5de539570baf4f36334f80ee85e9')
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
 k=cmd.index('--entrypoint');base=cmd[:k];tail=cmd[k:];filtered=[];i=0
 while i<len(base):
  if base[i]=='--env' and (base[i+1].startswith('SEASON_COMPARE_CAPTURES=') or base[i+1].startswith('HARK_WINTER_DIAGNOSTIC_FILE=')):i+=2
  else:filtered.append(base[i]);i+=1
 tail=tail[:];tail[tail.index('1000')]='650'
 for key,value in {'HARK_THEME_KIND':kind,'HARK_POST_THEME':'light','HARK_ACCUM_ONLY':'1','HARK_ACCUM_CAPTURE':'/hark-run/accumulation','HARK_WINTER_DIAGNOSTIC_FILE':'/hark-run/diagnostic/accumulation.txt'}.items():filtered+=['--env',key+'='+value]
 req(kind in ('early','reduced','identity') and (kind!='identity' or engine=='webkit'))
 log=b.P/('ez-snowcap-native-'+kind+'-light.log')
 with log.open('xb') as f:
  os.fchmod(f.fileno(),0o600)
  try:rc=subprocess.run(filtered+tail,stdout=f,stderr=subprocess.STDOUT,timeout=680).returncode
  except subprocess.TimeoutExpired:rc=124
 req(log.stat().st_size<=8388608);lines=log.read_text(errors='replace').splitlines()
 d.project_theme(lines);entry_project(lines)
 def finite(x):return type(x) in (float,int) and math.isfinite(x) and -1000000<=x<=1000000
 def arms(rows):
  req(type(rows)is list and len(rows)<=36)
  for a in rows:
   req(set(a)=={'kind','frame','t','card','active','a'} and a['kind'] in ('attach','raf') and type(a['frame'])is int and 0<=a['frame']<=12 and finite(a['t']) and type(a['card'])is int and 0<a['card']<1000 and type(a['active'])is int and 0<=a['active']<=8)
   z=a['a']
   if z is not None:req(set(z)=={'id','start','current','state'} and type(z['id'])is int and 0<z['id']<1000 and z['state'] in ('idle','running','paused','finished','pending') and all(z[k] is None or finite(z[k]) for k in ('start','current')))
 for line in lines:
  if line.startswith('HARK_TARGET_ARM '):
   v=json.loads(line.split(' ',1)[1]);req(set(v)=={'engine','kind','rows'} and v['engine']==engine and v['kind']==kind);arms(v['rows']);print('EZ_TARGET_ARM '+b.canon(v)+' no_values=1',flush=True)
  if line.startswith('HARK_TARGET_EARLY_PHASE '):
   v=json.loads(line.split(' ',1)[1]);allowed={'dashboard_route','running_window','actual_target','native_click','theme_commit','first_original_q','entry_end','reentry','prearm'}
   req(set(v)=={'engine','phase','marks','code','arm'} and v['engine']==engine and v['phase'] in allowed and re.fullmatch('[a-z0-9_]{1,50}',v['code']) and len(v['marks'])<=10)
   for m in v['marks']:req(set(m)=={'phase','wall'} and m['phase'] in allowed and type(m['wall'])is int and 0<m['wall']<10**14)
   arms(v['arm']);print('EZ_TARGET_EARLY_PHASE '+b.canon(v)+' no_values=1',flush=True)
  if line.startswith(('HARK_TARGET_FAIL ','HARK_THEME_EARLY_FAIL ')):
   v=json.loads(line.split(' ',1)[1]);req(set(v) in ({'engine','kind','code'},{'engine','code'}) and v['engine']==engine and v.get('kind',kind)==kind and re.fullmatch('[a-z0-9_]{1,50}',v['code']));print('EZ_TARGET_FAIL '+b.canon(v)+' no_values=1',flush=True)
  if line.startswith('HARK_TARGET_CONTEXT '):
   v=json.loads(line.split(' ',1)[1]);req(set(v)=={'engine','originalTime','scrollY','viewport','extra'} and v['engine']==engine and all(v[k] is None or finite(v[k]) for k in ('originalTime','scrollY')) and (v['viewport'] is None or v['viewport']==[1440,900]))
   z=v['extra']
   if z is not None:
    req(set(z)=={'time','reduced','wrapper','wrapperMatrix','cap','upperCTM','lowerCTM'} and finite(z['time']) and type(z['reduced'])is bool and (v['originalTime'] is None or z['time']>=v['originalTime']))
    for k in ('wrapper','wrapperMatrix','cap','upperCTM','lowerCTM'):req(z[k] is None or (type(z[k])is list and len(z[k])==(4 if k in ('wrapper','cap') else 6) and all(finite(a) for a in z[k])))
   print('EZ_TARGET_CONTEXT '+b.canon(v)+' later_extra=1 no_values=1',flush=True)
  if line.startswith('HARK_TARGET_REDUCED_BASE '):
   v=json.loads(line.split(' ',1)[1]);z=v['red'];req(set(v)=={'engine','red'} and v['engine']==engine and set(z)=={'initial','final','static'} and z['static'] is True and all(finite(z[k]) and -.02<=z[k]<=.02 for k in ('initial','final')));print('EZ_TARGET_REDUCED_BASE '+b.canon(v)+' no_values=1',flush=True)
 prefix={'reduced':'HARK_TARGET_REDUCED_PASS ','early':'HARK_THEME_EARLY_PASS ','identity':'HARK_TARGET_IDENTITY_PASS '}[kind]
 rows=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith(prefix)]
 expected={'reduced':{'engine':engine,'firstOriginal':True,'staticNegative':True},'early':{'engine':engine,'theme':'light','actualEarly':True,'firstPaint':True,'sameIdentity':True,'routeNewEntry':True,'original350':True},'identity':{'engine':engine,'roundtrip':True}}[kind]
 req(rc==0 and rows==[expected]);print('EZ_TARGET_DIAG_PASS kind='+kind+' diagnostic_only=1 full_product_vote=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);{'admit':admit,'remote':n.remote,'prepare':prepare,'witness':witness,'run':run}[sys.argv[1]]()
 except Exception as e:print('EZ_THEME_TARGET_FAIL class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
