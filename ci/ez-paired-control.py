"""One matched diagnostic arm, original byte-binding and native validation intact."""
import sys,os,importlib.util,shutil,json,math
from pathlib import Path
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('original_control',here/'ez-demo-direct-geometry-r1.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
b.MARKER='ci/ez-demo-direct-geometry-paired-20261228-r1.request'
b.BRANCH='refs/heads/ci/ez-demo-direct-geometry-paired-20261228-r1'
env0=b.envsafe
def envsafe():
 x=env0();x['HARK_FULL_LANE']='geometry_webkit_candidate_normal';return x
b.envsafe=envsafe
def native():
 path=b.R/'ci/hark-date-geometry-candidate-oci.sh';s=path.read_text()
 # Original OCI command, original native receipt and 2500/6 timing retained verbatim.
 a='python3 ci/hark-geometry-regression-adapt.py "$work/runner.cjs" ci/hark-geometry-regression-tail-webkit-split.cjs'
 assert s.count(a)==1;s=s.replace(a,a+'\npython3 ci/ez-paired-adapter.py "$work/runner.cjs"')
 a='  python3 ci/hark-geometry-regression-receipt-webkit-split.py "$raw"'
 assert s.count(a)==1;s=s.replace(a,'  python3 ci/ez-paired-projector.py "$raw" || true\n'+a)
 path.write_text(s)
 for n in ('ez-paired-adapter.py','ez-paired-projector.py'):shutil.copyfile(here/n,b.R/'ci'/n)
 native_ok=False
 try:b.native();native_ok=True
 except Exception:pass
 log=b.D/'native.log';assert log.is_file() and log.stat().st_size<=8*1024*1024
 rows=[]
 for line in log.read_text(errors='replace').splitlines():
  if line.startswith('EZ_PAIRED_SUMMARY '):rows.append(json.loads(line.split(' ',1)[1]))
  elif line.startswith('HARK_GEOMETRY_HOST_SNAPSHOT '):
   x=json.loads(line.split(' ',1)[1]);phase=x.get('phase');assert phase in ('before-container','after-container')
   def safe(q,keys):return {k:v for k,v in q.items() if k in keys and type(v) in (int,float) and math.isfinite(v) and 0<=v<10**16}
   p={k:safe(x.get(k,{}),{'avg10','avg60','avg300','total'}) for k in ('cpu_pressure','io_pressure','memory_pressure')}
   p.update({'phase':phase,'cpu':safe(x.get('cgroup_cpu',{}),{'nr_throttled','throttled_usec','usage_usec','nr_periods'})})
   print('EZ_PAIRED_HOST '+json.dumps(p,separators=(',',':')),flush=True)
  elif line.startswith('HARK_FULL_AGGREGATE_STATUS '):
   x=json.loads(line.split(' ',1)[1]);q={k:v for k,v in x.items() if k in ('samples','active_samples','missed_slots','unavailable','complete','thread_wait_available','node_clock_domain_verified','observational_only') and type(v) in (int,bool)}
   print('EZ_PAIRED_SCHEDULER '+json.dumps(q,separators=(',',':')),flush=True)
 assert len(rows)==1 and rows[0].get('same_runner_container') is True and rows[0].get('diagnostic_only') is True and rows[0].get('release_eligible') is False
 print('EZ_PAIRED_SUMMARY '+json.dumps(rows[0],separators=(',',':'),allow_nan=False),flush=True)
 print('EZ_PAIRED_NATIVE result='+('pass' if native_ok else 'fail')+' diagnostic_only=1 release_eligible=0 production=0',flush=True)
 if not native_ok:raise SystemExit(1)
if __name__=='__main__':
 try:
  os.umask(0o077);assert (b.LANE,b.ENGINE,b.MODE)==('candidate','webkit','normal')
  stage=sys.argv[1];{'admit':b.admit,'remote':b.remotecheck,'prepare':b.prepare,'native':native}[stage]()
 except Exception as e:print('EZ_PAIRED_FAIL class='+type(e).__name__+' diagnostic_only=1 release_eligible=0',flush=True);sys.exit(78)
