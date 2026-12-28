"""Native A/B seasonal witness on exact protected staged bytes (no writes)."""
import hashlib,json,os,re,shutil,subprocess,sys,time,urllib.error,urllib.parse,urllib.request,importlib.util,tempfile,math
from pathlib import Path
spec=importlib.util.spec_from_file_location('stage',Path(__file__).with_name('ez-demo-jiangnan-direct-r1.py'))
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
b.MARKER='ci/ez-demo-a1-diag375-20261228-r1.request'
MARKER=b.MARKER
extra=b.P/'ez-season-native-input.json'; proof=b.P/'ez-season-native-proof'; receipt=b.P/'ez-season-native-remote.json'
lane=os.environ.get('SEASON_LANE');engine=os.environ.get('SEASON_ENGINE')
def req(v):b.req(v)
def read(p):return json.loads(p.read_text())
def put(p,v):
 fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(b.canon(v))
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-a1-diag375-20261228-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-a1-diag375-20261228-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 req(lane in ('old','candidate') and engine in ('chromium','webkit'))
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique)
 fields={'candidate_stage_deployment','proof_ref','historical_ref','historical_fixture_sha256','old_cabin_sha256','fixed_anchor_deployment','fixed_anchor_source','previous_stage_deployment','previous_index_sha1','previous_index_sha256','fixed_index_sha1','fixed_index_sha256','scene_blob'}
 req(set(x)==set(b.KEYS)|fields)
 z={k:x.pop(k) for k in fields}
 for k,v in z.items():
  pat=r'dpl_[A-Za-z0-9]+' if k in ('candidate_stage_deployment','fixed_anchor_deployment','previous_stage_deployment') else r'[a-f0-9]{64}' if k.endswith('sha256') else r'[a-f0-9]{40}'
  req(type(v)is str and re.fullmatch(pat,v));print('::add-mask::'+v,flush=True)
 req(z['candidate_stage_deployment']!=x['previous_deployment'] and z['old_cabin_sha256']!=x['cabin_sha256'])
 os.environ['INPUT_JSON']=b.canon(x); b.admit(); put(extra,z)
def remote():
 x=read(b.cfg);z=read(extra);tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 req(z['fixed_anchor_source']==x['candidate_source'] and len({z['candidate_stage_deployment'],z['fixed_anchor_deployment'],z['previous_stage_deployment'],x['previous_deployment']})==4)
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
 def protected(id,source,index_sha256):
  p=dep(id,id);req(p.get('target') in (None,'preview'))
  meta=p.get('meta')or{};req(meta.get('ezDirectSource')==source and meta.get('ezDirectIndex')==index_sha256 and re.fullmatch('[a-f0-9]{64}',meta.get('ezDirectWire','')))
  settings=p.get('projectSettings')
  if isinstance(settings,dict) and 'outputDirectory' in settings:req(settings['outputDirectory']=='.')
  return meta
 def files(id,index_sha1):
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
  walk(tree);req(len(actual)==409 and actual.get('index.html')==index_sha1 and len([k for k in actual if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)])==107);return actual
 p=call('/v9/projects/'+x['project']);req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and (p.get('ssoProtection')or{}).get('deploymentType')=='all_except_custom_domains')
 # Fixed deployment raw metadata may be absent after static redeploy; never substitute it for protected source proof.
 oldmeta=protected(z['previous_stage_deployment'],x['previous_source'],z['previous_index_sha256'])
 newmeta=protected(z['candidate_stage_deployment'],x['candidate_source'],z['fixed_index_sha256'])
 dep(x['previous_deployment'],x['previous_deployment']);dep(x['alias'],z['fixed_anchor_deployment']);dep(z['fixed_anchor_deployment'],z['fixed_anchor_deployment'])
 oldfiles=files(z['previous_stage_deployment'],z['previous_index_sha1']);newfiles=files(z['candidate_stage_deployment'],z['fixed_index_sha1'])
 req(oldfiles==files(x['previous_deployment'],z['previous_index_sha1']) and newfiles==files(z['fixed_anchor_deployment'],z['fixed_index_sha1']))
 # Public index uses no authorization and no redirects. Stage and fixed UID maps plus exact index tie native proof to user's actual DEMO.
 r=urllib.request.Request('https://'+x['alias']+'/?season_native='+str(time.time_ns()),headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'ez-season-proof'},method='GET')
 with op.open(r,timeout=30) as a:
  data=a.read(1048577);req(a.status==200 and len(data)<=1048576 and b.h(data)==z['fixed_index_sha256'] and hashlib.sha1(data).hexdigest()==z['fixed_index_sha1'])
 dep(x['alias'],z['fixed_anchor_deployment'])
 meta,actual=(oldmeta,oldfiles) if lane=='old' else (newmeta,newfiles)
 v={'wire':meta['ezDirectWire'],'index':meta['ezDirectIndex'],'files':actual}
 if receipt.exists():req(read(receipt)==v)
 else:put(receipt,v)
 print('EZ_SEASON_REMOTE pass readonly=1 stage_fixed_equal409=1 tutorials107=1 fixed_index_exact=1 protected_source_bound=1 fixed_anchor_unchanged=1 no_values=1 production=0',flush=True)
