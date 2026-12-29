"""Exact B11 private date-only hop atop B10, dual byte and native local calendar proof."""
import hashlib,importlib.util,json,os,re,shutil,subprocess,sys,tempfile,urllib.error,urllib.parse,urllib.request,time
from pathlib import Path
spec=importlib.util.spec_from_file_location('progress',Path(__file__).with_name('ez-demo-toast-progress-identity-r1.py'))
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
d=p.d;n=p.n;b=p.b;req=b.req;engine=n.engine
MARKER='ci/ez-demo-b11-date-boundary-20261229-r1.request'
b.MARKER=n.MARKER=d.MARKER=p.MARKER=MARKER
scope=b.P/'b11-date-extra.json';summary=b.P/'b11-date-summary.json'
oldwire=b.P/'b11-b10-wire'
PATHS={
 'index.html':('1','1','index'),
 'public/landing01.html':('1','1','landing'),
 'public/seasonal-pointer-20261210-demo-overlap-r7.js':('5','1','pointer'),
 'scripts/smoke-hark-christmas-boundary.cjs':('40','15','fixture'),
 'src/components/common/WinterCardSnow.vue':('7','3','scene')}
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b11-date-boundary-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b11-date-boundary-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 fields={'b11_source','b11_hop_numstat_sha256','b11_union_numstat_sha256','b10_actual_run','b10_actual_trigger','b10_canonical_sha256','b10_wire_sha256','b10_index_sha1','b10_index_sha256','legacy_date_fixture_blob','legacy_date_codec_blob'}|{f'b11_{side}_{k}_blob' for _,_,k in PATHS.values() for side in ('old','new')}
 z={k:x.pop(k) for k in fields}
 for k,v in z.items():
  req(type(v)is str and re.fullmatch(r'[0-9]{6,20}' if k.endswith('_run') else r'[a-f0-9]{64}' if k.endswith('sha256') else r'[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 req(z['b11_source']!=x['b10_candidate_source'])
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(s):
  url='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['b10_actual_run']+s
  q=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-b11-date'},method='GET')
  with op.open(q,timeout=15) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 prior=get('');path='.github/workflows/ez-demo-snowcap-toast-progress-identity-20261229-r1.yml'
 req(prior['head_sha']==z['b10_actual_trigger'] and prior['event']=='push' and prior['run_attempt']==1 and prior['status']=='completed' and prior['conclusion']=='failure' and prior['path'] in (path,path+'@refs/heads/ci/ez-demo-snowcap-toast-progress-identity-20261229-r1'))
 js=get('/jobs?filter=latest&per_page=100');req(js['total_count']==3 and {j['name']:j['conclusion'] for j in js['jobs']}=={'native_ch':'failure','native_wk':'failure','verdict':'failure'})
 for j in js['jobs']:
  if j['name']!='verdict':
   req(j['status']=='completed' and j['run_id']==int(z['b10_actual_run']) and any(s['name']=='Compile corrected exact private source and record local wire commitment' and s['conclusion']=='success' for s in j['steps']))
 os.environ['INPUT_JSON']=b.canon(x);p.admit();n.put(scope,z)
 print('EZ_B11_B10_BUILD_EVIDENCE both_compile_green=1 old_native_red_retained=1 full_product_vote=0',flush=True)

def raw_at(s,ref,path):return subprocess.check_output(['git','-C',str(s),'show',ref+':'+path],stderr=subprocess.DEVNULL)
def prove(s,x):
 z=n.read(scope);old=n.read(p.extra)['b10_candidate_source'];new=z['b11_source']
 req(b.git(s,'rev-parse','HEAD')==new and not b.git(s,'status','--porcelain') and b.git(s,'show','-s','--format=%P',new)==old and b.git(s,'merge-base',old,new)==old)
 req(b.git(s,'diff','--name-status','--no-renames',old,new).splitlines()==['M\t'+k for k in sorted(PATHS)])
 hop=b.git(s,'diff','--numstat','--no-renames',old,new)
 req(hop.splitlines()==[a+'\t'+c+'\t'+k for k,(a,c,_) in sorted(PATHS.items())] and b.h(hop.encode())==z['b11_hop_numstat_sha256'])
 union=b.git(s,'diff','--numstat','--no-renames',x['previous_source'],new)
 req(len(union.splitlines())==11 and b.h(union.encode())==z['b11_union_numstat_sha256'] and b.git(s,'rev-list','--count',x['previous_source']+'..'+new)=='11')
 for k,(_,_,name) in PATHS.items():
  req(z['b11_old_'+name+'_blob']!=z['b11_new_'+name+'_blob'] and b.git(s,'rev-parse',old+':'+k)==z['b11_old_'+name+'_blob'] and b.git(s,'rev-parse',new+':'+k)==z['b11_new_'+name+'_blob'] and b.git(s,'hash-object',str(s/k))==z['b11_new_'+name+'_blob'])
 for k in ('index.html','public/landing01.html'):
  orig=raw_at(s,old,k);cur=(s/k).read_bytes();a=b'seasonal-pointer-20261210-demo-overlap-r7.js?v=20261230';c=a.replace(b'20261230',b'20270115')
  req(orig.count(a)==1 and cur.count(c)==1 and orig.replace(a,c,1)==cur and cur.replace(c,a,1)==orig)
 # Source bodies stay private: exact old/new Git object pins, exact five-path inverse,
 # and actual updated private calendar fixture establish the date-only code change.
 # Never serialize private source or a literal patch into this public control.
 with tempfile.TemporaryDirectory(prefix='ez-b11-date-reverse-',dir=b.P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   r=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(r.returncode==0);return r.stdout
  idx('read-tree',new);patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',old,new);req(bool(patch));idx('apply','--cached','--reverse','--check','-',payload=patch);idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--exit-code',old))
 print('EZ_B11_SOURCE exact_five=1 exact_date_inverse=1 union11_hops11=1 override_untouched=1 no_values=1 production=0',flush=True)

def manifest(root):
 m=b.mapfiles(root);rows=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(m.items())]
 return b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))

