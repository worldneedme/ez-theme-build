"""Project paired blank/product numeric timing only. Diagnostic, never gate vote."""
import sys,json,math,os
from pathlib import Path
def check(v):
 if not v:raise ValueError()
def num(x,lo=0,hi=30000):
 check(type(x) in (int,float) and math.isfinite(x) and lo<=x<=hi);return round(x,3)
def stats(a):
 check(type(a)is list and len(a)<=512);q=sorted(num(x) for x in a)
 return {'count':len(q),'max':q[-1] if q else None,'p50':q[max(0,math.ceil(.5*len(q))-1)] if q else None,'p90':q[max(0,math.ceil(.9*len(q))-1)] if q else None}
def blank(q):
 check(q['position'] in ('before','after'))
 raw=q['stamps'];s=[num(x) for x in raw];check(1<=len(raw)<=512 and raw==sorted(raw))
 check(type(q['qualified'])is int and 0<=q['qualified']<=6 and q['qualified']==sum(x>=1000 for x in raw))
 check(all(type(q[k])is bool for k in ('expired','visible','focused')))
 r=num(q['ready_ms']);return {'position':q['position'],'frames':len(s),'qualified':q['qualified'],'ready_ms':r,'callback':stats(q['wait']),'eligible_callback_count':sum(x>=1000 for x in raw),'passed':q['qualified']==6 and not q['expired'] and q['visible'] and q['focused'] and r<=2500}
def product(q):
 check(q['lane']=='candidate' and q['engine']=='webkit' and q['mode'] in ('normal','cold-reduced') and q['mode']==os.environ['HARK_GEOMETRY_MODE'] and q['phase']=='cold')
 v=q['clockLedger'];check(v['lost']==0 and len(v['work'])<=512 and len(v['wait'])<=512)
 check(all(type(z['expired'])is bool for z in v['wait']))
 event=q['eventLedger'];check(event['lost']==0 and len(event['rows'])<=128);start=num(event['start'],0,600000)
 events=[]
 for z in event['rows']:
  check(z['role'] in ('card','wrapper') and z['event'] in ('transitionrun','transitionstart','transitionend','transitioncancel','animationstart','animationend','animationcancel') and type(z['trusted'])is bool)
  events.append({'role':z['role'],'event':z['event'],'t':num(z['ms']-start,-30000,30000),'trusted':z['trusted']})
 f=q['frameStates'];check(1<=len(f)<=512);rows=[]
 for z in f:
  check(type(z['eligible'])is bool and type(z['cardOK'])is bool)
  d=z['card'].get('delta');dy=None if d is None else num(d[1],-30000,30000)
  rows.append({'ms':num(z['ms']),'eligible':z['eligible'],'cardOK':z['cardOK'],'dy':dy,**{k:z['card'][k] for k in ('loaded','fadeDone','identity','portal','aligned') if type(z['card'].get(k)) is bool}})
 return {'lane':q['lane'],'mode':q['mode'],'raf_gaps':stats(q['rafGaps']),'passed':q['passed']==1,'ready_ms':num(q['ready'] if q['passed']==1 else q['readyMs']),'ready_frames':q['frames'] if q['passed']==1 else q['readyFrames'],'observed_frames':len(rows),'late_callbacks':sum(z['ms']>=1000 for z in rows),'work':stats(v['work']),'callback':stats([z['ms'] for z in v['wait'] if not z['expired']]),'deadline_wait':stats([z['ms'] for z in v['wait'] if z['expired']]),'frames':rows,'passive_events':events}
def project(p):
 check(p.is_file() and not p.is_symlink() and p.stat().st_size<=4*1024*1024)
 b=[];real=[]
 for l in p.read_text(errors='replace').splitlines():
  if l.startswith('HARK_PAIRED_BLANK '):b.append(blank(json.loads(l.split(' ',1)[1])))
  elif l.startswith('HARK_GEOMETRY_REGRESSION '):
   q=json.loads(l.split(' ',1)[1])
   if q['phase']=='cold':real.append(product(q))
 check([z['position'] for z in b]==['before','after'] and len(real)==1)
 return {'before':b[0],'product':real[0],'after':b[1],'same_runner_container':True,'diagnostic_only':True,'release_eligible':False}
if __name__=='__main__':
 try:print('EZ_PAIRED_SUMMARY '+json.dumps(project(Path(sys.argv[1])),separators=(',',':'),allow_nan=False),flush=True)
 except Exception:print('EZ_PAIRED_UNAVAILABLE diagnostic_only=1 release_eligible=0',flush=True);sys.exit(78)