def prepare():
 x=read(b.cfg);z=read(extra);src=b.W/'source'
 req(b.git(src,'rev-parse','HEAD')==(x['previous_source'] if lane=='old' else x['candidate_source']))
 req(not b.git(src,'status','--porcelain'))
 if lane=='old':
  def old(s,c):
   req(b.git(s,'rev-parse','HEAD')==c['previous_source'] and not b.git(s,'status','--porcelain'))
   data=(s/'src/assets/winter-paper/B-cabin.webp').read_bytes();req(len(data)==12160 and b.h(data)==c['cabin_sha256'])
  b.prove_chain=old
 else:
  def a1(s,c):
   a,m=c['previous_source'],c['candidate_source']
   path='src/components/common/winterPaperScene.js'
   req(c['candidate_parent']==a and a!=m and b.git(s,'rev-parse','HEAD')==m and not b.git(s,'status','--porcelain'))
   req(b.git(s,'show','-s','--format=%P',m)==a and b.git(s,'merge-base',a,m)==a and b.git(s,'rev-list','--count',a+'..'+m)=='1')
   req(b.git(s,'diff','--name-status','--no-renames',a,m)=='M\t'+path and b.git(s,'diff','--numstat','--no-renames',a,m)=='18\t7\t'+path)
   req(b.git(s,'rev-parse',m+':'+path)==z['scene_blob'])
   data=(s/'src/assets/winter-paper/B-cabin.webp').read_bytes();req(len(data)==12160 and b.h(data)==c['cabin_sha256'])
   for k in ('B-hero.webp','B-tree.webp','B-snowman.webp','B-cabin.webp'):
    k='src/assets/winter-paper/'+k
    req((s/k).read_bytes()==subprocess.check_output(['git','-C',str(s),'show',a+':'+k],stderr=subprocess.DEVNULL))
   with tempfile.TemporaryDirectory(prefix='ez-a1-native-reverse-',dir=b.P) as tmp:
    env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
    def idx(*args,payload=None):
     q=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(q.returncode==0);return q.stdout
    idx('read-tree',m)
    patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,m);req(bool(patch))
    idx('apply','--cached','--reverse','--check','-',payload=patch)
    idx('apply','--cached','--reverse','-',payload=patch)
    req(not idx('diff','--cached','--no-ext-diff','--exit-code',a))
   req(not b.git(s,'status','--porcelain'))
   print('EZ_A1_CHAIN pass hops=1 exact_path=1 reverse_index=1 scene_blob=1 unchanged_sprites=4 no_values=1 production=0',flush=True)
  b.prove_chain=a1
 b.build()
 r=read(receipt);files=b.mapfiles(b.wire)
 rows=[[k,b.h(p.read_bytes()),p.stat().st_size] for k,p in sorted(files.items())]
 req({k:hashlib.sha1(p.read_bytes()).hexdigest() for k,p in files.items()}==r['files'] and b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==r['wire'] and b.h(files['index.html'].read_bytes())==r['index'])
 print('EZ_SEASON_EXACT_BYTES pass canonical413=1 wire409=1 exact_staged_bytes=1 no_values=1 production=0',flush=True)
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
 # Both old C8 and new A1 have the previously approved four-motif courtyard and exact same WebP bytes.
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
 # Diagnostic only: run exactly first unproved row, without changing a single row assertion.
 patch(script,[
  ("const sizes=[\n ['phone-320',320,700,true], ['phone-375',375,812,true], ['phone-390',390,844,true], ['phone-430',430,932,true],\n ['tablet-820',820,1180,false], ['desktop-1280',1280,900,false], ['desktop-1440',1440,900,false], ['desktop-1920',1920,1080,false]\n];\n", "const sizes=[['phone-375',375,812,true]];\n",1),
  ("['light','dark'].flatMap(theme=>(width===320?['','header-card','alert-card']:['']).map(lead=>[theme,lead]))","[['light','']]",1),
  ("   winterDiag.stage('star_snow',{engine});","   if(process.env.SEASON_DIAG_ONLY==='1')return;\n   winterDiag.stage('star_snow',{engine});",1),
  ("      const x=await scenery.evaluate(inspectPaperArt);","      const x=await scenery.evaluate(inspectPaperArt);\n      console.log('HARK_A1_DIAG_METRICS '+JSON.stringify({sceneWidth:x.scene.w,anchorY:x.closestHeader?.y,points:x.points.map(p=>[p.k,p.inkWidth,p.inkHeight,p.relativeCenter,p.paintLeft,p.paintRight,p.paintTop,p.paintBottom,p.visualBottom,p.delta,p.opacity]),darkClass:x.darkClass,darkOrigin:x.darkOrigin,osDark:x.osDark,decorative:x.decorative,fits:x.fits,noLegacy:x.noLegacy,noRaisedPlatform:x.noRaisedPlatform,maskHasGradient:x.mask.includes('linear-gradient'),bankOpacity:x.bankOpacity,shadows:x.shadows.length,edgeProps:x.edgeProps.length}));",1)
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
 for n in ('dist','proof','ez-faq-playwright','diagnostic'):(io/n).mkdir()
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 for k,v in {'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','CI':'true','GITHUB_ACTIONS':'true','RUNNER_TEMP':'/hark-run','NOTICE_ONLINE':'0','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','HARK_PARITY_ENGINE':engine,'NOTICE_DEPLOY_WORKFLOW':'/hark-run/proof/notice-fixture.readonly','WINTER_MATRIX_VERSION':'candidate','SEASON_DIAG_ONLY':'1','HARK_WINTER_DIAGNOSTIC_FILE':'/hark-run/diagnostic/result.txt'}.items():cmd+=['--env',k+'='+v]
 for src,dst,readonly in [(io,'/hark-run',True),(io/'diagnostic','/hark-run/diagnostic',False),(b.wire,'/hark-run/dist',True),(proof,'/hark-run/proof',True),(b.P/'ez-faq-playwright','/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)]:
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if readonly else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL','180','/hark/node','/hark-run/proof/smoke-hark-winter-composition.cjs']
 log=b.P/'ez-season-native.log'
 with log.open('xb') as f:os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=195).returncode
 req(log.stat().st_size<=8388608)
 raw=log.read_text(errors='replace');lines=raw.splitlines()
 count=sum(l.startswith('[HARK WINTER COMPOSITION PASS]') for l in lines);req(count in (0,1))
 metrics=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('HARK_A1_DIAG_METRICS ')];req(len(metrics)<=1)
 def num(v,lo=-5000,hi=5000):return type(v) in (int,float) and math.isfinite(v) and lo<=v<=hi
 if metrics:
  q=metrics[0];fields={'sceneWidth','anchorY','points','darkClass','darkOrigin','osDark','decorative','fits','noLegacy','noRaisedPlatform','maskHasGradient','bankOpacity','shadows','edgeProps'}
  req(set(q)==fields and num(q['sceneWidth'],0,375) and num(q['anchorY']) and type(q['points']) is list and len(q['points'])==4)
  req([v[0] for v in q['points']]==['cabin','tree','sleigh','snowman'] and all(len(v)==11 and all(num(x) for x in v[1:]) for v in q['points']))
  req(all(type(q[k]) is bool for k in ('darkClass','darkOrigin','osDark','decorative','fits','noLegacy','noRaisedPlatform','maskHasGradient')) and len(q['bankOpacity'])==2 and all(num(x,0,1) for x in q['bankOpacity']) and all(type(q[k]) is int and 0<=q[k]<=10 for k in ('shadows','edgeProps')))
  print('EZ_A1_DIAG_METRICS '+b.canon(q)+' role='+lane+' engine='+engine+' no_values=1',flush=True)
 # Never print a browser exception, message, stack, page content, URL or source line.
 # Classify only an exact known private-source assertion line or finite known reason.
 reasons={
  'incorrect responsive paper asset count':'asset_count',
  'missing decoded WebP':'asset_missing',
  'two continuous banks required':'banks_missing',
  'invisible WebP':'asset_invisible',
  'paper geometry failed to settle after authenticated rescan':'rescan_deadline',
  'mobile scene not bound to the real card':'card_binding',
  'mobile Christmas card/scene moved independently':'narrow_follow',
  'explicit site mode must override opposite OS appearance':'opposite_os',
  'exact seasonal motif centers':'centers',
 }
 linesites=[
  ('assert.equal(x.darkClass','dark_class'),('assert.equal(x.darkOrigin','dark_origin'),
  ('assert.deepEqual(x.bankOpacity','bank_opacity'),('assert.deepEqual(x.points.map(p=>p.opacity)','sprite_opacity'),
  ('assert(x.decorative&&x.fits','decorative_bounds'),('assert(x.points.every((p,i)=>Math.abs(p.inkWidth','ink_extent_contact'),
  ('assert(c.inkWidth<s.inkWidth','ratios_cabin'),('assert(m.inkHeight<s.inkHeight','ratios_snowman'),
  ('assert(gaps.every(g=>g>9)','gap'),('assert(depth>=3.3','depth'),('assert(x.shadows.length','shadows'),
  ('assert(span/x.scene.w>','span'),('assert.equal(x.edgeProps.length','edge_count'),('assert(x.edgeProps.every','edge_bounds'),
  ('if(x.edgeProps.length) assert','edge_span'),('assert.deepEqual(x.points.map(p=>p.k)','motif_order')
 ]
 reason='pass' if rc==0 else 'unknown'
 if rc!=0:
  matched=[v for k,v in reasons.items() if k in raw]
  if len(set(matched))==1:reason=matched[0]
  if reason=='unknown':
   # Only the first assertion frame from the two expected filenames is considered.
   match=re.search(r'/hark-run/proof/(paper-winter-inspect-drain\.cjs|smoke-hark-winter-composition\.cjs):(\d{1,5}):\d{1,5}',raw)
   if match:
    fname,ln=match.group(1),int(match.group(2));source=(proof/fname).read_text().splitlines()
    if 1<=ln<=len(source):
     family=[v for k,v in linesites if k in source[ln-1]]
     if len(family)==1:reason=family[0]
  diag=io/'diagnostic'/'result.txt'
  req(diag.is_file() and not diag.is_symlink() and 0<diag.stat().st_size<=512)
  valid=subprocess.check_output([str(node),str(proof/'hark-winter-diagnostics.cjs'),str(diag)],text=True).strip()
  req(valid.startswith('HARK_WINTER_DIAG '));d=json.loads(valid.split(' ',1)[1]);req(d.get('engine')==engine and d.get('width')==375 and d.get('theme')=='light')
  req(d.get('stage') in {'geometry','geometry_rescan','auth_initial','auth_submit','auth_dashboard_url','auth_dashboard_dom','auth_notice'} and d.get('exception') in {'Error','TimeoutError','AssertionError','TypeError','ReferenceError','unknown'} and d.get('cause') in {'renderer_crash','target_closed','deadline','assertion','unknown'})
  print('EZ_A1_DIAG_FAILURE '+b.canon(d)+' reason='+reason+' role='+lane+' no_values=1',flush=True)
 else:req(count==1 and len(metrics)==1)
 print('EZ_A1_DIAG_ROW complete=1 width=375 theme=light rc='+str(rc)+' row_pass='+str(int(rc==0))+' reason='+reason+' role='+lane+' engine='+engine+' diagnostic_only=1 product_pass=0 no_values=1 production=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);action=sys.argv[1];{'admit':admit,'remote':remote,'prepare':prepare,'witness':witness,'native':native}[action]()
 except Exception as e:print('EZ_SEASON_FAIL class='+('http_'+str(e.code) if isinstance(e,urllib.error.HTTPError) else type(e).__name__)+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
