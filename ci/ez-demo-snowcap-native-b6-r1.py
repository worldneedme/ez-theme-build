"""Native A/B seasonal witness on exact protected staged bytes (no writes)."""
import hashlib,json,os,re,shutil,subprocess,sys,time,urllib.error,urllib.parse,urllib.request,importlib.util,tempfile,math,ast,struct,zlib,statistics
from pathlib import Path
spec=importlib.util.spec_from_file_location('stage',Path(__file__).with_name('ez-demo-jiangnan-direct-r1.py'))
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
b.MARKER='ci/ez-demo-snowcap-native-20261229-b6-r1.request'
MARKER=b.MARKER
extra=b.P/'ez-season-native-input.json'; proof=b.P/'ez-season-native-proof'; receipt=b.P/'ez-season-native-remote.json'
lane=os.environ.get('SEASON_LANE');engine=os.environ.get('SEASON_ENGINE')
def req(v):b.req(v)
def read(p):return json.loads(p.read_text())
def put(p,v):
 fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(b.canon(v))
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-snowcap-native-20261229-b6-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-snowcap-native-20261229-b6-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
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
 fields={'proof_ref','historical_ref','historical_fixture_sha256','old_cabin_sha256','previous_stage_deployment','previous_index_sha1','previous_index_sha256','pointer_blob','pre_shorttap_pointer_blob','shorttap_pointer_blob','packing_source','shorttap_source','shorttap_numstat_sha256','pre_clock_accumulation_blob','response_numstat_sha256','pre_clock_union_numstat_sha256','response_source','pre_deadline_accumulation_blob','clock_numstat_sha256','pre_deadline_union_numstat_sha256','candidate_stage_deployment','candidate_fixed_deployment','candidate_index_sha1','candidate_index_sha256','candidate_wire_sha256','intermediate_source','component_blob','accumulation_blob','intermediate_accumulation_blob','css_blob','scene_blob','union_numstat_sha256','hop_numstat_sha256','packing_numstat_sha256','before_evidence_ch','before_evidence_wk','before_receipt_ch','before_receipt_wk','before_run'}
 req(set(x)==set(b.KEYS)|fields)
 z={k:x.pop(k) for k in fields}
 for k,v in z.items():
  pat=r'[0-9]{6,20}' if k=='before_run' else r'dpl_[A-Za-z0-9]+' if k in ('previous_stage_deployment','candidate_stage_deployment','candidate_fixed_deployment') else r'[a-f0-9]{64}' if k.endswith('sha256') else r'[a-f0-9]{40}'
  req(type(v)is str and re.fullmatch(pat,v));print('::add-mask::'+v,flush=True)
 req(len({z['previous_stage_deployment'],x['previous_deployment'],z['candidate_stage_deployment'],z['candidate_fixed_deployment']})==4 and z['old_cabin_sha256']!=x['cabin_sha256'])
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
 stage=dep(z['previous_stage_deployment'],z['previous_stage_deployment']);req(stage.get('target') in (None,'preview'))
 meta=stage.get('meta')or{};req(meta.get('ezDirectSource')==x['previous_source'] and meta.get('ezDirectIndex')==z['previous_index_sha256'] and re.fullmatch('[a-f0-9]{64}',meta.get('ezDirectWire','')))
 dep(x['previous_deployment'],x['previous_deployment'])
 actual=files(z['previous_stage_deployment'],z['previous_index_sha1']);req(actual==files(x['previous_deployment'],z['previous_index_sha1']))
 candidate=dep(z['candidate_stage_deployment'],z['candidate_stage_deployment']);req(candidate.get('target') in (None,'preview') and not candidate.get('alias'))
 cm=candidate.get('meta')or{};req(cm.get('ezDirectSource')==x['candidate_source'] and cm.get('ezDirectIndex')==z['candidate_index_sha256'] and cm.get('ezDirectWire')==z['candidate_wire_sha256'])
 candidate_files=files(z['candidate_stage_deployment'],z['candidate_index_sha1'])
 # Prior baseline remains immutable; fixed DEMO is now explicitly authorized B6 preview.
 dep(z['candidate_fixed_deployment'],z['candidate_fixed_deployment']);dep(x['alias'],z['candidate_fixed_deployment'])
 req(candidate_files==files(z['candidate_fixed_deployment'],z['candidate_index_sha1']))
 r=urllib.request.Request('https://'+x['alias']+'/?clearance_native='+str(time.time_ns()),headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'ez-season-proof'},method='GET')
 with op.open(r,timeout=30) as a:
  data=a.read(1048577);req(a.status==200 and len(data)<=1048576 and b.h(data)==z['candidate_index_sha256'] and hashlib.sha1(data).hexdigest()==z['candidate_index_sha1'])
 dep(x['alias'],z['candidate_fixed_deployment'])
 v={'wire':meta['ezDirectWire'],'index':meta['ezDirectIndex'],'files':actual,'candidate_files':candidate_files,'candidate_fixed_verified':True}
 if receipt.exists():req(read(receipt)==v)
 else:put(receipt,v)
 print('EZ_A2_DESKTOP_REMOTE pass readonly=1 original_immutable_equal409=1 tutorials107=1 candidate_fixed_equal409=1 fixed_index_exact=1 alias_readonly=1 candidate_local_bytes=1 no_values=1 production=0',flush=True)

