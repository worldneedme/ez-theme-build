from pathlib import Path
import json,math,re,sys
raw,lane,stage,rc=sys.argv[1:];rc=int(rc)
assert lane in ('old','candidate') and stage in ('latency','route')
p=Path(raw);assert p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024*1024
enums={'old','candidate','passed','timeout','other','TypeError','ReferenceError','RangeError','SyntaxError','Error','light','dark','absent','unavailable','none','hidden','toggle','topbar-overlay','winter-overlay','dialog-overlay','before','input','input-microtask','mutation','final','pointerdown','pointerup','click','html','body','button','class','data-theme','aria-pressed','mouse','touch','pen','sample-failed'}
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
 assert set(d)=={'profile','outcome','setup','clickReturned','trace','pageErrors'}
 pr=d['profile'];assert set(pr)=={'round','mobile','reduce','osDark','originLine','measuredDark'}
 assert pr['round'] in (1,2,3) and pr['originLine']==1075 and all(type(pr[k]) is bool for k in ('mobile','reduce','osDark','measuredDark'))
 assert pr['reduce']==(pr['round']==2) and pr['osDark']==(pr['round']%2==0 if pr['mobile'] else pr['round']%2!=0)
 assert type(d['setup']) is bool and type(d['clickReturned']) is bool and d['outcome'] in ('passed','timeout','other') and len(d['pageErrors'])<=16
 tr=d['trace']
 if tr is not None:
  assert set(tr)=={'profile','rows','lost','restored'} and tr['profile']==pr and type(tr['lost']) is int and tr['lost']>=0 and type(tr['restored']) is bool
  assert 1<=len(tr['rows'])<=128 and all(x['kind'] in ('before','input','input-microtask','mutation','final') for x in tr['rows'])
  # Validate safe bounded scalar schema before output, but preserve raw order and raw timestamp anomalies.
  for row in tr['rows']:
   assert type(row.get('ordinal')) is int and 0<=row['ordinal']<128
   assert type(row.get('depth')) is int and 0<=row['depth']<128
   assert type(row.get('complete')) is bool and row.get('sampleError') in (None,'sample-failed')
   assert all((row.get(k) is None or type(row.get(k)) in (int,float) and math.isfinite(row[k]) and abs(row[k])<=10**16) for k in ('ms','msAfter'))
  clean(tr)
 rows.append(d)
 safe=clean(d);trace=safe.pop('trace')
 print('HARK_THEME_ROUTE_DIAG_SUMMARY '+json.dumps({'lane':lane,**safe,'trace':None if trace is None else {k:v for k,v in trace.items() if k!='rows'}},separators=(',',':'),allow_nan=False),flush=True)
 if trace is not None:
  for row in trace['rows']:
   print('HARK_THEME_ROUTE_DIAG_ROW '+json.dumps({'lane':lane,'profile':safe['profile'],**row},separators=(',',':'),allow_nan=False),flush=True)

# Cross-record judgments occur only after all safe traces have been emitted; never reorder or discard.
invalid=0
for d in rows:
 tr=d['trace']
 if tr is None:
  invalid+=1;continue
 rr=tr['rows'];ord_ok=[x['ordinal'] for x in rr]==list(range(len(rr)));complete=all(x['complete'] and x['sampleError'] is None and type(x['state']) is dict for x in rr)
 backward=sum(a['ms'] is not None and b['ms'] is not None and b['ms']<a['ms'] for a,b in zip(rr,rr[1:]));interval=sum(x['ms'] is None or x['msAfter'] is None or x['ms']<0 or x['msAfter']<x['ms'] for x in rr)
 print('HARK_THEME_ROUTE_DIAG_CLOCK '+json.dumps({'lane':lane,'profile':d['profile'],'ordinalExact':ord_ok,'complete':complete,'startBackward':backward,'intervalInvalid':interval,'maxDepth':max(x['depth'] for x in rr)},separators=(',',':')),flush=True)
 if not ord_ok or not complete or backward or interval:invalid+=1
assert invalid==0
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