def build_b11():
 x=n.read(b.cfg);z=n.read(scope);src=b.W/'source';prove(src,x)
 for a in [('--get','core.sshCommand'),('--get-regexp',r'^http\..*\.extraheader$')]:
  q=subprocess.run(['git','-C',str(src),'config','--local',*a],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 b.private.mkdir(mode=0o700);(b.private/'home').mkdir(mode=0o700);b.wire.mkdir(mode=0o700)
 env={k:v for k,v in os.environ.items() if k in ('PATH','HOME','LANG','LC_ALL','TZ','CI','GITHUB_ACTIONS','RUNNER_ENVIRONMENT','RUNNER_TEMP','NODE_PATH')};env['HOME']=str(b.private/'home');env['npm_config_cache']=str(b.private/'cache');out=b.private/'dist'
 def run(cmd,label,e):
  with (b.private/label).open('xb') as f:
   os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,cwd=src,env=e,stdout=f,stderr=subprocess.STDOUT,timeout=480).returncode
  req(rc==0)
 run(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'log0',env)
 for i,tz in enumerate(('Asia/Singapore','Asia/Shanghai','UTC')):
  label='datefixture'+str(i);run(['node','scripts/smoke-hark-christmas-boundary.cjs'],label,{**env,'TZ':tz})
  log=(b.private/label);req(log.stat().st_size<=65536 and log.read_text().strip()=='PASS 94 boundary assertions; TZ='+tz+'; seasonal-pointer-20261210-demo-overlap-r7.js')
  print('EZ_B11_PRIVATE_CALENDAR pass tz='+tz+' assertions=94 synthetic_clock=1 real_vue=1 no_values=1',flush=True)
 run(['npm','run','build','--','--outDir',str(out)],'log1',env)
 files=b.mapfiles(out);req(len(files)==413 and {k for k in files if b.blocked(k)}==b.EXCLUDED and 'index.html' in files and 'scripts/smoke-hark-christmas-boundary.cjs' not in files)
 canonical=manifest(out)
 tutorials=[k for k in files if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tutorials)==107)
 for k in tutorials:
  raw=files[k].read_bytes();prev=raw_at(src,x['previous_source'],'public/'+k);req(raw[:4]==b'RIFF' and raw[8:12]==b'WEBP' and raw==(src/'public'/k).read_bytes()==prev)
 for k,f in files.items():
  if k in b.EXCLUDED:
   raw=f.read_bytes();prior_blob=b.git(src,'rev-parse',n.read(p.extra)['b10_candidate_source']+':public/'+k);req(hashlib.sha1(('blob '+str(len(raw))).encode()+bytes([0])+raw).hexdigest()==prior_blob)
   continue
  dest=b.wire/k;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest)
 req(len(b.mapfiles(b.wire))==409 and not any(b.blocked(k) for k in b.mapfiles(b.wire)))
 shutil.rmtree(src);shutil.rmtree(b.private)
 return canonical

