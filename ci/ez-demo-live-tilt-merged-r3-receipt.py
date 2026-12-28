from pathlib import Path
import os,json,sys,math,struct
p=Path(sys.argv[1]);assert p.is_dir() and not p.is_symlink()
side=os.environ['EZ_TILT_SIDE'];engine=os.environ['ENGINE']
assert side=='candidate' and engine in ('chromium','webkit')
r=json.loads((p/'receipt.json').read_text())
assert set(r)=={'side','engine','rows','reduced','syntheticFixture','physicalPhone','productWrites'}
assert r['side']==side and r['engine']==engine and r['syntheticFixture'] is True and r['physicalPhone'] is False and r['productWrites']==0
spec={'scale':.99,'deg':6,'glow':.24} if side=='baseline' else {'scale':1.028,'deg':7,'glow':.18}
pairs={(w,h,t) for w,h in ((320,700),(390,844),(430,932),(820,1180),(1440,900)) for t in ('dark','light')}
assert len(r['rows'])==10 and {(x['width'],x['height'],x['theme']) for x in r['rows']}==pairs
sizes={}
for x in r['rows']:
 assert set(x)=={'side','engine','width','height','theme','expected','native','drag','downScale','downDepth','rx','ry','peakAndSettle','exactDocument','peerUnchanged','layoutPreserved','trustedDown','trustedUp','reboundFrames','clearance','origin'}
 w,h,t=x['width'],x['height'],x['theme'];touch=w<=640;drag=not(touch and engine=='webkit')
 assert x['side']==side and x['engine']==engine and x['expected']==spec
 assert x['native']==('trusted-touchscreen-tap' if touch else 'trusted-mouse')
 assert x['drag']==('native-tested' if drag else 'not_available_in_playwright_webkit')
 assert x['peerUnchanged'] is drag
 for key in ('peakAndSettle','exactDocument','layoutPreserved','trustedDown','trustedUp'):assert x[key] is True
 assert all(isinstance(x[key],(int,float)) and math.isfinite(x[key]) for key in ('downScale','downDepth','rx','ry'))
 assert abs(x['downScale']-spec['scale'])<.004 and x['downDepth']>.001 and abs(x['rx'])<=spec['deg']+.01 and abs(x['ry'])<=spec['deg']+.01
 c=x['clearance'];expected=-4 if w<=768 and t=='light' else 0
 assert set(c)=={'expected','down','downY','up','hold'} and c['expected']==expected
 assert all(type(v) in (int,float) and math.isfinite(v) for v in [c['down'],c['downY'],c['up'],*c['hold']])
 assert abs(c['down']-expected)<.01 and abs(c['downY']-2)<.01 and abs(c['up'])<.01
 assert len(c['hold'])==(4 if drag else 0)
 if drag:assert all(abs(v-expected)<.01 for v in c['hold'][:3]) and abs(c['hold'][3])<.01
 o=x['origin'];assert set(o)=={'down','up','hold'} and len(o['hold'])==(4 if drag else 0)
 def origin(row,active):
  assert type(row) is list and len(row)==6 and all(type(v) in (int,float) and math.isfinite(v) and abs(v)<=4096 for v in row)
  ox,oy,bw,bh,dx,dy=row;assert bw>0 and bh>0
  assert abs(ox-bw*(.25 if active else .5))<.06 and abs(oy-bh*(1 if active else .5))<.06
 origin(o['down'],expected==-4);origin(o['up'],False)
 for i,v in enumerate(o['hold']):origin(v,expected==-4 and i<3)
 assert len(x['reboundFrames'])==2 and all(isinstance(n,int) and n>=0 for n in x['reboundFrames']) and sum(x['reboundFrames'])>0
 if w in (390,430,1440):
  for phase in (('idle','pressed','follow6','follow18','detail') if drag else ('idle','detail')):
   sizes[f'{side}-{engine}-{w}x{h}-{t}-{phase}.png']=(w,h)
assert len(r['reduced'])==4 and {(x['width'],x['height'],x['theme']) for x in r['reduced']}=={(w,h,t) for w,h in ((390,844),(1440,900)) for t in ('dark','light')}
for x in r['reduced']:
 assert set(x)=={'width','height','theme','trusted','noOptics','noRelease','noClearance','centeredOrigin','detail','clickLifecycle'} and all(x[k] is True for k in ('trusted','noOptics','noRelease','noClearance','centeredOrigin','detail'))
 c=x['clickLifecycle'];assert set(c)=={'captureCount','clickCount','pointerCount','sameEventCard','visibleCapture','closedEmptyBubble','visibleBubble','captureOrigin','bubbleOrigin'}
 assert type(c['captureCount']) is int and c['captureCount']==1 and type(c['clickCount']) is int and c['clickCount']==1 and type(c['pointerCount']) is int and 2<=c['pointerCount']<=32
 assert c['sameEventCard'] is True and c['visibleCapture'] is True
 assert type(c['closedEmptyBubble']) is bool and type(c['visibleBubble']) is bool and c['closedEmptyBubble']!=c['visibleBubble']
 origin(c['captureOrigin'],False)
 if c['visibleBubble']:origin(c['bubbleOrigin'],False)
 else:assert c['bubbleOrigin'] is None
assert len(sizes)==(30 if engine=='chromium' else 18)
assert {f.name for f in p.iterdir()}==set(sizes)|{'receipt.json'}
for f in p.iterdir():
 assert f.is_file() and not f.is_symlink() and 0<f.stat().st_size<=8388608
 if f.suffix=='.png':
  b=f.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==sizes[f.name]
