import json,math,re,shutil,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);assert src.is_dir() and not src.is_symlink() and not dst.exists()
r=json.loads((src/'receipt.json').read_text())
assert set(r)=={'lane','viewport','syntheticAccount','syntheticClock','previewOnly','strictPass','physicalIphone','observed','category','cropHeight','measurements','images'}
assert re.fullmatch(r'(desktop|mobile390|mobile320)-(light|dark)',r['lane'])
w,h=(320,740) if r['lane'].startswith('mobile320') else (390,844) if r['lane'].startswith('mobile390') else (1440,900)
assert r['viewport']==[w,h] and r['syntheticAccount'] is r['previewOnly'] is True and r['syntheticClock'] is r['strictPass'] is r['physicalIphone'] is False
assert type(r['observed']) is bool
assert r['category'] is None if r['observed'] else r['category'] in ('timeout','assert','other')
assert r['cropHeight'] is None or type(r['cropHeight']) is int and 1<=r['cropHeight']<=h
assert isinstance(r['images'],list) and len(set(r['images']))==len(r['images']) and set(r['images'])<={'full.png','top-strip.png','blocked.png'}
assert {x.name for x in src.iterdir()}==set(r['images'])|{'receipt.json'}
num=lambda x:type(x) in (float,int) and math.isfinite(x) and -10000<=x<=10000
rect=lambda v:isinstance(v,list) and len(v)==4 and all(num(x) for x in v) and v[0]<=v[2] and v[1]<=v[3]
m=r['measurements']
if r['observed']:assert set(r['images'])=={'full.png','top-strip.png'} and m is not None
if m is not None:
 assert set(m)=={'card','anchor','strip','headers','art','paintGaps','documentWidth','theme','holidayActive'}
 assert all(rect(m[k]) for k in ('card','anchor','strip')) and len(m['headers'])<=12 and all(rect(v) for v in m['headers'])
 assert type(m['documentWidth']) is int and 0<=m['documentWidth']<=10000 and m['theme'] in ('','light','dark') and type(m['holidayActive']) is bool
 assert len(m['paintGaps'])==3 and all(num(n) for n in m['paintGaps'])
 assert [v['id'] for v in m['art']]==['cabin','tree','sleigh','snowman']
 for row in m['art']:
  assert set(row)=={'id','natural','rect','paint','fringe','ink','headerClearance','cardEdge','animationNone','pointerNone','altEmpty','sameOrigin'}
  assert len(row['natural'])==2 and all(type(x) is int and 0<x<=4096 for x in row['natural'])
  assert all(rect(row[k]) for k in ('rect','paint','fringe')) and len(row['ink'])==2 and all(num(x) and x>=0 for x in row['ink'])
  assert row['headerClearance'] is None or num(row['headerClearance'])
  assert num(row['cardEdge']) and all(type(row[k]) is bool for k in ('animationNone','pointerNone','altEmpty','sameOrigin'))
dst.mkdir(mode=0o700)
for p in src.iterdir():
 assert p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=8388608
 if p.suffix=='.png':
  b=p.open('rb').read(24);expected=[w,r['cropHeight']] if p.name=='top-strip.png' else [w,h]
  assert b[:8]==b'\x89PNG\r\n\x1a\n' and [int.from_bytes(b[16:20],'big'),int.from_bytes(b[20:24],'big')]==expected
 shutil.copyfile(p,dst/p.name)
print('EZ_A2_VISUAL observed='+str(int(r['observed']))+' png='+str(len(r['images']))+' strict_pass=0')
