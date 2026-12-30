# Consume existing private capture after native execution only.
import json,math
from pathlib import Path
def project(p):
 def req(v):
  if not v:raise ValueError()
 def num(v,lo=0,hi=10000):
  req(type(v) in (int,float) and math.isfinite(v) and lo<=v<=hi);return v
 def pairs(q):
  out={}
  for k,v in q:req(k not in out);out[k]=v
  return out
 req(p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024*1024)
 samples=[]
 for line in p.read_text(errors='strict').splitlines():
  if not line.startswith('HARK_GEOMETRY_REGRESSION '):continue
  q=json.loads(line.split(' ',1)[1],object_pairs_hook=pairs)
  if q.get('phase')=='cold':samples.append(q)
 req(len(samples)==1);q=samples[0]
 req((q.get('lane'),q.get('engine'),q.get('mode'))==('candidate','webkit','normal') and type(q['passed']) is int and q['passed'] in (0,1))
 passed=q['passed']==1
 ready=num(q['ready'] if passed else q['readyMs'])
 reason='pass' if passed else q['reason']
 req(reason in ('pass','frame-deadline','deadline','route-or-search','foreground-lost','duplicate-active-sleigh','live-toggle-node-changed','missing-original-shadow','art-violated-static-contract-during-entry','art-drift-during-entry','live-toggle-inactive-or-card-unready'))
 rows=q['frameStates'];gaps=q['rafGaps'];req(type(rows)is list and type(gaps)is list and 1<=len(rows)==len(gaps)<=512)
 req(type(q['frames'])is int and q['frames']==(6 if passed else len(rows)))
 out=[];prev=None
 for i,r in enumerate(rows):
  req(type(r)is dict and type(r['eligible'])is bool and type(r['cardOK'])is bool)
  start=num(r['loopStartMs']);end=num(r['loopEndMs']);ms=num(r['ms']);rg=num(gaps[i])
  req(start<=end<=ready and start-.501<=ms<=end+.501)
  stamp=r['rafStampMs']
  if i==0:req(stamp is None and abs(rg-start)<=.11)
  else:
   stamp=num(stamp,-10000,10000)
   req(prev['end']<=start and stamp<=start+1 and abs(rg-(start-prev['start']))<=.11)
   if prev['stamp'] is not None:req(stamp>=prev['stamp'])
  out.append({'ordinal':i,'start_ms':start,'end_ms':end,'sync_ms':end-start,'await_ms':None if prev is None else start-prev['end'],'raf_native_stamp_ms':stamp,'raf_native_gap_ms':None if prev is None or prev['stamp'] is None else stamp-prev['stamp'],'eligible':r['eligible'],'card_ok':r['cardOK']})
  prev={'start':start,'end':end,'stamp':stamp}
 return {'original_passed':passed,'original_reason':reason,'original_ready_ms':ready,'observed_rows':len(out),'rows':out,'terminal_callback_unavailable':reason=='frame-deadline','terminal_after_last_end_ms':ready-prev['end'],'terminal_tail_cause':'unclassified_no_callback' if reason=='frame-deadline' else 'unclassified','clock':'same_page_monotonic_relative','diagnostic_vote':0,'strict_vote':0}
if __name__=='__main__':
 import sys
 try:
  print('EZ_B18_WK_LOOP_TIMELINE '+json.dumps(project(Path(sys.argv[1])),separators=(',',':'),sort_keys=True,allow_nan=False),flush=True)
 except Exception:
  print('EZ_B18_WK_LOOP_UNAVAILABLE reason=absent_or_closed_schema diagnostic_vote=0 strict_vote=0',flush=True);sys.exit(78)
