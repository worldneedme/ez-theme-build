import json,pathlib,sys,re
p=pathlib.Path(sys.argv[1]);assert p.is_dir() and not p.is_symlink()
names={f'{e}-{w}x{h}-{t}-{s}.png' for e in ('chromium','webkit') for w,h in ((1440,900),(390,1000)) for t in ('light','dark') for s in ('before','after','comparison')}
assert {x.name for x in p.iterdir()}==names|{'receipt.json'}
for f in p.iterdir():
 assert f.is_file() and not f.is_symlink() and f.stat().st_size<=8388608
 if f.suffix=='.png': assert f.open('rb').read(8)==b'\x89PNG\r\n\x1a\n'
r=json.loads((p/'receipt.json').read_text());assert set(r)=={'source','rows','screenshots','synthetic','candidateScopePaths','candidate','comparisonBaseline','layoutGrid','deployed','production'}
assert r['source']=='e576d9ebaa8473ed5166ff199e1a25415aa2b616' and r['screenshots']==24 and r['synthetic'] is True and r['candidateScopePaths']==4 and r['candidate']=='de8a5faba80e11a6c713b44f7e5b1cfab2129603' and r['comparisonBaseline']=='historical-e576d9eb' and r['layoutGrid']=='3+3' and r['deployed'] is True and r['production'] is False
assert len(r['rows'])==20
assert {(x['engine'],x['w'],x['h'],x['theme']) for x in r['rows']}=={(e,w,h,t) for e in ('chromium','webkit') for w,h in ((1440,900),(390,1000),(320,1000),(768,1024),(769,1024)) for t in ('light','dark')}
for row in r['rows']:
 assert row['checksBefore']==[6,5] and row['checksAfter']==[1,1] and row['disabled']==[0,1]
 assert row['keyboard']==2 and row['pointer']==1 and row['priceChanged'] and row['otherPlanUnchanged'] and row['documentOverflow'] is False
 assert len(row['layoutBefore'])==len(row['layoutAfter'])==2
 for a,b in zip(row['layoutBefore'],row['layoutAfter']):
  assert b['rows']==[3,3] and b['maxWidth']-b['minWidth']<=1.01
  if row['w']==1440: assert a['rows']==[4,2]
  if row['w'] in (320,390): assert a['rows']==[3,3]
  assert a['overflow'] is False and b['overflow'] is False and a['focusFit'] and b['focusFit']
  assert a['minWidth']>=63.85 and b['minWidth']>=63.85 and a['minHeight']>=43.85 and b['minHeight']>=43.85
  assert abs(a['card'][0]-b['card'][0])<=1.01 and b['card'][1]<=a['card'][1]+1.01
  assert abs(a['grid'][0]-b['grid'][0])<=1.01 and b['grid'][1]<=a['grid'][1]+1.01 and a['gap']==b['gap']
 assert all(x>=v for x,v in zip(row['minBefore'],(63.85,43.85))) and all(x>=v for x,v in zip(row['minAfter'],(63.85,43.85)))
print('HARK_PERIOD_ARTIFACT allowlisted_png=24 receipt=1 rows=20 layout_grid=1 live_demo=1 production=0')