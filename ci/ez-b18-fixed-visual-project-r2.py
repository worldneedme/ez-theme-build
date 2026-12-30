import json,sys,re,shutil
from pathlib import Path
src,dst=map(Path,sys.argv[1:3]);rc=int(sys.argv[3])
assert src.is_dir() and not src.is_symlink() and not dst.exists()
r=json.loads((src/'receipt.json').read_text())
assert set(r)=={'lane','viewport','theme','actualFixedHost','guestLoginUnsubmitted','syntheticDashboardAccount','productionTraffic','physicalIphone','strictPass','complete','failedPhase','errorClass','observed','images'}
assert re.fullmatch(r'(desktop|mobile390)-(light|dark)',r['lane'])
assert r['viewport']==([1440,900] if r['lane'].startswith('desktop') else [390,844]) and r['theme']==r['lane'].split('-')[1]
assert r['actualFixedHost'] is r['guestLoginUnsubmitted'] is True
assert r['productionTraffic'] is r['physicalIphone'] is r['strictPass'] is False
assert type(r['complete']) is bool and r['syntheticDashboardAccount'] is r['complete']
if r['complete']:
 assert rc==0 and r['failedPhase'] is None and r['errorClass']=='none'
 assert set(r['observed'])=={'winterScene','snowCap'} and all(type(v)is bool for v in r['observed'].values())
 assert r['images']==['guest-login.png','dashboard.png']
else:
 assert rc==1 and r['failedPhase'] in ('guest_capture','dashboard_context','dashboard_route','dashboard_goto','dashboard_login','dashboard_doc_proof','dashboard_visible','dashboard_theme','dashboard_capture')
 assert r['errorClass'] in ('timeout','assert','other') and r['observed'] is None and r['images']==['guest-login.png']
assert {p.name for p in src.iterdir()}==set(r['images'])|{'receipt.json'}
dst.mkdir(mode=0o700)
for name in r['images']:
 p=src/name;assert p.is_file() and not p.is_symlink() and 24<p.stat().st_size<=8388608
 b=p.open('rb').read(24)
 assert b[:8]==b'\x89PNG\r\n\x1a\n' and [int.from_bytes(b[16:20],'big'),int.from_bytes(b[20:24],'big')]==r['viewport']
 shutil.copyfile(p,dst/name)
r['actualRc']=rc
(dst/'receipt.json').write_text(json.dumps(r,sort_keys=True)+'\n')
print('EZ_B18_FIXED_VISUAL checked_png='+str(len(r['images']))+' exact_native_dimensions=1 complete='+str(int(r['complete']))+' strict_vote=0 production=0')
