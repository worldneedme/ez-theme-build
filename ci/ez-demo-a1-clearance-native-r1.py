"""Native A/B seasonal witness on exact protected staged bytes (no writes)."""
import hashlib,json,os,re,shutil,subprocess,sys,time,urllib.error,urllib.parse,urllib.request,importlib.util,tempfile,math
from pathlib import Path
spec=importlib.util.spec_from_file_location('stage',Path(__file__).with_name('ez-demo-jiangnan-direct-r1.py'))
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
b.MARKER='ci/ez-demo-a1-clearance-native-20261228-r1.request'
MARKER=b.MARKER
extra=b.P/'ez-season-native-input.json'; proof=b.P/'ez-season-native-proof'; receipt=b.P/'ez-season-native-remote.json'
lane=os.environ.get('SEASON_LANE');engine=os.environ.get('SEASON_ENGINE')
def req(v):b.req(v)
def read(p):return json.loads(p.read_text())
def put(p,v):
 fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(b.canon(v))
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-a1-clearance-native-20261228-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-a1-clearance-native-20261228-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 req(lane=='candidate' and engine in ('chromium','webkit'))
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 fields={'proof_ref','historical_ref','historical_fixture_sha256','old_cabin_sha256','previous_stage_deployment','previous_index_sha1','previous_index_sha256','clearance_blob'}
 req(set(x)==set(b.KEYS)|fields)
 z={k:x.pop(k) for k in fields}
 for k,v in z.items():
  pat=r'dpl_[A-Za-z0-9]+' if k=='previous_stage_deployment' else r'[a-f0-9]{64}' if k.endswith('sha256') else r'[a-f0-9]{40}'
  req(type(v)is str and re.fullmatch(pat,v));print('::add-mask::'+v,flush=True)
 req(z['previous_stage_deployment']!=x['previous_deployment'] and z['old_cabin_sha256']!=x['cabin_sha256'])
 os.environ['INPUT_JSON']=b.canon(x); b.admit(); put(extra,z)
def remote():
 x=read(b.cfg);z=read(extra);tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def call(path):
  url='https://api.vercel.com'+path+'?'+urllib.parse.urlencode({'teamId':x['team']})
  q=urllib.request.Request(url,headers={'Authorization':'Bearer '+tok,'Accept':'application/json','User-Agent':'ez-season-proof'},method='GET')
  with op.open(q,timeout=30) as r:
   raw=r.read(8388609);req(len(raw)<=8388608);return json.loads(raw,object_pairs_hook=b.unique)
 def ident(p):return p.get('id') or p.get('uid')
 def project(p):return p.get('projectId') or (p.get('project') or {}).get('id')
 def dep(n,id):
  p=call('/v13/deployments/'+n);req(ident(p)==id and project(p)==x['project'] and p.get('readyState')=='READY');return p
 def files(id):
  tree=call('/v6/deployments/'+id+'/files')
  if isinstance(tree,dict):tree=tree.get('files',tree.get('fileTree'))
  actual={}
  def walk(nodes,prefix=''):
   req(isinstance(nodes,list))
   for n in nodes:
    name=n['name'];req(isinstance(name,str) and name not in ('','.','..') and '/' not in name and not any(ord(c)<32 for c in name));k=prefix+name
    if n['type']=='directory':walk(n['children'],k+'/')
    else:
     req(n['type']=='file');k=k[4:] if k.startswith('src/') else k;v=n.get('uid')
     req(k not in actual and re.fullmatch('[a-f0-9]{40}',v) and not b.blocked(k));actual[k]=v
  walk(tree);req(len(actual)==409 and actual.get('index.html')==z['previous_index_sha1'] and len([k for k in actual if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)])==107);return actual
 p=call('/v9/projects/'+x['project']);req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and (p.get('ssoProtection')or{}).get('deploymentType')=='all_except_custom_domains')
 stage=dep(z['previous_stage_deployment'],z['previous_stage_deployment']);req(stage.get('target') in (None,'preview'))
 meta=stage.get('meta')or{};req(meta.get('ezDirectSource')==x['previous_source'] and meta.get('ezDirectIndex')==z['previous_index_sha256'] and re.fullmatch('[a-f0-9]{64}',meta.get('ezDirectWire','')))
 dep(x['alias'],x['previous_deployment']);dep(x['previous_deployment'],x['previous_deployment'])
 actual=files(z['previous_stage_deployment']);req(actual==files(x['previous_deployment']))
 r=urllib.request.Request('https://'+x['alias']+'/?clearance_native='+str(time.time_ns()),headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'ez-season-proof'},method='GET')
 with op.open(r,timeout=30) as a:
  data=a.read(1048577);req(a.status==200 and len(data)<=1048576 and b.h(data)==z['previous_index_sha256'] and hashlib.sha1(data).hexdigest()==z['previous_index_sha1'])
 dep(x['alias'],x['previous_deployment'])
 v={'wire':meta['ezDirectWire'],'index':meta['ezDirectIndex'],'files':actual}
 if receipt.exists():req(read(receipt)==v)
 else:put(receipt,v)
 print('EZ_CLEARANCE_REMOTE pass readonly=1 original_fixed_equal409=1 tutorials107=1 fixed_index_exact=1 fixed_unchanged=1 candidate_local_only=1 no_values=1 production=0',flush=True)
