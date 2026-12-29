"""Read-only legacy visual regression orchestration. Generic public control only."""
import base64,hashlib,json,os,re,shutil,subprocess,sys,tempfile,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
from collections import Counter
P=Path(os.environ['RUNNER_TEMP']); W=Path(os.environ['GITHUB_WORKSPACE'])
CONTROL=W/'control'; R=P/'legacy-visual-runtime'; INPUT=P/'legacy-visual-input.json'
MARKER='ci/ez-b13-topbar-dark-curves-20261229-r1.request'
LANE=os.environ['LEGACY_LANE']
LANES={'topbar'}
EXCLUDE={'Wxqq123/pass.php','theme/Wxqq123/password.php','theme/metron/img/tutorial.tar.gz','theme/metron/img/tutorial/img.zip'}
def req(ok):
 if not ok:raise RuntimeError('strict visual guard')
def h(raw):return hashlib.sha256(raw).hexdigest()
def dig(v,n):return type(v)is str and re.fullmatch('[a-f0-9]{'+str(n)+'}',v)
def unique(pairs):
 d={}
 for k,v in pairs:req(k not in d);d[k]=v
 return d
def put(path,x):
 req(not path.exists() and not path.is_symlink())
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'w') as f:json.dump(x,f,separators=(',',':'))
def read():return json.loads(INPUT.read_text(),object_pairs_hook=unique)
def git(p,*args,raw=False):
 r=subprocess.run(['git','-C',str(p),*args],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=False);req(r.returncode==0);return r.stdout if raw else r.stdout.decode().rstrip('\n')
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-b13-topbar-dark-curves-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-b13-topbar-dark-curves-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
 req(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo) and run_id>0 and trigger!=control)
 req(e['GITHUB_EVENT_NAME']=='push' and e['GITHUB_RUN_ATTEMPT']=='1' and e['GITHUB_SHA']==trigger and e['GITHUB_REF']==ref and e['GITHUB_WORKFLOW_REF']==repo+'/'+path+'@'+ref)
 req(e['RUNNER_ENVIRONMENT']=='github-hosted' and e['GITHUB_ACTOR'].lower()==owner and e['GITHUB_TRIGGERING_ACTOR'].lower()==owner)
 req(x['source_repository'].split('/')[0].lower()==owner and x['source_repository'].lower()!=repo.lower())
 req(ev['before']==control and ev['after']==trigger and ev['ref']==ref and ev['created'] is False and ev['forced'] is False and ev['deleted'] is False)
 req(ev['sender']['login'].lower()==owner and ev['repository']['full_name'].lower()==repo.lower() and len(ev['commits'])==1 and ev['commits'][0]['id']==trigger)
 event_commit=ev['commits'][0]
 if {'added','modified','removed'} <= event_commit.keys():req(event_commit['added']==[MARKER] and not event_commit['modified'] and not event_commit['removed'])
 token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 class NoAdmissionRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError()
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoAdmissionRedirect())
 def get(resource,params=None):
  url='https://api.github.com/repos/'+repo+resource
  if params:url+='?'+urllib.parse.urlencode(params)
  q=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-direct-admission'},method='GET')
  with op.open(q,timeout=12) as r:
   req(r.status==200);raw=r.read(2*1024*1024+1);req(len(raw)<=2*1024*1024);return json.loads(raw)
 def exact(r):
  req(r['id']==run_id and r['run_attempt']==1 and r['head_sha']==trigger and r['head_branch']==branch and r['event']=='push')
  req(r['path'] in (path,path+'@'+ref) and r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower())
  req(r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner and type(r['workflow_id']) is int and r['workflow_id']>0)
  req(r['status'] in ('queued','requested','pending','in_progress') and r['conclusion'] is None)
 for tries in range(6):
  try:
   r=get('/actions/runs/'+str(run_id));exact(r)
   z=get('/actions/runs',{'head_sha':trigger,'per_page':100});count=z['total_count'];runs=z['workflow_runs'];req(type(count) is int and 0<=count<=1 and len(runs)==count)
   if count==1:
    exact(runs[0]);req(runs[0]['workflow_id']==r['workflow_id']);wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['id']==r['workflow_id'] and wf['path']==path)
    if r['status']=='in_progress' and runs[0]['status']=='in_progress':
     print('EZ_DIRECT_RUN_ADMISSION pass attempt=1 exact_run=1 unique_head=1 owner=1 readonly=1',flush=True);return
  except urllib.error.HTTPError as ex:
   if ex.code not in (404,500,502,503,504):raise RuntimeError()
  except (TimeoutError,urllib.error.URLError):pass
  if tries<5:time.sleep(3*(tries+1))
 raise RuntimeError()

def prove_compiled_map(x):
 q=x['compiled_map_provenance'];req(isinstance(q,dict) and set(q)=={'run_id','control','trigger'})
 req(type(q['run_id']) is int and q['run_id']>0 and dig(q['control'],40) and dig(q['trigger'],40) and q['control']!=q['trigger'])
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 suffix='ez-b13-exact-compiled-map-20261229-r1'
 branch='ci/'+suffix;path='.github/workflows/'+suffix+'.yml';marker='ci/'+suffix+'.request';c=q['control'];t=q['trigger'];rid=q['run_id']
 class NoProvenanceRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError('provenance redirect')
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoProvenanceRedirect())
 def get(resource):
  u='https://api.github.com/repos/'+repo+resource
  a=urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-compiled-map-provenance'},method='GET')
  with op.open(a,timeout=12) as r:
   req(r.status==200);b=r.read(2097153);req(len(b)<=2097152);return json.loads(b)
 r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['run_attempt']==1 and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['path'] in (path,path+'@refs/heads/'+branch) and r['status']=='completed' and r['conclusion']=='success')
 req(r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower() and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner)
 a=get('/actions/runs?head_sha='+t+'&per_page=100')
 req(a['total_count']==1 and len(a['workflow_runs'])==1 and a['workflow_runs'][0]['id']==rid)
 wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['id']==r['workflow_id'] and wf['path']==path)
 z=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100')
 req(z['total_count']==3 and len(z['jobs'])==3 and {v['name']:v['conclusion'] for v in z['jobs']}=={'compile_a':'success','compile_b':'success','verdict':'success'} and all(v['status']=='completed' for v in z['jobs']))
 cmp=get('/compare/'+c+'...'+t);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==marker and cmp['files'][0]['status']=='added')
 commit=get('/git/commits/'+t);req([v['sha'] for v in commit['parents']]==[c])
 f=get('/contents/'+marker+'?ref='+t);req(base64.b64decode(f['content'])==b'run\n')
 print('EZ_B13_COMPILED_MAP_PROVENANCE exact=1 dual_success=1 unique_head=1 direct_marker=1 readonly=1 no_values=1',flush=True)
