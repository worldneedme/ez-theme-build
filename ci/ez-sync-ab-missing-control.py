"""Two previously missing observations only; do not alter either original native control."""
import os,sys,importlib.util,json,math
from pathlib import Path
here=Path(__file__).resolve().parent
old=os.environ.get('GEOMETRY_LANE')=='old'
name='ez-sync-ab-old-control.py' if old else 'ez-sync-ab-control.py'
spec=importlib.util.spec_from_file_location('exact_ab_control',here/name)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
b=m.b
b.BRANCH='refs/heads/ci/ez-demo-direct-geometry-sync-ab-missing-20261228-r1'
b.MARKER='ci/ez-demo-direct-geometry-sync-ab-missing-20261228-r1.request'
def native():
 # Original return/receipt unchanged; capture even a sterile-only A2 failure as observation.
 try:m.native()
 finally:
  if not old:
   try:
    f=b.D/'native.log';assert f.is_file() and f.stat().st_size<=8*1024*1024
    for l in f.read_text(errors='replace').splitlines():
     if l.startswith(('HARK_STATIC_FRAME_ENV ','HARK_STATIC_COLD_FRAME_ENV ')):
      tag,raw=l.split(' ',1);q=json.loads(raw);g=q['gaps']
      assert type(g)is list and len(g)<=512 and all(type(v) in (float,int) and math.isfinite(v) and 0<=v<=30000 for v in g)
      out={'scope':'global' if tag=='HARK_STATIC_FRAME_ENV' else 'profile','max_gap':max(g,default=0),'visible':q.get('visible') is True,'focused':q.get('focused') is True}
      for k in ('count','elapsed','firstSix'):
       v=q[k];assert type(v) in (int,float) and math.isfinite(v) and 0<=v<=30000;out[k]=v
      print('EZ_SYNC_MISSING_A2_STERILE '+json.dumps(out,separators=(',',':')),flush=True)
   except Exception:print('EZ_SYNC_MISSING_A2_STERILE_UNAVAILABLE observational_only=1',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077)
  if old:assert (b.LANE,b.ENGINE,b.MODE)==('old','webkit','normal')
  else:
   m.validate_inputs();assert (m.ROLE,m.ARM,b.LANE,b.ENGINE,b.MODE)==('A','a2','candidate','webkit','normal')
  stage=sys.argv[1]
  table={'admit':b.admit,'remote':b.remotecheck,'prepare':b.prepare if old else m.prepare,'native':native}
  table[stage]()
 except Exception as e:print('EZ_SYNC_MISSING_FAIL class='+type(e).__name__+' no_values=1 production=0',flush=True);sys.exit(78)
