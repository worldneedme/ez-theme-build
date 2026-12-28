import hashlib,json,math,os,re,statistics,sys
from pathlib import Path
from PIL import Image,ImageDraw
raw=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(mode=0o700)
def req(v):
 if not v:raise RuntimeError()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lum(rgb):return .2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2]
def percentile(vals,p):
 q=sorted(vals);return q[min(len(q)-1,max(0,int((len(q)-1)*p)))] if q else 0
def bounds(im,x,y,w,t):
 return range(max(0,int(x)),min(im.width,int(math.ceil(x+w)))),range(max(0,int(y)),min(im.height,int(math.ceil(y+t))))
def textcontrast(im,geo):
 b=geo['title'];xs,ys=bounds(im,b['x']+1,b['y']+1,max(1,b['w']-2),max(1,b['h']-2));v=[lum(im.getpixel((x,y))) for y in ys for x in xs];return round(percentile(v,.9)-percentile(v,.1),3)
def seam(im,geo,safe):
 # Outside-card viewport gutters expose a genuine full-width tint/mask break,
 # without mistaking the normal top card border or decorative waves for it.
 xlist=list(range(3,min(9,im.width-1)))+list(range(max(1,im.width-9),im.width-3));upper=max(1,safe+1);lower=min(im.height-2,safe+76)
 p=[[statistics.median(im.getpixel((x,y))[ch] for x in xlist) for ch in range(3)] for y in range(upper,lower+1)]
 return round(max((max(abs(x-y) for x,y in zip(a,b)) for a,b in zip(p,p[1:])),default=0),3)
def rim(im,geo,safe):
 b=geo['card'];rad=float(re.match(r'[0-9.]+',geo['radius']).group()) if re.match(r'[0-9.]+',geo['radius']) else 0
 low=max(safe+12,math.ceil(b['y']+rad+3),3);high=min(safe+57,math.floor(b['y']+b['h']-rad-3),im.height-3)
 vals=[]
 for y in range(low,high+1):
  for x,sgn in ((round(b['x']),1),(round(b['x']+b['w'])-1,-1)):
   if x<10 or x>im.width-11:continue
   center=[lum(im.getpixel((x+i,y))) for i in range(-2,3)];inside=[lum(im.getpixel((x+sgn*i,y))) for i in range(5,10)];outside=[lum(im.getpixel((x-sgn*i,y))) for i in range(5,10)]
   vals.append(max(0,max(center)-max(statistics.median(inside),statistics.median(outside))))
 return {'p90':round(percentile(vals,.9),3),'samples':len(vals)}
def pair(a,b,fn):
 ia,ib=(Image.open(raw/x['file']).convert('RGB') for x in (a,b));req(ia.size==ib.size)
 panel=Image.new('RGB',(ia.width*2,ia.height+44),(245,245,245));panel.paste(ia,(0,44));panel.paste(ib,(ia.width,44));d=ImageDraw.Draw(panel);d.text((12,12),'LEFT: current',fill=(25,25,25));d.text((ia.width+12,12),'RIGHT: safe-area blend',fill=(25,25,25));panel.save(out/fn)
data=json.loads((raw/'receipt.json').read_text());req(data['schema']==1 and data['synthetic_api'] is True and data['physical_phone'] is False)
rows=data['rows'];req(len(rows)==96);by={}
for r in rows:
 req(re.fullmatch(r'(chromium|webkit)-(1440|390)-(light|dark)-(0|47|59)-[AB]-(cardtop|near|mid|below)\.png',r['file']) and h(raw/r['file'])==r['sha256']);key=(r['id'],r['side'],r['pos']);req(key not in by);by[key]=r
summary=[];groups=sorted(set(r['id'] for r in rows));req(len(groups)==12);all_pass=True
for gid in groups:
 res={};red=[];example=by[gid,'A','cardtop'];forced=example['engine']=='webkit' and example['safe'] in (47,59)
 for side in ['A','B']:
  res[side]={}
  for pos in ['cardtop','near','mid','below']:
   r=by[gid,side,pos];im=Image.open(raw/r['file']).convert('RGB');g=r['geo'];req(im.size==(r['w'],r['h']) and abs(g['target']-g['measured'])<=1.5)
   res[side][pos]={'title_contrast':textcontrast(im,g),'gutter_edge':seam(im,g,r['safe']),'rim':rim(im,g,r['safe'])}
 for pos in ['cardtop','near','mid','below']:
  aa,bb=by[gid,'A',pos],by[gid,'B',pos];ga,gb=aa['geo'],bb['geo']
  if any(abs(ga['card'][k]-gb['card'][k])>1.5 for k in ['x','w','h']):red.append('card_geometry_'+pos)
  if any(ga[k]!=gb[k] for k in ['border','sideBorder','radius','width','periods','active','buy']):red.append('card_style_'+pos)
  if res['B'][pos]['gutter_edge']>max(3,res['A'][pos]['gutter_edge']):red.append('gutter_edge_'+pos)
  if forced and res['B'][pos]['rim']['samples'] and res['A'][pos]['rim']['samples'] and pos!='below':
   av,bv=res['A'][pos]['rim']['p90'],res['B'][pos]['rim']['p90']
   if bv>max(2,av+1):red.append('rim_regression_'+pos)
 if abs(res['A']['below']['title_contrast']-res['B']['below']['title_contrast'])>3:red.append('below_mask_title')
 if forced:
  b=res['B'];a=res['A'];
  if b['near']['title_contrast']>b['mid']['title_contrast']+3 or b['mid']['title_contrast']>b['below']['title_contrast']+3:red.append('title_not_gradual')
  if max(a['near']['title_contrast']-b['near']['title_contrast'],a['mid']['title_contrast']-b['mid']['title_contrast'])<1:red.append('title_blur_not_improved')
  available=[(a[pos]['rim']['p90'],b[pos]['rim']['p90']) for pos in ('cardtop','near','mid') if a[pos]['rim']['samples'] and b[pos]['rim']['samples'] and a[pos]['rim']['p90']>3]
  if available and not any(bv<=max(2,av*.8) for av,bv in available):red.append('rim_not_reduced')
  if not available:red.append('rim_not_reproduced')
 # Preserve all evidence even when the gate is red; only synthetic screenshots
 # and aggregate pixel measurements are copied to the private evidence branch.
 for pos in ['cardtop','mid']:pair(by[gid,'A',pos],by[gid,'B',pos],gid+'-'+pos+'-left-right.png')
 summary.append({'group':gid,'synthetic_safe':forced,'measurements':res,'red':red,'pass':not red});all_pass=all_pass and not red
report={'schema':1,'physical_phone':False,'synthetic_api':True,'groups':summary,'pass':all_pass,'criteria':{'gutter_edge_abs_or_baseline':3,'below_title_tolerance':3,'rim_regression_tolerance':1,'rim_improvement_ratio':.8,'title_monotonic_tolerance':3,'geometry_tolerance':1.5},'comparison_images':24}
(out/'summary.json').write_text(json.dumps(report,sort_keys=True,separators=(',',':')));os.chmod(out/'summary.json',0o600)
for p in out.glob('*.png'):os.chmod(p,0o600)
print('EZ_FADE_METRICS result='+('pass' if all_pass else 'red')+' groups=12 comparisons=24 no_values=1 physical_phone=0')
