import json,math,sys
from pathlib import Path
order,raw,rc=sys.argv[1:]
orders={'ABDC':'ABDC','BCAD':'BCAD','CDBA':'CDBA','DACB':'DACB'}
profiles={'A':(320,700,'reduce'),'B':(1440,900,'no-preference'),'C':(320,700,'no-preference'),'D':(1440,900,'reduce')}
assert order in orders and rc.isdecimal() and 0<=int(rc)<=255
p=Path(raw);assert p.is_file() and not p.is_symlink() and p.stat().st_size<=2**20
def num(x):return type(x) in (int,float) and math.isfinite(x) and 0<=x<=30000
def load(s):return json.loads(s)
def emit(x):print('EZ_WK_BLANK_SAMPLE '+json.dumps(x,separators=(',',':'),sort_keys=True,allow_nan=False))
rows=[];active=None;done=None;fatal=False
for l in p.read_text(errors='replace').splitlines():
 if l.startswith('EZ_WK_BLANK_BEGIN '):
  q=load(l.split(' ',1)[1]);i=len(rows);assert active is None and i<4 and q=={'order':order,'index':i,'code':order[i]}
  active=dict(q)
 elif l.startswith('HARK_STATIC_COLD_FRAME_ENV '):
  assert active is not None and 'measurement' not in active
  q=load(l.split(' ',1)[1]);w,h,m=profiles[active['code']]
  assert set(q)==set('engine where width height motion theme count elapsed gaps visible focused firstSix'.split()) and (q['engine'],q['where'],q['width'],q['height'],q['motion'],q['theme'])==('webkit','same-profile-sterile-before-fresh-context',w,h,m,'light')
  g=q['gaps'];assert type(q['count']) is int and 0<=q['count']<=512 and len(g)==max(0,q['count']-1) and all(num(v) for v in g) and num(q['elapsed']) and num(q['firstSix'])
  assert type(q['visible']) is bool and type(q['focused']) is bool and abs(sum(g[:5])-q['firstSix'])<1e-6
  verdict=q['visible'] and q['focused'] and q['elapsed']<=1000 and q['count']>=6 and q['firstSix']<=1000 and sum(g)>=319 and max(g,default=math.inf)<=100
  active['measurement']={k:q[k] for k in ('count','elapsed','gaps','visible','focused','firstSix')}
  active['measurement'].update(max_gap=max(g,default=None),sustained=sum(g),original_predicate=verdict)
 elif l.startswith('EZ_WK_BLANK_END '):
  assert active is not None
  q=load(l.split(' ',1)[1]);assert set(q)=={'order','index','code','result'} and all(q[k]==active[k] for k in ('order','index','code')) and q['result'] in ('pass','predicate-fail','runtime-fail')
  m=active.get('measurement');assert q['result']=='runtime-fail' or m is not None and m['original_predicate']==(q['result']=='pass')
  active['result']=q['result'];rows.append(active);emit(active);active=None
 elif l.startswith('EZ_WK_BLANK_DONE '):
  assert done is None;done=load(l.split(' ',1)[1])
 elif l=='EZ_WK_BLANK_FATAL':fatal=True
assert active is None and len(rows)==4 and not fatal and done=={'order':order,'samples':4,'errors':sum(q['result']!='pass' for q in rows),'strict_vote':0,'product_vote':0}
assert (int(rc)==0)==all(q['result']=='pass' for q in rows)
print('EZ_WK_BLANK_COMPLETE samples=4 all_retained=1 product_vote=0 strict_vote=0')
sys.exit(0 if int(rc)==0 else 1)
