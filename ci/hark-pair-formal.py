"""Static draft: classify actual native evidence, never turn a failed gate green."""
from pathlib import Path
import json,math,re

def req(x):
 if not x: raise ValueError('pair receipt rejected')
def number(x):
 req(type(x) in (int,float) and math.isfinite(x));return x
def classify(path,native_rc):
 p=Path(path);req(p.is_file() and not p.is_symlink() and p.stat().st_size<=64*1024*1024)
 data=[];sterile=[];failure=[];receipts=[]
 for line in p.read_text(errors='replace').splitlines():
  if line.startswith('HARK_GEOMETRY_REGRESSION '):
   d=json.loads(line.split(' ',1)[1]);req((d['engine'],d['lane'],d['mode'])==('webkit','candidate','normal'));data.append(d)
  elif line.startswith(('HARK_STATIC_FRAME_ENV ','HARK_STATIC_COLD_FRAME_ENV ')):
   tag,raw=line.split(' ',1);sterile.append((tag,json.loads(raw)))
  elif line.startswith('HARK_GEOMETRY_CONTROL result=fail'):failure.append(line)
  elif line.startswith('HARK_GEOMETRY_ARM_RECEIPT '):receipts.append(line)
 req(len(data)<=2000 and len(receipts)==1)
 m=re.fullmatch(r'HARK_GEOMETRY_ARM_RECEIPT engine=webkit lane=candidate mode=normal rc=(\d+) rows=(\d+) deployment=0 production=0',receipts[0]);req(m and int(m[1])==native_rc and int(m[2])==len(data))
 def phase(name):return [d for d in data if d['phase']==name]
 req([(x['step'],x['state']) for x in phase('stage')]==[(step,state) for step in ('launch','sterile-global','sterile-profile','open') for state in ('begin','pass')])
 req([x[0] for x in sterile]==['HARK_STATIC_FRAME_ENV','HARK_STATIC_COLD_FRAME_ENV']);g,s=[x[1] for x in sterile]
 req(all(x['engine']=='webkit' and x['visible'] is True and x['focused'] is True and number(x['elapsed'])<=1000 for x in (g,s)))
 req(g['count']==6 and s['count']>=6 and s['firstSix']<=1000 and sum(s['gaps'])>=319 and max(s['gaps'])<=100)
 req(len(phase('cold'))==1);cold=phase('cold')[0]
 if native_rc==0:
  req(cold['passed']==1 and not failure and len(phase('arm-pass'))==1 and phase('arm-pass')[0]['coldPassed'] is True)
  frames=cold['frames'];ready=number(cold['ready']);req(type(frames) is int and frames>=6 and ready<=2500)
  # Native rc0 already independently requires normal/cancel, route reentry and listener lifecycle.
  return {'outcome':'strict_pass','native_rc':0,'cold_passed':True,'ready_ms':ready,'ready_frames':frames,'reason':'none'}
 # Negative evidence only if original strict candidate witness reached its actual cold deadline,
 # but separate controlled native geometry still passed. No generic assertion/transport/host failure counts.
 req(native_rc==1 and failure==['HARK_GEOMETRY_CONTROL result=fail stage=diagnostic-cold-failed kind=cold'])
 req(cold['passed']==0 and cold['reason'] in ('deadline','frame-deadline') and number(cold['readyMs'])>=2500)
 req(type(cold['frames']) is int and cold['frames']>=1 and type(cold['readyFrames']) is int and 0<=cold['readyFrames']<6)
 req(len(phase('transition-result'))==1 and len(phase('seed'))==1 and phase('seed')[0]['stable']==6 and not phase('arm-pass'))
 d=phase('transition-result')[0];rows=phase('transition-frame')
 req(d['cancel'] is False and d['kind']=='aligned' and d['stable']>=6 and number(d['firstReady'])<=2500 and 0<=d['maxStale']<6)
 req(len(rows)==d['frames'] and [x['ordinal'] for x in rows]==list(range(len(rows))))
 req(all(x['same'] is True and x['loaded'] is True and x['foreground'] is True and x['cancel'] is False for x in rows))
 ends=[number(e['ms']) for e in d['events'] if e['kind']=='transitionend'];req(ends);end=max(ends)
 streak=best=0
 for x in rows:
  delta=x['delta'];req(type(delta) is list and len(delta)==3)
  stale=x.get('postEnd',False) is True and number(x['ms'])>=end and abs(number(x['y']))<=.02 and abs(number(delta[1])-3)<=.2 and abs(number(delta[0]))<=.2 and abs(number(delta[2]))<=.2
  streak=streak+1 if stale else 0;best=max(best,streak)
 req(best==d['maxStale'] and all(x.get('postEnd') is True and number(x['ms'])>=end and abs(number(x['y']))<=.02 and all(abs(number(v))<=.2 for v in x['delta']) for x in rows[-6:]))
 req(len(phase('diagnostic-only'))==1 and phase('diagnostic-only')[0]['coldPassed'] is False and phase('diagnostic-only')[0]['releaseEligible'] is False)
 return {'outcome':'cold_deadline_failed','native_rc':1,'cold_passed':False,'ready_ms':cold['readyMs'],'ready_frames':cold['readyFrames'],'reason':cold['reason']}
