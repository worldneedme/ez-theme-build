"""Native A/B seasonal witness on exact protected staged bytes (no writes)."""
import hashlib,json,os,re,shutil,subprocess,sys,time,urllib.error,urllib.parse,urllib.request,importlib.util,tempfile,math,ast
from pathlib import Path
spec=importlib.util.spec_from_file_location('stage',Path(__file__).with_name('ez-demo-jiangnan-direct-r1.py'))
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
b.MARKER='ci/ez-demo-a2-desktop-native-20261228-r2.request'
MARKER=b.MARKER
extra=b.P/'ez-season-native-input.json'; proof=b.P/'ez-season-native-proof'; receipt=b.P/'ez-season-native-remote.json'
lane=os.environ.get('SEASON_LANE');engine=os.environ.get('SEASON_ENGINE')
def req(v):b.req(v)
def read(p):return json.loads(p.read_text())
def put(p,v):
 fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(b.canon(v))
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-a2-desktop-native-20261228-r2';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-a2-desktop-native-20261228-r2.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 fields={'proof_ref','historical_ref','historical_fixture_sha256','old_cabin_sha256','previous_stage_deployment','previous_index_sha1','previous_index_sha256','desktop_css_blob'}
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
 print('EZ_A2_DESKTOP_REMOTE pass readonly=1 original_fixed_equal409=1 tutorials107=1 fixed_index_exact=1 fixed_unchanged=1 candidate_local_only=1 no_values=1 production=0',flush=True)
