from pathlib import Path
import json,math,sys
p=Path(sys.argv[1]);rc=int(sys.argv[2]);assert p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024*1024
prefix='HARK_PAPER_ART_FAILURE '
rows=[json.loads(s[len(prefix):]) for s in p.read_text(errors='replace').splitlines() if s.startswith(prefix)]
assert len(rows)<=6 and (rc!=0 or not rows)
def num(v):return v is None or type(v) in (int,float) and math.isfinite(v) and abs(v)<=10**8
def box(v):return v is None or type(v) is list and len(v)==4 and all(num(n) for n in v)
def count(v):return type(v) is int and 0<=v<=10**5
for d in rows:
 assert set(d)=={'engine','round','mobile','reduce','osDark','phase','originLine','name','category','reason','state'}
 assert d['engine']=='webkit' and d['round'] in (1,2,3) and all(type(d[k]) is bool for k in ('mobile','reduce','osDark'))
 assert (d['phase'],d['originLine']) in (('before',1070),('after',1082))
 assert d['name'] in ('Error','TimeoutError','TypeError','ReferenceError','RangeError','SyntaxError','DOMException','InvalidStateError','IndexSizeError','EncodingError','TargetClosedError','other')
 assert d['category'] in ('responsive_count','banks_missing','asset_missing','asset_invisible','decode_error','canvas_or_image_state','svg_geometry','locator_timeout','locator_or_evaluate')
 assert d['reason'] in ('captured','unavailable','capture_error')
 st=d['state']
 if st is None:assert d['reason']!='captured'
 else:
  assert d['reason']=='captured' and set(st)=={'activeCount','sceneCount','artCount','rearCount','frontCount','rear','front','wrap','visible','viewport','rootDark','card','anchor','scene','arts'}
  assert all(count(st[k]) for k in ('activeCount','sceneCount','artCount','rearCount','frontCount')) and all(type(st[k]) is bool for k in ('rear','front','wrap','visible','rootDark'))
  assert type(st['viewport']) is list and len(st['viewport'])==2 and all(count(v) for v in st['viewport'])
  assert all(box(st[k]) for k in ('card','anchor','scene'))
  assert [a['kind'] for a in st['arts']]==['cabin','tree','sleigh','snowman']
  for a in st['arts']:
   assert set(a)=={'kind','count','complete','naturalWidth','naturalHeight','rect','display','visibility','opacity'}
   assert count(a['count']) and (a['complete'] is None or type(a['complete']) is bool)
   assert all(a[k] is None or count(a[k]) for k in ('naturalWidth','naturalHeight')) and box(a['rect']) and num(a['opacity'])
   assert a['display'] in (None,'none','other') and a['visibility'] in (None,'visible','other')
 print(prefix+json.dumps(d,separators=(',',':'),allow_nan=False),flush=True)
print('HARK_PAPER_ART_RECEIPT original_rc=%d failure_records=%d no_retry=1'%(rc,len(rows)))
