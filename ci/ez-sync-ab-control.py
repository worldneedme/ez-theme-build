"""Exact A/B local geometry trial. A is fixed deployed byte reference, B never deployed."""
import os,sys,json,math,hashlib,re,shutil,subprocess,importlib.util
from pathlib import Path
from collections import Counter
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('geometry_base',here/'ez-demo-direct-geometry-r1.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
b.BRANCH='refs/heads/ci/ez-demo-direct-geometry-sync-ab-20261228-r1'
b.MARKER='ci/ez-demo-direct-geometry-sync-ab-20261228-r1.request'
b.FIELDS+=['baseline_winter_blob','experimental_source','experimental_blob']
ROLE=os.environ.get('AB_ROLE','');ARM=os.environ.get('AB_ARM','');PATH='src/components/common/WinterCardSnow.vue'
env0=b.envsafe
def envsafe():
 e=env0();e['HARK_FULL_LANE']='geometry_'+b.ENGINE+'_candidate_'+('reduced' if b.MODE=='cold-reduced' else 'normal');return e
b.envsafe=envsafe
def req(v):b.req(v)
def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def gitbytes(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.DEVNULL)
def validate_inputs():
 req(b.LANE=='candidate' and ((ROLE=='A' and b.ENGINE=='webkit' and b.MODE=='normal' and ARM in ('a1','a2')) or (ROLE=='B' and ((b.ENGINE=='webkit' and b.MODE=='normal' and ARM in ('b1','b2')) or (b.ENGINE,b.MODE,ARM) in (('webkit','cold-reduced','bwr'),('chromium','normal','bcn'),('chromium','cold-reduced','bcr'))))))
def reverse_check(x,src,exp):
 b.checkrepo(exp,x['experimental_source'])
 req(b.git(exp,'show','-s','--format=%P','HEAD')==x['candidate_source'])
 req(b.git(exp,'diff','--name-status','--no-renames',x['candidate_source'],'HEAD')=='M\t'+PATH)
 req(b.git(exp,'diff','--numstat','--no-renames',x['candidate_source'],'HEAD')=='6\t1\t'+PATH)
 original=(src/PATH).read_bytes();candidate=(exp/PATH).read_bytes()
 req(blob(original)==x['baseline_winter_blob'] and blob(candidate)==x['experimental_blob'] and original!=candidate)
 req(gitbytes(exp,'show',x['candidate_source']+':'+PATH)==original)
 # Reverse exact one-file Git patch into an isolated untracked scratch tree, no source edits.
 patch=gitbytes(exp,'diff','--binary','--no-ext-diff','--no-renames',x['candidate_source'],'HEAD','--',PATH)
 req(0<len(patch)<=65536);root=b.D/'reverse';p=root/PATH;p.parent.mkdir(parents=True,mode=0o700);p.write_bytes(candidate)
 for args in (['--check'],[]):
  q=subprocess.run(['git','apply','--no-index','--reverse',*args,'-'],cwd=root,input=patch,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=b.envsafe(),timeout=10);req(q.returncode==0)
 req(p.read_bytes()==original and blob(p.read_bytes())==x['baseline_winter_blob'])
 shutil.rmtree(root)
 print('EZ_SYNC_AB_DELTA pass direct_parent=1 files=1 additions=6 deletions=1 reverse_exact=1 production=0',flush=True)
def identity(k):
 m=re.fullmatch(r'(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)',k)
 return ('compiled',m[1],m[2]) if m else ('stable',k)
def prepare():
 x=b.cfgread();src=b.R/'.ez-period-candidate';exp=b.R/'.ez-period-experiment'
 b.checkrepo(src,x['candidate_source']);req(blob((src/PATH).read_bytes())==x['baseline_winter_blob'])
 reverse_check(x,src,exp)
 # Original baseline byte-binding always executes, even in B jobs.
 b.prepare()
 prior=b.read(b.D/'candidate.json');a=b.maps(b.P/'shop-period-after');req(b.canonical(a)==prior['manifest'] and b.wire(a)==prior['wire'])
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 env=b.envsafe();home=b.D/'experiment-home';home.mkdir(mode=0o700);env['HOME']=str(home);env['npm_config_cache']=str(b.D/'experiment-cache');out=b.P/'shop-period-experiment'
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'experiment-npm',exp,env,480)
 b.capt(['npm','run','build','--','--outDir',str(out)],'experiment-build',exp,env,480)
 z=b.maps(out)
 req(len(z)==len(a)==413 and {k for k in z if b.blocked(k)}==b.EXCLUDED)
 req(Counter(map(identity,a))==Counter(map(identity,z)))
 req(all(b.H(a[k].read_bytes())==b.H(z[k].read_bytes()) for k in a if identity(k)[0]=='stable' and k!='index.html'))
 for name in ('landing01.html','index.html'):req(b'seasonal-pointer-20261210-demo-overlap-r7.js?v=20261230' in z[name].read_bytes())
 tutorials=[k for k in z if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tutorials)==107)
 for k in tutorials:
  data=z[k].read_bytes();req(data[:4]==b'RIFF' and data[8:12]==b'WEBP' and data==a[k].read_bytes()==(exp/'public'/k).read_bytes())
 fixture=b.read(b.R/'ci/hark-doc-carousel-fixture-r4.json');assets=fixture['assets'];req(len(assets)==18 and len({v['path'] for v in assets})==18)
 for o in assets:
  k=o['path'].lstrip('/');req(k in a and k in z);data=z[k].read_bytes();req(data[:4]==b'RIFF' and data[8:12]==b'WEBP' and len(data)==o['size'] and blob(data)==o['git'])
 result={'manifest':b.canonical(z),'index':b.H(z['index.html'].read_bytes()),'wire':b.wire(z)}
 req(result['manifest']!=prior['manifest'] and result['wire']!=prior['wire'])
 req(any(k not in z or a[k].read_bytes()!=z[k].read_bytes() for k in a if identity(k)[0]=='compiled'))
 # Both roles perform the same two exact builds, then discard the unmeasured tree.
 if ROLE=='B':
  b.put(b.D/'candidate-B.json',result);os.replace(b.D/'candidate-B.json',b.D/'candidate.json')
  b.render({**x,'candidate_source':x['experimental_source'],'index_sha256':result['index']})
  shutil.rmtree(b.P/'shop-period-after');os.rename(out,b.P/'shop-period-after')
 else:shutil.rmtree(out)
 shutil.rmtree(exp);shutil.rmtree(home);shutil.rmtree(b.D/'experiment-cache',ignore_errors=True)
 print('EZ_SYNC_AB_INPUT role='+ROLE+' fixed_A_exact409=1 local_B_exact413=1 local_B_wire409=1 both_builds=2 real_tutorials107=1 source_removed=1 no_deploy=1',flush=True)