def prepare():
 x=read(b.cfg);z=read(extra);src=b.W/'source'
 req(b.git(src,'rev-parse','HEAD')==x['candidate_source'] and not b.git(src,'status','--porcelain'))
 def clearance(s,c):
  a,r,q,h,response_ref,clock_ref,m=c['previous_source'],z['intermediate_source'],z['packing_source'],z['shorttap_source'],z['response_source'],c['candidate_parent'],c['candidate_source']
  req(len({a,r,q,h,response_ref,clock_ref,m})==7 and b.git(s,'rev-parse','HEAD')==m and not b.git(s,'status','--porcelain'))
  req(b.git(s,'show','-s','--format=%P',m)==clock_ref and b.git(s,'show','-s','--format=%P',clock_ref)==response_ref and b.git(s,'show','-s','--format=%P',response_ref)==h and b.git(s,'show','-s','--format=%P',h)==q and b.git(s,'show','-s','--format=%P',q)==r and b.git(s,'show','-s','--format=%P',r)==a and b.git(s,'merge-base',a,m)==a and b.git(s,'rev-list','--count',a+'..'+m)=='6')
  pointer='public/seasonal-pointer-20261210-demo-overlap-r7.js'
  component='src/components/common/WinterCardSnow.vue'
  accum='src/components/common/WinterSnowAccumulation.vue'
  scene='src/components/common/winterPaperScene.js'
  css='src/assets/styles/components/_winter-snow.scss'
  original={pointer:('M','22','0','pre_shorttap_pointer_blob'),component:('M','21','2','component_blob'),accum:('A','324','0','intermediate_accumulation_blob'),scene:('M','4','1','scene_blob')}
  packed={**original,accum:('A','284','0','pre_clock_accumulation_blob'),css:('M','41','0','css_blob')}
  shorttap={**packed,pointer:('M','23','1','shorttap_pointer_blob')}
  response={**packed,pointer:('M','44','1','pointer_blob')}
  clock={**response,accum:('A','295','0','pre_deadline_accumulation_blob')}
  final={**clock,accum:('A','355','0','accumulation_blob')}
  for parent,child,paths in ((a,r,original),(a,q,packed),(a,h,shorttap),(a,response_ref,response),(a,clock_ref,clock),(a,m,final)):
   req(b.git(s,'diff','--name-status','--no-renames',parent,child).splitlines()==[v[0]+'\t'+k for k,v in sorted(paths.items())])
   req(b.git(s,'diff','--numstat','--no-renames',parent,child).splitlines()==[v[1]+'\t'+v[2]+'\t'+k for k,v in sorted(paths.items())])
   for k,path_spec in paths.items():req(b.git(s,'rev-parse',child+':'+k)==z[path_spec[3]])
  req(b.h(b.git(s,'diff','--numstat','--no-renames',a,response_ref).encode())==z['pre_clock_union_numstat_sha256'] and b.h(b.git(s,'diff','--numstat','--no-renames',a,clock_ref).encode())==z['pre_deadline_union_numstat_sha256'] and b.h(b.git(s,'diff','--numstat','--no-renames',a,m).encode())==z['union_numstat_sha256'])
  req(b.git(s,'diff','--name-status','--no-renames',r,q).splitlines()==['M\t'+css,'M\t'+accum])
  req(b.git(s,'diff','--numstat','--no-renames',r,q).splitlines()==['41\t0\t'+css,'0\t40\t'+accum] and b.h(b.git(s,'diff','--numstat','--no-renames',r,q).encode())==z['packing_numstat_sha256'])
  req(b.git(s,'diff','--name-status','--no-renames',q,h)=='M\t'+pointer and b.git(s,'diff','--numstat','--no-renames',q,h)=='2\t2\t'+pointer and b.h(b.git(s,'diff','--numstat','--no-renames',q,h).encode())==z['shorttap_numstat_sha256'])
  req(b.git(s,'diff','--name-status','--no-renames',h,response_ref)=='M\t'+pointer and b.git(s,'diff','--numstat','--no-renames',h,response_ref)=='31\t10\t'+pointer and b.h(b.git(s,'diff','--numstat','--no-renames',h,response_ref).encode())==z['response_numstat_sha256'])
  req(b.git(s,'diff','--name-status','--no-renames',response_ref,clock_ref)=='M\t'+accum and b.git(s,'diff','--numstat','--no-renames',response_ref,clock_ref)=='11\t0\t'+accum and b.h(b.git(s,'diff','--numstat','--no-renames',response_ref,clock_ref).encode())==z['clock_numstat_sha256'])
  req(b.git(s,'diff','--name-status','--no-renames',clock_ref,m)=='M\t'+accum and b.git(s,'diff','--numstat','--no-renames',clock_ref,m)=='64\t4\t'+accum and b.h(b.git(s,'diff','--numstat','--no-renames',clock_ref,m).encode())==z['hop_numstat_sha256'])
  def content(ref,k):return subprocess.check_output(['git','-C',str(s),'show',ref+':'+k],stderr=subprocess.DEVNULL)
  oldscene=content(a,scene);newscene=(s/scene).read_bytes()
  split=b'export function makePaperScene'
  req(oldscene.count(split)==newscene.count(split)==1 and oldscene.split(split)[0]==newscene.split(split)[0])
  oldcss=content(a,css);midcss=content(r,css);newcss=(s/css).read_bytes()
  oldcomp=content(r,accum);newcomp=content(response_ref,accum);clockcomp=content(clock_ref,accum);finalcomp=(s/accum).read_bytes()
  req(newcomp.split(b'<script',1)[0]==clockcomp.split(b'<script',1)[0]==finalcomp.split(b'<script',1)[0])
  oldlines=newcomp.splitlines(keepends=True);newlines=clockcomp.splitlines(keepends=True)
  i=0
  for line in newlines:
   if i<len(oldlines) and line==oldlines[i]:i+=1
  req(i==len(oldlines) and len(newlines)-len(oldlines)==11)
  req(oldcss==midcss and newcss.startswith(oldcss) and oldcomp.startswith(newcomp))
  added=newcss[len(oldcss):].decode();removed=oldcomp[len(newcomp):].decode()
  req(added.count('\n')==41 and removed.count('\n')==40 and removed.startswith('<style scoped>\n') and removed.rstrip().endswith('</style>'))
  def declarations(text):return sorted((a,b.strip()) for a,b in re.findall(r'(?<![\w-])([-\w]+)\s*:\s*([^;{}]+);',text))
  req(len(declarations(added))==29 and declarations(added)==declarations(removed))
  for k in ('src/assets/winter-paper/B-hero.webp','src/assets/winter-paper/B-tree.webp','src/assets/winter-paper/B-snowman.webp','src/assets/winter-paper/B-cabin.webp'):
   req((s/k).read_bytes()==content(a,k)==content(r,k)==content(q,k)==content(h,k)==content(response_ref,k)==content(clock_ref,k))
  data=(s/'src/assets/winter-paper/B-cabin.webp').read_bytes();req(len(data)==12160 and b.h(data)==c['cabin_sha256'])
  with tempfile.TemporaryDirectory(prefix='ez-snowcap-native-reverse-',dir=b.P) as tmp:
   env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
   def idx(*args,payload=None):
    o=subprocess.run(['git','-C',str(s),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(o.returncode==0);return o.stdout
   idx('read-tree',m)
   for parent,child in ((clock_ref,m),(response_ref,clock_ref),(h,response_ref),(q,h),(r,q),(a,r)):
    patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',parent,child);req(bool(patch))
    idx('apply','--cached','--reverse','--check','-',payload=patch)
    idx('apply','--cached','--reverse','-',payload=patch);req(not idx('diff','--cached','--no-ext-diff','--exit-code',parent))
  req(not b.git(s,'status','--porcelain'))
  print('EZ_SNOWCAP_CHAIN pass hops=6 union_paths=5 packing_paths=2 shorttap_paths=1 response_paths=1 shared_clock_paths=1 visible_deadline_paths=1 reverse_index=1 unchanged_sprites=4 original_bank_scene_exact=1 original_css_prefix=1 pre_clock_template_script_exact=1 final_template_exact=1 shared_clock_additions11=1 css_declaration_occurrences=29 no_values=1 production=0',flush=True)
 b.prove_chain=clearance
 b.build()
 files=b.mapfiles(b.wire);rows=[[k,b.h(p.read_bytes()),p.stat().st_size] for k,p in sorted(files.items())]
 req(len(rows)==409 and not any(b.blocked(k) for k in files))
 wire=b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'));index=files['index.html'].read_bytes()
 remote_data=read(receipt)
 req(wire!=remote_data['wire'] and wire==z['candidate_wire_sha256'] and b.h(index)==z['candidate_index_sha256'] and hashlib.sha1(index).hexdigest()==z['candidate_index_sha1'])
 req({k:hashlib.sha1(p.read_bytes()).hexdigest() for k,p in files.items()}==remote_data['candidate_files'])
 print('EZ_A2_DESKTOP_LOCAL_BYTES canonical413=1 wire409=1 tutorials107=1 source_bound=1 candidate_stage_equal409=1 candidate_fixed_equal409=1 local_only=1 wire_sha256='+wire+' index_sha1='+hashlib.sha1(index).hexdigest()+' index_sha256='+b.h(index)+' production=0',flush=True)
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
    "  const fit=phone?Math.min(1,Math.max(0,x.scene.w/255)):1;\n  const widths=[126,72,218,107],heights=[68,114,112,113];\n  const caps=phone?[[46*.70,27*.70],[30*.89,22*.89],[72*.70,37.1*.70],[23*.89,16*.89]]:[[68*.70,39*.70],[42*.89,29.3*.89],[106*.70,55*.70],[34*.89,21.4*.89]];\n  const expected=caps.map(([cw,ch],i)=>{const s=Math.min(cw/widths[i],ch/heights[i],1)*fit;return [widths[i]*s,heights[i]*s]});",1),
   ("  const centers=phone?[15,30,74.5,93.5]:[15,28.5,75,93.5];",
    "  const centers=phone?[15,30,74.5,93.5]:[15,28.5,75,93.5];\n  const gap=(i,j)=>((expected[i][0]+expected[j][0])/2+10)*100/x.scene.w;\n  centers[1]=Math.max(centers[1],centers[0]+gap(0,1));\n  centers[2]=Math.min(centers[2],centers[3]-gap(2,3));",1)
  ])
  patch(script,[
   ("(width<=768?15.58:20.7)","(width<=768?22*.89*74/114*Math.min(1,el.getBoundingClientRect().width/255):29.3*.89*74/114)",1)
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
 # The same native 1920 title/drag/reduced test uses the previously approved Tilt R4 optics contract.
 # Scope the exact anchored edits to this one private witness function only.
 whole=(proof/script).read_text();start=whole.index('async function verifyWideNoticeHover(');end=whole.index('\nasync function',start+10);section=whole[start:end]
 wide_rows=[["      try{\n        const target=inline?p.locator('.dashboard-container .notice-card'):p.locator('dialog[open] .notice-stack-card-0');","      let wideStep='target',pressAt=null,wideLogged=false;\n      const reportWide=async step=>{try{const q=await p.evaluate(({x,y})=>{\n        const el=document.querySelector('dialog[open] .notice-stack-card-0'), title=el?.querySelector('.notice-stack-title');\n        const num=v=>Number.isFinite(v)&&Math.abs(v)<=10000?v:null;\n        const rect=e=>{const b=e?.getBoundingClientRect();return b?[b.x,b.y,b.width,b.height].map(num):null};\n        const s=el&&getComputedStyle(el),m=s&&new DOMMatrixReadOnly(s.transform==='none'?undefined:s.transform),g=el&&getComputedStyle(el,'::after');\n        const before=el&&getComputedStyle(el,'::before');\n        const w=window.__harkWideNative||{}, ev=e=>e?{trusted:e.trusted===true,mouse:e.mouse===true,xy:e.xy.map(num),bounds:e.bounds.map(num)}:null;\n        return {target:!!el,title:!!title,box:rect(el),titleBox:rect(title),visible:document.visibilityState==='visible',\n          hit:Number.isFinite(x)&&Number.isFinite(y)?document.elementFromPoint(x,y)?.closest('.notice-stack-card')===el:null,\n          pressed:!!el?.hasAttribute('data-notice-pressed'),optics:!!el?.hasAttribute('data-notice-press-optics'),release:!!el?.hasAttribute('data-notice-releasing'),\n          is2D:m?m.is2D:null,scale:m?num(Math.hypot(m.m11,m.m12,m.m13)):null,depth:m?num(Math.max(Math.abs(m.m13),Math.abs(m.m23))):null,\n          m41:m?num(m.m41):null,m42:m?num(m.m42):null,rx:s?num(parseFloat(s.getPropertyValue('--notice-press-rx'))):null,ry:s?num(parseFloat(s.getPropertyValue('--notice-press-ry'))):null,\n          glow:!!g&&/rgba\\(210,\\s*238,\\s*255,\\s*0?\\.18\\)/.test(g.backgroundImage),beforeGloss:before?(before.content==='none'?0:num(Number(before.opacity))):null,\n          reduced:matchMedia('(prefers-reduced-motion: reduce)').matches,animations:el?el.getAnimations().length:null,down:ev(w.down),move:ev(w.move),up:ev(w.up)};\n        },{x:pressAt?.x??null,y:pressAt?.y??null});console.log('HARK_A4_WIDE_OBS '+JSON.stringify({engine,theme,step,...q}));}catch{}};\n      try{\n        const target=inline?p.locator('.dashboard-container .notice-card'):p.locator('dialog[open] .notice-stack-card-0');"],["        const toast=p.locator('.toast.toast-show .toast-close button').first();","        wideStep='title';const toast=p.locator('.toast.toast-show .toast-close button').first();"],["        const pressAt={x:titleBounds.x+titleBounds.width*.55,y:titleBounds.y+titleBounds.height*.55};\n        await p.mouse.move(pressAt.x,pressAt.y);","        pressAt={x:titleBounds.x+titleBounds.width*.55,y:titleBounds.y+titleBounds.height*.55};\n        await target.evaluate(el=>{\n          const w=window.__harkWideNative={down:null,move:null,up:null};\n          const rec=e=>{const b=el.getBoundingClientRect();return {trusted:e.isTrusted,mouse:e.pointerType==='mouse',xy:[e.clientX,e.clientY],bounds:[b.x,b.y,b.width,b.height]}};\n          el.addEventListener('pointerdown',e=>{w.down=rec(e)},{capture:true,once:true});\n          window.addEventListener('pointermove',e=>{if(w.down)w.move=rec(e)},{capture:true});\n          window.addEventListener('pointerup',e=>{if(w.down)w.up=rec(e)},{capture:true,once:true});\n        });\n        const peer=()=>target.evaluate(el=>{const peer=el.closest('.notice-stack--tactile').querySelector('.notice-stack-card-1'),s=getComputedStyle(peer);return [peer.offsetWidth,peer.offsetHeight,s.transform,s.zIndex]});\n        const peerIdle=await peer();\n        wideStep='hover';await p.mouse.move(pressAt.x,pressAt.y);"],["        let pressed;\n        await p.mouse.down();","        let pressed;wideStep='held';await p.mouse.down();"],["            if(!el?.hasAttribute('data-notice-pressed'))return false;\n            const c=getComputedStyle(el), m=new DOMMatrixReadOnly(c.transform), scale=Math.hypot(m.m11,m.m12,m.m13);\n            const light=getComputedStyle(el,'::before');\n            return !m.is2D&&Math.max(Math.abs(m.m13),Math.abs(m.m23))>.002&&m.m42>0&&m.m42<4&&scale>.96&&scale<.995\n              &&(light.content==='none'||Number(light.opacity)<.05)&&\n              {w:el.offsetWidth,h:el.offsetHeight,m13:m.m13,m23:m.m23,gloss:Number(light.opacity)};","            if(!el?.hasAttribute('data-notice-pressed')||!el.hasAttribute('data-notice-press-optics'))return false;\n            const c=getComputedStyle(el), m=new DOMMatrixReadOnly(c.transform), scale=Math.hypot(m.m11,m.m12,m.m13);\n            const light=getComputedStyle(el,'::before'),after=getComputedStyle(el,'::after');\n            const extra=axis=>c.boxSizing==='border-box'?0:axis.reduce((n,k)=>n+parseFloat(c[k]),0),bw=parseFloat(c.width)+extra(['paddingLeft','paddingRight','borderLeftWidth','borderRightWidth']),bh=parseFloat(c.height)+extra(['paddingTop','paddingBottom','borderTopWidth','borderBottomWidth']),o=c.transformOrigin.trim().split(/\\s+/).slice(0,2).map((q,i)=>q.endsWith('%')?parseFloat(q)*(i?bh:bw)/100:parseFloat(q));\n            return !m.is2D&&Math.max(Math.abs(m.m13),Math.abs(m.m23))>.002&&m.m42>0&&m.m42<4&&Math.abs(scale-1.028)<.004\n              &&Math.abs(m.m41)<.01&&Math.abs(m.m42-2)<.01&&c.getPropertyValue('--hark-notice-press-away-x').trim()===''&&Math.abs(o[0]-bw*.5)<.06&&Math.abs(o[1]-bh*.5)<.06\n              &&(light.content==='none'||Number(light.opacity)<.05)&&after.backgroundImage.includes('radial-gradient')&&/rgba\\(210,\\s*238,\\s*255,\\s*0?\\.18\\)/.test(after.backgroundImage)&&\n              {w:el.offsetWidth,h:el.offsetHeight,m13:m.m13,m23:m.m23,scale,rx:parseFloat(c.getPropertyValue('--notice-press-rx')),ry:parseFloat(c.getPropertyValue('--notice-press-ry')),gloss:Number(light.opacity)};"],["          pressed=await proof.jsonValue();\n          await p.mouse.move(pressAt.x-28,pressAt.y-18,{steps:6});\n        } finally {await p.mouse.up();}","          pressed=await proof.jsonValue();\n          const down=await p.evaluate(()=>window.__harkWideNative.down);\n          assert(down?.trusted&&down.mouse&&down.bounds.length===4,'exact trusted wide press target');const [l,t,w,h]=down.bounds,clamp=v=>Math.max(-1,Math.min(1,v));\n          const expected=(x,y)=>[-clamp((y-t)/h*2-1)*7,clamp((x-l)/w*2-1)*7];\n          const [rx,ry]=expected(...down.xy);assert(Math.abs(pressed.rx-rx)<.08&&Math.abs(pressed.ry-ry)<.08,'approved normalized wide press angle');assert.deepEqual(await peer(),peerIdle,'wide peer unchanged during press');await reportWide('held-pass');\n          wideStep='follow';await p.mouse.move(pressAt.x-28,pressAt.y-18,{steps:6});\n          const [frx,fry]=expected(pressAt.x-28,pressAt.y-18);\n          await p.waitForFunction(({rx,ry})=>{const el=document.querySelector('dialog[open] .notice-stack-card-0');if(!el?.hasAttribute('data-notice-press-optics'))return false;const c=getComputedStyle(el),m=new DOMMatrixReadOnly(c.transform),g=getComputedStyle(el,'::after');return !m.is2D&&Math.max(Math.abs(m.m13),Math.abs(m.m23))>.002&&Math.abs(Math.hypot(m.m11,m.m12,m.m13)-1.028)<.004&&Math.abs(m.m41)<.01&&Math.abs(m.m42-2)<.01&&Math.abs(parseFloat(c.getPropertyValue('--notice-press-rx'))-rx)<.08&&Math.abs(parseFloat(c.getPropertyValue('--notice-press-ry'))-ry)<.08&&/rgba\\(210,\\s*238,\\s*255,\\s*0?\\.18\\)/.test(g.backgroundImage);},{rx:frx,ry:fry},{timeout:2500});\n          assert.deepEqual(await peer(),peerIdle,'wide peer unchanged during follow');await reportWide('follow-pass');\n        } catch(error){await reportWide(wideStep);wideLogged=true;throw error;} finally {await p.mouse.up();}\n        wideStep='release';await p.waitForFunction(()=>{const el=document.querySelector('dialog[open] .notice-stack-card-0');return !!el&&!el.hasAttribute('data-notice-press-optics')&&!el.hasAttribute('data-notice-pressed')&&!el.hasAttribute('data-notice-releasing');},undefined,{timeout:2500});\n        const up=await p.evaluate(()=>window.__harkWideNative.up);assert(up?.trusted&&up.mouse,'trusted wide release');await reportWide('release-pass');"],["        await p.emulateMedia({reducedMotion:'reduce'});","        wideStep='reduced';await p.emulateMedia({reducedMotion:'reduce'});"],["          if(!e||Number(o)>.02)return false;","          if(!e||Number(o)>.02||e.hasAttribute('data-notice-press-optics')||e.hasAttribute('data-notice-releasing'))return false;"],["        if(inline){\n          await target.locator('.btn-notice').nth(1).click();","        await reportWide('reduced-pass');\n        if(inline){\n          await target.locator('.btn-notice').nth(1).click();"],["      }finally{await ctx.close();}","      }catch(error){if(!wideLogged)await reportWide(wideStep);throw error;}finally{await ctx.close();}"]]
 for old,new in wide_rows:
  req(section.count(old)==1);section=section.replace(old,new,1)
 (proof/script).write_text(whole[:start]+section+whole[end:])
 print('EZ_A4_WIDE_ADAPT pass native_title_target=1 old_compression_replaced=1 approved_scale_angle_glow=1 original_layout_drag_reduced=1 no_values=1',flush=True)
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
 # New independent natural-time lane uses the same exact existing private
 # fixture, with one read-only observer opt-in. No old product tests removed.
 accum='ez-snowcap-native-b6-r1.cjs'
 shutil.copyfile(b.W/'control'/'ci'/accum,proof/accum)
 patch(script,[
  ("const { fixtureEntrySearch, fixtureInitialTheme, fixtureLeadCard, fixtureInline, fixtureEditorial, fixtureArticleLong, ...browserOptions } = opts;","const { fixtureEntrySearch, fixtureInitialTheme, fixtureLeadCard, fixtureInline, fixtureEditorial, fixtureArticleLong, fixtureAccumulationObserver, ...browserOptions } = opts;",1),
  ("  if (fixtureInitialTheme) await ctx.addInitScript(theme=>localStorage.setItem('theme',theme),fixtureInitialTheme);","  if (fixtureAccumulationObserver) await ctx.addInitScript(require('./ez-snowcap-native-b6-r1.cjs').install);\n  if (fixtureInitialTheme) await ctx.addInitScript(theme=>localStorage.setItem('theme',theme),fixtureInitialTheme);",1),
  ("  const br=await launch.launch();\n  try{","  const br=await launch.launch();\n  try{\n   if(process.env.HARK_ACCUM_ONLY==='1'){await require('./ez-snowcap-native-b6-r1.cjs').run(br,site.base,engine,open,winterDiag,paperGeometrySettled);continue;}",1)
 ])
 patch('hark-winter-diagnostics.cjs',[("'popup_scope','popup_scroll','done'","'popup_scope','popup_scroll','accumulation','done'",1)])
 for n in (script,inspect,'hark-winter-diagnostics.cjs',accum):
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
def project_wide(lines):
 rows=[json.loads(l.split(' ',1)[1]) for l in lines if l.startswith('HARK_A4_WIDE_OBS ')]
 req(len(rows)<=10 and len({(v['theme'],v['step']) for v in rows})==len(rows))
 fields={'engine','theme','step','target','title','box','titleBox','visible','hit','pressed','optics','release','is2D','scale','depth','m41','m42','rx','ry','glow','beforeGloss','reduced','animations','down','move','up'}
 steps={'target','title','hover','held','follow','release','reduced','held-pass','follow-pass','release-pass','reduced-pass'}
 def n(v):return v is None or type(v) in (int,float) and math.isfinite(v) and abs(v)<=10000
 def vector(v,k):return v is None or type(v)is list and len(v)==k and all(n(x) for x in v)
 for q in rows:
  req(set(q)==fields and q['engine']==engine and q['theme'] in ('light','dark') and q['step'] in steps)
  req(all(type(q[k]) is bool for k in ('target','title','visible','pressed','optics','release','glow','reduced')) and all(q[k] is None or type(q[k]) is bool for k in ('hit','is2D')))
  req(vector(q['box'],4) and vector(q['titleBox'],4) and all(n(q[k]) for k in ('scale','depth','m41','m42','rx','ry','beforeGloss','animations')))
  for k in ('down','move','up'):
   v=q[k];req(v is None or type(v) is dict and set(v)=={'trusted','mouse','xy','bounds'} and type(v['trusted']) is bool and type(v['mouse']) is bool and vector(v['xy'],2) and vector(v['bounds'],4))
  print('EZ_A4_WIDE_OBS '+b.canon(q)+' no_values=1',flush=True)
 return rows

def compare_pixels(lines,caps):
 # A4's immediately preceding strict, source-bound private captures. The
 # previous images are not rescaled or colour-converted; compare native RGB
 # samples at the exact same x/y coordinates. The old receipt must bind the
 # same engine, previous source, run, files, dimensions and per-file hash.
 x=read(b.cfg);z=read(extra);d=b.W/'before-evidence'
 key='ch' if engine=='chromium' else 'wk'
 req(d.is_dir() and not d.is_symlink() and b.git(d,'rev-parse','HEAD')==z['before_evidence_'+key] and not b.git(d,'status','--porcelain'))
 req(b.git(d,'rev-parse','HEAD:receipt.json')==z['before_receipt_'+key])
 r=json.loads((d/'receipt.json').read_text(),object_pairs_hook=b.unique)
 req(set(r)=={'engine','files','lane','run_id','source','strict_native'} and r['engine']==engine and r['lane']=='candidate' and r['run_id']==z['before_run'] and r['source']==x['previous_source'] and r['strict_native'] is True)
 names={f'{engine}-{w}-{t}-{k}.png' for w in (320,390,1440) for t in ('light','dark') for k in ('full','crop')}
 req(type(r['files']) is list and len(r['files'])==12 and {v['file'] for v in r['files']}==names)
 req({f.name for f in d.iterdir()}==names|{'receipt.json','.git'})
 def dims(q):
  req(q[:8]==b'\x89PNG\r\n\x1a\n' and q[12:16]==b'IHDR')
  return struct.unpack('>II',q[16:24])
 for v in r['files']:
  req(set(v)=={'bytes','file','height','sha256','width'} and type(v['bytes'])is int and 24<v['bytes']<=8388608 and re.fullmatch('[a-f0-9]{64}',v['sha256']))
  old=d/v['file'];new=caps/v['file'];req(old.is_file() and not old.is_symlink() and new.is_file() and not new.is_symlink())
  raw=old.read_bytes();req(len(raw)==v['bytes'] and b.h(raw)==v['sha256'] and dims(raw)==(v['width'],v['height']) and dims(new.read_bytes())==dims(raw))
 def decode(path):
  raw=path.read_bytes();width,height=dims(raw);req(0<width<=1920 and 0<height<=1200)
  chunk=8;data=[];ihdr=None;ended=False
  while chunk+12<=len(raw):
   sz=struct.unpack('>I',raw[chunk:chunk+4])[0];req(sz<=8388608 and chunk+12+sz<=len(raw))
   k=raw[chunk+4:chunk+8];payload=raw[chunk+8:chunk+8+sz]
   req(zlib.crc32(k+payload)&0xffffffff==int.from_bytes(raw[chunk+8+sz:chunk+12+sz],'big'))
   chunk+=12+sz
   if k==b'IHDR':req(ihdr is None and sz==13);ihdr=struct.unpack('>IIBBBBB',payload)
   elif k==b'IDAT':data.append(payload)
   elif k==b'IEND':req(sz==0);ended=True;break
  req(ended and chunk==len(raw) and ihdr is not None and ihdr[:2]==(width,height) and ihdr[2]==8 and ihdr[3] in (2,6) and ihdr[4:]==(0,0,0) and data)
  stride=3 if ihdr[3]==2 else 4
  length=(width*stride+1)*height;obj=zlib.decompressobj();pixels=obj.decompress(b''.join(data),length+1)
  req(len(pixels)==length and obj.eof and not obj.unconsumed_tail and not obj.unused_data)
  rows=[];prev=bytearray(width*stride)
  def paeth(a,b,c):
   p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c)
   return a if pa<=pb and pa<=pc else b if pb<=pc else c
  for y in range(height):
   offset=y*(width*stride+1);kind=pixels[offset];row=bytearray(pixels[offset+1:offset+1+width*stride])
   req(kind<=4)
   if kind:
    for i in range(len(row)):
     a=row[i-stride] if i>=stride else 0;b0=prev[i];c=prev[i-stride] if i>=stride else 0
     predict=a if kind==1 else b0 if kind==2 else (a+b0)//2 if kind==3 else paeth(a,b0,c)
     row[i]=(row[i]+predict)&255
   rows.append(row);prev=row
  def rgb(x,y):
   req(0<=x<width and 0<=y<height)
   i=x*stride
   if stride==4:req(rows[y][i+3]==255)
   return rows[y][i:i+3]
  return rgb
 geom=[json.loads(line.split(' ',1)[1]) for line in lines if line.startswith('HARK_A2_PREASSERT ')]
 bases={320:(95,[86.5,9],278),390:(95,[89.5,9],348),1440:(111,[104,12],1182)}
 def summary(seq):
  req(bool(seq));return {'mean':sum(seq)/len(seq),'p95':sorted(seq)[math.ceil(.95*len(seq))-1],'max':max(seq)}
 for w in (320,390,1440):
  for theme in ('light','dark'):
   ay,cap,sw=bases[w]
   chosen=[v for v in geom if v['width']==w and v['theme']==theme and v['anchorY']==ay and v['cap']==cap and v['sceneW']==sw]
   req(bool(chosen))
   # The preliminary same-card contact rows may repeat. Their x extents and
   # cap/card coordinates must agree, so no selecting the best-looking row.
   q=chosen[0]
   left=q['points'][0]['bankCenterX']-.15*sw
   col_start=math.ceil(left+.17*sw)
   col_end=math.floor(left+.84*sw)
   occupied=[(i['rect'][0]-4,i['rect'][2]+4) for i in q['points']]
   for another in chosen:
    req(all(abs(a['rect'][0]-c['rect'][0])<=.15 and abs(a['rect'][2]-c['rect'][2])<=.15 for a,c in zip(another['points'],q['points'])))
   columns=[i for i in range(col_start,col_end+1) if 0<=i<w and not any(lo<=i<=hi for lo,hi in occupied)]
   req(len(columns)>=32)
   name=f'{engine}-{w}-{theme}-full.png';old=decode(d/name);new=decode(caps/name)
   # Boundary samples are predetermined: card top, and separate lower seam
   # produced by the unchanged front-bank bottom closure y=19.6/22.
   boundaries={'card':math.floor(ay),'lower_bank':math.floor(cap[0]+cap[1]*19.6/22)}
   for k,y in boundaries.items():
    before=[];after=[]
    # Full symmetric 3 adjacent pairs around each boundary, all eligible
    # interior columns. No slope samples, smoothing, best-of, or discard.
    for col in columns:
     for row in range(y-1,y+2):
      before.append(max(abs(u-v) for u,v in zip(old(col,row-1),old(col,row))))
      after.append(max(abs(u-v) for u,v in zip(new(col,row-1),new(col,row))))
    m=summary(before);n=summary(after)
    report={'engine':engine,'width':w,'theme':theme,'boundary':k,'row':y,'columns':len(columns),'pairs':len(before),'before':m,'after':n,'delta':{k:n[k]-m[k] for k in m}}
    print('EZ_BANK_PIXEL_STEP '+b.canon(report)+' diagnostic_only=1 no_values=1',flush=True)
 print('EZ_BANK_PIXEL_COMPARE pass baseline_receipt_exact=1 raw_1to1=1 pairs=12 observation_only=1 no_values=1',flush=True)

def native():
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 for p in (b.wire,proof,b.P/'ez-faq-playwright'):req(p.is_dir() and not p.is_symlink() and ',' not in str(p))
 io=b.P/'ez-season-io';io.mkdir(mode=0o700)
 for n in ('dist','proof','ez-faq-playwright','captures','diagnostic','accumulation'):(io/n).mkdir()
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 for k,v in {'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','CI':'true','GITHUB_ACTIONS':'true','RUNNER_TEMP':'/hark-run','NOTICE_ONLINE':'0','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','HARK_PARITY_ENGINE':engine,'NOTICE_DEPLOY_WORKFLOW':'/hark-run/proof/notice-fixture.readonly','WINTER_MATRIX_VERSION':'candidate','SEASON_COMPARE_CAPTURES':'/hark-run/captures','HARK_WINTER_DIAGNOSTIC_FILE':'/hark-run/diagnostic/result.txt'}.items():cmd+=['--env',k+'='+v]
 for src,dst,readonly in [(io,'/hark-run',True),(io/'captures','/hark-run/captures',False),(io/'diagnostic','/hark-run/diagnostic',False),(io/'accumulation','/hark-run/accumulation',False),(b.wire,'/hark-run/dist',True),(proof,'/hark-run/proof',True),(b.P/'ez-faq-playwright','/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)]:
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if readonly else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL','1000','/hark/node','/hark-run/proof/smoke-hark-winter-composition.cjs']
 log=b.P/'ez-season-native.log'
 with log.open('xb') as f:os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=1050).returncode
 req(log.stat().st_size<=8388608)
 lines=log.read_text(errors='replace').splitlines()
 seen=project_preassert(lines)
 stars=project_star(lines)
 wide=project_wide(lines)
 # Preserve native exit and require exact original count of geometry cases.
 tags={'wide':'[HARK 1920 LEGACY NOTICE PHYSICAL PRESS PASS]','star':'[HARK STAR SNOW INDEPENDENCE PASS]','reservation':'HARK_A2_RESERVATION_ISOLATION ','composition':'[HARK WINTER COMPOSITION PASS]','preceding':'[HARK WINTER PRECEDING CARD PASS]','payload':'[HARK PAPER WEBP PASS]','theme':'[HARK PAPER THEME CONTROL PASS]','breakpoints':'[HARK PAPER BREAKPOINT PASS]'}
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
 req(rc==0 and counts=={'wide':2,'star':4,'reservation':1,'composition':22,'preceding':4,'payload':2,'theme':2,'breakpoints':1} and len(observations)==22 and all(clear) and len(stars)==4 and not any(v['bad'] for v in stars) and {(v['theme'],v['step']) for v in wide}=={(t,k) for t in ('light','dark') for k in ('held-pass','follow-pass','release-pass','reduced-pass')})
 caps=io/'captures'; names={f'{engine}-{w}-{t}-{k}.png' for w in (320,390,1440) for t in ('light','dark') for k in ('full','crop')}
 req({p.name for p in caps.iterdir()}==names)
 for f in caps.iterdir():
  req(f.is_file() and not f.is_symlink() and 24<f.stat().st_size<=8388608)
  raw=f.read_bytes()[:24];req(raw[:8]==b'\x89PNG\r\n\x1a\n')
  width,height=int.from_bytes(raw[16:20],'big'),int.from_bytes(raw[20:24],'big')
  vw=int(f.name.split('-')[1]);vh=700 if vw==320 else 844 if vw==390 else 900
  req((width,height)==(vw,vh) if f.name.endswith('-full.png') else 0<width<=vw and 0<height<=vh)
 compare_pixels(lines,caps)
 print('EZ_SEASON_CAPTURES pass originals=6 crops=6 local_only=1 no_values=1',flush=True)
 print('EZ_SEASON_NATIVE pass original_witness_exit0=1 candidate_local_bytes=1 role='+lane+' engine='+engine+' production=0',flush=True)
 native_accum(cmd,io)
def accum_dims(q):
 req(q[:8]==b'\x89PNG\r\n\x1a\n' and q[12:16]==b'IHDR')
 return struct.unpack('>II',q[16:24])

def accum_decode(path):
 raw=path.read_bytes();width,height=accum_dims(raw);req(0<width<=1920 and 0<height<=1200)
 chunk=8;data=[];ihdr=None;ended=False
 while chunk+12<=len(raw):
  sz=struct.unpack('>I',raw[chunk:chunk+4])[0];req(sz<=8388608 and chunk+12+sz<=len(raw))
  k=raw[chunk+4:chunk+8];payload=raw[chunk+8:chunk+8+sz]
  req(zlib.crc32(k+payload)&0xffffffff==int.from_bytes(raw[chunk+8+sz:chunk+12+sz],'big'))
  chunk+=12+sz
  if k==b'IHDR':req(ihdr is None and sz==13);ihdr=struct.unpack('>IIBBBBB',payload)
  elif k==b'IDAT':data.append(payload)
  elif k==b'IEND':req(sz==0);ended=True;break
 req(ended and chunk==len(raw) and ihdr is not None and ihdr[:2]==(width,height) and ihdr[2]==8 and ihdr[3] in (2,6) and ihdr[4:]==(0,0,0) and data)
 stride=3 if ihdr[3]==2 else 4
 length=(width*stride+1)*height;obj=zlib.decompressobj();pixels=obj.decompress(b''.join(data),length+1)
 req(len(pixels)==length and obj.eof and not obj.unconsumed_tail and not obj.unused_data)
 rows=[];prev=bytearray(width*stride)
 def paeth(a,b,c):
  p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c)
  return a if pa<=pb and pa<=pc else b if pb<=pc else c
 for y in range(height):
  offset=y*(width*stride+1);kind=pixels[offset];row=bytearray(pixels[offset+1:offset+1+width*stride])
  req(kind<=4)
  if kind:
   for i in range(len(row)):
    a=row[i-stride] if i>=stride else 0;b0=prev[i];c=prev[i-stride] if i>=stride else 0
    predict=a if kind==1 else b0 if kind==2 else (a+b0)//2 if kind==3 else paeth(a,b0,c)
    row[i]=(row[i]+predict)&255
  rows.append(row);prev=row
 def rgb(x,y):
  req(0<=x<width and 0<=y<height)
  i=x*stride
  if stride==4:req(rows[y][i+3]==255)
  return rows[y][i:i+3]
 return rgb


def project_accum_layout(lines):
 rows=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_LAYOUT_CHECK ')]
 ids=('card','bank','cabin','tree','sleigh','snowman','accumulation','upper','lower','anchor','board','cardParent')
 phases={'thin','growing','shedding','rest','full','static'}
 tags={'entry_settled','initial_middle','initial_full','full_negative','full_thin','full_regrowth'}
 def n(v,lo=-1000000,hi=1000000):return type(v)in (int,float) and math.isfinite(v) and lo<=v<=hi
 def vec(v,k):return type(v)is list and len(v)==k and all(n(x) for x in v)
 def frame(v):
  req(set(v)=={'width','height','theme','time','phase','paused','visibility','hidden','thickness','alpha','scrollY','routeEnter','themeSwitch','nodes'})
  req(v['width'] in (390,1440) and v['height']==(844 if v['width']==390 else 900) and v['theme'] in ('light','dark') and v['phase'] in phases and v['paused'] in ('true','false') and v['visibility'] in ('visible','hidden','prerender'))
  req(n(v['time'],0,1000000) and n(v['scrollY']) and n(v['thickness'],0,10) and n(v['alpha'],0,1) and all(type(v[k])is bool for k in ('hidden','routeEnter','themeSwitch')))
  req(set(v['nodes'])==set(ids))
  for k,q in v['nodes'].items():
   if q is None: continue
   req(set(q)=={'rect','relative','matrix','translate','scale','identity','opacity','enterClass','running','animations'} and vec(q['rect'],4) and vec(q['relative'],4))
   req(q['matrix'] is None or (type(q['matrix'])is list and len(q['matrix'])==6 and all(x is None or n(x) for x in q['matrix'])))
   req(all(type(q[name])is list and len(q[name])<=3 and all(x is None or n(x) for x in q[name]) for name in ('translate','scale')) and n(q['opacity'],0,1) and type(q['enterClass'])is bool)
   req(q['identity'] in (('cabin','tree','sleigh','snowman','unknown') if k in ids[2:6] else (k,)))
   req(type(q['running'])is int and 0<=q['running']<=8 and type(q['animations'])is list and len(q['animations'])<=8)
   for a in q['animations']:req(set(a)=={'play','time','duration'} and a['play'] in ('idle','running','paused','finished','pending') and (a['time'] is None or n(a['time'])) and (a['duration'] is None or n(a['duration'],0,1000000)))
 entries=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_ENTRY_FRAME ')]
 req(len(entries)<=4 and len({(e['frame']['width'],e['frame']['theme']) for e in entries})==len(entries))
 for e in entries:
  req(set(e)=={'engine','frame'} and e['engine']==engine);frame(e['frame'])
  print('EZ_SNOWCAP_ENTRY_FRAME '+b.canon(e)+' observation_only=1 no_values=1',flush=True)
 req(len(rows)<=24 and len({(q['from']['width'],q['from']['theme'],q['tag']) for q in rows})==len(rows))
 for q in rows:
  req(set(q)=={'engine','tag','from','to','delta','originalThresholdPass'} and q['engine']==engine and q['tag'] in tags and type(q['originalThresholdPass'])is bool)
  a,c=q['from'],q['to'];frame(a);frame(c)
  if q['tag']=='entry_settled':req(any(e['frame']==a for e in entries))
  req(a['width']==c['width'] and a['theme']==c['theme'] and a['height']==c['height'] and c['time']>=a['time'] and set(q['delta'])==set(ids))
  maxabs=0;maxrel=0;known=True
  for k,d in q['delta'].items():
   x,y=a['nodes'][k],c['nodes'][k]
   if x is None or y is None:
    req(d is None)
    if k in ids[:6]:known=False
    continue
   req(set(d)=={'absolute','relative'} and vec(d['absolute'],4) and vec(d['relative'],4))
   req(all(abs(v-(t-s))<1e-6 for v,t,s in zip(d['absolute'],y['rect'],x['rect'])))
   req(all(abs(v-(t-s))<1e-6 for v,t,s in zip(d['relative'],y['relative'],x['relative'])))
   if k in ids[:6]:
    maxabs=max(maxabs,max(map(abs,d['absolute'])));maxrel=max(maxrel,max(map(abs,d['relative'])))
  req(q['originalThresholdPass']==(known and maxabs<=.25))
  q['originalMaxAbsolute']=maxabs if known else None;q['maxRelative']=maxrel if known else None
  print('EZ_SNOWCAP_LAYOUT_CHECK '+b.canon(q)+(' entrance_observation=1' if q['tag']=='entry_settled' else '')+' observation_only=1 no_values=1',flush=True)
  if q['tag']=='entry_settled':req(not c['routeEnter'] and not c['themeSwitch'] and c['nodes']['card']['running']==0 and c['nodes']['board']['running']==0)
 return len(rows)

def project_accum_readiness_scroll(lines):
 def finite(v,lo=-1000000,hi=1000000):return type(v)in (int,float) and math.isfinite(v) and lo<=v<=hi
 def vec(v,n):return type(v)is list and len(v)==n and all(finite(x) for x in v)
 def mount(v):
  req(v is None or (set(v)=={'phase','level','time'} and v['phase'] in ('thin','growing','shedding','rest','full','static') and finite(v['level'],-10,20) and finite(v['time'],0,1000000)))
 misses=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_READINESS ')]
 fills=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_READINESS_RESOLVE ')]
 req(len(misses)<=4 and len(fills)<=len(misses) and len({(q['width'],q['theme']) for q in misses})==len(misses))
 for q in misses:
  req(set(q)=={'engine','width','theme','stage','time','ready','roots','caps','mount'} and q['engine']==engine and q['stage']=='missing' and q['width'] in (390,1440) and q['theme'] in ('light','dark') and finite(q['time'],0,1000000))
  req(set(q['ready'])=={'r','e','card','bank','upper','alpha','transform'} and all(type(v)is bool for v in q['ready'].values()) and not all(q['ready'].values()))
  req(all(type(q[k])is int and 0<=q[k]<=32 for k in ('roots','caps')));mount(q['mount'])
  print('EZ_SNOWCAP_READINESS '+b.canon(q)+' observation_only=1 no_values=1',flush=True)
 for q in fills:
  req(set(q)=={'engine','width','theme','elapsed','ready','time','mount'} and q['engine']==engine=='chromium' and type(q['ready'])is bool and finite(q['elapsed'],0,1000000) and (q['time'] is None or finite(q['time'],0,1000000)))
  pair=[m for m in misses if (q['width'],q['theme'])==(m['width'],m['theme'])];req(len(pair)==1)
  mount(q['mount']);req(q['mount']==pair[0]['mount'])
  print('EZ_SNOWCAP_READINESS_RESOLVE '+b.canon(q)+' observation_only=1 no_values=1',flush=True)
 scroll=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_SCROLL ')]
 names=['before','outside','frozen','returned'];req(len(scroll)<=4 and [q['stage'] for q in scroll]==names[:len(scroll)])
 for q in scroll:
  req(set(q)=={'engine','mode','stage','time','offsets','target','cap','paused','visibility','height'} and q['engine']==engine and q['mode']==('actual-scroll-into-view' if engine=='webkit' else 'native-wheel'))
  req(finite(q['time'],0,1000000) and q['height']==844 and vec(q['target'],4) and vec(q['cap'],4) and type(q['offsets'])is list and 0<len(q['offsets'])<=12 and all(vec(v,2) for v in q['offsets']) and q['paused'] in ('true','false') and q['visibility'] in ('visible','hidden','prerender'))
  if q['stage'] in ('outside','frozen'):req((q['cap'][1]+q['cap'][3]<=0 or q['cap'][1]>=q['height']) and q['paused']=='true')
  if q['stage']=='returned':req(q['paused']=='false' and all(abs(v-w)<=2 for a,c in zip(q['offsets'],scroll[0]['offsets']) for v,w in zip(a,c)))
  print('EZ_SNOWCAP_SCROLL '+b.canon(q)+' observation_only=1 no_values=1',flush=True)
 return len(scroll)

def project_strict_route_missing(lines):
 rows=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_STRICT_ROUTE_MISSING ')]
 resolved=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_STRICT_ROUTE_READY ')]
 req(len(rows)<=4 and len(resolved)<=len(rows) and len({(q['width'],q['theme']) for q in rows})==len(rows) and len({(q['width'],q['theme']) for q in resolved})==len(resolved))
 def finite(x,lo,hi):return type(x)in (int,float) and math.isfinite(x) and lo<=x<=hi
 def mount(v):req(v is None or (set(v)=={'phase','level','time'} and v['phase'] in ('thin','growing','shedding','rest','full','static') and finite(v['level'],-10,20) and finite(v['time'],0,1000000)))
 def missing(v):
  req(set(v)=={'time','ready','roots','caps','mount'} and finite(v['time'],0,1000000))
  req(set(v['ready'])=={'r','e','card','bank','upper','alpha','transform'} and all(type(x)is bool for x in v['ready'].values()) and not all(v['ready'].values()) and all(type(v[k])is int and 0<=v[k]<=32 for k in ('roots','caps')))
  mount(v['mount'])
 def remount(v):
  req(type(v)is list and len(v)<=8)
  for x in v:mount(x);req(x is not None and x['phase']=='static')
 for q in rows:
  req(set(q)=={'engine','width','theme','time','ready','roots','caps','mount','last','remount'} and q['engine']==engine and q['width'] in (390,1440) and q['theme'] in ('light','dark'))
  missing({k:q[k] for k in ('time','ready','roots','caps','mount')});mount(q['last']);remount(q['remount'])
  print('EZ_SNOWCAP_STRICT_ROUTE_MISSING '+b.canon(q)+' observation_only=1 no_values=1',flush=True)
 for q in resolved:
  req(set(q)=={'engine','width','theme','ready','time','missing','mount','remount'} and q['engine']==engine and q['width'] in (390,1440) and q['theme'] in ('light','dark') and type(q['ready'])is bool and (q['time'] is None or finite(q['time'],0,1000000)))
  mount(q['mount']);remount(q['remount'])
  if q['missing'] is not None:missing(q['missing'])
  pairs=[x for x in rows if (x['width'],x['theme'])==(q['width'],q['theme']) and x['mount']==q['mount'] and q['time'] is not None and x['time']<=q['time']]
  req(len(pairs)==1)
  print('EZ_SNOWCAP_STRICT_ROUTE_READY '+b.canon(q)+' observation_only=1 no_values=1',flush=True)

def project_strict_timing(lines):
 def finite(v,lo=-1000000,hi=1000000):return type(v)in (int,float) and math.isfinite(v) and lo<=v<=hi
 phases={'thin','growing','shedding','rest','full','static'}
 def optional(v,lo=-1000000,hi=1000000):return v is None or finite(v,lo,hi)
 rows=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_STRICT_SHED_WALL ')]
 req(len(rows)<=4 and len({(q['width'],q['theme']) for q in rows})==len(rows))
 for q in rows:
  req(set(q)=={'engine','width','theme','grow','response','shed','start','end','up','strict'} and q['engine']==engine and q['width'] in (390,1440) and q['theme'] in ('light','dark') and all(finite(q[k]) for k in ('grow','response','shed','start','end','up')))
  req(type(q['strict'])is bool and q['strict']==(0<=q['response']<=100 and 170<=q['shed']<=270) and abs(q['response']-(q['start']-q['up']))<1e-5 and abs(q['shed']-(q['end']-q['start']))<1e-5)
  print('EZ_SNOWCAP_STRICT_SHED_WALL '+b.canon(q)+' no_values=1',flush=True)
 timings=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_STRICT_SHED_TIMELINE ')]
 req(len(timings)<=4 and len({(q['width'],q['theme']) for q in timings})==len(timings))
 for q in timings:
  req(set(q)=={'engine','width','theme','rows'} and q['engine']==engine and q['width'] in (390,1440) and q['theme'] in ('light','dark') and type(q['rows'])is list and len(q['rows'])<=3)
  for a in q['rows']:
   req(set(a)=={'kind','time','timeline','count','phase','pending','play','startTime','currentTime','duration','thickness'} and a['kind'] in ('phase','ready','finished','ready_rejected','finished_rejected') and finite(a['time'],0,1000000) and type(a['count'])is int and 0<=a['count']<=8 and a['phase'] in phases|{None} and a['play'] in ('idle','running','paused','finished','pending',None) and (a['pending'] is None or type(a['pending'])is bool))
   req(all(optional(a[k]) for k in ('timeline','startTime','currentTime','duration')) and optional(a['thickness'],-1,10))
  print('EZ_SNOWCAP_STRICT_SHED_TIMELINE '+b.canon(q)+' observation_only=1 no_values=1',flush=True)

def native_accum(cmd,io):
 # The full original witness has already exited 0 at its existing 1000s
 # deadline. New real-time accumulation is a separate isolated second lane,
 # so added wall time cannot replace or loosen any earlier assertion.
 k=cmd.index('--entrypoint');base=cmd[:k];tail=cmd[k:]
 filtered=[];i=0
 while i<len(base):
  if base[i]=='--env' and (base[i+1].startswith('SEASON_COMPARE_CAPTURES=') or base[i+1].startswith('HARK_WINTER_DIAGNOSTIC_FILE=')):i+=2
  else:filtered.append(base[i]);i+=1
 tail=tail[:];tail[tail.index('1000')]='650'
 for key,value in {'HARK_ACCUM_ONLY':'1','HARK_ACCUM_CAPTURE':'/hark-run/accumulation','HARK_WINTER_DIAGNOSTIC_FILE':'/hark-run/diagnostic/accumulation.txt'}.items():filtered+=['--env',key+'='+value]
 log=b.P/'ez-snowcap-native.log'
 with log.open('xb') as f:
  os.fchmod(f.fileno(),0o600)
  try:rc=subprocess.run(filtered+tail,stdout=f,stderr=subprocess.STDOUT,timeout=680).returncode
  except subprocess.TimeoutExpired:rc=124
 req(log.stat().st_size<=8388608)
 lines=log.read_text(errors='replace').splitlines()
 layout_rows=project_accum_layout(lines)
 project_accum_readiness_scroll(lines)
 project_strict_timing(lines)
 project_strict_route_missing(lines)
 def numeric(v,lo,hi): return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi
 stages={'mount','readiness','settle','initial','middle','full','hit','negative','tap','shed','regrowth','offscreen','background','theme','reduced','route'}
 phases={'thin','growing','shedding','rest','full','static'}
 qs=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_NATIVE ')]
 fs=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_FAIL ')]
 req(len(qs)<=4 and len(fs)<=1 and len({(q['width'],q['theme']) for q in qs})==len(qs))
 if fs:
  v=fs[0]
  req(set(v)=={'engine','width','theme','step','code','exception','phase','level','thickness','alpha','paused','visible','phases','inputs'})
  req(v['engine']==engine and v['width'] in (390,1440) and v['theme'] in ('light','dark') and v['step'] in stages and v['exception'] in ('Error','TimeoutError','AssertionError','TypeError','ReferenceError','other'))
  reasons={'route_readiness','mount_readiness','offscreen_target','offscreen_scroll_observed','entrance_not_settled','layout_props_missing','layout_moved','layer_semantics','paint_path_set','paint_bounds','negative_pre_full','negative_unwanted_shed','protected_control_missing','offscreen_precondition','offscreen_pause','scroll_return','hidden_pause','theme_precondition','theme_control_missing','theme_reset','route_remount_static','reduced_static_thin','reduced_hit_missing','reduced_unwanted_shed','thin_mount','middle_shape','full_shape','full_phase_missing','grow_wall_time','paint_not_thickened','snow_hit_missing','trusted_pointer_missing','shed_timing','thin_no_return','hidden_precondition','clip_geometry','hidden_unavailable','unknown_exception'}|{v+'_deadline' for v in stages}
  req(v['code'] in reasons)
  req(v['phase'] is None or v['phase'] in phases)
  req(v['paused'] in (None,'true','false') and v['visible'] in (None,'visible','hidden','prerender'))
  for x in ('level','thickness','alpha'):req(v[x] is None or numeric(v[x],-10,20))
  req(type(v['phases']) is list and len(v['phases'])<=8)
  for r in v['phases']:req(set(r)=={'phase','level','time'} and r['phase'] in phases and numeric(r['level'],-10,20) and numeric(r['time'],0,1000000))
  req(type(v['inputs']) is list and len(v['inputs'])<=4)
  for r in v['inputs']:req(set(r)=={'kind','trusted','ptype','time','x','y'} and r['kind'] in ('pointerdown','pointerup','pointercancel') and type(r['trusted']) is bool and r['ptype'] in ('mouse','touch','pen','') and numeric(r['time'],0,1000000) and numeric(r['x'],-5000,5000) and numeric(r['y'],-5000,5000))
  print('EZ_SNOWCAP_FAILURE '+b.canon(v)+' no_values=1 production=0',flush=True)
 hidden=[json.loads(x.split(' ',1)[1]) for x in lines if x.startswith('HARK_ACCUM_BACKGROUND_UNAVAILABLE ')]
 req(len(hidden)<=1)
 for r in hidden:
  req(set(r)=={'hidden','visibility'} and type(r['hidden']) is bool and r['visibility'] in ('visible','hidden','prerender'))
  print('EZ_SNOWCAP_BACKGROUND_UNAVAILABLE '+b.canon(r)+' no_values=1 production=0',flush=True)
 keys={'engine','width','theme','grow_ms','response_ms','shed_ms','initialLevel','fullLevel','thinLevel','regrowthLevel','initialThickness','middleThickness','fullThickness','thinThickness','initialAlpha','middleAlpha','fullAlpha','thinAlpha','initialHeight','fullHeight','thinHeight','clip','negative','offscreen','background','themeProof','route','reduced','layoutSame','realTrusted'}
 for q in qs:
  req(set(q)==keys and q['engine']==engine and q['width'] in (390,1440) and q['theme'] in ('light','dark'))
  req(numeric(q['grow_ms'],20000,30000) and numeric(q['response_ms'],0,100) and numeric(q['shed_ms'],170,270))
  for k0 in ('initialLevel','fullLevel','thinLevel','regrowthLevel'):req(numeric(q[k0],-.02,1.02))
  for k0 in ('initialThickness','middleThickness','fullThickness','thinThickness'):req(numeric(q[k0],1.35,5.25))
  for k0 in ('initialAlpha','middleAlpha','fullAlpha','thinAlpha'):req(numeric(q[k0],.46,.80))
  for k0 in ('initialHeight','fullHeight','thinHeight'):req(numeric(q[k0],0,10))
  req(abs(q['fullThickness']-5.2)<=.04 and abs(q['thinThickness']-1.4)<=.08 and .60<=q['middleAlpha']<=.70 and q['fullHeight']>q['initialHeight']+1 and q['fullHeight']>q['thinHeight']+1 and q['regrowthLevel']>q['thinLevel']+.015)
  req(q['negative']==('trusted-touch-cdp' if engine=='chromium' and q['width']==390 else 'trusted-mouse') and q['layoutSame'] is True and q['realTrusted'] is True and q['route'] is True)
  off=q['offscreen'];bg=q['background']
  if q['width']==390 and q['theme']=='light':
   req(set(off)=={'before','pausedA','pausedB','after','actualOffscreen'} and off['actualOffscreen'] is True and all(numeric(off[k0],-.02,1.02) for k0 in ('before','pausedA','pausedB','after')) and abs(off['pausedA']-off['pausedB'])<=.007 and off['after']>off['pausedB']+.015)
  else:req(off is None)
  if q['width']==1440 and q['theme']=='light':
   req(set(bg)=={'pausedA','pausedB','after','actualHidden'} and bg['actualHidden'] is True and all(numeric(bg[k0],-.02,1.02) for k0 in ('pausedA','pausedB','after')) and abs(bg['pausedA']-bg['pausedB'])<=.007 and bg['after']>bg['pausedB']+.015)
  else:req(bg is None)
  th=q['themeProof'];req(set(th)=={'before','after','roundtrip'} and th['roundtrip'] is True and all(numeric(th[k0],-.02,1.02) for k0 in ('before','after')) and th['after']>=th['before']-.025)
  red=q['reduced'];req(set(red)=={'initial','final','static'} and red['static'] is True and all(numeric(red[k0],-.02,.02) for k0 in ('initial','final')))
  clip=q['clip'];req(set(clip)=={'x','y','width','height'} and all(type(v)is int for v in clip.values()) and clip['height']==15 and 40<=clip['width']<=q['width'] and 0<=clip['x']<=q['width']-clip['width'] and 0<=clip['y']<=200)
  print('EZ_SNOWCAP_NATIVE '+b.canon(q)+' no_values=1',flush=True)
 print('EZ_SNOWCAP_COUNTS rc='+str(rc)+' actual_rows='+str(len(qs))+' expected_rows=4 layout_observations='+str(layout_rows)+' no_values=1 production=0',flush=True)
 req(rc==0 and len(qs)==4 and layout_rows==24 and not fs and not hidden and {(q['width'],q['theme']) for q in qs}=={(w,t) for w in (390,1440) for t in ('light','dark')})
 captures=io/'accumulation'
 names={f'{engine}-{w}-{t}-{k0}.png' for w in (390,1440) for t in ('light','dark') for k0 in ('initial','middle','full','thin')}
 req({v.name for v in captures.iterdir()}==names)
 for q in qs:
  w,t=q['width'],q['theme'];c=q['clip'];images={}
  for k0 in ('initial','middle','full','thin'):
   f=captures/f'{engine}-{w}-{t}-{k0}.png';req(f.is_file() and not f.is_symlink() and 24<f.stat().st_size<=1048576)
   req(accum_dims(f.read_bytes())==(c['width'],15));images[k0]=accum_decode(f)
  # Separate 1:1 raw pixel observation of the actual cap band. Same clip
  # each phase; no choosing best pixels, no manufactured improvement gate.
  for first,second in [('initial','middle'),('middle','full'),('full','thin'),('initial','thin')]:
   values=[max(abs(a-b0) for a,b0 in zip(images[first](x,y),images[second](x,y))) for x in range(c['width']) for y in range(4,12)]
   report={'engine':engine,'width':w,'theme':t,'from':first,'to':second,'pixels':len(values),'changed_gt2':sum(i>2 for i in values),'mean':sum(values)/len(values),'p95':sorted(values)[math.ceil(.95*len(values))-1],'max':max(values)}
   print('EZ_SNOWCAP_REAL_PIXEL '+b.canon(report)+' observation_only=1 no_values=1',flush=True)
   if (first,second)==('full','thin'): req(any(values))
 print('EZ_SNOWCAP_NATIVE_PASS arms=4 wall_clock=1 trusted_tap=1 actual_offscreen=1 actual_hidden=1 no_values=1 production=0',flush=True)

def publish():
 # Called only after strict native exit and post-run remote match. Dedicated private checkout.
 x=read(b.cfg); z=read(extra); ev=b.W/'evidence';caps=b.P/'ez-season-io'/'captures'
 req(b.git(ev,'rev-parse','HEAD')==z['proof_ref'] and not b.git(ev,'status','--porcelain'))
 req(b.git(ev,'remote','get-url','origin').lower() in ('git@github.com:'+x['source_repository'].lower()+'.git','ssh://git@github.com/'+x['source_repository'].lower()+'.git'))
 run=os.environ['GITHUB_RUN_ID'];req(re.fullmatch(r'[0-9]+',run))
 branch='evidence/ez-snowcap-native-'+run+'-'+lane+'-'+engine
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