def admit():
 req(LANE in LANES)
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=unique)
 req(set(x)=={'source_repository','approved_control','approved_trigger','candidate_source','chain','union_numstat_sha256','before_topbar_doc','before_guide','proof_ref','historical_ref','previous_host','candidate_digests','before_topbar_doc_digests','before_guide_digests','compiled_map_provenance'})
 for k in ('approved_control','approved_trigger','candidate_source','before_topbar_doc','before_guide','proof_ref','historical_ref'):req(dig(x[k],40))
 req(re.fullmatch('[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',x['source_repository']) and re.fullmatch('[a-zA-Z0-9.-]+',x['previous_host']))
 req(dig(x['union_numstat_sha256'],64));req(type(x['chain'])is list and len(x['chain'])==14)
 req(set(x['chain'][0])=={'source'} and dig(x['chain'][0]['source'],40))
 for q in x['chain'][1:]:req(set(q)=={'source','numstat_sha256'} and dig(q['source'],40) and dig(q['numstat_sha256'],64))
 req(len(set(q['source'] for q in x['chain']))==14 and x['chain'][-1]['source']==x['candidate_source'])
 for k in ('candidate_digests','before_topbar_doc_digests','before_guide_digests'):
  z=x[k]
  if k!='candidate_digests' and z is None:continue
  req(set(z)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and all(dig(z[a],40 if a=='index1' else 64) for a in ('canonical','wire','index1','index2')))
  req(type(z['canonical_count'])is int and type(z['wire_count'])is int and z['canonical_count']-z['wire_count']==4)
  req((z['canonical_count'],z['wire_count']) in (((413,409),) if k=='candidate_digests' else ((412,408),(413,409))))
 req(x['before_guide']==x['before_topbar_doc'] and x['before_guide_digests']==x['before_topbar_doc_digests'])
 def mask(z):
  if isinstance(z,str):print('::add-mask::'+z,flush=True)
  elif isinstance(z,list):
   for a in z:mask(a)
  elif isinstance(z,dict):
   for a in z.values():mask(a)
 mask(x)
 ev=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
 admit_actual_run(x,ev)
 prove_compiled_map(x)
 c=x['approved_control'];t=x['approved_trigger'];req(git(CONTROL,'rev-parse','HEAD')==t and git(CONTROL,'show','-s','--format=%P',t)==c)
 req(git(CONTROL,'diff','--name-status','--no-renames',c,t)=='A\t'+MARKER)
 req(git(CONTROL,'show',t+':'+MARKER,raw=True)==b'run\n')
 put(INPUT,x)
 print('EZ_VISUAL_ADMIT strict=1 no_values=1 production=0',flush=True)
def checkout(p,ref):
 req(p.is_dir() and not p.is_symlink() and git(p,'rev-parse','HEAD')==ref and not git(p,'status','--porcelain'))
 r=subprocess.run(['git','-C',str(p),'config','--local','--get-regexp',r'^(core\.sshcommand|http\..*\.extraheader)$'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);req(r.returncode==1)
def files(root):
 req(root.is_dir() and not root.is_symlink())
 entries=list(root.rglob('*'));req(all(not p.is_symlink() and (p.is_dir() or p.is_file()) for p in entries))
 return {p.relative_to(root).as_posix():p for p in entries if p.is_file()}
def prove(x):
 src=W/'source';checkout(src,x['candidate_source']);q=x['chain'];base=q[0]['source'];prev=base
 for row in q[1:]:
  v=row['source'];req(git(src,'show','-s','--format=%P',v)==prev and git(src,'merge-base',prev,v)==prev)
  req(h(git(src,'diff','--numstat','--no-renames',prev,v).encode())==row['numstat_sha256']);prev=v
 union=git(src,'diff','--numstat','--no-renames',base,prev)
 req(len(union.splitlines())==12 and h(union.encode())==x['union_numstat_sha256'] and git(src,'rev-list','--count',base+'..'+prev)=='13')
 with tempfile.TemporaryDirectory(prefix='ez-visual-reverse-',dir=P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*a,payload=None):
   p=subprocess.run(['git','-C',str(src),*a],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(p.returncode==0);return p.stdout
  idx('read-tree',prev)
  for left,right in reversed(list(zip(q,q[1:]))):
   a,b=left['source'],right['source'];diff=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',a,b);req(bool(diff))
   idx('apply','--cached','--reverse','--check','-',payload=diff);idx('apply','--cached','--reverse','-',payload=diff);req(not idx('diff','--cached','--no-ext-diff','--exit-code',a))
 print('EZ_VISUAL_SOURCE_CHAIN exact_hops=13 union12=1 reverse=1',flush=True)
def build(source,dest,expected,candidate,ref,old_count=None):
 raw=P/'legacy-visual-raw';req(not raw.exists() and not dest.exists())
 env={'HOME':os.environ['HOME'],'PATH':os.environ['PATH'],'CI':'true','TZ':'UTC','LANG':'C.UTF-8'}
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 with (P/'legacy-visual-build-private.log').open('wb') as log:
  for cmd,timeout in [(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],480),(['npm','run','build','--','--outDir',str(raw)],420)]:
   req(subprocess.run(cmd,cwd=source,env=env,stdout=log,stderr=log,timeout=timeout).returncode==0)
 z=files(raw);req(len(z)==(413 if candidate else old_count) and EXCLUDE<=set(z) and 'index.html' in z)
 rows=[];allrows=[];tuts=0
 dest.mkdir(mode=0o700)
 for k,p in sorted(z.items()):
  bn=p.name.lower();data=p.read_bytes();sha=h(data);allrows.append([k,sha,len(data)])
  req(bn!='.env' and not bn.startswith('.env.') and (not bn.endswith('.php') or k in EXCLUDE))
  if k in EXCLUDE:continue
  req(not bn.endswith(('.zip','.rar','.7z','.tar.gz')))
  if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k):
   tuts+=1;req(data[:4]==b'RIFF' and data[8:12]==b'WEBP' and git(source,'show',ref+':public/'+k,raw=True)==data)
  out=dest/k;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,out);rows.append([k,sha,len(data)])
 req(tuts==107 and len(rows)==len(z)-4)
 idx=z['index.html'].read_bytes()
 serial=lambda r:h(json.dumps(r,ensure_ascii=True,separators=(',',':')).encode('ascii'))
 canonical=serial(allrows) if candidate else h(''.join(v+'  ./'+k+'\n' for k,v,_ in allrows).encode())
 result={'canonical':canonical,'wire':serial(rows),'index1':hashlib.sha1(idx).hexdigest(),'index2':h(idx),'canonical_count':len(z),'wire_count':len(rows)}
 if expected is not None:req(result==expected)
 if candidate:req(git(source,'show',ref+':public/seasonal-pointer-20261210-demo-overlap-r7.js',raw=True)==(dest/'seasonal-pointer-20261210-demo-overlap-r7.js').read_bytes())
 shutil.rmtree(raw)
 print('EZ_VISUAL_EXACT_BUILD candidate='+str(int(candidate))+' canonical='+str(len(z))+' wire='+str(len(rows))+' tutorial107=1 expected_digest_bound='+str(int(expected is not None)),flush=True)
 return result
def tree(p,ref):
 return dict((line.split('\t',1)[1],line.split('\t',1)[0]) for line in git(p,'ls-tree','-r',ref).splitlines())