def safe_num(v):
 req(type(v) in (float,int) and math.isfinite(v) and 0<=v<=10**16);return v
def native():
 native_ok=False
 try:b.native();native_ok=True
 except Exception:pass
 # Exact original native wrapper validates all phases. This is diagnostic reporting only.
 # A strict failure is retained as data, never a candidate pass. All B must pass.
 log=b.D/'native.log';req(log.is_file() and log.stat().st_size<=8*1024*1024)
 cold=[];sterile=[]
 for line in log.read_text(errors='replace').splitlines():
  if line.startswith(('HARK_STATIC_FRAME_ENV ','HARK_STATIC_COLD_FRAME_ENV ')):
   tag,raw=line.split(' ',1);q=json.loads(raw);g=q.get('gaps',[])
   req(type(g)is list and len(g)<=512)
   s={'scope':'global' if tag=='HARK_STATIC_FRAME_ENV' else 'profile','count':safe_num(q['count']),'elapsed':safe_num(q['elapsed']),'first_six':safe_num(q['firstSix']),'max_gap':max([safe_num(i) for i in g],default=0),'visible':q['visible'] is True,'focused':q['focused'] is True};sterile.append(s)
  elif line.startswith('HARK_GEOMETRY_REGRESSION '):
   q=json.loads(line.split(' ',1)[1]);req((q['engine'],q['lane'],q['mode'])==(b.ENGINE,'candidate',b.MODE))
   if q['phase']=='cold':
    s={'passed':q['passed']==1,'ready_ms':safe_num(q['ready'] if q['passed']==1 else q['readyMs']),'ready_frames':safe_num(q['frames'] if q['passed']==1 else q['readyFrames'])}
    if q['passed']!=1:
     s['observed_frames']=safe_num(q['frames'])
     f=q.get('frameStates',[]);req(type(f)is list and len(f)<=512)
     s['late_callbacks']=sum(safe_num(z['ms'])>=1000 for z in f)
     s['frames']=[{'ms':safe_num(z['ms']),'eligible':z['eligible'] is True,'cardOK':z['cardOK'] is True} for z in f]
    cold.append(s)
 # A pre-product sterile failure is not an interpretable A/B result.
 req(len(cold)==1 and [z['scope'] for z in sterile]==['global','profile'])
 if native_ok:req(cold[0]['passed'] and cold[0]['ready_ms']<=2500 and cold[0]['ready_frames']>=6)
 print('EZ_SYNC_AB_RESULT '+b.J({'arm':ARM,'role':ROLE,'engine':b.ENGINE,'mode':b.MODE,'native':'pass' if native_ok else 'fail','cold':cold[0],'sterile':sterile,'diagnostic_only':ROLE=='A','release_eligible':False,'deployment_changed':False}),flush=True)
 with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('observation=complete\nstrict_result='+('pass' if native_ok else 'fail')+'\n')
 if ROLE=='B' and not native_ok:raise SystemExit(1)
if __name__=='__main__':
 try:
  os.umask(0o077);validate_inputs();stage=sys.argv[1];{'admit':b.admit,'remote':b.remotecheck,'prepare':prepare,'native':native}[stage]()
 except Exception as e:print('EZ_SYNC_AB_FAIL arm='+ARM+' class='+type(e).__name__+' no_values=1 production=0',flush=True);sys.exit(78)