def compare_wire():
 z=n.read(scope);a=b.mapfiles(oldwire);c=b.mapfiles(b.wire);req(len(a)==len(c)==409)
 def key(k):return re.sub(r'^(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)$',r'\1.@.\2',k)
 def groups(x):
  g={}
  for k in x:g.setdefault(key(k),[]).append(k)
  return g
 ga,gc=groups(a),groups(c);req(set(ga)==set(gc) and all(len(ga[k])==len(gc[k]) for k in ga))
 def norm(raw,m):
  if not m:return raw
  return re.sub(b'|'.join(re.escape(v) for v in sorted(m,key=len,reverse=True)),lambda q:m[q.group()],raw)
 def names(g):return {Path(k).name.encode():key(k).encode() for k in g if key(k)!=k}
 na,nc=names(a),names(c);pairs={}
 for k in ga:
  x,y=ga[k],gc[k]
  if len(x)==1:pairs[y[0]]=x[0];continue
  aa={b.h(norm(a[v].read_bytes(),na)):v for v in x};cc={b.h(norm(c[v].read_bytes(),nc)):v for v in y};req(len(aa)==len(x)==len(cc) and set(aa)==set(cc));pairs.update({cc[q]:aa[q] for q in aa})
 req(len(pairs)==409 and len(set(pairs.values()))==409);repl={Path(k).name.encode():Path(v).name.encode() for k,v in pairs.items() if k!=v};req(len(repl)==sum(k!=v for k,v in pairs.items()))
 tuts=0;semantic=0;query=0;pointer=0
 def blob(raw):return hashlib.sha1(('blob '+str(len(raw))).encode()+bytes([0])+raw).hexdigest()
 for k,v in pairs.items():
  raw=c[k].read_bytes();prev=a[v].read_bytes()
  if k in ('index.html','landing01.html'):
   if k=='index.html':raw=norm(raw,repl)
   aquery=b'seasonal-pointer-20261210-demo-overlap-r7.js?v=20261230';cquery=aquery.replace(b'20261230',b'20270115')
   req(k==v and raw.count(cquery)==1 and prev.count(aquery)==1 and raw.replace(cquery,aquery,1)==prev);query+=1
  elif k=='seasonal-pointer-20261210-demo-overlap-r7.js':
   req(k==v and blob(raw)==z['b11_new_pointer_blob'] and blob(prev)==z['b11_old_pointer_blob']);pointer+=1
  elif k.startswith(('static/js/','static/css/')):
   normalized=norm(raw,repl)
   if normalized!=prev:
    req(re.fullmatch(r'static/js/WinterCardSnow\.@\.js',key(k)) and normalized.count(b'20261231')==1 and normalized.count(b'20270115')==1 and b'20261231' not in prev and b'20270115' not in prev);semantic+=1
  else:req(k==v and raw==prev)
  if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k):tuts+=1;req(k==v and raw==prev)
 req(tuts==107 and query==2 and pointer==1 and semantic==1)
 print('EZ_B11_BUILD_COMPARE normalized409=1 tutorials107=1 query2=1 exact_pointer=1 semantic_scene_js=1 all_other_bytes_equal=1 production=0',flush=True)