def prepare():
 x=read(b.cfg);z=read(extra);src=b.W/'source'
 req(b.git(src,'rev-parse','HEAD')==x['candidate_source'] and not b.git(src,'status','--porcelain'))
 def clearance(s,c):
  a,m=c['previous_source'],c['candidate_source'];path='src/components/common/WinterCardSnow.vue'
  req(c['candidate_parent']==a and a!=m and b.git(s,'rev-parse','HEAD')==m and not b.git(s,'status','--porcelain'))
  req(b.git(s,'show','-s','--format=%P',m)==a and b.git(s,'merge-base',a,m)==a and b.git(s,'rev-list','--count',a+'..'+m)=='1')
  req(b.git(s,'diff','--name-status','--no-renames',a,m)=='M\t'+path and b.git(s,'diff','--numstat','--no-renames',a,m)=='1\t1\t'+path)
  req(b.git(s,'rev-parse',m+':'+path)==z['clearance_blob'])
  # Product source remains private; exact diff is dynamically checked by blob and single-line reverse patch.
  for k in ('B-hero.webp','B-tree.webp','B-snowman.webp','B-cabin.webp'):
   k='src/assets/winter-paper/'+k
   req((s/k).read_bytes()==subprocess.check_output(['git','-C',str(s),'show',a+':'+k],stderr=subprocess.DEVNULL))
  data=(s/'src/assets/winter-paper/B-cabin.webp').read_bytes();req(len(data)==12160 and b.h(data)==c['cabin_sha256'])
  with tempfile.TemporaryDirectory(prefix='ez-clearance-native-reverse-',dir=b.P) as tmp:
   env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
   def idx(*args,payload=None):
    q=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(q.returncode==0);return q.stdout
   idx('read-tree',m)
   patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,m);req(bool(patch))
   idx('apply','--cached','--reverse','--check','-',payload=patch)
   idx('apply','--cached','--reverse','-',payload=patch)
   req(not idx('diff','--cached','--no-ext-diff','--exit-code',a))
  req(not b.git(s,'status','--porcelain'))
  print('EZ_CLEARANCE_CHAIN pass hops=1 exact_path=1 reverse_index=1 clearance_blob=1 unchanged_sprites=4 no_values=1 production=0',flush=True)
 b.prove_chain=clearance
 b.build()
 files=b.mapfiles(b.wire);rows=[[k,b.h(p.read_bytes()),p.stat().st_size] for k,p in sorted(files.items())]
 req(len(rows)==409 and not any(b.blocked(k) for k in files))
 wire=b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'));index=files['index.html'].read_bytes()
 req(wire!=read(receipt)['wire'])
 print('EZ_CLEARANCE_LOCAL_BYTES canonical413=1 wire409=1 tutorials107=1 source_bound=1 local_only=1 wire_sha256='+wire+' index_sha1='+hashlib.sha1(index).hexdigest()+' index_sha256='+b.h(index)+' production=0',flush=True)
