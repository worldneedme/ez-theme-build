"""Exact staged-B versus local-C welcome-card fill trial; no deployment writes."""
import os,sys,json,re,math,subprocess,shutil,importlib.util,hashlib
from pathlib import Path
from collections import Counter
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('stage_proof',here/'ez-sync-stage-proof-control.py')
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
b=s.b;m=s.m
b.BRANCH='refs/heads/ci/ez-demo-direct-geometry-fill-ab-20261228-r1'
b.MARKER='ci/ez-demo-direct-geometry-fill-ab-20261228-r1.request'
b.FIELDS+=['fill_source','fill_base_blob','fill_blob']
ROLE=os.environ.get('FILL_ROLE','');ARM=os.environ.get('FILL_ARM','');PATH='src/views/dashboard/Dashboard.vue'
def req(v):b.req(v)
def validate():
 req(b.LANE=='candidate')
 req((ROLE=='B' and (b.ENGINE,b.MODE,ARM) in (('webkit','normal','b1'),('webkit','normal','b2'))) or
     (ROLE=='C' and ((b.ENGINE=='webkit' and b.MODE=='normal' and ARM in ('c1','c2')) or (b.ENGINE,b.MODE,ARM) in (('webkit','cold-reduced','cwr'),('chromium','normal','ccn'),('chromium','cold-reduced','ccr')))) or
     (ROLE=='visual' and (b.ENGINE,b.MODE,ARM) in (('chromium','normal','vch'),('webkit','normal','vwk'))))
def reverse(x,base,c):
 b.checkrepo(base,x['experimental_source']);b.checkrepo(c,x['fill_source'])
 req(b.git(c,'show','-s','--format=%P','HEAD')==x['experimental_source'])
 req(b.git(c,'diff','--name-status','--no-renames',x['experimental_source'],'HEAD')=='M\t'+PATH)
 req(b.git(c,'diff','--numstat','--no-renames',x['experimental_source'],'HEAD')=='4\t0\t'+PATH)
 old=(base/PATH).read_bytes();new=(c/PATH).read_bytes()
 req(m.blob(old)==x['fill_base_blob'] and m.blob(new)==x['fill_blob'] and old!=new)
 req(m.gitbytes(c,'show',x['experimental_source']+':'+PATH)==old)
 patch=m.gitbytes(c,'diff','--binary','--no-ext-diff','--no-renames',x['experimental_source'],'HEAD','--',PATH);req(0<len(patch)<=65536)
 root=b.D/'fill-reverse';p=root/PATH;p.parent.mkdir(parents=True,mode=0o700);p.write_bytes(new)
 for args in (['--check'],[]):
  q=subprocess.run(['git','apply','--no-index','--reverse',*args,'-'],cwd=root,input=patch,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=b.envsafe(),timeout=10);req(q.returncode==0)
 req(p.read_bytes()==old and m.blob(p.read_bytes())==x['fill_base_blob']);shutil.rmtree(root)
 print('EZ_FILL_DELTA pass direct_parent=1 files=1 additions=4 deletions=0 reverse_exact=1 production=0',flush=True)
def prepare():
 x=b.cfgread();base=b.R/'.ez-period-candidate';c=b.R/'.ez-period-fill'
 reverse(x,base,c)
 # B exact raw stage409 binding and one independent B build, original old immutable references.
 s.prepare()
 v=b.read(b.D/'candidate.json');a=b.maps(b.P/'shop-period-after');req(b.canonical(a)==v['manifest'] and b.wire(a)==v['wire'])
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 env=b.envsafe();home=b.D/'fill-home';home.mkdir(mode=0o700);env['HOME']=str(home);env['npm_config_cache']=str(b.D/'fill-cache');out=b.P/'shop-period-fill'
 b.capt(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],'fill-npm',c,env,480)
 b.capt(['npm','run','build','--','--outDir',str(out)],'fill-build',c,env,480)
 z=b.maps(out);req(len(z)==len(a)==413 and {k for k in z if b.blocked(k)}==b.EXCLUDED)
 req(Counter(map(m.identity,a))==Counter(map(m.identity,z)))
 req(all(b.H(a[k].read_bytes())==b.H(z[k].read_bytes()) for k in a if m.identity(k)[0]=='stable' and k!='index.html'))
 for name in ('landing01.html','index.html'):req(b'seasonal-pointer-20261210-demo-overlap-r7.js?v=20261230' in z[name].read_bytes())
 tutorials=[k for k in z if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tutorials)==107)
 for k in tutorials:
  data=z[k].read_bytes();req(data[:4]==b'RIFF' and data[8:12]==b'WEBP' and data==a[k].read_bytes()==(c/'public'/k).read_bytes())
 fixture=b.read(b.R/'ci/hark-doc-carousel-fixture-r4.json');assets=fixture['assets'];req(len(assets)==18 and len({v['path'] for v in assets})==18)
 for o in assets:
  k=o['path'].lstrip('/');req(k in a and k in z);data=z[k].read_bytes();req(data[:4]==b'RIFF' and data[8:12]==b'WEBP' and len(data)==o['size'] and m.blob(data)==o['git'])
 result={'manifest':b.canonical(z),'index':b.H(z['index.html'].read_bytes()),'wire':b.wire(z)}
 req(result['manifest']!=v['manifest'] and result['wire']!=v['wire'])
 req(any(k not in z or a[k].read_bytes()!=z[k].read_bytes() for k in a if m.identity(k)[0]=='compiled'))
 if ROLE=='C':
  b.put(b.D/'fill.json',result);os.replace(b.D/'fill.json',b.D/'candidate.json')
  b.render({**x,'candidate_source':x['fill_source'],'index_sha256':result['index']})
  shutil.rmtree(b.P/'shop-period-after');os.rename(out,b.P/'shop-period-after')
 elif ROLE=='B':shutil.rmtree(out)
 else:b.put(b.D/'fill.json',result)
 shutil.rmtree(c);shutil.rmtree(home);shutil.rmtree(b.D/'fill-cache',ignore_errors=True)
 print('EZ_FILL_INPUT role='+ROLE+' B_staged_exact409=1 local_C_exact413=1 local_C_wire409=1 both_builds=2 tutorials107=1 no_deploy=1',flush=True)