def prepare():
 z=n.read(scope);out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink());before=out.read_bytes()
 p.prepare();added=out.read_bytes()[len(before):].decode();kv=dict(line.split('=',1) for line in added.splitlines() if '=' in line)
 req(kv.get('exact_expected')=='1' and (kv.get('canonical'),kv.get('wire'),kv.get('index1'),kv.get('index2'))==(z['b10_canonical_sha256'],z['b10_wire_sha256'],z['b10_index_sha1'],z['b10_index_sha256']))
 req(manifest(b.wire)==z['b10_wire_sha256']);idx=b.wire/'index.html';req(hashlib.sha1(idx.read_bytes()).hexdigest()==z['b10_index_sha1'] and b.h(idx.read_bytes())==z['b10_index_sha256'])
 req(not oldwire.exists());b.wire.rename(oldwire);src=b.W/'date-source';req(src.is_dir() and not (b.W/'source').exists());src.rename(b.W/'source')
 canonical=build_b11();compare_wire();wire=manifest(b.wire);idx=b.wire/'index.html';i1=hashlib.sha1(idx.read_bytes()).hexdigest();i2=b.h(idx.read_bytes());req(all(a!=c for a,c in zip((canonical,wire,i1,i2),(z['b10_canonical_sha256'],z['b10_wire_sha256'],z['b10_index_sha1'],z['b10_index_sha256']))))
 n.put(summary,{'canonical':canonical,'wire':wire,'index1':i1,'index2':i2})
 with out.open('a') as f:f.write('b11_exact=1\nb11_canonical='+canonical+'\nb11_wire='+wire+'\nb11_index1='+i1+'\nb11_index2='+i2+'\n')
 print('EZ_B11_BYTES canonical413='+canonical+' wire409='+wire+' index_sha1='+i1+' index_sha256='+i2+' prior_B10_exact4=1 tutorials107=1 exclusions4=1 no_values=1 production=0',flush=True)

def wire():
 z=n.read(summary);req(manifest(b.wire)==z['wire'] and len(b.mapfiles(b.wire))==409);idx=b.wire/'index.html';req(hashlib.sha1(idx.read_bytes()).hexdigest()==z['index1'] and b.h(idx.read_bytes())==z['index2']);return z
def exact_control(name,ref,paths):
 p0=b.W/name;req(p0.is_dir() and not p0.is_symlink() and b.git(p0,'rev-parse','HEAD')==ref and not b.git(p0,'status','--porcelain'))
 for path,blob in paths.items():
  f=p0/path;req(f.is_file() and not f.is_symlink() and b.git(p0,'rev-parse','HEAD:'+path)==blob and b.git(p0,'hash-object',str(f))==blob)
def date_prepare():
 z=n.read(scope);prior=n.read(n.extra);s=wire()
 exact_control('date-control','0a20eada96cdc8bd9614781141e3b771ee275169',{'ci/ez-demo-live-date-r1.py':'a33f575c226d7e35b8834d29f54ca18ed86e3b59','ci/hark-adapt-combined-calendar-r2.py':'0ecbbc8c9efaf76cddc32653191be3c07b88e506','ci/hark-adapt-date-only-natural-landing-r1.py':'211e8dd3ebe95a5f966dc5b7c89ccef7235bec1a','ci/hark-date-only-landing-receipt.py':'61b4ecd07a42c436445da4a009e8bc6aeab24864'})
 exact_control('v2-control','ef31008d95b47add8c5a323650b12943cda3758b',{})
 exact_control('v2-proof',prior['proof_ref'],{'harness/smoke-demo-oldlayout-calendar.cjs':z['legacy_date_fixture_blob'],'harness/fixture-codec.yml':z['legacy_date_codec_blob']})
 exact_control('v2-historic',prior['historical_ref'],{})
 f=b.W/'v2-historic/harness/notice-fixture.readonly';req(f.is_file() and not f.is_symlink() and b.h(f.read_bytes())==prior['historical_fixture_sha256'])
 n.put(b.P/'date-live-private.json',{'candidate_source':z['b11_source'],'proof_ref':prior['proof_ref'],'historical_ref':prior['historical_ref'],'index_sha1':s['index1'],'index_sha256':s['index2']})
 ctrl=b.W/'date-control/ci/ez-demo-live-date-r1.py'
 with (b.P/'date-patch-private.log').open('xb') as f:
  os.fchmod(f.fileno(),0o600);req(subprocess.run([sys.executable,str(ctrl),'patch'],stdout=f,stderr=subprocess.STDOUT,timeout=90).returncode==0)
 patch=b.W/'control/ci/ez-demo-b11-date-native-patch-r1.py'
 with (b.P/'date-b11-patch-private.log').open('xb') as f:
  os.fchmod(f.fileno(),0o600);req(subprocess.run([sys.executable,str(patch),str(b.P/'v2-online-harness')],stdout=f,stderr=subprocess.STDOUT,timeout=90).returncode==0)
 print('EZ_B11_DATE_WITNESS exact_legacy_adapters=2 exact_anchor_delta=14 query_version5=1 private_only=1',flush=True)

