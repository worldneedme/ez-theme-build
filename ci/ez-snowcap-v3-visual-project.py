import json,math,re,shutil,sys,statistics,hashlib,tempfile
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);assert src.is_dir() and not src.is_symlink() and not dst.exists()
r=json.loads((src/'receipt.json').read_text())
assert set(r)=={'lane','viewport','syntheticAccount','syntheticClock','previewOnly','strictPass','physicalIphone','observed','category','cropHeight','seamClip','measurements','images','motion'}
assert re.fullmatch(r'desktop-(light|dark)',r['lane'])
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
for i,v in enumerate(frames):
 assert set(v)=={'name','ms','phase','afterPhase','thickness','opacity','captureMs'} and v['name']==f'{i:04d}.png'
 assert v['phase'] in ('thin','growing','shedding','rest','full') and v['afterPhase'] in ('thin','growing','shedding','rest','full') and num(v['thickness']) and 0<=v['thickness']<=8 and num(v['opacity']) and 0<=v['opacity']<=1 and type(v['captureMs']) is int and 0<=v['captureMs']<=12000
 raw=src/'frames'/v['name'];checked_png(raw,[w,r['cropHeight']])
 if i in mapping:assert raw.read_bytes()==(src/mapping[i]).read_bytes()
times=motion['frameTimesMs'];rounded=[round((t-times[0])/10)*10 for t in times]
dur=[end-start for start,end in zip(rounded,rounded[1:])]
assert all(10<=x<=12000 for x in dur);dur.append(round(statistics.median(dur)/10)*10)
motion['recordedSpanMs']=times[-1]-times[0];motion['maxFrameGapMs']=max(end-start for start,end in zip(times,times[1:]));motion['effectiveFps']=round(1000*(len(times)-1)/motion['recordedSpanMs'],2)
# Observe the desktop snow/card area at original width and native pixels.
# Full PNGs already copied exactly; this GIF crop changes framing only.
assert w==1440 and r['cropHeight']>=164
crop={'x':0,'y':60,'width':1440,'height':104};motion['gifCrop']=crop
motion['encoding']='actual_native_png_frames_1to1_snow_crop_shared_palette_no_dither_original_monotonic_timing_10ms_rounding'
motion['gifStatus']='failed';motion['gifFailure']='projector';motion['gifParts']=[];motion['encodedFrames']=0;motion['encodedDurationMs']=0
class GifSizeError(RuntimeError):pass
def encode_motion():
 from PIL import Image
 assert __import__('PIL').__version__=='11.3.0'
 box=(crop['x'],crop['y'],crop['x']+crop['width'],crop['y']+crop['height'])
 n=len(frames);sample=sorted({0,n//4,n//2,3*n//4,n-1,motion['shedIndex'],motion['restIndex'],motion['reaccumIndex']})
 # Train one neutral palette only from actual captured frames, avoiding
 # per-frame palette shifts and dithering that inflate GIF and flicker.
 training=Image.new('RGB',(crop['width'],crop['height']*len(sample)))
 for row,i in enumerate(sample):
  with Image.open(src/'frames'/frames[i]['name']) as im:training.paste(im.convert('RGB').crop(box),(0,row*crop['height']))
 palette=training.quantize(colors=128,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
 pics=[]
 for v in frames:
  with Image.open(src/'frames'/v['name']) as im:pics.append(im.convert('RGB').crop(box).quantize(palette=palette,dither=Image.Dither.NONE))
 cap=8388608
 with tempfile.TemporaryDirectory(prefix='ez-gif-private-',dir=src.parent) as tmp:
  tmp=Path(tmp);parts=[]
  def fit(lo,hi):
   path=tmp/f'{lo:04d}-{hi:04d}.gif'
   opts=dict(save_all=True,append_images=pics[lo+1:hi],duration=dur[lo:hi],optimize=True,disposal=1)
   if lo==0 and hi==n:opts['loop']=0
   pics[lo].save(path,**opts)
   if not path.is_file() or path.stat().st_size<=0:raise GifSizeError()
   if path.stat().st_size>cap:
    path.unlink()
    if hi-lo<2 or len(parts)>=8:raise GifSizeError()
    mid=lo+(hi-lo)//2;fit(lo,mid);fit(mid,hi);return
   with Image.open(path) as gif:
    assert gif.size==(crop['width'],crop['height']) and gif.n_frames>=1
    encoded=gif.n_frames;total=0
    for ii in range(encoded):gif.seek(ii);total+=gif.info['duration']
   assert total==sum(dur[lo:hi])
   parts.append((lo,hi,path,encoded,total));req=len(parts)<=8
   if not req:raise GifSizeError()
  fit(0,n)
  assert 1<=len(parts)<=8 and parts[0][0]==0 and parts[-1][1]==n and all(a[1]==b[0] for a,b in zip(parts,parts[1:]))
  output=[]
  for i,(lo,hi,path,encoded,total) in enumerate(parts):
   name='motion.gif' if len(parts)==1 else f'motion-part{i+1:02d}.gif'
   target=dst/name;assert not target.exists();shutil.copyfile(path,target)
   output.append({'file':name,'firstNativeFrame':lo,'lastNativeFrame':hi-1,'nativeFrames':hi-lo,'encodedFrames':encoded,'durationMs':total,'bytes':target.stat().st_size})
  assert sum(z['nativeFrames'] for z in output)==n and sum(z['durationMs'] for z in output)==sum(dur)
  return output
try:
 parts=encode_motion()
 motion['gifStatus']='ok';motion['gifFailure']=None;motion['gifParts']=parts;motion['encodedFrames']=sum(z['encodedFrames'] for z in parts);motion['encodedDurationMs']=sum(z['durationMs'] for z in parts)
 r['images'] += [z['file'] for z in parts]
except Exception as e:
 # GIF compression is a delivery concern, never erase already verified
 # real PNG screenshots or relabel observation as a strict product pass.
 for tempgif in dst.glob('motion*.gif'):tempgif.unlink()
 motion['gifStatus']='failed';motion['gifFailure']='size' if isinstance(e,GifSizeError) else 'codec' if isinstance(e,ImportError) else 'projector';motion['gifParts']=[];motion['encodedFrames']=0;motion['encodedDurationMs']=0
(dst/'receipt.json').write_text(json.dumps(r,sort_keys=True)+'\n')
print('EZ_SNOWCAP_V3_VISUAL observed=1 png=8 gif_status='+motion['gifStatus']+' gif_parts='+str(len(motion['gifParts']))+' native_frames='+str(len(frames))+' encoded_frames='+str(motion['encodedFrames'])+' actual_duration_ms='+str(motion['encodedDurationMs'])+' actual_click=1 strict_pass=0')
