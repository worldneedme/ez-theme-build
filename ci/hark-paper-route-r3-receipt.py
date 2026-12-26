from pathlib import Path
import json,sys,math
f=Path(sys.argv[1]);engine=sys.argv[2];rc=int(sys.argv[3]);assert engine in ('chromium','webkit')
assert f.is_file() and not f.is_symlink() and f.stat().st_size<12*1024*1024
rows=[]
def boolean(v):return type(v) is bool
def integer(v,cap=32768):return type(v) is int and 0<=v<=cap
for line in f.read_bytes().split(b'\n'):
 if not line.startswith(b'HARK_PAPER_ROUTE_DIAG '):continue
 assert 0<len(line)<=2048 and all(32<=b<=126 for b in line)
 d=json.loads(line.split(b' ',1)[1]);assert set(d)=={'engine','round','mobile','label','stage','kind','detail','state'}
 assert d['engine']==engine and d['round'] in (1,2,3) and boolean(d['mobile']) and d['label'] in ('initial','theme')
 assert d['stage'] in ('stability','element-handle','inspect-decode-alpha','identity-after-inspect','complete')
 assert d['kind'] in ('PASS','WITNESS','DECODE','BANK_CTM','BANK','CANVAS','ASSET_COUNT','DEADLINE','STABILITY','STABILITY_TIMEOUT','ASSERTION','TYPE','OTHER_ERROR','OTHER')
 assert d['detail'] in ('none','WITNESS_BEFORE_DECODE','WITNESS_AFTER_DECODE','DECODE_EncodingError','DECODE_AbortError','DECODE_InvalidStateError','DECODE_TypeError','DECODE_Other','BANK_CTM','CANVAS_CONTEXT','CANVAS_SecurityError','CANVAS_InvalidStateError','CANVAS_IndexSizeError','CANVAS_TypeError','CANVAS_Other','ASSET_COUNT','DEADLINE','WITNESS','BANK')
 s=d['state']
 if s is not None:
  assert set(s)=={'scenes','connected','root','themeMatch','themeSwitching','imgs','complete','natural','stable','same','underlay','visible'}
  assert all(boolean(s[k]) for k in ('connected','root','themeMatch','themeSwitching','same','underlay','visible'))
  assert all(integer(s[k]) for k in ('scenes','imgs','stable'))
  assert len(s['complete'])==len(s['natural'])==s['imgs']<=16 and all(boolean(v) for v in s['complete'])
  assert all(type(v) is list and len(v)==2 and all(integer(x) for x in v) for v in s['natural'])
 if d['kind']=='PASS':
  assert s is not None and d['stage']=='complete' and s['scenes']==1 and s['connected'] and s['root'] and s['themeMatch'] and not s['themeSwitching'] and s['same'] and s['underlay'] and s['visible'] and s['stable']>=2 and s['imgs']==(3 if d['mobile'] else 4) and all(s['complete']) and all(all(x>0 for x in v) for v in s['natural'])
 rows.append(d)
 print('HARK_PAPER_ROUTE_DIAG '+json.dumps(d,separators=(',',':'),allow_nan=False))
if rc==0:
 assert len(rows)==12 and {(r['round'],r['mobile'],r['label']) for r in rows}=={(r,m,l) for r in (1,2,3) for m in (False,True) for l in ('initial','theme')} and all(r['kind']=='PASS' for r in rows)
 print('HARK_PAPER_ROUTE_R3_RECEIPT engine='+engine+' rows=12 same_handle=1 no_retry=1 result=pass')
else:
 print('HARK_PAPER_ROUTE_R3_RECEIPT engine='+engine+' completed='+str(sum(r['kind']=='PASS' for r in rows))+' failures='+str(sum(r['kind']!='PASS' for r in rows))+' result=fail')
