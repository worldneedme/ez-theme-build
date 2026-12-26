from pathlib import Path
import sys,re,json,shutil,struct
src,dst=map(Path,sys.argv[1:]);assert src.is_dir() and not src.is_symlink() and not dst.exists()
name=src.name
assert name==dst.name and (name in {'hark-ui-evidence','hark-width-visual','hark-notice-ink-evidence','hark-shop-period-evidence','hark-snow-b-evidence','hark-snow-b-frames','hark-topbar-live-evidence','hark-doc-carousel-live-chromium','hark-doc-carousel-live-webkit'})
paths=list(src.rglob('*'));assert len(paths)<=240 and all(not x.is_symlink() for x in paths)
dst.mkdir(mode=0o700)
n=0
for x in sorted(paths):
 rel=x.relative_to(src);parts=rel.parts
 assert all(re.fullmatch(r'[A-Za-z0-9_.-]{1,120}',i) and i not in ('.','..') for i in parts)
 if x.is_dir():
  assert name=='hark-snow-b-frames' and len(parts)==1
  (dst/rel).mkdir(mode=0o700)
  continue
 assert x.is_file() and 0<x.stat().st_size<=8388608
 if name=='hark-snow-b-frames':
  assert len(parts)==2 and re.fullmatch(r'\d{3}\.png',parts[1]) and x.suffix=='.png'
 else:
  assert len(parts)==1 and (x.suffix=='.png' or x.name=='receipt.json')
 if x.suffix=='.png':
  b=x.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n'
  w,h=struct.unpack('>II',b[16:24]);assert 1<=w<=4096 and 1<=h<=4096
 else:assert type(json.loads(x.read_text())) is dict
 shutil.copyfile(x,dst/rel);(dst/rel).chmod(0o600);n+=1
assert n>0
print('HARK_OCI_OUTPUT names='+name+' files='+str(n)+' whitelist=1')
