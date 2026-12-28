"""Exact original old WK-normal control, independent from local A/B arms."""
import sys,os,json,math,importlib.util
from pathlib import Path
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('geometry_base',here/'ez-demo-direct-geometry-r1.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
b.BRANCH='refs/heads/ci/ez-demo-direct-geometry-sync-ab-20261228-r1'
b.MARKER='ci/ez-demo-direct-geometry-sync-ab-20261228-r1.request'
b.FIELDS+=['baseline_winter_blob','experimental_source','experimental_blob']
env0=b.envsafe
def envsafe():
 e=env0();e['HARK_FULL_LANE']='geometry_webkit_old_normal';return e
b.envsafe=envsafe
def native():
 # Do not alter original receipt, outcome, sterile failure, or native return status.
 try:b.native()
 finally:
  # Best-effort numeric projection for failed sterile-profile diagnosis; not a gate.
  try:
   f=b.D/'native.log';assert f.is_file() and f.stat().st_size<=8*1024*1024
   for l in f.read_text(errors='replace').splitlines():
    if l.startswith(('HARK_STATIC_FRAME_ENV ','HARK_STATIC_COLD_FRAME_ENV ')):
     tag,raw=l.split(' ',1);q=json.loads(raw)
     g=q.get('gaps',[]);assert type(g)is list and len(g)<=512 and all(type(v) in (float,int) and math.isfinite(v) and 0<=v<=30000 for v in g)
     out={'scope':'global' if tag=='HARK_STATIC_FRAME_ENV' else 'profile','max_gap':max(g,default=0),'visible':q.get('visible') is True,'focused':q.get('focused') is True}
     for k in ('count','elapsed','firstSix'):
      v=q[k];assert type(v) in (int,float) and math.isfinite(v) and 0<=v<=30000;out[k]=v
     print('EZ_SYNC_OLD_STERILE '+json.dumps(out,separators=(',',':')),flush=True)
  except Exception:print('EZ_SYNC_OLD_STERILE_UNAVAILABLE observational_only=1',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);assert (b.LANE,b.ENGINE,b.MODE)==('old','webkit','normal')
  stage=sys.argv[1];{'admit':b.admit,'remote':b.remotecheck,'prepare':b.prepare,'native':native}[stage]()
 except Exception as e:print('EZ_SYNC_OLD_FAIL class='+type(e).__name__+' no_values=1 production=0',flush=True);sys.exit(78)