def witness():
 x=read(b.cfg);z=read(extra);p=b.W/'proof';h=b.W/'historic'
 for d,r in [(p,z['proof_ref']),(h,z['historical_ref'])]:
  req(b.git(d,'rev-parse','HEAD')==r and not b.git(d,'status','--porcelain'))
  for a in [('--get','core.sshCommand'),('--get-regexp',r'^http\..*\.extraheader$')]:
   q=subprocess.run(['git','-C',str(d),'config','--local',*a],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)
 proof.mkdir(mode=0o700)
 f=h/'harness/notice-fixture.readonly';req(f.is_file() and not f.is_symlink() and b.h(f.read_bytes())==z['historical_fixture_sha256'])
 shutil.copyfile(f,proof/'notice-fixture.readonly')
 script='smoke-hark-winter-composition.cjs';inspect='paper-winter-inspect-drain.cjs'
 for n in (script,inspect,'hark-winter-diagnostics.cjs'):
  f=p/'harness'/n;req(f.is_file() and not f.is_symlink());shutil.copyfile(f,proof/n)
 def patch(n,rows):
  f=proof/n;s=f.read_text()
  for a,c,num in rows:
   req(s.count(a)==num);s=s.replace(a,c)
  f.write_text(s)
 # Exact A1 dimensions and four-motif courtyard retained; no product witness changes beyond earlier approved values.
 if lane in ('old','candidate'):
  patch(inspect,[
   ("['cabin', 11484, '"+z['old_cabin_sha256']+"']","['cabin', 12160, '"+x['cabin_sha256']+"']",1),
   ("(innerWidth<=768?3:4)","4",1),
   ("(innerWidth<=768?['tree','sleigh','snowman']:['cabin','tree','sleigh','snowman'])","['cabin','tree','sleigh','snowman']",1),
   ("phone?[[15.2,24],[47.3,24.3],[16.5,17.4]]:[[46.2,26]","phone?[[29,15.65],[15.2,24],[47.3,24.3],[16.5,17.4]]:[[46.2,24.93]",1),
   ("phone?[1,1,1]:[theme==='dark'?.91:.87,1,1,1]","[theme==='dark'?.91:.87,1,1,1]",1),
   ("  assert.equal(x.darkClass,theme==='dark');","  assert.deepEqual(x.points.map(p=>p.k),['cabin','tree','sleigh','snowman']);\n  const centers=phone?[15,30,74.5,93.5]:[15,28.5,75,93.5];\n  assert(x.points.every((p,i)=>Math.abs(p.relativeCenter-centers[i])<.15),'exact seasonal motif centers');\n  assert.equal(x.darkClass,theme==='dark');",1)
  ])
  patch(script,[
   ("width,n:width<=768?3:4","width,n:4",1),
   ("[[480,3,0],[481,3,0],[768,3,0],[769,4,0],[1440,4,2],[481,3,0]]","[[480,4,0],[481,4,0],[768,4,0],[769,4,0],[1440,4,2],[481,4,0]]",1),
   ("scope.pick.length===(mobile?3:4)","scope.pick.length===4",1),
   ("paper?.querySelectorAll('img').length===(innerWidth<=768?3:4)","paper?.querySelectorAll('img').length===4",1),
   ("[theme==='light'?(mobile?'tree':'cabin'):'gap','content']","[theme==='light'?(mobile?'tree':'cabin'):'gap','content',...(mobile?['cabin']:[])]",1)
  ])
 if lane=='candidate':
  patch(inspect,[
   ("  const expected=phone?[[29,15.65],[15.2,24],[47.3,24.3],[16.5,17.4]]:[[46.2,24.93],[20.1,31.9],[74.9,38.5],[22.1,23.3]];",
    "  const fit=phone?Math.min(1,Math.max(0,x.scene.w/255)):1;\n  const widths=[126,72,218,107],heights=[68,114,112,113];\n  const caps=phone?[[46,27],[30,22],[72,37.1],[23,16]]:[[68,39],[42,29.3],[106,55],[34,21.4]];\n  const expected=caps.map(([cw,ch],i)=>{const s=Math.min(cw/widths[i],ch/heights[i],1)*fit;return [widths[i]*s,heights[i]*s]});",1),
   ("  const centers=phone?[15,30,74.5,93.5]:[15,28.5,75,93.5];",
    "  const centers=phone?[15,30,74.5,93.5]:[15,28.5,75,93.5];\n  const gap=(i,j)=>((expected[i][0]+expected[j][0])/2+10)*100/x.scene.w;\n  centers[1]=Math.max(centers[1],centers[0]+gap(0,1));\n  centers[2]=Math.min(centers[2],centers[3]-gap(2,3));",1)
  ])
  patch(script,[
   ("(width<=768?15.58:20.7)","(width<=768?22*74/114*Math.min(1,el.getBoundingClientRect().width/255):29.3*74/114)",1)
  ])
 # Retain original sizes and add geometry-only 361/768 rows (pointer matrix unchanged).
 patch(script,[
  ("   for(const [name,width,height,mobile] of sizes){","   for(const [name,width,height,mobile] of [...sizes,['phone-361',361,780,true],['phone-768',768,1024,true]]){",1)
 ])
 # Observation only after existing strict geometry, route and theme assertions.
 patch(script,[
  ("      if(captures&&!online&&!fixtureLeadCard){","      if(process.env.SEASON_COMPARE_CAPTURES&&!online&&!fixtureLeadCard&&[320,361,375,390,430,768,1440].includes(width)){\n        const g=await scenery.evaluate(el=>({usableWidth:el.getBoundingClientRect().width,compact:el.closest('.winter-snow-origin').classList.contains('is-compact'),motifs:el.querySelectorAll('img.winter-paper-art').length}));\n        assert(Number.isFinite(g.usableWidth)&&g.usableWidth>=(width<=768?220:320));\n        const topbar=await page.evaluate(()=>{const card=document.querySelector('.dashboard-container .welcome-card');if(!card)throw Error('missing card');const cardTop=card.getBoundingClientRect().top;return {cardTop,boxes:[...document.querySelectorAll('.static-layout .site-logo,.static-layout .top-toolbar,.static-layout .slide-tabs-container')].map(el=>el.getBoundingClientRect().toJSON()).filter(r=>r.width>0&&r.height>0&&r.top<cardTop&&r.bottom>0)};});\n        assert(topbar.boxes.length>=2);\n        const gaps=[];for(const b of topbar.boxes)for(const p of x.points)if(Math.min(b.right,p.paintRight)-Math.max(b.left,p.paintLeft)>0)gaps.push(Math.max(p.paintTop-b.bottom,b.top-p.paintBottom));\n        const topbarMinGap=gaps.length?Math.min(...gaps):null;const cardMinGap=topbar.cardTop-Math.max(...x.points.map(p=>p.visualBottom));\n        console.log('HARK_SEASON_OBSERVATION '+JSON.stringify({engine,width,height,theme,...g,topbarMinGap,cardMinGap}));\n        assert((topbarMinGap===null||topbarMinGap>=0)&&cardMinGap>=-3,'A1 actual header/card clearance');\n        if([320,390,1440].includes(width)){\n        const stem=engine+'-'+width+'-'+theme;\n        await page.screenshot({path:path.join(process.env.SEASON_COMPARE_CAPTURES,stem+'-full.png'),animations:'disabled'});\n        const cropTop=Math.max(0,Math.floor(Math.min(...x.points.map(v=>v.paintTop))-16));\n        const left=Math.max(0,Math.floor(x.scene.x)-3);\n        const crop={x:left,y:cropTop,width:Math.min(width-left,Math.ceil(x.scene.w)+6),height:Math.min(height-cropTop,Math.round(x.scene.y-cropTop+48))};\n        await page.screenshot({path:path.join(process.env.SEASON_COMPARE_CAPTURES,stem+'-crop.png'),clip:crop,animations:'disabled'});\n        }\n      }\n      if(captures&&!online&&!fixtureLeadCard){",1)
 ])
 for n in (script,inspect,'hark-winter-diagnostics.cjs'):
  req(subprocess.run(['node','--check',str(proof/n)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0)
 shutil.rmtree(p);shutil.rmtree(h)
 print('EZ_SEASON_WITNESS prepared=1 baseline_approved_seasonal='+str(int(lane=='old'))+' candidate_intended_assertions='+str(int(lane=='candidate'))+' original_thresholds=1 no_values=1',flush=True)
def native():
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 for p in (b.wire,proof,b.P/'ez-faq-playwright'):req(p.is_dir() and not p.is_symlink() and ',' not in str(p))
 io=b.P/'ez-season-io';io.mkdir(mode=0o700)
 for n in ('dist','proof','ez-faq-playwright','captures','diagnostic'):(io/n).mkdir()
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 for k,v in {'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','CI':'true','GITHUB_ACTIONS':'true','RUNNER_TEMP':'/hark-run','NOTICE_ONLINE':'0','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','HARK_PARITY_ENGINE':engine,'NOTICE_DEPLOY_WORKFLOW':'/hark-run/proof/notice-fixture.readonly','WINTER_MATRIX_VERSION':'candidate','SEASON_COMPARE_CAPTURES':'/hark-run/captures','HARK_WINTER_DIAGNOSTIC_FILE':'/hark-run/diagnostic/result.txt'}.items():cmd+=['--env',k+'='+v]
 for src,dst,readonly in [(io,'/hark-run',True),(io/'captures','/hark-run/captures',False),(io/'diagnostic','/hark-run/diagnostic',False),(b.wire,'/hark-run/dist',True),(proof,'/hark-run/proof',True),(b.P/'ez-faq-playwright','/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)]:
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if readonly else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL','1000','/hark/node','/hark-run/proof/smoke-hark-winter-composition.cjs']
 log=b.P/'ez-season-native.log'
 with log.open('xb') as f:os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=1050).returncode
 req(log.stat().st_size<=8388608)
 lines=log.read_text(errors='replace').splitlines()
 # Preserve native exit and require exact original count of geometry cases.
 tags={'composition':'[HARK WINTER COMPOSITION PASS]','preceding':'[HARK WINTER PRECEDING CARD PASS]','payload':'[HARK PAPER WEBP PASS]','theme':'[HARK PAPER THEME CONTROL PASS]','breakpoints':'[HARK PAPER BREAKPOINT PASS]'}
 counts={k:sum(line.startswith(tag) for line in lines) for k,tag in tags.items()}
 print('EZ_SEASON_NATIVE_COUNTS '+b.canon(counts)+' rc='+str(rc)+' role='+lane+' engine='+engine+' no_values=1',flush=True)
 observations=[json.loads(line.split(' ',1)[1]) for line in lines if line.startswith('HARK_SEASON_OBSERVATION ')]
 expect={(w,t) for w in (320,361,375,390,430,768,1440) for t in ('light','dark')}
 req(len(observations)<=14 and len({(v['width'],v['theme']) for v in observations})==len(observations) and all((v['width'],v['theme']) in expect for v in observations))
 def finite(v,lo,hi):return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi
 clear=[]
 for v in observations:
  req(set(v)=={'engine','width','height','theme','usableWidth','compact','motifs','topbarMinGap','cardMinGap'} and v['engine']==engine and type(v['compact']) is bool and finite(v['usableWidth'],220 if v['width']<=768 else 320,v['width']) and v['motifs']==4 and (v['topbarMinGap'] is None or finite(v['topbarMinGap'],-5000,5000)) and finite(v['cardMinGap'],-5000,5000))
  clear.append((v['topbarMinGap'] is None or v['topbarMinGap']>=0) and v['cardMinGap']>=-3)
  print('EZ_SEASON_OBSERVATION '+b.canon(v),flush=True)
 if rc!=0:
  raw='\n'.join(lines);reason='unknown'
  reasons={'incorrect responsive paper asset count':'asset_count','missing decoded WebP':'asset_missing','two continuous banks required':'banks_missing','invisible WebP':'asset_invisible','paper geometry failed to settle after authenticated rescan':'rescan_deadline','mobile scene not bound to the real card':'card_binding','mobile Christmas card/scene moved independently':'narrow_follow','explicit site mode must override opposite OS appearance':'opposite_os','exact seasonal motif centers':'centers','A1 actual header/card clearance':'header_card_clearance'}
  matching=[v for k,v in reasons.items() if k in raw]
  if len(set(matching))==1:reason=matching[0]
  if reason=='unknown':
   sites=[('assert.equal(x.darkClass','dark_class'),('assert.equal(x.darkOrigin','dark_origin'),('assert.deepEqual(x.bankOpacity','bank_opacity'),('assert.deepEqual(x.points.map(p=>p.opacity)','sprite_opacity'),('assert(x.decorative&&x.fits','decorative_bounds'),('assert(x.points.every((p,i)=>Math.abs(p.inkWidth','ink_extent_contact'),('assert(c.inkWidth<s.inkWidth','ratios_cabin'),('assert(m.inkHeight<s.inkHeight','ratios_snowman'),('assert(gaps.every(g=>g>9)','gap'),('assert(depth>=3.3','depth'),('assert(x.shadows.length','shadows'),('assert(span/x.scene.w>','span'),('assert.equal(x.edgeProps.length','edge_count'),('assert(x.edgeProps.every','edge_bounds'),('if(x.edgeProps.length) assert','edge_span'),('assert.deepEqual(x.points.map(p=>p.k)','motif_order')]
   m=re.search(r'/hark-run/proof/(paper-winter-inspect-drain\.cjs|smoke-hark-winter-composition\.cjs):(\d{1,5}):\d{1,5}',raw)
   if m:
    fname,ln=m.group(1),int(m.group(2));source=(proof/fname).read_text().splitlines()
    if 1<=ln<=len(source):
     fam=[v for k,v in sites if k in source[ln-1]]
     if len(fam)==1:reason=fam[0]
  dfile=io/'diagnostic'/'result.txt'
  if dfile.is_file() and not dfile.is_symlink() and 0<dfile.stat().st_size<=512:
   line=subprocess.check_output([str(node),str(proof/'hark-winter-diagnostics.cjs'),str(dfile)],text=True).strip()
   if line.startswith('HARK_WINTER_DIAG '):
    diag=json.loads(line.split(' ',1)[1]);print('EZ_CLEARANCE_FAILURE '+b.canon(diag)+' reason='+reason+' no_values=1',flush=True)
  else:print('EZ_CLEARANCE_FAILURE reason='+reason+' diagnostic_unavailable=1 no_values=1',flush=True)
 req(rc==0 and counts=={'composition':20,'preceding':4,'payload':2,'theme':2,'breakpoints':1} and len(observations)==14 and all(clear))
 caps=io/'captures'; names={f'{engine}-{w}-{t}-{k}.png' for w in (320,390,1440) for t in ('light','dark') for k in ('full','crop')}
 req({p.name for p in caps.iterdir()}==names)
 for f in caps.iterdir():
  req(f.is_file() and not f.is_symlink() and 24<f.stat().st_size<=8388608)
  raw=f.read_bytes()[:24];req(raw[:8]==b'\x89PNG\r\n\x1a\n')
  width,height=int.from_bytes(raw[16:20],'big'),int.from_bytes(raw[20:24],'big')
  vw=int(f.name.split('-')[1]);vh=700 if vw==320 else 844 if vw==390 else 900
  req((width,height)==(vw,vh) if f.name.endswith('-full.png') else 0<width<=vw and 0<height<=vh)
 print('EZ_SEASON_CAPTURES pass originals=6 crops=6 local_only=1 no_values=1',flush=True)
 print('EZ_SEASON_NATIVE pass original_witness_exit0=1 candidate_local_bytes=1 role='+lane+' engine='+engine+' production=0',flush=True)
def publish():
 # Called only after strict native exit and post-run remote match. Dedicated private checkout.
 x=read(b.cfg); z=read(extra); ev=b.W/'evidence';caps=b.P/'ez-season-io'/'captures'
 req(b.git(ev,'rev-parse','HEAD')==z['proof_ref'] and not b.git(ev,'status','--porcelain'))
 req(b.git(ev,'remote','get-url','origin').lower() in ('git@github.com:'+x['source_repository'].lower()+'.git','ssh://git@github.com/'+x['source_repository'].lower()+'.git'))
 run=os.environ['GITHUB_RUN_ID'];req(re.fullmatch(r'[0-9]+',run))
 branch='evidence/ez-a1-clearance-native-'+run+'-'+lane+'-'+engine
 def cmd(*args):
  q=subprocess.run(['git','-C',str(ev),*args],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90);req(q.returncode==0);return q.stdout
 req(not cmd('ls-remote','--heads','origin','refs/heads/'+branch))
 cmd('switch','--orphan',branch)
 req(not b.git(ev,'status','--porcelain'))
 names={f'{engine}-{w}-{t}-{k}.png' for w in (320,390,1440) for t in ('light','dark') for k in ('full','crop')}
 req({p.name for p in caps.iterdir()}==names)
 data=[]
 for n in sorted(names):
  f=caps/n;req(f.is_file() and not f.is_symlink() and 24<f.stat().st_size<=8388608)
  buf=f.read_bytes();req(buf[:8]==b'\x89PNG\r\n\x1a\n')
  width,height=int.from_bytes(buf[16:20],'big'),int.from_bytes(buf[20:24],'big')
  vw=int(n.split('-')[1]);vh=700 if vw==320 else 844 if vw==390 else 900
  req((width,height)==(vw,vh) if n.endswith('-full.png') else 0<width<=vw and 0<height<=vh)
  dest=ev/n;req(not dest.exists());dest.write_bytes(buf)
  data.append({'file':n,'bytes':len(buf),'sha256':b.h(buf),'width':width,'height':height})
 manifest={'run_id':run,'lane':lane,'engine':engine,'source':x['previous_source'] if lane=='old' else x['candidate_source'],'strict_native':True,'files':data}
 (ev/'receipt.json').write_text(b.canon(manifest)+'\n')
 cmd('add','--',*sorted(names),'receipt.json')
 req(set(b.git(ev,'diff','--cached','--name-only').splitlines())==names|{'receipt.json'})
 cmd('-c','user.name=ez-native-evidence','-c','user.email=ez-native-evidence@users.noreply.github.com','commit','-m','Private synthetic seasonal screenshots [skip ci]')
 cmd('push','--porcelain','origin','HEAD:refs/heads/'+branch)
 expected=b.git(ev,'rev-parse','HEAD')
 actual=cmd('ls-remote','--heads','origin','refs/heads/'+branch).decode().strip().split('\t')
 req(actual==[expected,'refs/heads/'+branch])
 print('EZ_SEASON_PRIVATE_EVIDENCE pass allowlisted_png=12 receipt=1 synthetic=1 private_only=1 lane='+lane+' engine='+engine+' no_values=1',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);action=sys.argv[1];{'admit':admit,'remote':remote,'prepare':prepare,'witness':witness,'native':native,'publish':publish}[action]()
 except Exception as e:print('EZ_SEASON_FAIL class='+('http_'+str(e.code) if isinstance(e,urllib.error.HTTPError) else type(e).__name__)+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
