import hashlib,json,re,shutil,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);assert src.is_dir() and not src.is_symlink() and not dst.exists()
r=json.loads((src/'receipt.json').read_text());assert set(r)=={'lane','viewport','synthetic','previewOnly','strictPass','iphone','rows'}
assert r['lane'] in ('desktop-light','desktop-dark','mobile-light','mobile-dark') and r['viewport']==([390,844] if r['lane'].startswith('mobile') else [1440,900])
assert r['synthetic'] is True and r['previewOnly'] is True and r['strictPass'] is False and r['iphone'] is False
items=['topbar','date-current','date-30','date-31','guide','doc','tilt','shop'];assert [x['item'] for x in r['rows']]==items
per={'topbar':{'scrolled'},'date-current':{'holidayActive','snow','sleigh'},'date-30':{'holidayActive','snow','sleigh'},'date-31':{'holidayActive','snow','sleigh'},'guide':{'background','barContent','barWidth','barColor'},'doc':{'desktopImage','dots','decoded'},'tilt':{'pressed','transform','origin'},'shop':{'healthy','warning','soldout','disabled'}}
allowed={'topbar-top','topbar-scrolled','date-current','date-30','date-31','guide','doc-article','doc-first','doc-next','tilt-idle','tilt-held','shop'}|{x+'-blocked' for x in items}
files=[]
for row in r['rows']:
 assert set(row) in ({'item','status','images','observations'},{'item','status','images','observations','category'})
 assert row['status'] in ('observed','blocked')
 if 'category' in row:assert row['status']=='blocked' and row['category'] in ('timeout','assert','other')
 assert isinstance(row['images'],list) and set(row['observations'])<=per[row['item']]
 for k,v in row['observations'].items():
  if isinstance(v,str):assert len(v)<=180 and re.fullmatch(r'[A-Za-z0-9.,"%()\- +]+',v)
  else:assert type(v) in (int,bool) and 0<=int(v)<=10000
 for name in row['images']:assert name.endswith('.png') and name[:-4] in allowed;files.append(name)
assert len(files)==len(set(files))<=24 and {p.name for p in src.iterdir()}==set(files)|{'receipt.json'}
dst.mkdir(mode=0o700)
for p in src.iterdir():
 assert p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=8388608
 if p.suffix=='.png':
  b=p.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n' and [int.from_bytes(b[16:20],'big'),int.from_bytes(b[20:24],'big')]==r['viewport']
 shutil.copyfile(p,dst/p.name)
print('EZ_MERGE_PREVIEW projected observed='+str(sum(x['status']=='observed' for x in r['rows']))+' blocked='+str(sum(x['status']=='blocked' for x in r['rows']))+' png='+str(len(files))+' strict_pass=0')
