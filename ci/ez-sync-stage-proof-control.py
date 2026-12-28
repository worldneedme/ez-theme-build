"""Full strict native geometry on exact protected staged B bytes; fixed A remains unchanged."""
import os,sys,json,re,hashlib,math,subprocess,shutil,urllib.request,urllib.parse,urllib.error,importlib.util
from pathlib import Path
from collections import Counter
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('exact_ab_control',here/'ez-sync-ab-control.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
b=m.b
b.BRANCH='refs/heads/ci/ez-demo-direct-geometry-sync-stage-proof-20261228-r1'
b.MARKER='ci/ez-demo-direct-geometry-sync-stage-proof-20261228-r1.request'
env0=b.envsafe
def envsafe():
 e=env0();e['HARK_FULL_LANE']='geometry_'+b.ENGINE+'_'+b.LANE+'_'+('reduced' if b.MODE=='cold-reduced' else 'normal');return e
b.envsafe=envsafe
def req(v):b.req(v)
def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.uniq)
 req(set(x)==set(b.FIELDS)|{'candidate_stage_deployment'})
 sid=x.pop('candidate_stage_deployment')
 req(type(sid)is str and re.fullmatch(r'dpl_[A-Za-z0-9]+',sid) and sid not in (x['stage_deployment'],x['deployment']))
 print('::add-mask::'+sid,flush=True)
 os.environ['INPUT_JSON']=b.J(x)
 b.admit()
 b.put(b.D/'candidate-stage.json',{'deployment':sid})
def remote():
 # Exact original fixed A admission and public index proof, no writes.
 b.remotecheck()
 x=b.cfgread();sid=b.read(b.D/'candidate-stage.json')['deployment'];tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 qop=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def call(path):
  url='https://api.vercel.com'+path+'?'+urllib.parse.urlencode({'teamId':x['team']})
  q=urllib.request.Request(url,headers={'Authorization':'Bearer '+tok,'Accept':'application/json','User-Agent':'ez-demo-geometry-stage-proof'},method='GET')
  with qop.open(q,timeout=30) as r:
   raw=r.read(8*1024*1024+1);req(len(raw)<=8*1024*1024);return json.loads(raw,object_pairs_hook=b.uniq)
 def ident(p):return p.get('id') or p.get('uid')
 def project(p):return p.get('projectId') or (p.get('project') or {}).get('id')
 def dep(n,id):
  p=call('/v13/deployments/'+n);req(ident(p)==id and project(p)==x['project'] and p.get('readyState')=='READY');return p
 p=dep(sid,sid);req(p.get('target') in (None,'preview'))
 settings=p.get('projectSettings')
 if isinstance(settings,dict) and 'outputDirectory' in settings:req(settings['outputDirectory']=='.')
 meta=p.get('meta')or{}
 req(meta.get('ezDirectSource')==x['experimental_source'] and re.fullmatch('[a-f0-9]{64}',meta.get('ezDirectWire','')) and re.fullmatch('[a-f0-9]{64}',meta.get('ezDirectIndex','')))
 tree=call('/v6/deployments/'+sid+'/files')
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
 walk(tree);req(len(actual)==409 and 'index.html' in actual)
 req(len([k for k in actual if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)])==107)
 dep(x['alias'],x['deployment'])
 v={'wire':meta['ezDirectWire'],'index':meta['ezDirectIndex'],'files':actual};p=b.D/'staged-B.json'
 if p.exists():req(b.read(p)==v)
 else:b.put(p,v)
 print('EZ_SYNC_STAGE_PROOF_REMOTE pass protected_candidate=1 exact409=1 tutorials107=1 fixed_A_unchanged=1 metadata_exact=1 production=0',flush=True)
def reverse_check(x,src):
 path=m.PATH;b.checkrepo(src,x['experimental_source'])
 req(b.git(src,'show','-s','--format=%P','HEAD')==x['candidate_source'])
 req(b.git(src,'merge-base',x['previous_source'],'HEAD')==x['previous_source'])
 req(b.git(src,'diff','--name-status','--no-renames',x['previous_source'],'HEAD').splitlines()==['M\t'+k for k in b.CHANGES])
 req(b.git(src,'diff','--name-status','--no-renames',x['candidate_source'],'HEAD')=='M\t'+path)
 req(b.git(src,'diff','--numstat','--no-renames',x['candidate_source'],'HEAD')=='6\t1\t'+path)
 original=m.gitbytes(src,'show',x['candidate_source']+':'+path);candidate=(src/path).read_bytes()
 req(m.blob(original)==x['baseline_winter_blob'] and m.blob(candidate)==x['experimental_blob'] and original!=candidate)
 patch=m.gitbytes(src,'diff','--binary','--no-ext-diff','--no-renames',x['candidate_source'],'HEAD','--',path)
 req(0<len(patch)<=65536);root=b.D/'reverse';p=root/path;p.parent.mkdir(parents=True,mode=0o700);p.write_bytes(candidate)
 for args in (['--check'],[]):
  q=subprocess.run(['git','apply','--no-index','--reverse',*args,'-'],cwd=root,input=patch,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=b.envsafe(),timeout=10);req(q.returncode==0)
 req(p.read_bytes()==original and m.blob(p.read_bytes())==x['baseline_winter_blob']);shutil.rmtree(root)
 print('EZ_SYNC_STAGE_PROOF_DELTA pass direct_parent=1 files=1 additions=6 deletions=1 reverse_exact=1 production=0',flush=True)
