import json,math,re,shutil,sys,statistics,hashlib
from PIL import Image
assert __import__('PIL').__version__=='11.3.0'
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);assert src.is_dir() and not src.is_symlink() and not dst.exists()
r=json.loads((src/'receipt.json').read_text())
assert set(r)=={'lane','viewport','syntheticAccount','syntheticClock','previewOnly','strictPass','physicalIphone','observed','category','cropHeight','seamClip','measurements','images','motion'}
assert re.fullmatch(r'(desktop|mobile390|mobile320)-(light|dark)',r['lane'])
w,h=(320,740) if r['lane'].startswith('mobile320') else (390,844) if r['lane'].startswith('mobile390') else (1440,900)
assert r['viewport']==[w,h] and r['syntheticAccount'] is r['previewOnly'] is True and r['syntheticClock'] is r['strictPass'] is r['physicalIphone'] is False
assert r['observed'] is True and r['category'] is None
assert r['seamClip']=={'x':0,'y':80 if w==1440 else 65,'width':w,'height':48 if w==1440 else 45}
assert r['cropHeight'] is None or type(r['cropHeight']) is int and 1<=r['cropHeight']<=h
assert isinstance(r['images'],list) and len(set(r['images']))==len(r['images']) and set(r['images'])=={'full.png','top-strip.png','bank-seam.png','thin.png','shedding.png','rest.png','reaccum.png','second-full.png'}
assert {x.name for x in src.iterdir()}==set(r['images'])|{'receipt.json','frames.json','frames'}
num=lambda x:type(x) in (float,int) and math.isfinite(x) and -10000<=x<=10000
rect=lambda v:isinstance(v,list) and len(v)==4 and all(num(x) for x in v) and v[0]<=v[2] and v[1]<=v[3]
m=r['measurements']
assert m is not None
if m is not None:
 assert set(m)=={'card','anchor','strip','headers','art','bank','paintGaps','documentWidth','theme','holidayActive'}
 assert all(rect(m[k]) for k in ('card','anchor','strip')) and len(m['headers'])<=12 and all(rect(v) for v in m['headers'])
 assert type(m['documentWidth']) is int and 0<=m['documentWidth']<=10000 and m['theme'] in ('','light','dark') and type(m['holidayActive']) is bool
 b=m['bank']; assert set(b)=={'rear','front','cap','rearOpacity','frontOpacity','bottomRgb','bottomAlpha','maskLinear'}
 assert all(rect(b[k]) for k in ('rear','front','cap')) and all(num(b[k]) and 0<=b[k]<=1 for k in ('rearOpacity','frontOpacity','bottomAlpha'))
 assert len(b['bottomRgb'])==3 and all(type(n) in (int,float) and 0<=n<=255 for n in b['bottomRgb']) and type(b['maskLinear']) is bool
 assert len(m['paintGaps'])==3 and all(num(n) for n in m['paintGaps'])
 assert [v['id'] for v in m['art']]==['cabin','tree','sleigh','snowman']
 for row in m['art']:
  assert set(row)=={'id','natural','rect','paint','fringe','ink','headerClearance','cardEdge','animationNone','pointerNone','altEmpty','sameOrigin'}
  assert len(row['natural'])==2 and all(type(x) is int and 0<x<=4096 for x in row['natural'])
  assert all(rect(row[k]) for k in ('rect','paint','fringe')) and len(row['ink'])==2 and all(num(x) and x>=0 for x in row['ink'])
  assert row['headerClearance'] is None or num(row['headerClearance'])
  assert num(row['cardEdge']) and all(type(row[k]) is bool for k in ('animationNone','pointerNone','altEmpty','sameOrigin'))
