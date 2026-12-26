from pathlib import Path
import json,struct,sys,runpy,math
p,frames,encoder=map(Path,sys.argv[1:])
assert encoder.is_file() and not encoder.is_symlink()
encode=runpy.run_path(str(encoder))['encode_gif']
assert p.is_dir() and not p.is_symlink() and frames.is_dir() and not frames.is_symlink()
r=json.loads((p/'receipt.json').read_text())
pairs={(e,w,h,t) for e in ('chromium','webkit') for w,h in ((1440,900),(390,844),(320,740)) for t in ('light','dark')}
assert len(r['rows'])==12 and {(x['engine'],x['w'],x['h'],x['theme']) for x in r['rows']}==pairs
assert r['synthetic'] is True and r['production'] is False and r['deployed'] is True and r['perFrameJSProductAdded']==0 and r['frameSamplingMs']==9200
assert r['livePages']==28 and r['beforePages']==12 and r['liveIndex']=='b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb' and r['beforeIndex']=='df81d449137c8f278a86cf5146a3dad576707a3aa10839a085bf1215a05dfeda'
assert r['source']=='30b41888af7080c6dff8793ecd0c6e49819456c1' and r['beforeSource']=='323323c2a62addc12972ace3f5c255cb063d95de'
assert len(r['dates'])==14 and {(x['engine'],x['day'],x['holiday']) for x in r['dates']}=={(e,d,int(d in ('2026-12-10','2026-12-26','2026-12-27','2026-12-30'))) for e in ('chromium','webkit') for d in ('2026-12-09','2026-12-10','2026-12-26','2026-12-27','2026-12-30','2026-12-31','2027-01-01')}
assert len(r['natural'])==2 and {x['engine'] for x in r['natural']}=={'chromium','webkit'}
for x in r['natural']:
 from datetime import date
 d=date.fromisoformat(x['day'])
 assert x['holiday']==int(d.month==12 and 10<=d.day<=30) and x['query']=='' and x['storageCleared']==1 and x['forced']==0 and x['realClock']==1
sizes={}; gifs={}
for x in r['rows']:
 w,h=x['w'],x['h'];a,b=x['after'],x['before'];tag=f"{x['engine']}-{w}x{h}-{x['theme']}"
 assert a['count']<= (11 if w<=768 else 22) and a['crystals']>0 and a['far']>0
 if w in (390,1440): assert a['count']==(11 if w==390 else 22)
 for side in (a,b):
  f=side['perf']; assert f['elapsed']>=9200 and f['wallSpan']>=9000 and f['firstDelay']>=0 and f['timeout'] is False and f['nonpositive']==0 and f['frames']>0 and f['fps']>0 and 0<f['median']<=f['p95']<=f['max']
  assert f['visibilityLost'] is False and len(f['rawIntervals'])==f['frames'] and all(math.isfinite(t) and math.isfinite(wall) and t>0 and wall>0 for t,wall in f['rawIntervals'])
  assert abs(sum(t for t,wall in f['rawIntervals'])-f['elapsed'])<=.02 and abs(sum(wall for t,wall in f['rawIntervals'])-f['wallSpan'])<=.02
  invalid=f['invalidFirst']
  if invalid is not None:
   assert not invalid['timeout'] and not invalid['visibilityLost'] and invalid['elapsed']>=9200 and invalid['wallSpan']>=9000 and invalid['nonpositive']>0
   assert len(invalid['rawIntervals'])==invalid['frames'] and all(math.isfinite(t) and math.isfinite(wall) and t>=0 and wall>0 for t,wall in invalid['rawIntervals']) and sum(t==0 for t,wall in invalid['rawIntervals'])==invalid['nonpositive']
  assert 0<=f['over50']<=f['over33']<=f['frames'] and ((f['longTaskSupported'] and f['longTasks']>=0) or (not f['longTaskSupported'] and f['longTasks'] is None))
 if w!=320:
  assert a['trustedTextHit']==1
  pause=a['pause']; proofs=pause.pop('proofs')
  assert pause=={'hiddenSimPause':1,'hiddenFreeze':1,'offscreenActual':1,'reducedHidden':1,'resume':1}
  assert len(proofs)==5 and [q['phase'] for q in proofs]==['hidden-simulation','hidden-resume','offscreen-intersection','offscreen-resume','reduced-resume']
  for q in proofs:
   assert q['count']==a['count'] and q['same'] is True and q['finite'] is True and q['pending']==0 and q['wrong']==0
   if q['phase'] in ('hidden-simulation','offscreen-intersection'): assert q['mode']=='paused' and q['elapsed']>=450 and 0<=q['maxAbsDelta']<1
   else: assert q['mode']=='running' and q['elapsed']>=200 and q['minDelta']>100
  sizes[tag+'-before.png']=(w,h);sizes[tag+'-after.png']=(w,h);gifs[tag]=tuple(a['gifSize'])
assert set(z.name for z in p.iterdir())==set(sizes)|{'receipt.json'}
assert set(z.name for z in frames.iterdir())==set(gifs)
for z in p.iterdir():
 assert z.is_file() and not z.is_symlink() and 0<z.stat().st_size<=8388608
 if z.suffix=='.png':
  b=z.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==sizes[z.name]
encodes={}
for tag,size in gifs.items():
 d=frames/tag;assert d.is_dir() and not d.is_symlink() and 0<size[0]<=1440 and 0<size[1]<=200
 assert set(z.name for z in d.iterdir())=={f'{i:03d}.png' for i in range(13)}
 for z in d.iterdir():
  assert not z.is_symlink() and z.is_file() and z.stat().st_size<=8388608
  b=z.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==size
 dest=p/(tag+'.gif')
 proof=encode([d/f'{i:03d}.png' for i in range(13)],dest,size)
 b=dest.open('rb').read(10);assert b[:6]==b'GIF89a' and struct.unpack('<HH',b[6:10])==size and 0<dest.stat().st_size<=8388608
 assert proof['frames']==13 and proof['frameDelayMs']==750 and proof['loop']==0 and proof['roundtrip']==1 and proof['bytes']==dest.stat().st_size
 encodes[tag]=proof
 print('HARK_SNOW_GIF '+json.dumps({'tag':tag,**proof},separators=(',',':')))
assert set(encodes)==set(gifs) and len(encodes)==8
r['gifEncodes']=encodes
(p/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
print('HARK_SNOW_B_ARTIFACT png=16 gif=8 frames=13 delay_ms=750 rows=12 calendar=14 natural=2 live_pages=28 baseline_pages=12 deployed=1 production=0')
