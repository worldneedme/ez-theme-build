"""Project only bounded exact native date and foreground midnight observations."""
from pathlib import Path
from collections import Counter
import json,sys,hashlib,math,re
log=Path(sys.argv[1]);io=Path(sys.argv[2]);engine=sys.argv[3];mode=sys.argv[4]
assert engine in ('chromium','webkit') and mode in ('matrix','rollover') and log.is_file() and not log.is_symlink() and log.stat().st_size<=8388608
lines=log.read_text(errors='strict').splitlines()
natural=json.loads("[[\"2026-12-09\",false],[\"2026-12-26\",true],[\"2026-12-27\",true],[\"2026-12-30\",true],[\"2026-12-31\",true],[\"2027-01-01\",true],[\"2027-01-15\",true],[\"2027-01-16\",false],[\"2027-01-17\",false],[\"2027-02-01\",false],[\"2025-12-30\",true],[\"2025-12-31\",false],[\"2026-01-15\",false],[\"2027-12-30\",true],[\"2027-12-31\",false],[\"2028-01-15\",false]]")
landing=json.loads("[[\"2026-12-09\",false],[\"2026-12-10\",true],[\"2026-12-26\",true],[\"2026-12-27\",true],[\"2026-12-30\",true],[\"2026-12-31\",true],[\"2027-01-01\",true],[\"2027-01-15\",true],[\"2027-01-16\",false],[\"2027-01-17\",false],[\"2027-02-01\",false],[\"2025-12-30\",true],[\"2025-12-31\",false],[\"2026-01-15\",false],[\"2027-12-30\",true],[\"2027-12-31\",false],[\"2028-01-15\",false]]")
transitions=json.loads("[[\"2026-12-09\",\"2026-12-10\",false,true],[\"2026-12-30\",\"2026-12-31\",true,true],[\"2026-12-31\",\"2027-01-01\",true,true],[\"2027-01-15\",\"2027-01-16\",true,false],[\"2027-12-30\",\"2027-12-31\",true,false]]")
def iso(r):return '%04d-%02d-%02d'%(r['year'],r['month'],r['date'])
def num(v):return type(v) in (int,float) and math.isfinite(v)
if mode=='matrix':
 rows=[]
 for line in lines:
  if line.startswith('{'):
   r=json.loads(line)
   if r.get('pass') is True and r.get('engine')==engine:rows.append(r)
 probes=[r for r in rows if r.get('route') in ('dashboard','more') and r.get('extra') is False]
 extras=[r for r in rows if r.get('extra') is True]
 def item(r):
  assert set(r)=={'pass','engine','width','theme','route','date','month','year','holiday','sleigh','star','flake','path','query','effects','nav','extra','caseId'}
  assert r['sleigh'] is r['holiday'] and type(r['holiday'])is bool and type(r['caseId'])is str
  if r['holiday']:assert r['star'] is True
  if r['caseId']=='original-reduced':assert r['effects']==[['static',1,'none']]
  elif r['holiday']:assert len(r['effects'])==2 and [v[0] for v in r['effects']]==['strip','global'] and r['flake'] is True
  else:assert r['effects']==[['off']]
  return (r['caseId'],iso(r),r['width'],r['theme'],r['route'],r['holiday'])
 expect=[('original-normal','2026-12-10',w,t,route,True) for w in (390,1440) for t in ('light','dark') for route in ('more','dashboard')]+[('original-direct','2026-12-10',390,'dark','more',True)]
 expect+=[('natural-'+date,date,390,'dark','more',active) for date,active in natural]
 expect+=[('force-on','2027-01-16',390,'dark','more',True),('holiday-on','2027-01-16',390,'dark','more',True),('force-off','2027-01-15',390,'dark','more',False)]
 if engine=='chromium':expect += [('original-route-off','2026-12-10',390,'dark','more',False),('original-reduced','2026-12-10',390,'dark','more',True)]
 assert len(probes)==(30 if engine=='chromium' else 28) and Counter(map(item,probes))==Counter(expect)
 assert len(extras)==9 and Counter(map(item,extras))==Counter(('extra-'+day,day,w,t,'more',active) for day,active in [('2026-12-30',True),('2027-01-15',True),('2027-01-16',False)] for w,t in [(1440,'light'),(1440,'dark'),(390,'light')])
 forced=[r for r in rows if r.get('landing') is True]
 assert len(forced)==1 and forced[0].get('modal')=='native opened' and set(forced[0].get('assets',[]))=={'/seasonal-pointer-20261210-demo-overlap-r7.js?v=20270115'}
 prefix='HARK_DATE_NATURAL_LANDING ';land=[json.loads(s[len(prefix):]) for s in lines if s.startswith(prefix)]
 assert land==[dict(engine=engine,day=date,active=active,modalOpened=True,versioned=True,sameBytes=True) for date,active in landing]
 for r in probes+extras:print('EZ_B11_DATE_ROW '+json.dumps({'engine':engine,'case':r['caseId'],'date':iso(r),'width':r['width'],'theme':r['theme'],'route':r['route'],'holiday':r['holiday'],'sleigh':r['sleigh'],'effects':len(r['effects'])},sort_keys=True,separators=(',',':')))
 for r in land:print(prefix+json.dumps(r,sort_keys=True,separators=(',',':')))
 count=len(probes)+9+17
else:
 prefix='HARK_B11_ROLLOVER ';rs=[json.loads(s[len(prefix):]) for s in lines if s.startswith(prefix)]
 assert len(rs)==5
 for r,(a,c,aa,cc) in zip(rs,transitions):
  assert set(r)=={'engine','beforeDay','afterDay','beforeActive','afterActive','nativeClicks','naturalMidnight','wallMs','pageMs'}
  assert (r['engine'],r['beforeDay'],r['afterDay'],r['beforeActive'],r['afterActive'])==(engine,a,c,aa,cc) and r['nativeClicks'] is True and r['naturalMidnight'] is True
  assert num(r['wallMs']) and num(r['pageMs']) and r['wallMs']>0 and r['pageMs']>0 and abs(r['wallMs']-r['pageMs'])<1000
  print(prefix+json.dumps(r,sort_keys=True,separators=(',',':')))
 count=10
pics=io/('hark-date-live-'+engine);assert pics.is_dir() and not pics.is_symlink()
files=list(pics.iterdir());assert len(files)==count and all(p.is_file() and not p.is_symlink() and re.fullmatch(r'[0-9]{2}-[A-Za-z0-9-]+\.png',p.name) and 24<p.stat().st_size<=8388608 and p.read_bytes()[:8]==bytes.fromhex('89504e470d0a1a0a') for p in files)
# No publication or retained screenshot files. Only exact count/aggregate hash.
h=hashlib.sha256(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)},sort_keys=True,separators=(',',':')).encode()).hexdigest()
print('EZ_B11_DATE_RECEIPT engine='+engine+' mode='+mode+' native_pngs='+str(count)+' png_manifest_sha256='+h+' actual_browser=1 synthetic_calendar=1 no_upload=1')