def transport(io,script,codec,env,limit):
 ext=wire()
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 play=b.P/'ez-faq-playwright'
 io.mkdir(mode=0o700);(io/'dist').mkdir();(io/'ez-faq-playwright').mkdir();(io/'codec').touch(mode=0o600);(io/'notice-deploy-workflow.yml').touch(mode=0o600);(io/'harness.cjs').touch(mode=0o600)
 for src in (io,script,codec,play,node,b.wire):req(src.exists() and not src.is_symlink() and ',' not in str(src))
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 e={'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','GITHUB_ACTIONS':'true','CI':'true','RUNNER_ENVIRONMENT':'github-hosted','RUNNER_TEMP':'/hark-run','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','NOTICE_ONLINE':'0',**env}
 for k,v in e.items():cmd+=['--env',k+'='+v]
 for src,dst,ro in ((io,'/hark-run',False),(b.wire,'/hark-run/dist',True),(script,'/hark-run/harness.cjs',True),(codec,'/hark-run/codec',True),(codec,'/hark-run/notice-deploy-workflow.yml',True),(play,'/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)):
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if ro else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL',str(limit),'/hark/node','/hark-run/harness.cjs']
 logfile=b.P/(io.name+'.log')
 with logfile.open('xb') as f:
  os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=limit+30).returncode
 req(logfile.stat().st_size<=8388608)
 return rc,logfile


def date(mode):
 req(engine in ('chromium','webkit') and mode in ('matrix','rollover'));s=wire()
 io=b.P/('b11-date-'+mode+'-io');script=b.P/'v2-online-harness/smoke-demo-oldlayout-calendar.cjs'
 rc,log=transport(io,script,b.W/'v2-proof/harness/fixture-codec.yml',{'NOTICE_DEPLOY_WORKFLOW':'/hark-run/codec','HARK_PARTICLE_DIST':'/hark-run/dist','HARK_MORE_ENGINE':engine,'EXPECTED_COMBINED_INDEX_SHA':s['index2'],'HARK_B11_DATE_MODE':mode},1450 if mode=='matrix' else 740)
 if rc:
  print('EZ_B11_DATE_NATIVE_RED engine='+engine+' mode='+mode+' no_values=1',flush=True)
 req(rc==0)
 receipt=b.W/'control/ci/ez-demo-b11-date-native-receipt-r1.py'
 receipt_log=b.P/('b11-date-'+mode+'-receipt.log')
 with receipt_log.open('xb') as f:
  os.fchmod(f.fileno(),0o600);req(subprocess.run([sys.executable,str(receipt),str(log),str(io),engine,mode],stdout=f,stderr=subprocess.STDOUT,timeout=90).returncode==0)
 req(receipt_log.stat().st_size<=262144)
 rows=receipt_log.read_text().splitlines();allowed=('EZ_B11_DATE_ROW ','HARK_DATE_NATURAL_LANDING ','HARK_B11_ROLLOVER ','EZ_B11_DATE_RECEIPT ')
 req(len(rows)==((30 if engine=='chromium' else 28)+9+17+1 if mode=='matrix' else 6) and all(any(v.startswith(k) for k in allowed) for v in rows))
 for line in rows:print(line,flush=True)
 wire()
 if mode=='matrix':
  print('EZ_B11_DATE_NATIVE_STRICT engine='+engine+' original_probes='+str(17 if engine=='chromium' else 15)+' expanded_probes='+str(30 if engine=='chromium' else 28)+' extras=9 landing=17 local_wire=1 synthetic_calendar=1 native_inputs=1 no_upload=1 production=0',flush=True)
 else:
  print('EZ_B11_DATE_ROLLOVER_STRICT engine='+engine+' foreground_midnight=5 wall_clock=1 native_inputs=1 local_wire=1 ordinary_resume_separate_required=1 no_upload=1 production=0',flush=True)

if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','remote','date_prepare','date','rollover'));{'admit':admit,'prepare':prepare,'remote':n.remote,'date_prepare':date_prepare,'date':lambda:date('matrix'),'rollover':lambda:date('rollover')}[sys.argv[1]]()
 except Exception as e:print('EZ_B11_DATE_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
