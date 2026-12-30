import json,sys,re,shutil
from pathlib import Path
src,dst=map(Path,sys.argv[1:])
assert src.is_dir() and not src.is_symlink() and not dst.exists()
r=json.loads((src/'receipt.json').read_text())
assert set(r)=={'lane','viewport','theme','actualFixedHost','guestLoginUnsubmitted','syntheticDashboardAccount','productionTraffic','physicalIphone','strictPass','observed','images'}
assert re.fullmatch(r'(desktop|mobile390)-(light|dark)',r['lane'])
assert r['viewport']==([1440,900] if r['lane'].startswith('desktop') else [390,844]) and r['theme']==r['lane'].split('-')[1]
assert r['actualFixedHost'] is r['guestLoginUnsubmitted'] is r['syntheticDashboardAccount'] is True
assert r['productionTraffic'] is r['physicalIphone'] is r['strictPass'] is False
assert set(r['observed'])=={'winterScene','snowCap'} and all(type(v)is bool for v in r['observed'].values())
assert r['images']==['guest-login.png','dashboard.png'] and {p.name for p in src.iterdir()}==set(r['images'])|{'receipt.json'}
dst.mkdir(mode=0o700)
for name in r['images']:
 p=src/name;assert p.is_file() and not p.is_symlink() and 24<p.stat().st_size<=8388608
 b=p.open('rb').read(24)
 assert b[:8]==b'\x89PNG\r\n\x1a\n' and [int.from_bytes(b[16:20],'big'),int.from_bytes(b[20:24],'big')]==r['viewport']
 shutil.copyfile(p,dst/name)
(dst/'receipt.json').write_text(json.dumps(r,sort_keys=True)+'\n')
print('EZ_B18_FIXED_VISUAL checked_png=2 exact_native_dimensions=1 strict_vote=0 production=0')