def prepare():
 x=b.cfgread();r=b.read(b.D/'staged-B.json');x2={**x,'candidate_source':x['experimental_source'],'index_sha256':r['index']}
 if b.LANE=='old':
  b.prepare();b.render(x2)
  return
 old=b.R/'.geom-prior-dist/dist';historic=b.R/'.ez-period-historic';proof=b.R/'.geom-proof';src=b.R/'.ez-period-candidate'
 req(b.git(b.R,'rev-parse','HEAD')=='ab5c09d7b85709d64a33d937cdacc6100909954f' and not b.git(b.R,'status','--porcelain','--untracked-files=no'))
 for p,ref in [(old.parent,x['geometry_old_dist']),(proof,x['proof_ref']),(historic,x['historical_ref'])]:b.checkrepo(p,ref)
 reverse_check(x,src);b.render(x2)
 req((old/'SOURCE_COMMIT').read_text().strip()==x['geometry_old_source'] and (old/'BUILD_RUN_ID').read_text().strip()=='51944505187')
 b.capt(['python3','ci/hark-geometry-prior-proof.py',str(old),str(proof/'FILE_SHA256SUMS'),'stamped'],'oldproof')
 a=b.maps(old);req({'SOURCE_COMMIT','BUILD_RUN_ID','SMOKE_RESULT.txt'}.issubset(a));a={k:p for k,p in a.items() if k not in ('SOURCE_COMMIT','BUILD_RUN_ID','SMOKE_RESULT.txt')}
 req(len(a)==413 and b.canonical(a)==x['geometry_old_manifest'] and b.H(a['index.html'].read_bytes())==x['geometry_old_index'] and b.wire(a)==x['geometry_old_wire'])
 f=historic/'harness/notice-fixture.readonly';req(f.is_file() and not f.is_symlink() and b.H(f.read_bytes())==x['historical_fixture_sha256'])
 dest=b.P/'notice-deploy-workflow.yml';req(not dest.exists());shutil.copyfile(f,dest);dest.chmod(0o600)
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 env=b.envsafe();home=b.D/'home';home.mkdir(mode=0o700);env['HOME']=str(home);env['npm_config_cache']=str(b.D/'cache');out=b.P/'shop-period-after'
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'npm',src,env,480)
 b.capt(['npm','run','build','--','--outDir',str(out)],'build',src,env,480)
 z=b.maps(out);req(len(z)==413 and {k for k in z if b.blocked(k)}==b.EXCLUDED)
 req(Counter(map(m.identity,a))==Counter(map(m.identity,z)))
 req(all(b.H(a[k].read_bytes())==b.H(z[k].read_bytes()) for k in a if m.identity(k)[0]=='stable' and k!='index.html'))
 for name in ('landing01.html','index.html'):req(b'seasonal-pointer-20261210-demo-overlap-r7.js?v=20261230' in z[name].read_bytes())
 tutorials=[k for k in z if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tutorials)==107)
 for k in tutorials:
  data=z[k].read_bytes();req(data[:4]==b'RIFF' and data[8:12]==b'WEBP' and data==(src/'public'/k).read_bytes())
 fixture=b.read(b.R/'ci/hark-doc-carousel-fixture-r4.json');assets=fixture['assets'];req(len(assets)==18 and len({v['path'] for v in assets})==18)
 for o in assets:
  k=o['path'].lstrip('/');req(k in a and k in z)
  for t in (a,z):
   data=t[k].read_bytes();req(data[:4]==b'RIFF' and data[8:12]==b'WEBP' and len(data)==o['size'] and m.blob(data)==o['git'])
 req({k:b.S(v.read_bytes()) for k,v in z.items() if k not in b.EXCLUDED}==r['files'] and b.H(z['index.html'].read_bytes())==r['index'] and b.wire(z)==r['wire'])
 manifest=b.canonical(z);req(manifest!=x['geometry_old_manifest']);b.put(b.D/'candidate.json',{'manifest':manifest,'index':r['index'],'wire':r['wire']})
 shutil.rmtree(src);shutil.rmtree(home);shutil.rmtree(b.D/'cache',ignore_errors=True)
 print('EZ_SYNC_STAGE_PROOF_PREPARE pass one_B_build=1 canonical413=1 exact_staged409=1 tutorials107=1 source_removed=1 production=0',flush=True)
def native():
 # Original strict native geometry and original verdict/rc remain untouched.
 try:b.native()
 finally:
  # Observational numeric sterile-frame evidence even on pre-product failure.
  try:
   f=b.D/'native.log';req(f.is_file() and f.stat().st_size<=8*1024*1024)
   for l in f.read_text(errors='replace').splitlines():
    if l.startswith(('HARK_STATIC_FRAME_ENV ','HARK_STATIC_COLD_FRAME_ENV ')):
     tag,raw=l.split(' ',1);q=json.loads(raw);g=q['gaps']
     req(type(g)is list and len(g)<=512 and all(type(v) in (float,int) and math.isfinite(v) and 0<=v<=30000 for v in g))
     out={'scope':'global' if tag=='HARK_STATIC_FRAME_ENV' else 'profile','max_gap':max(g,default=0),'visible':q.get('visible') is True,'focused':q.get('focused') is True}
     for k in ('count','elapsed','firstSix'):
      v=q[k];req(type(v) in (int,float) and math.isfinite(v) and 0<=v<=30000);out[k]=v
     print('EZ_SYNC_STAGE_PROOF_STERILE '+json.dumps(out,separators=(',',':')),flush=True)
  except Exception:print('EZ_SYNC_STAGE_PROOF_STERILE_UNAVAILABLE observational_only=1',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);action=sys.argv[1];{'admit':admit,'remote':remote,'prepare':prepare,'native':native}[action]()
 except Exception as e:print('EZ_SYNC_STAGE_PROOF_FAIL class='+('http_'+str(e.code) if isinstance(e,urllib.error.HTTPError) else type(e).__name__)+' no_values=1 production=0',flush=True);sys.exit(78)