def prepare():
 x=read(b.cfg);z=read(extra);src=b.W/'source'
 req(b.git(src,'rev-parse','HEAD')==x['candidate_source'] and not b.git(src,'status','--porcelain'))
 def clearance(s,c):
  a,m=c['previous_source'],c['candidate_source'];path='src/assets/styles/components/_winter-snow.scss'
  req(c['candidate_parent']==a and a!=m and b.git(s,'rev-parse','HEAD')==m and not b.git(s,'status','--porcelain'))
  req(b.git(s,'show','-s','--format=%P',m)==a and b.git(s,'merge-base',a,m)==a and b.git(s,'rev-list','--count',a+'..'+m)=='1')
  req(b.git(s,'diff','--name-status','--no-renames',a,m)=='M\t'+path and b.git(s,'diff','--numstat','--no-renames',a,m)=='12\t0\t'+path)
  req(b.git(s,'rev-parse',m+':'+path)==z['desktop_css_blob'])
  for k in ('B-hero.webp','B-tree.webp','B-snowman.webp','B-cabin.webp'):
   k='src/assets/winter-paper/'+k
   req((s/k).read_bytes()==subprocess.check_output(['git','-C',str(s),'show',a+':'+k],stderr=subprocess.DEVNULL))
  data=(s/'src/assets/winter-paper/B-cabin.webp').read_bytes();req(len(data)==12160 and b.h(data)==c['cabin_sha256'])
  with tempfile.TemporaryDirectory(prefix='ez-a2-desktop-reverse-',dir=b.P) as tmp:
   env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
   def idx(*args,payload=None):
    q=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(q.returncode==0);return q.stdout
   idx('read-tree',m)
   patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,m);req(bool(patch))
   idx('apply','--cached','--reverse','--check','-',payload=patch)
   idx('apply','--cached','--reverse','-',payload=patch)
   req(not idx('diff','--cached','--no-ext-diff','--exit-code',a))
  req(not b.git(s,'status','--porcelain'))
  print('EZ_A2_DESKTOP_CHAIN pass hops=1 exact_css_path=1 reverse_index=1 desktop_css_blob=1 unchanged_sprites=4 no_values=1 production=0',flush=True)
 b.prove_chain=clearance
 b.build()
 files=b.mapfiles(b.wire);rows=[[k,b.h(p.read_bytes()),p.stat().st_size] for k,p in sorted(files.items())]
 req(len(rows)==409 and not any(b.blocked(k) for k in files))
 wire=b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'));index=files['index.html'].read_bytes()
 req(wire!=read(receipt)['wire'])
 print('EZ_A2_DESKTOP_LOCAL_BYTES canonical413=1 wire409=1 tutorials107=1 source_bound=1 local_only=1 wire_sha256='+wire+' index_sha1='+hashlib.sha1(index).hexdigest()+' index_sha256='+b.h(index)+' production=0',flush=True)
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
 # Reuse the immutable previously approved Snow B R4 classic adapter recipe, not a new approximation.
 adapter=b.W/'control'/'ci/hark-adapt-classic-snow-b-r4.py'
 req(adapter.is_file() and not adapter.is_symlink() and b.h(adapter.read_bytes())=='37e3f15fd153dfef27af156818204d902c9b17603a8e297451656d0679e57dcc')
 tree=ast.parse(adapter.read_text());nodes=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='spec' for t in n.targets)]
 req(len(nodes)==1 and isinstance(nodes[0].value,ast.Call) and len(nodes[0].value.args)==1)
 spec=json.loads(ast.literal_eval(nodes[0].value.args[0]));selected=[row for row in spec if row[0]==script]
 req(len(selected)==1 and selected[0][1]=='4d3cac5712c4de6d99cce3a5c0ac0ef77fc6a62aded2802d05122f804bc07c98' and len(selected[0][2])==5)
 original=(proof/script).read_bytes();req(b.h(original)==selected[0][1])
 for old,new in selected[0][2]:
  old,new=old.encode(),new.encode();req(original.count(old)==1);original=original.replace(old,new,1)
 (proof/script).write_bytes(original)
 print('EZ_SNOW_B_CLASSIC_ADAPTER pass recipe_exact=1 original_witness_sha=1 anchors=5 prior_assertions_preserved=1 production=0',flush=True)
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
    "  const fit=phone?Math.min(1,Math.max(0,x.scene.w/255)):1;\n  const widths=[126,72,218,107],heights=[68,114,112,113];\n  const caps=phone?[[46*.88,27*.88],[30*.96,22*.96],[72*.88,37.1*.88],[23*.96,16*.96]]:[[68*.88,39*.88],[42*.96,29.3*.96],[106*.88,55*.88],[34*.96,21.4*.96]];\n  const expected=caps.map(([cw,ch],i)=>{const s=Math.min(cw/widths[i],ch/heights[i],1)*fit;return [widths[i]*s,heights[i]*s]});",1),
   ("  const centers=phone?[15,30,74.5,93.5]:[15,28.5,75,93.5];",
    "  const centers=phone?[15,30,74.5,93.5]:[15,28.5,75,93.5];\n  const gap=(i,j)=>((expected[i][0]+expected[j][0])/2+10)*100/x.scene.w;\n  centers[1]=Math.max(centers[1],centers[0]+gap(0,1));\n  centers[2]=Math.min(centers[2],centers[3]-gap(2,3));",1)
  ])
  patch(script,[
   ("(width<=768?15.58:20.7)","(width<=768?22*.96*74/114*Math.min(1,el.getBoundingClientRect().width/255):29.3*.96*74/114)",1)
  ])
 # Diagnostic fields share the exact original canvas decode and bank sample; assertions remain untouched.
 patch(inspect,[
  ("    const delta=paintBottom-banks[index<2?0:1]((paintLeft+paintRight)/2);",
   "    const bankCenterX=(paintLeft+paintRight)/2;const bankY=banks[index<2?0:1](bankCenterX);\n    const delta=paintBottom-bankY;",1),
  ("      opacity:Number(css.opacity)};",
   "      opacity:Number(css.opacity),diag:{natural:[w,h],alpha22:[x0,y0,x1+1,y1+1],alpha8Bottom:softBottom+1,rect:[r.left,r.top,r.right,r.bottom],bankCenterX,bankY,rawDelta:delta}};",1),
  ("  return {points,shadows,scene:{x:round(a.x),y:round(a.y),w:round(a.width)},width:innerWidth,",
   "  const anchor=area.closest('.winter-snow-anchor').getBoundingClientRect(),cap=wrap.getBoundingClientRect(),ridge=front.ownerSVGElement.getBoundingClientRect();\n  const topbar=[...document.querySelectorAll('.static-layout .site-logo,.static-layout .top-toolbar,.static-layout .slide-tabs-container')].map(el=>el.getBoundingClientRect()).filter(r=>r.width>0&&r.height>0&&r.top<(leading?.y??Infinity)&&r.bottom>0).map(r=>[r.left,r.top,r.right,r.bottom]);\n  const dashboard=origin.closest('.main-board')?.querySelector('.dashboard-container');const reservation={supports:CSS.supports('selector(:has(*))'),matched:origin.parentElement.matches('.main-board:has(> .winter-snow-origin.is-paper-holiday:not(.is-mobile):not(.is-compact)):has(.dashboard-container)'),padding:dashboard?parseFloat(getComputedStyle(dashboard).paddingTop):null,offset:parseFloat(getComputedStyle(origin).getPropertyValue('--ws-cap-offset-y'))};\n  return {points,shadows,scene:{x:round(a.x),y:round(a.y),w:round(a.width)},width:innerWidth,diag:{dpr:devicePixelRatio,anchor:[anchor.top,anchor.height],cap:[cap.top,cap.height],ridge:[ridge.top,ridge.height],mobile:origin.classList.contains('is-mobile'),compact:origin.classList.contains('is-compact'),topbar,reservation},",1),
  ("  assert(x.points.every((p,i)=>Math.abs(p.relativeCenter-centers[i])<.15)",
   "  const flags=['ink_w','ink_h','left','right','top','bottom','delta','pointer','animation','alt'];\n  const points=x.points.map((p,i)=>{const check=[Math.abs(p.inkWidth-expected[i][0])<.4,Math.abs(p.inkHeight-expected[i][1])<.4,p.paintLeft>=14,p.paintRight<=width-14,p.paintTop>=0,p.visualBottom<=anchorY+3,p.delta>=-.55&&p.delta<=1.5,p.pointer==='none',p.animation==='none',p.alt===''];return {id:p.k,expected:expected[i],actual:[p.inkWidth,p.inkHeight],paint:[p.paintLeft,p.paintTop,p.paintRight,p.paintBottom],visualBottom:p.visualBottom,relativeBottom:p.visualBottom-anchorY,delta:p.delta,center:p.relativeCenter,expectedCenter:centers[i],gapNext:x.points[i+1]?x.points[i+1].paintLeft-p.paintRight:null,bad:flags.filter((_,j)=>!check[j]),...p.diag}});\n  const hg=[];for(const q of x.diag.topbar)for(const p of x.points)if(Math.min(q[2],p.paintRight)-Math.max(q[0],p.paintLeft)>0)hg.push(Math.max(p.paintTop-q[3],q[1]-p.paintBottom));\n  console.log('HARK_A2_PREASSERT '+JSON.stringify({engine:process.env.HARK_PARITY_ENGINE,width,theme,sceneW:x.scene.w,anchorY,depth:Math.min(s.paintBottom,m.paintBottom)-Math.max(c?.paintBottom??-Infinity,t.paintBottom),separation:m.paintBottom-s.paintBottom,topbarMinGap:hg.length?Math.min(...hg):null,points,...x.diag}));\n  const reserve=x.diag.reservation;assert(reserve.supports&&reserve.matched===!phone&&reserve.padding===(phone?15:21)&&reserve.offset===(phone?-4.5:-7)&&Math.abs(x.diag.cap[0]-x.diag.anchor[0]-reserve.offset)<=.25&&Math.abs(x.diag.ridge[0]-x.diag.cap[0])<=.25,'desktop holiday reservation exact');\n  assert(x.points.every((p,i)=>Math.abs(p.relativeCenter-centers[i])<.15)",1)
 ])
 # Observe the exact approved Star/Snow B proof before its unchanged assertion; no product timing is altered.
 patch(script,[
  ("      return {bright,heldBright,flakes:live.length,expected,minAdvance,down,starPausedIndependently:held,shapes,depths,crystals:crystals.length,dots:dots.length,clipped,band:fallZone.getBoundingClientRect().height};",
   "      return {bright,heldBright,flakes:live.length,expected,minAdvance,down,starPausedIndependently:held,shapes,depths,crystals:crystals.length,dots:dots.length,clipped,band:fallZone.getBoundingClientRect().height,plan};",1),
  ("    assert(proof.bright>.75&&proof.heldBright>.75&&proof.flakes===proof.expected&&proof.flakes===(touch?11:22)",
   "    const starBad=[];for(const [id,ok] of Object.entries({bright:proof.bright>.75,held:proof.heldBright>.75,count:proof.flakes===proof.expected&&proof.flakes===(touch?11:22),shapes:proof.shapes,depths:proof.depths,crystals:proof.crystals===(touch?2:4),dots:proof.dots>proof.crystals,clip:proof.clipped,band:proof.band>=(touch?48:69),advance:proof.minAdvance>150,down:proof.down>.5,independent:proof.starPausedIndependently}))if(!ok)starBad.push(id);\n    console.log('HARK_A2_STAR_PREASSERT '+JSON.stringify({engine,width,theme,...proof,bad:starBad}));\n    assert(proof.bright>.75&&proof.heldBright>.75&&proof.flakes===proof.expected&&proof.flakes===(touch?11:22)",1)
 ])
 # Retain original sizes and add geometry-only 361/768 rows (pointer matrix unchanged).
 patch(script,[
  ("   for(const [name,width,height,mobile] of sizes){","   for(const [name,width,height,mobile] of (process.env.HARK_A2_DIAG_ROW ? [['diagnostic',Number(process.env.HARK_A2_DIAG_ROW),Number(process.env.HARK_A2_DIAG_HEIGHT),Number(process.env.HARK_A2_DIAG_ROW)<=768]] : [...sizes,['phone-361',361,780,true],['phone-768',768,1024,true],['tablet-769',769,1024,false]])){",1)
 ])
 # Isolated fallback is diagnostic-only and never contributes a strict pass.
 patch(script,[
  ("['light','dark'].flatMap(theme=>(width===320?['','header-card','alert-card']:['']).map(lead=>[theme,lead]))","(process.env.HARK_A2_DIAG_ROW?[[process.env.HARK_A2_DIAG_THEME,'']]:['light','dark'].flatMap(theme=>(width===320?['','header-card','alert-card']:['']).map(lead=>[theme,lead])))",1),
  ("   winterDiag.stage('star_snow',{engine});","   if(process.env.HARK_A2_DIAG_ROW)return;\n   winterDiag.stage('star_snow',{engine});",1)
 ])
 # Additional negative controls prove :has support, exact dashboard-only rule, and no holiday-off/shop effect.
 patch(script,[
  ("async function verifyPaperBreakpoints(br,base,engine){",
   "async function verifyReservationIsolation(br,base,engine){\n  const [ctx,page]=await open(br,base,{fixtureEntrySearch:'christmas=1',fixtureInitialTheme:'light',viewport:{width:1440,height:900},reducedMotion:'reduce'},true);\n  try{\n    const measure=()=>page.evaluate(()=>{const board=document.querySelector('.main-board'),d=board?.querySelector('.dashboard-container'),o=board?.querySelector(':scope > .winter-snow-origin');const matched=!!board?.matches('.main-board:has(> .winter-snow-origin.is-paper-holiday:not(.is-mobile):not(.is-compact)):has(.dashboard-container)');return {supports:CSS.supports('selector(:has(*))'),matched,padding:d?parseFloat(getComputedStyle(d).paddingTop):null,offset:o?parseFloat(getComputedStyle(o).getPropertyValue('--ws-cap-offset-y')):null};});\n    await page.waitForFunction(()=>{const b=document.querySelector('.main-board'),d=b?.querySelector('.dashboard-container');return !!b?.matches('.main-board:has(> .winter-snow-origin.is-paper-holiday:not(.is-mobile):not(.is-compact)):has(.dashboard-container)')&&parseFloat(getComputedStyle(d).paddingTop)===21;});\n    const on=await measure();assert(on.supports&&on.matched&&on.padding===21&&on.offset===-7,'desktop reservation on');\n    await page.evaluate(()=>location.hash='#/dashboard?christmas=0');\n    await page.waitForFunction(()=>{const b=document.querySelector('.main-board'),d=b?.querySelector('.dashboard-container');return !!d&&!b.matches('.main-board:has(> .winter-snow-origin.is-paper-holiday:not(.is-mobile):not(.is-compact)):has(.dashboard-container)')&&parseFloat(getComputedStyle(d).paddingTop)===20;});\n    const off=await measure();assert(off.supports&&!off.matched&&off.padding===20&&(off.offset===null||off.offset===-6),'desktop reservation holiday-off');\n    await page.evaluate(()=>location.hash='#/shop?christmas=1');\n    await page.waitForFunction(()=>location.hash.startsWith('#/shop')&&!!document.querySelector('.main-board')&&!document.querySelector('.dashboard-container'));\n    const shop=await measure();assert(shop.supports&&!shop.matched&&shop.padding===null&&(shop.offset===null||shop.offset===-6||shop.offset===-4),'desktop reservation other-route');\n    console.log('HARK_A2_RESERVATION_ISOLATION '+JSON.stringify({engine,on,off,shop}));\n  }finally{await ctx.close();}\n}\n\nasync function verifyPaperBreakpoints(br,base,engine){",1),
  ("   if(process.env.HARK_A2_DIAG_ROW)return;\n   winterDiag.stage('star_snow',{engine});",
   "   if(process.env.HARK_A2_DIAG_ROW)return;\n   winterDiag.stage('geometry',{engine,width:1440,theme:'light'});\n   await verifyReservationIsolation(br,site.base,engine);\n   winterDiag.stage('star_snow',{engine});",1)
 ])
 # Observation only after existing strict geometry, route and theme assertions.
 patch(script,[
  ("      if(captures&&!online&&!fixtureLeadCard){","      if(process.env.SEASON_COMPARE_CAPTURES&&!online&&!fixtureLeadCard&&[320,361,375,390,430,768,769,820,1280,1440,1920].includes(width)){\n        const g=await scenery.evaluate(el=>({usableWidth:el.getBoundingClientRect().width,compact:el.closest('.winter-snow-origin').classList.contains('is-compact'),motifs:el.querySelectorAll('img.winter-paper-art').length}));\n        assert(Number.isFinite(g.usableWidth)&&g.usableWidth>=(width<=768?220:320));\n        const topbar=await page.evaluate(()=>{const card=document.querySelector('.dashboard-container .welcome-card');if(!card)throw Error('missing card');const cardTop=card.getBoundingClientRect().top;return {cardTop,boxes:[...document.querySelectorAll('.static-layout .site-logo,.static-layout .top-toolbar,.static-layout .slide-tabs-container')].map(el=>el.getBoundingClientRect().toJSON()).filter(r=>r.width>0&&r.height>0&&r.top<cardTop&&r.bottom>0)};});\n        assert(topbar.boxes.length>=2);\n        const gaps=[];for(const b of topbar.boxes)for(const p of x.points)if(Math.min(b.right,p.paintRight)-Math.max(b.left,p.paintLeft)>0)gaps.push(Math.max(p.paintTop-b.bottom,b.top-p.paintBottom));\n        const topbarMinGap=gaps.length?Math.min(...gaps):null;const cardMinGap=topbar.cardTop-Math.max(...x.points.map(p=>p.visualBottom));\n        console.log('HARK_SEASON_OBSERVATION '+JSON.stringify({engine,width,height,theme,...g,topbarMinGap,cardMinGap}));\n        assert((topbarMinGap===null||topbarMinGap>=0)&&cardMinGap>=-3,'A2 actual header/card clearance');\n        if([320,390,1440].includes(width)){\n        const stem=engine+'-'+width+'-'+theme;\n        await page.screenshot({path:path.join(process.env.SEASON_COMPARE_CAPTURES,stem+'-full.png'),animations:'disabled'});\n        const cropTop=Math.max(0,Math.floor(Math.min(...x.points.map(v=>v.paintTop))-16));\n        const left=Math.max(0,Math.floor(x.scene.x)-3);\n        const crop={x:left,y:cropTop,width:Math.min(width-left,Math.ceil(x.scene.w)+6),height:Math.min(height-cropTop,Math.round(x.scene.y-cropTop+48))};\n        await page.screenshot({path:path.join(process.env.SEASON_COMPARE_CAPTURES,stem+'-crop.png'),clip:crop,animations:'disabled'});\n        }\n      }\n      if(captures&&!online&&!fixtureLeadCard){",1)
 ])
 for n in (script,inspect,'hark-winter-diagnostics.cjs'):
  req(subprocess.run(['node','--check',str(proof/n)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0)
 shutil.rmtree(p);shutil.rmtree(h)
 print('EZ_SEASON_WITNESS prepared=1 baseline_approved_seasonal='+str(int(lane=='old'))+' candidate_intended_assertions='+str(int(lane=='candidate'))+' original_thresholds=1 no_values=1',flush=True)
def project_preassert(lines,diagnostic=False):
 rows=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('HARK_A2_PREASSERT ')]
 req(len(rows)<=(1 if diagnostic else 42))
 def finite(v,lo=-5000,hi=5000):return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi
 def vector(v,n,lo=-5000,hi=5000):return type(v) is list and len(v)==n and all(finite(x,lo,hi) for x in v)
 fields={'engine','width','theme','sceneW','anchorY','depth','separation','topbarMinGap','points','dpr','anchor','cap','ridge','mobile','compact','topbar','reservation'}
 pf={'id','expected','actual','paint','visualBottom','relativeBottom','delta','center','expectedCenter','gapNext','bad','natural','alpha22','alpha8Bottom','rect','bankCenterX','bankY','rawDelta'}
 allowed_bad={'ink_w','ink_h','left','right','top','bottom','delta','pointer','animation','alt'}
 natural=[[128,72],[74,116],[220,114],[109,116]]
 for q in rows:
  req(set(q)==fields and q['engine']==engine and q['theme'] in ('light','dark') and type(q['width']) is int and q['width'] in (320,361,375,390,430,768,769,820,1280,1440,1920))
  req(finite(q['sceneW'],0,q['width']) and finite(q['anchorY']) and finite(q['depth']) and finite(q['separation']) and (q['topbarMinGap'] is None or finite(q['topbarMinGap'])) and finite(q['dpr'],.5,8))
  req(vector(q['anchor'],2) and vector(q['cap'],2) and vector(q['ridge'],2) and type(q['mobile']) is bool and type(q['compact']) is bool and q['mobile']==(q['width']<=768))
  req(type(q['topbar']) is list and len(q['topbar'])<=3 and all(vector(v,4) for v in q['topbar']))
  rr=q['reservation'];req(type(rr)is dict and set(rr)=={'supports','matched','padding','offset'} and type(rr['supports']) is bool and type(rr['matched']) is bool and (rr['padding'] is None or finite(rr['padding'],0,100)) and finite(rr['offset'],-20,20))
  req(type(q['points']) is list and len(q['points'])==4 and [v['id'] for v in q['points']]==['cabin','tree','sleigh','snowman'])
  for i,v in enumerate(q['points']):
   req(set(v)==pf and v['natural']==natural[i] and vector(v['alpha22'],4,0,256) and all(type(k) is int for k in v['alpha22']) and type(v['alpha8Bottom']) is int and 0<=v['alpha22'][0]<v['alpha22'][2]<=v['natural'][0] and 0<=v['alpha22'][1]<v['alpha22'][3]<=v['alpha8Bottom']<=v['natural'][1])
   req(vector(v['expected'],2,0,256) and vector(v['actual'],2,0,256) and vector(v['paint'],4) and vector(v['rect'],4))
   req(all(finite(v[k]) for k in ('visualBottom','relativeBottom','delta','center','expectedCenter','bankCenterX','bankY','rawDelta')) and (v['gapNext'] is None or finite(v['gapNext'])))
   req(type(v['bad']) is list and len(set(v['bad']))==len(v['bad']) and set(v['bad'])<=allowed_bad)
  # Entire projection is finite numeric coordinates plus exact enums; no image paths, fixture, URL, code or raw logs.
  print('EZ_A2_PREASSERT '+b.canon(q)+' diagnostic_only='+str(int(diagnostic))+' no_values=1',flush=True)
 return {(q['width'],q['theme']) for q in rows}
def project_star(lines):
 rows=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('HARK_A2_STAR_PREASSERT ')]
 req(len(rows)<=4 and len({(v['width'],v['theme']) for v in rows})==len(rows))
 def n(x,lo,hi):return type(x) in (float,int) and math.isfinite(x) and lo<=x<=hi
 fields={'engine','width','theme','bright','heldBright','flakes','expected','minAdvance','down','starPausedIndependently','shapes','depths','crystals','dots','clipped','band','plan','bad'}
 shape_fields={'crystal','far','w','h','sizeOK','arms','alpha','dur','delay','paintOK','pointer','ease','sway'}
 failures={'bright','held','count','shapes','depths','crystals','dots','clip','band','advance','down','independent'}
 for q in rows:
  req(set(q)==fields and q['engine']==engine and q['width'] in (390,1440) and q['theme'] in ('light','dark'))
  req(n(q['bright'],0,1) and n(q['heldBright'],0,1) and n(q['minAdvance'],-30000,30000) and n(q['down'],-5000,5000) and n(q['band'],0,500))
  req(all(type(q[k]) is int and 0<=q[k]<=50 for k in ('flakes','expected','crystals','dots')) and all(type(q[k]) is bool for k in ('starPausedIndependently','shapes','depths','clipped')))
  req(type(q['bad']) is list and len(q['bad'])==len(set(q['bad'])) and set(q['bad'])<=failures)
  req(type(q['plan']) is list and len(q['plan'])<=50)
  for v in q['plan']:
   req(set(v)==shape_fields and all(type(v[k]) is bool for k in ('crystal','far','sizeOK','paintOK','pointer','ease')) and n(v['w'],0,100) and n(v['h'],0,100) and type(v['arms']) is int and 0<=v['arms']<=24 and n(v['alpha'],0,1) and n(v['dur'],0,60) and n(v['delay'],-60,60) and n(v['sway'],0,100))
  print('EZ_A2_STAR_PREASSERT '+b.canon(q)+' no_values=1',flush=True)
 return rows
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
 seen=project_preassert(lines)
 stars=project_star(lines)
 # Preserve native exit and require exact original count of geometry cases.
 tags={'star':'[HARK STAR SNOW INDEPENDENCE PASS]','reservation':'HARK_A2_RESERVATION_ISOLATION ','composition':'[HARK WINTER COMPOSITION PASS]','preceding':'[HARK WINTER PRECEDING CARD PASS]','payload':'[HARK PAPER WEBP PASS]','theme':'[HARK PAPER THEME CONTROL PASS]','breakpoints':'[HARK PAPER BREAKPOINT PASS]'}
 counts={k:sum(line.startswith(tag) for line in lines) for k,tag in tags.items()}
 print('EZ_SEASON_NATIVE_COUNTS '+b.canon(counts)+' rc='+str(rc)+' role='+lane+' engine='+engine+' no_values=1',flush=True)
 observations=[json.loads(line.split(' ',1)[1]) for line in lines if line.startswith('HARK_SEASON_OBSERVATION ')]
 expect={(w,t) for w in (320,361,375,390,430,768,769,820,1280,1440,1920) for t in ('light','dark')}
 req(len(observations)<=22 and len({(v['width'],v['theme']) for v in observations})==len(observations) and all((v['width'],v['theme']) in expect for v in observations))
 def finite(v,lo,hi):return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi
 clear=[]
 for v in observations:
  req(set(v)=={'engine','width','height','theme','usableWidth','compact','motifs','topbarMinGap','cardMinGap'} and v['engine']==engine and type(v['compact']) is bool and finite(v['usableWidth'],220 if v['width']<=768 else 320,v['width']) and v['motifs']==4 and (v['topbarMinGap'] is None or finite(v['topbarMinGap'],-5000,5000)) and finite(v['cardMinGap'],-5000,5000))
  clear.append((v['topbarMinGap'] is None or v['topbarMinGap']>=0) and v['cardMinGap']>=-3)
  print('EZ_SEASON_OBSERVATION '+b.canon(v),flush=True)
 isolation=[json.loads(line.split(' ',1)[1]) for line in lines if line.startswith('HARK_A2_RESERVATION_ISOLATION ')]
 req(len(isolation)<=1)
 for q in isolation:
  req(set(q)=={'engine','on','off','shop'} and q['engine']==engine)
  for k in ('on','off','shop'):
   v=q[k];req(set(v)=={'supports','matched','padding','offset'} and v['supports'] is True and type(v['matched']) is bool and all(v[n] is None or finite(v[n],-20,100) for n in ('padding','offset')))
  req(q['on']=={'supports':True,'matched':True,'padding':21,'offset':-7} and not q['off']['matched'] and q['off']['padding']==20 and q['off']['offset'] in (None,-6) and not q['shop']['matched'] and q['shop']['padding'] is None and q['shop']['offset'] in (None,-6,-4))
  print('EZ_A2_RESERVATION_ISOLATION '+b.canon(q)+' no_values=1',flush=True)
 if rc!=0:
  raw='\n'.join(lines);reason='unknown'
  reasons={'desktop holiday reservation exact':'desktop_reservation','desktop reservation on':'desktop_reservation_on','desktop reservation holiday-off':'desktop_reservation_off','desktop reservation other-route':'desktop_reservation_other','incorrect responsive paper asset count':'asset_count','missing decoded WebP':'asset_missing','two continuous banks required':'banks_missing','invisible WebP':'asset_invisible','paper geometry failed to settle after authenticated rescan':'rescan_deadline','mobile scene not bound to the real card':'card_binding','mobile Christmas card/scene moved independently':'narrow_follow','explicit site mode must override opposite OS appearance':'opposite_os','exact seasonal motif centers':'centers','A2 actual header/card clearance':'header_card_clearance'}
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
    diag=json.loads(line.split(' ',1)[1]);print('EZ_A2_FAILURE '+b.canon(diag)+' reason='+reason+' no_values=1',flush=True)
  else:print('EZ_A2_FAILURE reason='+reason+' diagnostic_unavailable=1 no_values=1',flush=True)
 if rc!=0:
  # The existing strict run retains its original failure. Reuse exact built bytes for bounded independent missing desktop/boundary diagnostics.
  heights={768:1024,769:1024,820:1180,1280:900,1440:900,1920:1080}
  target={(w,t) for w in heights for t in ('light','dark')};need=sorted(target-seen);req(len(need)<=12)
  k=cmd.index('--entrypoint');base=cmd[:k];tail=cmd[k:] 
  # No screenshot output or stale strict diagnostic file in isolated fallback.
  filtered=[];j=0
  while j<len(base):
   if base[j]=='--env' and (base[j+1].startswith('SEASON_COMPARE_CAPTURES=') or base[j+1].startswith('HARK_WINTER_DIAGNOSTIC_FILE=')):j+=2
   else:filtered.append(base[j]);j+=1
  tail=tail[:];tail[tail.index('1000')]='100'
  for w,t in need:
   out=b.P/f'ez-a2-diagnostic-{w}-{t}.log'
   add=[]
   for key,value in {'HARK_A2_DIAG_ROW':str(w),'HARK_A2_DIAG_HEIGHT':str(heights[w]),'HARK_A2_DIAG_THEME':t,'HARK_WINTER_DIAGNOSTIC_FILE':f'/hark-run/diagnostic/row-{w}-{t}.txt'}.items():add+=['--env',key+'='+value]
   with out.open('xb') as f:
    os.fchmod(f.fileno(),0o600)
    try:row_rc=subprocess.run(filtered+add+tail,stdout=f,stderr=subprocess.STDOUT,timeout=115).returncode
    except subprocess.TimeoutExpired:row_rc=124
   req(out.stat().st_size<=8388608);rlines=out.read_text(errors='replace').splitlines()
   seen_row=project_preassert(rlines,True);req(not seen_row or seen_row=={(w,t)})
   dfile=io/'diagnostic'/f'row-{w}-{t}.txt'
   if row_rc!=0 and dfile.is_file() and not dfile.is_symlink() and 0<dfile.stat().st_size<=512:
    safe=subprocess.check_output([str(node),str(proof/'hark-winter-diagnostics.cjs'),str(dfile)],text=True).strip()
    if safe.startswith('HARK_WINTER_DIAG '):print('EZ_A2_FALLBACK_FAILURE '+b.canon(json.loads(safe.split(' ',1)[1]))+' no_values=1',flush=True)
   print(f'EZ_A2_FALLBACK_ROW width={w} theme={t} rc={row_rc} preassert={int(bool(seen_row))} diagnostic_only=1 product_pass=0 no_values=1',flush=True)
   out.unlink()
 req(rc==0 and counts=={'star':4,'reservation':1,'composition':22,'preceding':4,'payload':2,'theme':2,'breakpoints':1} and len(observations)==22 and all(clear) and len(stars)==4 and not any(v['bad'] for v in stars))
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
 branch='evidence/ez-a2-desktop-native-'+run+'-'+lane+'-'+engine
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
