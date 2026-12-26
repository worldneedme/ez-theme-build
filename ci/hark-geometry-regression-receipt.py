from pathlib import Path
import json,sys,re,math
p,engine,lane,mode,rc=sys.argv[1:];rc=int(rc)
assert engine in ('chromium','webkit') and lane in ('old','candidate') and mode in ('normal','cold-reduced')
path=Path(p);assert path.is_file() and not path.is_symlink() and path.stat().st_size<=4*1024*1024
allowed={'old','candidate','normal','cold-reduced','chromium','webkit','cold','seed','transition-frame','transition-result','route-reentry','cleanup-reentry','listener-lifecycle','add','remove','arm-pass','other','parse','frame-deadline','deadline','board','card','body','visible','block','relative','static','transitionrun','transitionstart','transitionend','transitioncancel','aligned','expected_stale','bad_transition_start','setup_deadline','identity_or_art','missing_real_cancel','missing_real_end'}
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
data=[]
for line in path.read_text(errors='replace').splitlines():
 if line.startswith('HARK_GEOMETRY_REGRESSION '):
  d=json.loads(line.split(' ',1)[1]);assert (d['engine'],d['lane'],d['mode'])==(engine,lane,mode)
  data.append(d)
  print('HARK_GEOMETRY_REGRESSION '+json.dumps(clean(d),separators=(',',':'),allow_nan=False))
 elif line.startswith('HARK_GEOMETRY_CONTROL result=fail'):
  kind=line.split('kind=')[-1]
  print('HARK_GEOMETRY_CONTROL result=fail kind='+kind if kind in ('cold','assertion','other') else 'HARK_GEOMETRY_CONTROL result=fail kind=other')
if rc==0:
 def phase(name):return [d for d in data if d['phase']==name]
 assert len(phase('cold'))==1 and len(phase('arm-pass'))==1
 a=phase('arm-pass')[0];assert a['gateMs']==2500 and a['consecutive']==6 and a['tolerance']==.2 and a['controlled']==1
 assert a['negative']==(lane=='old') and a['routeReentry']==(lane=='candidate')
 expected=[False,True] if lane=='candidate' and mode=='normal' else [False]
 assert [x['cancel'] for x in phase('transition-result')]==expected
 assert len(phase('seed'))==len(expected) and all(x['stable']==6 for x in phase('seed'))
 for d in phase('transition-result'):
  rows=[x for x in phase('transition-frame') if x['cancel']==d['cancel']]
  assert len(rows)==d['frames'] and [x['ordinal'] for x in rows]==list(range(len(rows)))
  assert all(x['same'] and x['loaded'] and x['foreground'] for x in rows)
  assert any(e['kind']=='transitionend' for e in d['events'])
  if lane=='old':
   assert d['kind']=='expected_stale' and d['maxStale']>=6 and d['stale']>=6 and d['firstReady'] is None
   assert all(abs(x['delta'][1]-3)<=.2 and abs(x['delta'][0])<=.2 and abs(x['delta'][2])<=.2 for x in rows[-6:])
  else:
   assert d['kind']=='aligned' and d['stable']>=6 and d['firstReady']<=2500
   assert all(abs(x['y'])<=.02 and all(abs(v)<=.2 for v in x['delta']) for x in rows[-6:])
   if d['cancel']:assert d['sawIntermediate'] and d['reverse'] and d['release'] and any(e['kind']=='transitioncancel' for e in d['events'])
 if lane=='candidate':
  assert phase('cold')[0]['passed']==1 and len(phase('route-reentry'))==1 and phase('route-reentry')[0]['passed']==1
  assert len(phase('cleanup-reentry'))==1 and phase('cleanup-reentry')[0]['oldDetached'] and phase('cleanup-reentry')[0]['newCard']
  assert len(phase('listener-lifecycle'))==1
  ll=phase('listener-lifecycle')[0];assert ll['passed'] and ll['restored'] and ll['errors']==0 and len(ll['pairs'])==2
  one,two=ll['pairs'];assert one['callback']!=two['callback']
  for x in (one,two):
   a=[e for e in ll['rows'] if e['kind']=='add' and e['target']==x['target'] and e['callback']==x['callback'] and not e['capture']]
   assert len(a)==2 and {e['type'] for e in a}=={'transitionend','transitioncancel'}
  a=[e for e in ll['rows'] if e['kind']=='remove' and e['target']==one['target'] and e['callback']==one['callback'] and not e['capture']]
  assert len(a)==2 and {e['type'] for e in a}=={'transitionend','transitioncancel'}
  assert not any(e['kind']=='remove' and e['target']==two['target'] and e['callback']==two['callback'] for e in ll['rows'])
print('HARK_GEOMETRY_ARM_RECEIPT engine=%s lane=%s mode=%s rc=%d rows=%d deployment=0 production=0'%(engine,lane,mode,rc,len(data)))