def prepare():
 x=read();prove(x);key='before_guide' if LANE=='guide' else 'before_topbar_doc';before=x[key];src=W/'source';old=W/'before';hist=W/'historic';proof=W/'proof'
 for p,v in [(old,before),(hist,x['historical_ref']),(proof,x['proof_ref'])]:checkout(p,v)
 a,b=tree(old,before),tree(src,x['candidate_source']);diff=sum(a.get(k)!=b.get(k) for k in set(a)|set(b));req(1<=diff<=500)
 fixture=hist/'harness/notice-fixture.readonly';codec=proof/'harness/fixture-codec.yml'
 req(fixture.is_file() and not fixture.is_symlink() and h(fixture.read_bytes())=='1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3')
 req(codec.is_file() and not codec.is_symlink() and h(codec.read_bytes())=='c779d66fb800c835063a2cf46446da5746fe0113cf55f20ffdbb1e1dedfc5e4d')
 f=P/'notice-deploy-workflow.yml';req(not f.exists());shutil.copyfile(fixture,f);f.chmod(0o600)
 build(src,P/'shop-period-after',x['candidate_digests'],True,x['candidate_source'])
 old_result=build(old,P/'shop-period-before',x[key+'_digests'],False,before,412)
 put(P/'legacy-visual-old-proof.json',old_result)
 with Path(os.environ['GITHUB_OUTPUT']).open('a') as f:f.write('old_commitment='+h(json.dumps(old_result,sort_keys=True,separators=(',',':')).encode())+'\n')
 authored=None
 if LANE=='topbar':
  text=(src/'src/views/layout/MainBoard.vue').read_text()
  needle='rgba(var(--hark-top-tint-rgb), .062) calc(var(--hark-top-tint-safe) + 66px)'
  req(text.count(needle)==1);i=text.index(needle);a=text.rfind('linear-gradient(',0,i);b=text.find(';',i);req(a>=0 and b>i);authored=text[a:b].strip()
  expected=[('1','0'),('1','calc(var(--hark-top-tint-safe) + 4px)'),('.965','calc(var(--hark-top-tint-safe) + 12px)'),('.82','calc(var(--hark-top-tint-safe) + 22px)'),('.52','calc(var(--hark-top-tint-safe) + 40px)'),('.20','calc(var(--hark-top-tint-safe) + 57px)'),('.062','calc(var(--hark-top-tint-safe) + 66px)'),('0','calc(var(--hark-top-tint-safe) + 70px)'),('0','100%')]
  got=re.findall(r'rgba\(var\(--hark-top-tint-rgb\),\s*([.\d]+)\)\s*(0|100%|calc\(var\(--hark-top-tint-safe\) \+ \d+px\))',authored)
  req(got==expected and re.match(r'linear-gradient\(\s*to bottom\s*,',authored) and authored.endswith(')') and len(authored)<=2048)
 for p in (src,old,hist,proof):shutil.rmtree(p)
 R.mkdir(mode=0o700);(R/'ci').mkdir(mode=0o700)
 pick={'topbar':'hark-topbar','doc-chromium':'hark-doc-carousel','doc-webkit':'hark-doc-carousel','guide':'hark-notice-guide-accent'}[LANE]
 version='r4' if LANE.startswith('doc-') else 'r2'
 names=[pick+'-run-'+version+'.cjs',pick+'-oci-'+version+'.sh']
 mapping={'@@PREVIOUS_SOURCE@@':before,'@@CANDIDATE_SOURCE@@':x['candidate_source'],'@@PRIOR_FULL_SOURCE@@':before,'@@PREVIOUS_HOST@@':x['previous_host'],'@@HISTORICAL_FIXTURE_SHA256@@':'1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3'}
 for name in names:
  raw=(CONTROL/'ci/full-templates'/(name+'.template')).read_text()
  for k,v in mapping.items():raw=raw.replace(k,v)
  req(not re.search(r'@@[A-Z0-9_]+@@',raw))
  if name=='hark-topbar-run-r2.cjs':
   anchor="  assert(safeMax<=2,'candidate safe-area/meta mismatch '+safeMax);"
   req(raw.count(anchor)==1)
   raw=raw.replace(anchor,"  if(safeMax>2||boundaryMax>2||bandMax>2||m.stats.edgeMax>2)console.log('HARK_TOPBAR_THRESHOLD_DIAG '+JSON.stringify({safeMax,boundaryMax,bandMax,tail:m.stats.edgeMax}));\n"+anchor,1)
  if name=='hark-topbar-run-r2.cjs':
   for anchor,replacement in json.loads("[[\"async function capture(browser,base,engine,w,h,inset,theme,side){\",\"\\nfunction isolationMetric(m){\\n const band=m.pixels.filter(x=>x.n>=2&&x.jump!==null&&x.y<=m.geometry.edge+3);\\n assert(band.length>=m.geometry.edge-5,'forced band too sparsely sampled');\\n const bandMax=Math.max(...band.map(x=>x.jump)),maxima=band.filter(x=>x.jump===bandMax);\\n const y=where.inset===59?116:106,r=m.pixels[y];assert(r&&r.y===y&&r.n>=2&&Array.isArray(r.bandPairs)&&r.bandPairs.length===r.n,'isolation target sample');\\n return {bandMax,bandCount:band.length,maxRows:maxima.length,maxY:maxima.slice(0,16).map(x=>x.y),row:{y:r.y,n:r.n,rgb:r.rgb,jump:r.jump,pairs:r.bandPairs}};\\n}\\nfunction emitIsolation(arm,m,controls,strict){\\n console.log('HARK_TOPBAR_LAYER_ISOLATION '+JSON.stringify({...where,arm,edge:m.geometry.edge,...isolationMetric(m),controls,strict}));\\n}\\nasync function isolationState(p){\\n return p.evaluate(()=>{\\n  const top=document.querySelector('.main-board.hark-sky .hark-ios-fade-top');\\n  if(!top)throw Error('isolation top missing');\\n  const nodes=[...top.querySelectorAll(':scope > i'),top.querySelector(':scope > b')];\\n  if(nodes.length!==6||!nodes[5])throw Error('isolation layer inventory');\\n  return {viewport:[innerWidth,innerHeight,devicePixelRatio],nodes:nodes.map(e=>{\\n   const s=getComputedStyle(e),r=e.getBoundingClientRect();\\n   return {raw:e.getAttribute('style'),inlineOpacity:e.style.getPropertyValue('opacity'),priority:e.style.getPropertyPriority('opacity'),\\n    inlineBackground:e.style.getPropertyValue('background-image'),backgroundPriority:e.style.getPropertyPriority('background-image'),inlineOther:[...e.style].filter(k=>k!=='opacity'&&k!=='background-image').map(k=>[k,e.style.getPropertyValue(k),e.style.getPropertyPriority(k)]),\\n    css:{display:s.display,width:s.width,height:s.height,top:s.top,bottom:s.bottom,opacity:s.opacity,background:s.backgroundImage,mask:s.maskImage||s.webkitMaskImage,blur:s.backdropFilter,pointer:s.pointerEvents,visibility:s.visibility},\\n    rect:[r.x,r.y,r.width,r.height]};\\n  })};\\n });\\n}\\n\\n\\nfunction failField(phase,checks,metric=null){\\n const pass=Object.values(checks).every(Boolean);\\n if(!pass)console.log('HARK_TOPBAR_DARK_FIELD '+JSON.stringify({...where,diagnosticPhase:phase,checks,metric}));\\n assert(pass,'dark isolation field '+phase);\\n}\\n\\nconst curveResults={E40:[],E22:[]},baselineErrors=[],lightReference=[];\\nfunction originalResult(m,theme,inset,proof,prior){\\n let failure=null,receipt=null;\\n try{\\n  const cascade=cascadeCheck(m,theme,inset,'after',where);receipt=forcedReceipt(m,theme,inset,'after',proof,cascade);\\n  const cropHeight=Math.min(where.h,Math.max(180,m.geometry.edge+32,(inset||0)+110));\\n  compare(prior,{m,force:receipt,cropHeight,toastDetached:1},where.phase,inset);\\n }catch(e){failure=e;receipt=null}\\n return {strict:failure===null,failure,receipt};\\n}\\nfunction guardKnown(m,actual){\\n const q=isolationMetric(m),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);\\n if(where.inset===47){\\n  failField('A0_FIELD',{originalRed:actual.strict,uniqueMax:q.bandMax===2&&actual.receipt?.safeMax===0&&actual.receipt?.boundaryMax===1&&m.stats.edgeMax===1,lanes:q.row.n===12,deltas:true,rgb:true},{bandMax:q.bandMax,maxRows:q.maxRows,maxY:q.maxY,rowJump:q.row.jump,laneCount:q.row.n,rgbMatches:0});\\n }else if(where.phase==='top'){\\n  const expectedPairs=[[[16,30,50],[18,31,51]],[[15,31,50],[18,31,52]],[[15,31,50],[18,31,52]],[[15,31,50],[18,31,52]],[[15,31,50],[18,31,52]],[[15,31,51],[18,31,52]],[[20,37,57],[22,37,59]],[[20,37,58],[22,37,59]],[[20,37,58],[22,38,60]],[[20,37,59],[23,38,60]],[[20,37,59],[23,38,60]],[[20,37,59],[23,39,60]]];\\n  const rgbMatches=q.row.pairs.filter((r,i)=>same([r.before,r.after],expectedPairs[i])).length;\\n  failField('A0_FIELD',{originalRed:actual.failure?.name==='AssertionError'&&actual.failure.message==='candidate new visible band jump 3',uniqueMax:q.bandMax===3&&q.maxRows===1&&q.maxY[0]===116&&q.row.jump===3,lanes:q.row.n===12&&same(q.row.pairs.map(a=>a.x),[427,425,421,417,413,409,3,5,9,13,17,21]),deltas:same(q.row.pairs.map(a=>a.delta),[2,3,3,3,3,3,2,2,2,3,3,3]),rgb:rgbMatches===12},{bandMax:q.bandMax,maxRows:q.maxRows,maxY:q.maxY,rowJump:q.row.jump,laneCount:q.row.n,rgbMatches});\\n }\\n}\\nasync function isolateTopbarLayers(p,a0,theme,inset,proof,cascade,prior){\\n const {w,h,phase}=where;\\n assert(where.engine==='chromium'&&where.side==='after'&&((w===390&&h===1000&&inset===47&&phase==='top')||(w===430&&h===932&&inset===59&&theme==='dark')));\\n const result0=originalResult(a0,theme,inset,proof,prior);guardKnown(a0,result0);\\n if(result0.failure)baselineErrors.push(result0.failure);\\n const base=await isolationState(p);const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);\\n failField('A0_STATE',{viewport:same(base.viewport,[w,h,1]),pointer:base.nodes[0].css.pointer==='none'&&base.nodes[5].css.pointer==='none',visible:base.nodes[0].css.opacity!=='0'&&base.nodes[5].css.opacity!=='0'});\\n emitIsolation('A0',a0,{sameLanes:true,onlyLayer:null,restored:null,sameA:true},result0.strict);\\n const lanes=m=>m.pixels.map(r=>[r.y,r.sampleX]),baselineLanes=lanes(a0);\\n async function frame(label){\\n  await calm(p);await cleanVisual(p);const shot=await p.screenshot({animations:'disabled',scale:'css',caret:'hide'});\\n  failField(label,{toast:await p.locator('.toast-container .toast').count()===0,dimensions:same(pngdim(shot),[w,h])});\\n  const m=await measure(p,shot,w,h,inset);\\n  failField(label,{geometry:m.geometry.dark===(theme==='dark')&&m.geometry.scrolled===(phase==='scrolled')&&(phase==='top'?m.geometry.scrollY<=12:m.geometry.scrollY>12),lanes:same(lanes(m),baselineLanes)});\\n  return m;\\n }\\n if(theme==='light'){\\n  const a1=await frame('A1_FRAME'),r1=originalResult(a1,theme,inset,proof,prior),mismatch=a1.pixels.filter((r,i)=>!same(r,a0.pixels[i])).length;\\n  failField('A1_STATE',{style:same(await isolationState(p),base),geometry:same(a1.geometry,a0.geometry),pixels:same(a1.pixels,a0.pixels),metric:same(isolationMetric(a1),isolationMetric(a0))&&r1.strict===result0.strict},{mismatch});\\n  emitIsolation('A1',a1,{sameLanes:true,onlyLayer:null,restored:true,sameA:true},r1.strict);lightReference.push(r1.strict);return result0.receipt;\\n }\\n const node=p.locator('.main-board.hark-sky .hark-ios-fade-top > b');failField('C_NODE',{sole:await node.count()===1});\\n const baseStops=parseStops(base.nodes[5].css.background,a0.geometry.iosTop[3]);const authored=AUTHORED_TINT;\\n const edits={E40:[[57,'.20','.225'],[66,'.062','.069']],E22:[[40,'.52','.5125'],[57,'.20','.22208'],[66,'.062','.06833']]};\\n function sourceVariant(arm){\\n  let raw=authored;\\n  for(const [pos,oldAlpha,newAlpha] of edits[arm]||[]){\\n   const old='rgba(var(--hark-top-tint-rgb), '+oldAlpha+') calc(var(--hark-top-tint-safe) + '+pos+'px)';\\n   const next='rgba(var(--hark-top-tint-rgb), '+newAlpha+') calc(var(--hark-top-tint-safe) + '+pos+'px)';\\n   assert.equal(raw.split(old).length,2,'unique authored stop');raw=raw.replace(old,next);\\n  }\\n  return raw;\\n }\\n async function arm(name){\\n  const val=sourceVariant(name);let result,actualResult;\\n  try{\\n   await node.evaluate((e,v)=>e.style.setProperty('background-image',v,'important'),val);\\n   result=await frame('C_FRAME');const actual=await isolationState(p),expected=structuredClone(base),rendered=actual.nodes[5].css.background;\\n   expected.nodes[5].raw=actual.nodes[5].raw;expected.nodes[5].inlineBackground=actual.nodes[5].inlineBackground;expected.nodes[5].backgroundPriority='important';expected.nodes[5].css.background=rendered;\\n   const geom=structuredClone(a0.geometry);geom.iosTopInk.background=rendered;\\n   let stopProof=false;\\n   if(name==='R0')stopProof=rendered===base.nodes[5].css.background&&same(result.pixels,a0.pixels)&&same(result.geometry,a0.geometry);\\n   else {\\n    const actualStops=parseStops(rendered,a0.geometry.iosTop[3]),changes=new Map(edits[name].map(([pos,oldAlpha,newAlpha])=>[inset+pos,Number(newAlpha)]));\\n    let changed=0;\\n    stopProof=actualStops.length===baseStops.length&&actualStops.every((z,i)=>{\\n     const old=baseStops[i];if(!old||z.px!==old.px||!same(z.rgb,old.rgb)||z.pos!==old.pos)return false;\\n     if(!changes.has(z.px))return z.alpha===old.alpha;\\n     changed++;return Math.abs(z.alpha-changes.get(z.px))<=1/255+.0005&&z.alpha!==old.alpha;\\n    })&&changed===changes.size;\\n   }\\n   failField('C_STATE',{style:same(actual,expected)&&actual.nodes[5].inlineBackground.length>0,geometry:same(result.geometry,geom),stops:stopProof});\\n   actualResult=originalResult(result,theme,inset,proof,prior);\\n   if(name==='R0')failField('R0_GATE',{same:actualResult.strict===result0.strict});\\n  }finally{\\n   await node.evaluate((e,raw)=>{if(raw===null)e.removeAttribute('style');else e.setAttribute('style',raw)},base.nodes[5].raw);\\n   await calm(p);failField('C_RESTORE',{style:same(await isolationState(p),base)});\\n  }\\n  emitIsolation(name,result,{sameLanes:true,onlyLayer:true,restored:true,sameA:name==='R0'?true:null},actualResult.strict);\\n  if(name!=='R0')curveResults[name].push(actualResult.strict);\\n }\\n await arm('R0');await arm('E40');await arm('E22');\\n const a1=await frame('A1_FRAME'),r1=originalResult(a1,theme,inset,proof,prior),mismatch=a1.pixels.filter((r,i)=>!same(r,a0.pixels[i])).length;\\n failField('A1_STATE',{style:same(await isolationState(p),base),geometry:same(a1.geometry,a0.geometry),pixels:same(a1.pixels,a0.pixels),metric:same(isolationMetric(a1),isolationMetric(a0))&&r1.strict===result0.strict},{mismatch});\\n emitIsolation('A1',a1,{sameLanes:true,onlyLayer:null,restored:true,sameA:true},r1.strict);\\n return result0.receipt;\\n}\\nasync function capture(browser,base,engine,w,h,inset,theme,side,prior=null){\"],[\"const defs=[[1440,900,null],[390,1000,null],[390,1000,0],[390,1000,47],[430,932,59]], themes=['light','dark'], phases=['top','scrolled'];\",\"const defs=[[390,1000,47],[430,932,59]], themes=['light','dark'], phases=['top','scrolled'];\"],[\"try{for(const engine of ['chromium','webkit']){\",\"try{for(const engine of ['chromium']){\"],[\"if(!xs.length)return {y,n:0,rgb:null,jump:null}; if(!y)return {y,n:xs.length,\",\"if(!xs.length)return {y,sampleX:xs,n:0,rgb:null,jump:null}; if(!y)return {y,sampleX:xs,n:xs.length,\"],[\"const a=xs.map(x=>read(x,y)),b=xs.map(x=>read(x,y-1));return {y,n:xs.length,rgb:[0,1,2].map(ch=>median(a.map(t=>t[ch]))),jump:median(a.map((v,i)=>Math.max(...v.map((n,ch)=>Math.abs(n-b[i][ch])))))}\",\"const a=xs.map(x=>read(x,y)),b=xs.map(x=>read(x,y-1));const jumps=a.map((v,i)=>Math.max(...v.map((n,ch)=>Math.abs(n-b[i][ch]))));return {y,sampleX:xs,n:xs.length,rgb:[0,1,2].map(ch=>median(a.map(t=>t[ch]))),jump:median(jumps),bandPairs:xs.map((x,i)=>({x,before:b[i],after:a[i],delta:jumps[i]}))}\"],[\"const force=inset===null?null:forcedReceipt(m,theme,inset,side,proof,cascade);\",\"let force;if(side==='after')force=await isolateTopbarLayers(p,m,theme,inset,proof,cascade,prior[phase]);else {force=forcedReceipt(m,theme,inset,side,proof,cascade);emitIsolation('OLD',m,{sameLanes:null,onlyLayer:null,restored:null,sameA:null},null);}for(const row of m.pixels){delete row.bandPairs;delete row.sampleX;}\"],[\"  styles.samples=Array.from\",\"  const seasonalDash=mb.querySelector('.dashboard-container'), seasonalOrigin=mb.querySelector(':scope > .winter-snow-origin'), seasonalRidge=seasonalOrigin?.querySelector('.winter-snow-ridge'), seasonalCard=seasonalDash?.querySelector('.welcome-card');\\n  const px=v=>{const n=parseFloat(v);return Number.isFinite(n)?n:null};\\n  const arts=seasonalOrigin?[...seasonalOrigin.querySelectorAll('.winter-paper-art')]:[];\\n  styles.seasonalBoard={match:mb.matches('.main-board:has(> .winter-snow-origin.is-paper-holiday:not(.is-mobile):not(.is-compact)):has(.dashboard-container)'),desktop:matchMedia('(min-width:769px)').matches,paddingTop:seasonalDash?px(getComputedStyle(seasonalDash).paddingTop):null,capOffset:seasonalOrigin?px(getComputedStyle(seasonalOrigin).getPropertyValue('--ws-cap-offset-y')):null,dashboard:seasonalDash?rect(seasonalDash):null,card:seasonalCard?rect(seasonalCard):null,origin:seasonalOrigin?rect(seasonalOrigin):null,ridge:seasonalRidge?rect(seasonalRidge):null,toolbar:toolbar?rect(toolbar):null,artCount:arts.length,art:arts.slice(0,8).map(rect)};\\n  styles.samples=Array.from\"],[\"function compare(a,b,phase,inset){\",\"function compareWitness(field,test,a,b,boardProof=null){\\n const shape=v=>{if(v===null)return {kind:'null'};if(typeof v==='number')return {kind:'number',scalar:Number.isFinite(v)&&Math.abs(v)<=4096?v:null};if(typeof v==='boolean')return {kind:'boolean',scalar:v};if(typeof v==='string')return {kind:'string',count:Math.min(v.length,4096)};if(Array.isArray(v)){const q={kind:'array',count:Math.min(v.length,4096)};if(v.length<=4&&v.every(x=>typeof x==='number'&&Number.isFinite(x)&&Math.abs(x)<=4096))q.rect=v;return q;}if(v&&typeof v==='object'){const q={kind:'object',count:Math.min(Object.keys(v).length,4096)};for(const k of ['logoTop','toolbarTop','contentTop'])if(typeof v[k]==='number'&&Number.isFinite(v[k])&&Math.abs(v[k])<=4096)q[k]=v[k];return q;}return {kind:'other'};};\\n try{return test();}catch(e){console.log('HARK_TOPBAR_COMPARE_FIELD '+JSON.stringify({field,...where,beforeShape:shape(a),afterShape:shape(b),boardProof:field==='board'?boardProof:null}));throw e;}\\n}\\nfunction compareSeasonalBoard(x,y){\\n const a=x.seasonalBoard,b=y.seasonalBoard;\\n const active=q=>q?.desktop===true&&q?.match===true;\\n if(!active(a)&&!active(b))return assert.deepEqual(x.board,y.board,'board');\\n assert.equal(active(a)&&active(b),true,'seasonal paired desktop scope');\\n assert.equal(a.paddingTop,20,'seasonal old padding');assert.equal(b.paddingTop,21,'seasonal new padding');\\n assert.equal(a.capOffset,-6,'seasonal old cap offset');assert.equal(b.capOffset,-7,'seasonal new cap offset');\\n const rect=r=>Array.isArray(r)&&r.length===4&&r.every(Number.isFinite);\\n for(const r of [x.board,y.board,a.dashboard,b.dashboard,a.card,b.card,a.ridge,b.ridge,a.toolbar,b.toolbar])assert.equal(rect(r),true,'seasonal rect shape');\\n const plusOne=n=>Math.round((n+1)*100)/100;\\n const taller=r=>[r[0],r[1],r[2],plusOne(r[3])];\\n const lower=r=>[r[0],plusOne(r[1]),r[2],r[3]];\\n assert.deepEqual(y.board,taller(x.board),'seasonal exact board height');\\n assert.deepEqual(b.dashboard,taller(a.dashboard),'seasonal exact dashboard height');\\n assert.deepEqual(b.card,lower(a.card),'seasonal exact card position');\\n assert.deepEqual(b.ridge,a.ridge,'seasonal ridge exact');\\n assert.deepEqual(b.toolbar,a.toolbar,'seasonal toolbar exact');\\n}\\nfunction compare(a,b,phase,inset){\"],[\"assert.deepEqual(x[k],y[k],k);\",\"compareWitness(k,()=>k==='board'?compareSeasonalBoard(x,y):assert.deepEqual(x[k],y[k],k),x[k],y[k],k==='board'?{before:x.seasonalBoard,after:y.seasonalBoard}:null);\"],[\"assert.deepEqual(omit(x.iosTopInk),omit(y.iosTopInk),'iosTopInk non-paint');\",\"compareWitness('iosTopInk non-paint',()=>assert.deepEqual(omit(x.iosTopInk),omit(y.iosTopInk),'iosTopInk non-paint'),omit(x.iosTopInk),omit(y.iosTopInk));\"],[\"assert.equal(x.iosTopInk.background,y.iosTopInk.background,'actual normal CSS unchanged');\",\"compareWitness('actual normal CSS unchanged',()=>assert.equal(x.iosTopInk.background,y.iosTopInk.background,'actual normal CSS unchanged'),x.iosTopInk.background,y.iosTopInk.background);\"],[\"assert.notEqual(x.iosTopInk.background,y.iosTopInk.background,'forced iOS paint must change');\",\"compareWitness('forced iOS paint must change',()=>assert.notEqual(x.iosTopInk.background,y.iosTopInk.background,'forced iOS paint must change'),x.iosTopInk.background,y.iosTopInk.background);\"],[\"assert(a.force&&b.force);\",\"compareWitness('force presence',()=>assert(a.force&&b.force),!!a.force,!!b.force);\"],[\"assert.equal(a.force.mode,b.force.mode);\",\"compareWitness('force mode',()=>assert.equal(a.force.mode,b.force.mode),a.force.mode,b.force.mode);\"],[\"assert.deepEqual(a.force.target,b.force.target);\",\"compareWitness('force target',()=>assert.deepEqual(a.force.target,b.force.target),a.force.target,b.force.target);\"],[\"assert(a.cropHeight===b.cropHeight);\",\"compareWitness('cropHeight',()=>assert(a.cropHeight===b.cropHeight),a.cropHeight,b.cropHeight);\"],[\"assert(a.toastDetached===1&&b.toastDetached===1);\",\"compareWitness('toastDetached',()=>assert(a.toastDetached===1&&b.toastDetached===1),a.toastDetached,b.toastDetached);\"],[\"assert(b.m.stats.edgeMax<=Math.max(2,a.m.stats.edgeMax),'new clipping line at edge');\",\"compareWitness('new clipping line at edge',()=>assert(b.m.stats.edgeMax<=Math.max(2,a.m.stats.edgeMax),'new clipping line at edge'),a.m.stats.edgeMax,b.m.stats.edgeMax);\"],[\"assert(b.m.stats.scanMax<=Math.max(2,a.m.stats.scanMax),'new background stripe');\",\"compareWitness('new background stripe',()=>assert(b.m.stats.scanMax<=Math.max(2,a.m.stats.scanMax),'new background stripe'),a.m.stats.scanMax,b.m.stats.scanMax);\"],[\"for(const phase of phases){stage='scroll-'+phase;where=\",\"for(const phase of (inset===59?phases:['top'])){stage='scroll-'+phase;where=\"],[\"try{for(const [w,h,inset] of defs)for(const theme of themes){\",\"try{for(const [w,h,inset] of defs)for(const theme of themes){if(inset===59&&theme!=='dark')continue;\"],[\"b=await capture(browser,after.base,engine,w,h,inset,theme,'after');\",\"b=await capture(browser,after.base,engine,w,h,inset,theme,'after',a);\"],[\"for(const phase of phases){stage='compare';where={engine,w,h,inset,theme,phase};const r=compare(a[phase],b[phase],phase,inset)\",\"for(const phase of (inset===59?phases:['top'])){stage='compare';where={engine,w,h,inset,theme,phase};if(!b[phase].force)continue;const r=compare(a[phase],b[phase],phase,inset)\"],[\" assert.equal(rows.length,40);assert.equal(rows.filter(x=>x.inset!==null).length,24);\",\" assert.equal(curveResults.E40.length,3);assert.equal(curveResults.E22.length,3);assert.deepEqual(lightReference,[true]);assert(baselineErrors.length>=1);console.log('HARK_TOPBAR_CURVE_COMPLETE '+JSON.stringify({E40:curveResults.E40.every(Boolean),E22:curveResults.E22.every(Boolean),darkCases:3,lightReference:true,productVote:0}));throw baselineErrors[0];\\n assert.equal(rows.length,40);assert.equal(rows.filter(x=>x.inset!==null).length,24);\"]]"):
    req(raw.count(anchor)==1);raw=raw.replace(anchor,replacement,1)
   req(raw.count('const defs=')==1);raw=raw.replace('const defs=','const AUTHORED_TINT='+json.dumps(authored)+';\nconst defs=',1)
  # Receipt-only sourceDiffPaths field records actual tree delta, not historical 7/1.
  if LANE in ('topbar','guide'):
   pattern=r'(sourceDiffPaths:|r\[\'sourceDiffPaths\'\]==)'+('7' if LANE=='topbar' else '1')
   raw,n=re.subn(pattern,lambda m:m.group(1)+str(diff),raw);req(n==1)
  out=R/'ci'/name;out.write_text(raw);out.chmod(0o600)
 for name in ({'topbar':['hark-topbar-stripe-r2.cjs'],'guide':[]}.get(LANE,['hark-doc-carousel-fixture-r4.json'])):shutil.copyfile(CONTROL/'ci'/name,R/'ci'/name)
 if LANE=='topbar':
  f=R/'ci/hark-topbar-stripe-r2.cjs';raw=f.read_text();anchor="    assert(active.avg>=5,'missing rendered blur/mask calibration: '+JSON.stringify(active));"
  req(raw.count(anchor)==1)
  raw=raw.replace(anchor,"    if(active.avg<5||tail.some(t=>t.max>2))console.log('HARK_TOPBAR_STRIPE_DIAG '+JSON.stringify({engine,theme,width,inset:top,active:active.avg,edgeMax:Math.max(...tail.map(t=>t.max))}));\n"+anchor,1);f.write_text(raw)
  f=R/'ci/hark-topbar-run-r2.cjs';raw=f.read_text()
  anchor="const out=require('node:child_process').execFileSync(process.execPath,['/hark/seam-stripe.cjs'],{env,encoding:'utf8',timeout:120000});"
  req(raw.count(anchor)==1)
  raw=raw.replace(anchor,"let out;try{out=require('node:child_process').execFileSync(process.execPath,['/hark/seam-stripe.cjs'],{env,encoding:'utf8',timeout:120000});}catch(e){for(const line of String(e.stdout||'').split('\\n'))if(/^HARK_(SEAM |TOPBAR_STRIPE_DIAG )/.test(line))console.log(line);throw e;}",1);f.write_text(raw)
 if LANE.startswith('doc-'):
  fx=json.loads((R/'ci/hark-doc-carousel-fixture-r4.json').read_text());assets=fx['assets'];req(len(assets)==18 and len({a['path'] for a in assets})==18)
  for root in (P/'shop-period-before',P/'shop-period-after'):
   for a in assets:
    p=root/a['path'].lstrip('/');req(p.is_file() and not p.is_symlink());data=p.read_bytes()
    req(data[:4]==b'RIFF' and data[8:12]==b'WEBP' and len(data)==a['size'] and hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==a['git'])
 print('EZ_VISUAL_PREPARE exact_original_templates=1 receipt_delta_only=1 source_deleted=1',flush=True)
