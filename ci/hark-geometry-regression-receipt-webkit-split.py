from pathlib import Path
import json,sys,re,math
p,engine,lane,mode,rc=sys.argv[1:];rc=int(rc)
assert engine in ('chromium','webkit') and lane in ('old','candidate') and mode in ('normal','cold-reduced')
path=Path(p);assert path.is_file() and not path.is_symlink() and path.stat().st_size<=4*1024*1024
allowed={'old','candidate','normal','cold-reduced','chromium','webkit','light','reduce','no-preference','cold','seed','transition-frame','transition-result','route-reentry','cleanup-reentry','listener-lifecycle','add','remove','arm-pass','other','parse','frame-deadline','deadline','board','card','body','visible','block','relative','static','transitionrun','transitionstart','transitionend','transitioncancel','aligned','observed_stale_recovered','observed_stale_deadline','lifecycle-reentry-1','lifecycle-reentry-2','stage','begin','pass','launch','sterile-global','sterile-profile','admission','open','controlled','same-engine-sterile-before-cold-contexts','same-profile-sterile-before-fresh-context','bad_transition_start','setup_deadline','identity_or_art','missing_real_cancel','missing_real_end','diagnostic-only','diagnostic-cold-failed'}
def clean(x,depth=0):
 assert depth<24
 if x is None or type(x) is bool:return x
 if type(x) in (int,float):
  assert math.isfinite(x) and abs(x)<=10**16
  return x
 if type(x) is str:return x if x in allowed else 'redacted-enum'
 if type(x) is list:
  assert len(x)<=2000
  return [clean(v,depth+1) for v in x]
 assert type(x) is dict and len(x)<=128
 return {k:clean(v,depth+1) for k,v in x.items() if re.fullmatch(r'[a-zA-Z0-9_-]{1,70}',k)}
data=[];sterile=[]
for line in path.read_text(errors='replace').splitlines():
 if line.startswith('HARK_GEOMETRY_REGRESSION '):
  d=json.loads(line.split(' ',1)[1]);assert (d['engine'],d['lane'],d['mode'])==(engine,lane,mode)
  data.append(d)
  print('HARK_GEOMETRY_REGRESSION '+json.dumps(clean(d),separators=(',',':'),allow_nan=False))
 elif line.startswith(('HARK_STATIC_FRAME_ENV ','HARK_STATIC_COLD_FRAME_ENV ')):
  tag,raw=line.split(' ',1);d=json.loads(raw);sterile.append((tag,d))
  print(tag+' '+json.dumps(clean(d),separators=(',',':'),allow_nan=False))
 elif line.startswith('HARK_GEOMETRY_CONTROL result=fail'):
  m=re.fullmatch(r'HARK_GEOMETRY_CONTROL result=fail stage=([a-z-]+) kind=(cold|assertion|other)',line)
  print('HARK_GEOMETRY_CONTROL result=fail stage='+m[1]+' kind='+m[2] if m and m[1] in allowed else 'HARK_GEOMETRY_CONTROL result=fail stage=other kind=other')
