from pathlib import Path
import json,math,re,sys
raw,lane,stage,rc=sys.argv[1:];rc=int(rc)
assert lane in ('old','candidate') and stage in ('latency','route')
p=Path(raw);assert p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024*1024
enums={'old','candidate','passed','timeout','other','TypeError','ReferenceError','RangeError','SyntaxError','Error','light','dark','absent','unavailable','none','hidden','toggle','topbar-overlay','winter-overlay','dialog-overlay','before','input','input-microtask','mutation','final','pointerdown','pointerup','click','html','body','button','class','data-theme','aria-pressed','mouse','touch','pen'}
def clean(x,depth=0):
 assert depth<24
 if x is None or type(x) is bool:return x
 if type(x) in (int,float):
  assert math.isfinite(x) and abs(x)<=10**16
  return x
 if type(x) is str:return x if x in enums else 'redacted-enum'
 if type(x) is list:
  assert len(x)<=128
  return [clean(v,depth+1) for v in x]
 assert type(x) is dict and len(x)<=64
 return {k:clean(v,depth+1) for k,v in x.items() if re.fullmatch(r'[a-zA-Z0-9_-]{1,70}',k)}
rows=[]
for line in p.read_text(errors='replace').splitlines():
 if not line.startswith('HARK_THEME_ROUTE_DIAG '):continue
 d=json.loads(line.split(' ',1)[1])
 assert set(d)=={'profile','outcome','clickReturned','setup','trace','pageErrors'}
 pr=d['profile'];assert set(pr)=={'round','mobile','reduce','osDark','originLine','measuredDark'}
 assert pr['round'] in (1,2,3) and pr['originLine']==1075 and all(type(pr[k]) is bool for k in ('mobile','reduce','osDark','measuredDark'))
 assert pr['reduce']==(pr['round']==2) and pr['osDark']==(pr['round']%2==0 if pr['mobile'] else pr['round']%2!=0)
 assert type(d['setup']) is bool and type(d['clickReturned']) is bool and d['outcome'] in ('passed','timeout','other') and len(d['pageErrors'])<=16
 tr=d['trace']
 if tr is not None:
  assert set(tr)=={'profile','rows','lost','restored'} and tr['profile']==pr and type(tr['lost']) is int and tr['lost']>=0 and type(tr['restored']) is bool
  assert 1<=len(tr['rows'])<=128 and all(x['kind'] in ('before','input','input-microtask','mutation','final') for x in tr['rows'])
  assert all(type(x['ms']) in (int,float) and math.isfinite(x['ms']) and x['ms']>=0 for x in tr['rows'])
  assert all(b['ms']>=a['ms'] for a,b in zip(tr['rows'],tr['rows'][1:]))
 rows.append(d)
 print('HARK_THEME_ROUTE_DIAG '+json.dumps({'lane':lane,**clean(d)},separators=(',',':'),allow_nan=False))
assert len(rows)<=6 and len({(d['profile']['round'],d['profile']['mobile']) for d in rows})==len(rows)
if rc==0:
 if stage=='latency':assert not rows
 else:
  assert [(d['profile']['round'],d['profile']['mobile']) for d in rows]==[(n,m) for n in (1,2,3) for m in (False,True)]
  for d in rows:
   tr=d['trace'];assert d['setup'] and d['clickReturned'] and d['outcome']=='passed' and tr and tr['lost']==0 and tr['restored']
   assert tr['rows'][0]['kind']=='before' and tr['rows'][-1]['kind']=='final'
   assert any(x['kind']=='input' and x.get('event')=='click' and x.get('trusted') is True and x.get('pathToggle') is True for x in tr['rows'])
print('HARK_THEME_DIAG_RECEIPT lane=%s stage=%s original_rc=%d traces=%d deployment=0 production=0'%(lane,stage,rc,len(rows)))