motion=r['motion']
assert set(motion)=={'realBrowserFrames','syntheticClock','interaction','frameCount','frameTimesMs','firstThickness','firstFullMs','clickMs','shedIndex','restIndex','reaccumIndex','secondFullMs','firstPhase'}
assert motion['realBrowserFrames'] is True and motion['syntheticClock'] is False and motion['interaction']=='playwright_trusted_pointer_or_touch'
assert motion['firstPhase'] in ('thin','growing') and num(motion['firstThickness']) and 0<=motion['firstThickness']<=2.4
frames=json.loads((src/'frames.json').read_text())
assert len(frames)==motion['frameCount'] and 70<=len(frames)<620 and motion['frameTimesMs']==[v['ms'] for v in frames]
assert set(motion['frameTimesMs'])==set(sorted(motion['frameTimesMs'])) and all(type(t)is int and 0<=t<=85000 for t in motion['frameTimesMs'])
assert all(motion['frameTimesMs'][i]<motion['frameTimesMs'][i+1] for i in range(len(frames)-1))
assert 0<=motion['shedIndex']<motion['restIndex']<motion['reaccumIndex']<len(frames)
for k in ('firstFullMs','clickMs','secondFullMs'):assert type(motion[k])is int and 0<=motion[k]<=85000
assert motion['firstFullMs']<32000 and motion['firstFullMs']<=motion['clickMs']<motion['secondFullMs']
assert frames[motion['shedIndex']]['phase']=='shedding' or frames[motion['shedIndex']]['afterPhase']=='shedding'
assert frames[motion['restIndex']]['phase'] in ('rest','thin','growing') and frames[motion['restIndex']]['thickness']<=1.75
assert frames[motion['reaccumIndex']]['phase']=='growing' and frames[motion['reaccumIndex']]['thickness']>=2.9
assert frames[-1]['phase']=='full' and 5<=frames[-1]['thickness']<=5.4
assert 20000<=motion['secondFullMs']-frames[motion['restIndex']]['ms']<=32000
assert {p.name for p in (src/'frames').iterdir()}=={f'{i:04d}.png' for i in range(len(frames))}
dst.mkdir(mode=0o700)
def checked_png(p,expected):
 assert p.is_file() and not p.is_symlink() and 24<p.stat().st_size<=8388608
 b=p.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n' and [int.from_bytes(b[16:20],'big'),int.from_bytes(b[20:24],'big')]==expected
for name in r['images']:
 p=src/name;expected=[w,r['cropHeight']] if p.name in ('thin.png','shedding.png','rest.png','reaccum.png','top-strip.png','second-full.png') else [w,r['seamClip']['height']] if p.name=='bank-seam.png' else [w,h]
 checked_png(p,expected);shutil.copyfile(p,dst/name)
mapping={0:'thin.png',motion['shedIndex']:'shedding.png',motion['restIndex']:'rest.png',motion['reaccumIndex']:'reaccum.png',len(frames)-1:'second-full.png'}
pics=[]
for i,v in enumerate(frames):
 assert set(v)=={'name','ms','phase','afterPhase','thickness','opacity','captureMs'} and v['name']==f'{i:04d}.png'
 assert v['phase'] in ('thin','growing','shedding','rest','full') and v['afterPhase'] in ('thin','growing','shedding','rest','full') and num(v['thickness']) and 0<=v['thickness']<=8 and num(v['opacity']) and 0<=v['opacity']<=1 and type(v['captureMs']) is int and 0<=v['captureMs']<=12000
 p=src/'frames'/v['name'];checked_png(p,[w,r['cropHeight']])
 if i in mapping:assert p.read_bytes()==(src/mapping[i]).read_bytes()
 with Image.open(p) as im:pics.append(im.convert('RGB').quantize(colors=256,method=Image.Quantize.MEDIANCUT))
times=motion['frameTimesMs'];rounded=[round((t-times[0])/10)*10 for t in times]
dur=[b-a for a,b in zip(rounded,rounded[1:])]
assert all(10<=x<=12000 for x in dur);dur.append(round(statistics.median(dur)/10)*10)
gif=dst/'motion.gif'
pics[0].save(gif,save_all=True,append_images=pics[1:],duration=dur,loop=0,optimize=True,disposal=1)
assert gif.is_file() and 0<gif.stat().st_size<=8388608
with Image.open(gif) as im:
 assert im.size==(w,r['cropHeight']) and im.n_frames>1
 n=im.n_frames;total=0
 for i in range(n):im.seek(i);total+=im.info['duration']
assert total==sum(dur)
motion['encodedFrames']=n;motion['encodedDurationMs']=total
motion['recordedSpanMs']=times[-1]-times[0];motion['maxFrameGapMs']=max(b-a for a,b in zip(times,times[1:]))
motion['effectiveFps']=round(1000*(len(times)-1)/motion['recordedSpanMs'],2)
motion['encoding']='actual_png_frames_native_size_original_monotonic_timing_10ms_rounding'
r['images'].append('motion.gif')
(dst/'receipt.json').write_text(json.dumps(r,sort_keys=True)+'\n')
print('EZ_SNOWCAP_V3_VISUAL observed=1 png=8 gif=1 native_frames='+str(len(frames))+' encoded_frames='+str(n)+' actual_duration_ms='+str(total)+' actual_click=1 strict_pass=0')