if rc==0:
 def phase(name):return [d for d in data if d['phase']==name]
 assert len(phase('cold'))==1 and len(phase('arm-pass'))==1
 assert [(x['step'],x['state']) for x in phase('stage')]==[(step,state) for step in ('launch','sterile-global','sterile-profile','open') for state in ('begin','pass')]
 assert [x[0] for x in sterile]==['HARK_STATIC_FRAME_ENV','HARK_STATIC_COLD_FRAME_ENV']
 g,s=[x[1] for x in sterile]
 assert all(x['engine']==engine and x['visible'] and x['focused'] and x['elapsed']<=1000 for x in (g,s))
 assert g['count']==6 and s['count']>=6 and s['firstSix']<=1000 and sum(s['gaps'])>=319 and max(s['gaps'])<=100
 a=phase('arm-pass')[0];assert a['gateMs']==2500 and a['consecutive']==6 and a['tolerance']==.2 and a['controlled']==1
 assert a['negative']==(lane=='old') and a['routeReentry']==(lane=='candidate')
 cold=phase('cold')[0]
 if a['coldPassed']:
  assert cold['passed']==1 and a['oldKnownNegativeCold'] is False
 else:
  assert lane=='old' and a['oldKnownNegativeCold'] is True and cold['passed']==0 and cold['reason'] in ('frame-deadline','deadline')
  c=cold['dom']['cardRect'];o=cold['dom']['origins'][0];b=o['anchorRect'];card=cold['card']
  assert cold['dom']['cardCount']==1 and cold['dom']['activeCount']==1 and o['parent']=='board'
  assert card['loaded'] and card['fadeDone'] and card['identity'] and card['opacity']>=.99 and card['portal'] and not card['aligned']
  assert abs(b[0]-c[0])<=.2 and abs(b[1]-c[1]-3)<=.2 and abs(b[2]-c[2])<=.2
 expected=[False,True] if lane=='candidate' and mode=='normal' else [False]
 assert [x['cancel'] for x in phase('transition-result')]==expected
 assert len(phase('seed'))==len(expected) and all(x['stable']==6 for x in phase('seed'))
 for d in phase('transition-result'):
  rows=[x for x in phase('transition-frame') if x['cancel']==d['cancel']]
  assert len(rows)==d['frames'] and [x['ordinal'] for x in rows]==list(range(len(rows)))
  assert all(x['same'] and x['loaded'] and x['foreground'] for x in rows)
  assert any(e['kind']=='transitionend' for e in d['events'])
  if lane=='old':
   assert d['kind'] in ('observed_stale_recovered','observed_stale_deadline') and d['maxStale']>=6
   end=max(e['ms'] for e in d['events'] if e['kind']=='transitionend')
   streak=best=0
   for x in rows:
    stale=x.get('postEnd',False) and x['ms']>=end and abs(x['y'])<=.02 and abs(x['delta'][1]-3)<=.2 and abs(x['delta'][0])<=.2 and abs(x['delta'][2])<=.2
    streak=streak+1 if stale else 0;best=max(best,streak)
   assert best==d['maxStale'] and best>=6
   if d['kind']=='observed_stale_deadline':
    assert d['stale']>=6 and d['firstReady'] is None and not d['originalDeadlinePassed'] and streak>=6
   else:assert d['originalDeadlinePassed'] and d['firstReady'] is not None and d['firstReady']<=2500
  else:
   assert d['kind']=='aligned' and d['stable']>=6 and d['firstReady']<=2500 and d['maxStale']<6
   end=max(e['ms'] for e in d['events'] if e['kind']=='transitionend')
   streak=best=0
   for x in rows:
    stale=x.get('postEnd',False) and x['ms']>=end and abs(x['y'])<=.02 and abs(x['delta'][1]-3)<=.2 and abs(x['delta'][0])<=.2 and abs(x['delta'][2])<=.2
    streak=streak+1 if stale else 0;best=max(best,streak)
   assert best==d['maxStale'] and best<6
   assert all(x.get('postEnd') and x['ms']>=end for x in rows[-6:])
   assert all(abs(x['y'])<=.02 and all(abs(v)<=.2 for v in x['delta']) for x in rows[-6:])
   if d['cancel']:assert d['sawIntermediate'] and d['reverse'] and d['release'] and any(e['kind']=='transitioncancel' for e in d['events'])
 if lane=='candidate':
  assert phase('cold')[0]['passed']==1 and len(phase('route-reentry'))==1 and phase('route-reentry')[0]['passed']==1
  assert len(phase('cleanup-reentry'))==1 and phase('cleanup-reentry')[0]['oldDetached'] and phase('cleanup-reentry')[0]['newCard']
  assert len(phase('listener-lifecycle'))==1
  ll=phase('listener-lifecycle')[0];assert ll['passed'] and ll['restored'] and ll['errors']==0 and len(ll['pairs'])==2
  one,two=ll['pairs'];assert one['callback']!=two['callback'] and all(x['active'] and all(abs(v)<=.2 for v in x['delta']) for x in (one,two))
  for n in (1,2):assert len(phase('lifecycle-reentry-'+str(n)))==1 and phase('lifecycle-reentry-'+str(n))[0]['passed']==1
  for x in (one,two):
   a=[e for e in ll['rows'] if e['kind']=='add' and e['target']==x['target'] and e['callback']==x['callback'] and not e['capture']]
   assert len(a)==2 and {e['type'] for e in a}=={'transitionend','transitioncancel'}
  a=[e for e in ll['rows'] if e['kind']=='remove' and e['target']==one['target'] and e['callback']==one['callback'] and not e['capture']]
  assert len(a)==2 and {e['type'] for e in a}=={'transitionend','transitioncancel'}
  final=(two['target'],two['callback'])
  # Every actually paired own-transform callback must either have both exact removals or be the final active pair.
  paired={(e['target'],e['callback']) for e in ll['rows'] if e['kind']=='add' and e['type']=='transitioncancel' and not e['capture']}
  assert final in paired
  for target,callback in paired:
   a=[e for e in ll['rows'] if e['kind']=='add' and e['target']==target and e['callback']==callback and not e['capture']]
   z=[e for e in ll['rows'] if e['kind']=='remove' and e['target']==target and e['callback']==callback and not e['capture']]
   assert len(a)==2 and {e['type'] for e in a}=={'transitionend','transitioncancel'}
   if (target,callback)==final:assert len(z)==0
   else:assert len(z)==2 and {e['type'] for e in z}=={'transitionend','transitioncancel'} and min(e['stamp'] for e in z)>=max(e['stamp'] for e in a)
print('HARK_GEOMETRY_ARM_RECEIPT engine=%s lane=%s mode=%s rc=%d rows=%d deployment=0 production=0'%(engine,lane,mode,rc,len(data)))