def native():
 native_ok=False
 try:b.native();native_ok=True
 except Exception:pass
 f=b.D/'native.log';req(f.is_file() and f.stat().st_size<=8*1024*1024);cold=[];sterile=[]
 for l in f.read_text(errors='replace').splitlines():
  if l.startswith(('HARK_STATIC_FRAME_ENV ','HARK_STATIC_COLD_FRAME_ENV ')):
   tag,raw=l.split(' ',1);q=json.loads(raw);g=q['gaps'];req(type(g)is list and len(g)<=512)
   sterile.append({'scope':'global' if tag=='HARK_STATIC_FRAME_ENV' else 'profile','max_gap':max([m.safe_num(i) for i in g],default=0),'count':m.safe_num(q['count']),'elapsed':m.safe_num(q['elapsed']),'first_six':m.safe_num(q['firstSix']),'visible':q['visible'] is True,'focused':q['focused'] is True})
  elif l.startswith('HARK_GEOMETRY_REGRESSION '):
   q=json.loads(l.split(' ',1)[1]);req((q['engine'],q['lane'],q['mode'])==(b.ENGINE,'candidate',b.MODE))
   if q['phase']=='cold':
    v={'passed':q['passed']==1,'ready_ms':m.safe_num(q['ready'] if q['passed']==1 else q['readyMs']),'ready_frames':m.safe_num(q['frames'] if q['passed']==1 else q['readyFrames'])}
    if q['passed']!=1:
     v['observed_frames']=m.safe_num(q['frames']);fs=q.get('frameStates',[]);req(type(fs)is list and len(fs)<=512);v['late_callbacks']=sum(m.safe_num(i['ms'])>=1000 for i in fs)
    cold.append(v)
 print('EZ_FILL_STERILE '+b.J({'arm':ARM,'rows':sterile}),flush=True)
 req(len(cold)==1 and [q['scope'] for q in sterile]==['global','profile'])
 if native_ok:req(cold[0]['passed'] and cold[0]['ready_ms']<=2500 and cold[0]['ready_frames']>=6)
 print('EZ_FILL_NATIVE '+b.J({'arm':ARM,'role':ROLE,'native':'pass' if native_ok else 'fail','cold':cold[0],'diagnostic_only':ROLE=='B','release_eligible':False,'production':False}),flush=True)
 with open(os.environ['GITHUB_OUTPUT'],'a') as out:out.write('observation=complete\nstrict_result='+('pass' if native_ok else 'fail')+'\n')
 if ROLE=='C' and not native_ok:raise SystemExit(1)
def visual():
 req(ROLE=='visual');env=b.envsafe();env.update({'GITHUB_WORKSPACE':str(b.R),'HARK_DOC_ENGINE':b.ENGINE,'HARK_PARITY_ENGINE':b.ENGINE})
 # Package/image setup exact inherited original. Visual is independent of every strict native arm.
 b.capt(['bash','ci/hark-doc-carousel-oci-r4.sh','setup'],'visual-setup',env=env,timeout=690)
 result=b.D/'visual';result.mkdir(mode=0o700)
 for role,dist,v in [('B',b.P/'shop-period-after',b.read(b.D/'candidate.json')),('C',b.P/'shop-period-fill',b.read(b.D/'fill.json'))]:
  z=b.maps(dist);req(b.canonical(z)==v['manifest'] and b.wire(z)==v['wire'] and b.H(z['index.html'].read_bytes())==v['index'])
  sub=result/role;sub.mkdir(mode=0o700)
  b.capt(['bash',str(here/'ez-fill-visual.sh'),role,str(dist),str(sub)],'visual-'+role,cwd=b.R,env=env,timeout=620)
 _,rc=b.capt(['python3',str(here/'ez-fill-visual-project.py'),str(result),b.ENGINE],'visual-proof',cwd=b.R,env=env,timeout=45,required=False)
 # Safe proof only. No PNG/raw JSON leaves private runner.
 log=b.D/'visual-proof.log';req(log.is_file() and log.stat().st_size<=65536)
 for l in log.read_text().splitlines():
  if re.fullmatch(r'EZ_FILL_VISUAL_PIXEL_MISMATCH count=[0-9]+ max=[0-9]+ production=0',l):print(l,flush=True)
  if rc==0 and re.fullmatch(r'EZ_FILL_VISUAL_PASS engine=(chromium|webkit) profiles=4 normal_events=8 zero_overlap=16 hit_targets=16 reduced_pixels_exact=4 production=0',l):
   print(l,flush=True)
   with open(os.environ['GITHUB_OUTPUT'],'a') as out:out.write('visual_result=pass\n')
   return
 raise RuntimeError()
if __name__=='__main__':
 try:
  os.umask(0o077);validate();stage=sys.argv[1];{'admit':s.admit,'remote':s.remote,'prepare':prepare,'native':native,'visual':visual}[stage]()
 except Exception as e:print('EZ_FILL_FAIL arm='+ARM+' class='+type(e).__name__+' no_values=1 production=0',flush=True);sys.exit(78)