def project_red(log,mode,rc):
 import math
 req(log.stat().st_size<=16777216)
 print('EZ_VISUAL_DIAG mode='+mode+' rc='+str(rc),flush=True)
 stages={'start','open','dashboard','wait-login-toast','force-parsed-ios','scroll-top','scroll-scrolled','clean-screenshot','pixel-measure','computed-cascade','safe-area-metrics','old-stripe-pressure','compare','pair-full','pair-closeup','login','route','initial-cascade','cycle','group-entry','reset-first','first-image-natural','user-gesture','slide-navigation','slide-natural-decode','slide-dot-geometry','slide-pixel-capture','native-vertical-center','asset-receipt','route-revisit','route-return-image','desktop','desktop-mode-390px-wheeling-calibration','init','snapshot','contrast-check','runtime-theme-switch','stack-open','stack-ink','stack-close','dashboard-open','shot','guide-crop','theme-flip','footer-close','before-after-manual','before-after-theme-flip','before-after-theme-return','browser','pair','guide-pair'}
 enums={'engine':{'chromium','webkit'},'theme':{'light','dark'},'side':{'before','after'},'phase':stages|{'top','scrolled'},'stage':stages}
 nums={'w','h','width','height','inset','delay','topDiff','insetDiff','safeMax','boundaryMax','bandMax','tail','valid','edgeRows','edgeMax','scanMax','active','dotIndex','index','groupIndex','rawIndex','stopCount'}
 def scalar(k,v):
  return (k in enums and isinstance(v,str) and v in enums[k]) or (k in nums and (v is None or type(v) in (int,float) and math.isfinite(v) and -1<=v<=4096)) or (k in ('paint','plateauMatches') and type(v)is bool)
 def clean(q):
  out={k:v for k,v in q.items() if scalar(k,v)}
  for k in ('before','after','stats'):
   if isinstance(q.get(k),dict):out[k]={a:b for a,b in q[k].items() if scalar(a,b)}
  if isinstance(q.get('stage'),dict):out['stage']=clean(q['stage'])
  a=q.get('contrasts')
  if isinstance(a,list) and len(a)==5 and all(type(v) in (float,int) and math.isfinite(v) and 0<=v<=21 for v in a):out['contrasts']=a
  if q.get('field') in ["board","bg","after","iosTop","iosBottom","iosTopCSS","iosBottomCSS","iosBottomInk","iosTopBlur","nativeIOS","scrollY","scrolled","dark","edge","inset","themeColor","nav","before","iosTopInk non-paint","actual normal CSS unchanged","forced iOS paint must change","force presence","force mode","force target","cropHeight","toastDetached","new clipping line at edge","new background stripe"]:out['field']=q['field']
  bp=q.get('boardProof')
  if q.get('field')=='board' and isinstance(bp,dict):
   def num(v):return v if type(v) in (int,float) and math.isfinite(v) and abs(v)<=4096 else None
   def rr(v):
    return [num(x) for x in v] if type(v)is list and len(v)==4 and all(num(x) is not None for x in v) else None
   sides={}
   for side in ('before','after'):
    k=bp.get(side)
    if not isinstance(k,dict):continue
    z={a:k[a] for a in ('match','desktop') if type(k.get(a)) is bool}
    z.update({a:num(k.get(a)) for a in ('paddingTop','capOffset','artCount')})
    z.update({a:rr(k.get(a)) for a in ('dashboard','card','origin','ridge','toolbar')})
    arts=k.get('art')
    if type(arts)is list and len(arts)<=8:z['art']=[rr(a) for a in arts]
    sides[side]=z
   out['boardProof']=sides
  for key in ('beforeShape','afterShape'):
   z=q.get(key)
   if not isinstance(z,dict) or z.get('kind') not in ('null','number','boolean','string','array','object','other'):continue
   w={'kind':z['kind']}
   for a in ('scalar','count','logoTop','toolbarTop','contentTop'):
    v=z.get(a)
    if a in z and (v is None or type(v)is bool or type(v) in (int,float) and math.isfinite(v) and -4096<=v<=4096):w[a]=v
   if isinstance(z.get('rect'),list) and len(z['rect'])<=4 and all(type(v) in (int,float) and math.isfinite(v) and abs(v)<=4096 for v in z['rect']):w['rect']=z['rect']
   out[key]=w
  return out
 tags={'HARK_TOPBAR_COMPARE_FIELD','HARK_TOPBAR_SAFE','HARK_TOPBAR_CASE','HARK_TOPBAR_THRESHOLD_DIAG','HARK_TOPBAR_STRIPE_DIAG','HARK_DOC_CASE','HARK_DOC_DOT_GEOMETRY','HARK_DOC_PIXEL_DIAG','HARK_NOTICE_CONTRAST'}
 count=0
 for line in log.read_text(errors='replace').splitlines():
  if count>=240:break
  tag,_,rest=line.partition(' ')
  if tag=='HARK_TOPBAR_DARK_FIELD':
   try:
    req(len(rest)<=8192);q=json.loads(rest,object_pairs_hook=unique);req(type(q)is dict and set(q)=={'engine','w','h','inset','theme','side','phase','diagnosticPhase','checks','metric'})
    req(q['engine']=='chromium' and q['side']=='after' and ((q['w'],q['h'],q['inset'],q['theme'],q['phase']) in ((390,1000,47,'light','top'),(390,1000,47,'dark','top'),(430,932,59,'dark','top'),(430,932,59,'dark','scrolled'))))
    phases={'A0_FIELD':{'originalRed','uniqueMax','lanes','deltas','rgb'},'A1_FIELD':{'originalRed','uniqueMax','lanes','deltas','rgb'},'A0_SAMPLE':{'row','band'},'A1_SAMPLE':{'row','band'},'A0_STATE':{'viewport','pointer','visible'},'C_NODE':{'sole'},'C_FRAME':[{'toast','dimensions'},{'geometry','lanes'}],'A1_FRAME':[{'toast','dimensions'},{'geometry','lanes'}],'C_STATE':{'style','geometry','stops'},'R0_GATE':{'same'},'C_RESTORE':{'style'},'A1_STATE':{'style','geometry','pixels','metric'}}
    phase=q['diagnosticPhase'];req(phase in phases and type(q['checks'])is dict and all(type(x)is bool for x in q['checks'].values()) and not all(q['checks'].values()))
    want=phases[phase];req(set(q['checks']) in want if type(want)is list else set(q['checks'])==want)
    m=q['metric']
    def integer(v,lo,hi):return type(v)is int and lo<=v<=hi
    if phase in ('A0_FIELD','A1_FIELD'):
     req(type(m)is dict and set(m)=={'bandMax','maxRows','maxY','rowJump','laneCount','rgbMatches'} and integer(m['bandMax'],0,255) and integer(m['maxRows'],1,136) and integer(m['rowJump'],0,255) and integer(m['laneCount'],2,12) and integer(m['rgbMatches'],0,12))
     req(type(m['maxY'])is list and len(m['maxY'])==min(m['maxRows'],16) and all(integer(y,1,136) for y in m['maxY']) and m['maxY']==sorted(set(m['maxY'])))
    elif phase=='A1_STATE':req(type(m)is dict and set(m)=={'mismatch'} and integer(m['mismatch'],0,180))
    else:req(m is None)
    print('EZ_TOPBAR_DARK_FIELD '+json.dumps(q,separators=(',',':')),flush=True)
   except (RuntimeError,ValueError,TypeError,KeyError,IndexError):print('EZ_TOPBAR_DARK_FIELD_REJECTED bounded_schema=0',flush=True)
   count+=1;continue
  if tag=='HARK_TOPBAR_LAYER_ISOLATION':
   try:
    req(len(rest)<=16384);q=json.loads(rest,object_pairs_hook=unique)
    def integer(v,lo,hi):return type(v)is int and lo<=v<=hi
    def rgb(v):return type(v)is list and len(v)==3 and all(integer(c,0,255) for c in v)
    req(type(q)is dict and set(q)=={'engine','w','h','inset','theme','side','phase','arm','edge','bandMax','bandCount','maxRows','maxY','row','controls','strict'})
    req(q['engine']=='chromium' and q['theme'] in ('light','dark') and q['phase'] in ('top','scrolled') and all(type(q[k])is int for k in ('w','h','inset','edge')) and (q['w'],q['h'],q['inset'],q['edge']) in ((390,1000,47,121),(430,932,59,133)) and (q['inset']==59 and q['theme']=='dark' or q['inset']==47 and q['phase']=='top'))
    expected={'OLD':('before',None,None,None,None),'A0':('after',True,None,None,True),'R0':('after',True,True,True,True),'E40':('after',True,True,True,None),'E22':('after',True,True,True,None),'A1':('after',True,None,True,True)}
    req(type(q['arm'])is str and q['arm'] in expected)
    side,*controls=expected[q['arm']];req(q['side']==side and type(q['controls'])is dict and set(q['controls'])=={'sameLanes','onlyLayer','restored','sameA'} and all(q['controls'][k] is v for k,v in zip(('sameLanes','onlyLayer','restored','sameA'),controls)))
    req(integer(q['bandMax'],0,255) and integer(q['bandCount'],q['edge']-5,q['edge']+3) and integer(q['maxRows'],1,q['bandCount']))
    yy=q['maxY'];req(type(yy)is list and len(yy)==min(q['maxRows'],16) and all(integer(v,1,q['edge']+3) for v in yy) and yy==sorted(set(yy)))
    r=q['row'];req(type(r)is dict and set(r)=={'y','n','rgb','jump','pairs'} and r['y']==(116 if q['inset']==59 else 106) and integer(r['jump'],0,q['bandMax']) and integer(r['n'],2,12) and rgb(r['rgb']))
    req(q['arm']=='OLD' or q['phase']=='scrolled' or r['n']==12)
    if q['arm'] in ('A0','A1') and q['inset']==59 and q['phase']=='top':req(q['bandMax']==3 and q['maxRows']==1 and yy==[116] and r['jump']==3 and q['strict'] is False)
    if q['arm'] in ('A0','A1') and q['inset']==47:req(q['bandMax']==2 and q['strict'] is True)
    req(q['strict'] is None if q['arm']=='OLD' else type(q['strict'])is bool)
    req(type(r['pairs'])is list and len(r['pairs'])==r['n'])
    w=q['w'];lanes=[w-3,w-5,w-9,w-13,w-17,w-21,3,5,9,13,17,21];used=[]
    def median(v):return sorted(v)[(len(v)-1)//2]
    for item in r['pairs']:
     req(type(item)is dict and set(item)=={'x','before','after','delta'} and type(item['x'])is int and item['x'] in lanes and item['x'] not in used and rgb(item['before']) and rgb(item['after']) and integer(item['delta'],0,255))
     used.append(item['x']);req(item['delta']==max(abs(v-u) for u,v in zip(item['before'],item['after'])))
    req(used==[v for v in lanes if v in used] and r['jump']==median([v['delta'] for v in r['pairs']]) and r['rgb']==[median([v['after'][i] for v in r['pairs']]) for i in range(3)])
    print('EZ_TOPBAR_LAYER_WITNESS '+json.dumps(q,separators=(',',':')),flush=True)
   except (RuntimeError,ValueError,TypeError,KeyError,IndexError):print('EZ_TOPBAR_LAYER_WITNESS_REJECTED bounded_schema=0',flush=True)
   count+=1
   continue
  if tag=='HARK_TOPBAR_CURVE_COMPLETE':
   try:
    q=json.loads(rest,object_pairs_hook=unique);req(type(q)is dict and set(q)=={'E40','E22','darkCases','lightReference','productVote'} and type(q['E40'])is bool and type(q['E22'])is bool and q['darkCases']==3 and q['lightReference'] is True and q['productVote']==0)
    print('EZ_TOPBAR_CURVE_COMPLETE '+json.dumps(q,separators=(',',':')),flush=True)
   except (RuntimeError,ValueError,TypeError,KeyError,IndexError):print('EZ_TOPBAR_CURVE_COMPLETE_REJECTED bounded_schema=0',flush=True)
   count+=1;continue
  if tag in tags:
   try:q=json.JSONDecoder().raw_decode(rest)[0]
   except (ValueError,TypeError):continue
   if isinstance(q,dict):print('EZ_VISUAL_SAMPLE '+json.dumps({'tag':tag,**clean(q)},separators=(',',':')),flush=True);count+=1
  elif tag in ('HARK_TOPBAR_BLOCKED','HARK_NOTICE_BLOCKED','HARK_DOC_BLOCKED'):
   z={};m=re.search(r'\{',rest)
   if m:
    try:q,end=json.JSONDecoder().raw_decode(rest[m.start():]);z=clean(q) if isinstance(q,dict) else {}
    except (ValueError,TypeError):pass
   tokens=rest.split(' ',2);stage=tokens[0]
   if stage in stages:z['stage']=stage
   kinds={'Error','AssertionError','TimeoutError','TypeError','ReferenceError','assert','timeout','type','other','error'}
   if len(tokens)>1 and tokens[1] in kinds:z['class']=tokens[1]
   print('EZ_VISUAL_BLOCKED '+json.dumps({'tag':tag,**z},separators=(',',':')),flush=True);count+=1
  elif re.fullmatch(r'HARK_SEAM engine=(chromium|webkit) case=[a-z-]{1,40} width=[0-9]{1,4} inset=[0-9]{1,3} dpr=[0-9.]{1,5} support=(native|forced-for-visual-fixture) render=[a-z-]{1,32} active=[0-9.]{1,12} edgeMax=[0-9]{1,3} result=pass',line):
   print('EZ_VISUAL_STRIPE '+line,flush=True);count+=1
def native():
 x=read();req(not any((W/p).exists() for p in ('source','before','historic','proof')))
 pick={'topbar':'hark-topbar-oci-r2.sh','doc-chromium':'hark-doc-carousel-oci-r4.sh','doc-webkit':'hark-doc-carousel-oci-r4.sh','guide':'hark-notice-guide-accent-oci-r2.sh'}[LANE]
 env=dict(os.environ);env['GITHUB_WORKSPACE']=str(R);env['HARK_DOC_ENGINE']=LANE[4:] if LANE.startswith('doc-') else 'chromium'
 # No credentials inherited by browser/fixture; original OCI supplies explicit env only.
 for name in ('INPUT_JSON','GH_ADMISSION_TOKEN','SOURCE_READ_KEY','SOURCE_WRITE_KEY','VERCEL_TOKEN','GITHUB_TOKEN','ACTIONS_RUNTIME_TOKEN','ACTIONS_ID_TOKEN_REQUEST_TOKEN'):env.pop(name,None)
 log=P/'legacy-visual-native-private.log'
 with log.open('wb') as f:
  for mode in ('setup','test'):
   r=subprocess.run(['bash',str(R/'ci'/pick),mode],env=env,stdout=f,stderr=f,timeout=1700)
   if r.returncode!=0:f.flush();project_red(log,mode,r.returncode)
   req(r.returncode==0)
 name={'topbar':'hark-seam-evidence','doc-chromium':'hark-doc-carousel-evidence','doc-webkit':'hark-doc-carousel-evidence','guide':'hark-notice-ink-evidence'}[LANE]
 out=P/name;z=files(out);receipt=json.loads((out/'receipt.json').read_text());counts={'topbar':(40,160),'doc-chromium':(4,60),'doc-webkit':(4,60),'guide':(8,32)}
 nr,np=counts[LANE];req(len(receipt['rows'])==nr and receipt['screenshots']==len(z)-1 and (len(z)-1==np if not LANE.startswith('doc-') else len(z)-1>=np))
 req(set(z)=={'receipt.json'}|{k for k in z if re.fullmatch('[A-Za-z0-9_.-]+\.png',k)})
 # Original OCI validates exact screenshot filename inventory, PNG dimensions and original receipt thresholds.
 # Bind this fresh receipt to the same exact candidate byte commitments.
 put(P/'legacy-visual-pass.json',{'lane':LANE,'source':x['candidate_source'],'digests':x['candidate_digests'],'rows':nr,'png':len(z)-1,'receipt_sha256':h((out/'receipt.json').read_bytes()),'old_digests':json.loads((P/'legacy-visual-old-proof.json').read_text()),'strict':True})
 print('EZ_TOPBAR_ISOLATION_UNEXPECTED_FULL_PASS product_vote=0 lane='+LANE+' rows='+str(nr)+' png='+str(len(z)-1)+' original_thresholds=1 candidate_exact=1 production=0',flush=True)
if __name__=='__main__':
 try:{'admit':admit,'prepare':prepare,'native':native}[sys.argv[1]]()
 except BaseException as e:
  kind=type(e).__name__
  if kind not in ('RuntimeError','NameError','KeyError','ValueError','TypeError','AssertionError','FileNotFoundError','PermissionError','TimeoutError','HTTPError','URLError','JSONDecodeError','CalledProcessError','TimeoutExpired'):kind='Other'
  print('EZ_VISUAL_RED lane='+str(LANE)+' phase='+str(sys.argv[1])+' class='+kind,flush=True);raise SystemExit(1)
