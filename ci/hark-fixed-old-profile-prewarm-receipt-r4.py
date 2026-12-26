from pathlib import Path
import json,math,sys
p,e,a,rc=sys.argv[1:];rc=int(rc);assert e in ('chromium','webkit') and a in ('global','320-light','390-dark','390-light','1440-light','1440-dark','ordinary') and 0<=rc<=255
expected=e=='webkit' and a!='global'
raw=Path(p);assert raw.is_file() and not raw.is_symlink() and raw.stat().st_size<=8*1024*1024
rows=[json.loads(l[len('HARK_OLD_PROFILE_PREWARM '):]) for l in Path(p).read_text().splitlines() if l.startswith('HARK_OLD_PROFILE_PREWARM ')]
assert len(rows)<=int(expected) and (rc!=0 or len(rows)==int(expected))
def finite(v):assert type(v) in (int,float) and math.isfinite(v) and abs(v)<10**9;return v
for x in rows:
 assert set(x)=={'engine','width','height','theme','motion','arm','elapsed','stamps','wall','timeout','visible','focused','gaps','wallGaps','first','productRead','selection','durationTargetMs'}
 w,h,t,m=(390,844,'light','no-preference') if a=='ordinary' else {'320-light':(320,700,'light','reduce'),'390-dark':(390,844,'dark','reduce'),'390-light':(390,844,'light','reduce'),'1440-light':(1440,900,'light','reduce'),'1440-dark':(1440,900,'dark','reduce')}[a]
 assert (x['engine'],x['arm'],x['width'],x['height'],x['theme'],x['motion'],x['productRead'],x['selection'],x['durationTargetMs'])==(e,a,w,h,t,m,0,0,750)
 assert all(type(x[k]) is bool for k in ('timeout','visible','focused')) and finite(x['elapsed'])>=0
 for k in ('stamps','wall','gaps','wallGaps'):
  assert type(x[k]) is list and len(x[k])<=301
  for v in x[k]:finite(v)
 st,wa,g,wg=(x[k] for k in ('stamps','wall','gaps','wallGaps'));assert len(st)==len(wa) and len(g)==len(wg)==max(0,len(st)-1)
 assert x['first']==(wa[0] if wa else None)
 assert all(abs(v-(b-a))<=.001 for v,a,b in zip(g,st,st[1:])) and all(abs(v-(b-a))<=.001 for v,a,b in zip(wg,wa,wa[1:]))
 if rc==0:assert x['timeout'] is False and x['elapsed']>=750
 print('HARK_OLD_PROFILE_PREWARM '+json.dumps(x,separators=(',',':'),allow_nan=False),flush=True)
print('HARK_OLD_PROFILE_PREWARM_RECEIPT '+json.dumps(dict(engine=e,arm=a,observed=len(rows),expected=int(expected),formal_rc=rc,selection=0),separators=(',',':')),flush=True)
