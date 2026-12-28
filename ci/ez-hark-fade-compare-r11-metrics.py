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

data=json.loads((raw/'receipt.json').read_text());req(data['schema']==1 and data['diagnostic_only'] is True and data['physical_phone'] is False)
rows=data['rows'];patterns=data['patterns'];req(len(rows)==32 and len(patterns)==32)
def difference(a,b,x1=0,y1=0,x2=390,y2=844):
 req(a.size==b.size==(390,844));n=0;total=0;count=0;maxv=0
 for y in range(max(0,y1),min(844,y2)):
  for x in range(max(0,x1),min(390,x2)):
   v=max(abs(p-q) for p,q in zip(a.getpixel((x,y)),b.getpixel((x,y))))
   n+=1;total+=v;count+=int(v>3);maxv=max(maxv,v)
 req(n>0);return round(total/n,4),maxv,count
def geom(a,b):
 for k in ['card','title']:
  if any(abs(a['geo'][k][j]-b['geo'][k][j])>1.5 for j in ['x','y','w','h']):return False
 if abs(a['geo']['scroll']-b['geo']['scroll'])>1.5:return False
 for k in ['nav','top']:
  u,v=a['lifecycle'][k],b['lifecycle'][k]
  if not u or not v or u['visible']!=v['visible'] or u['quiet'] is not True or v['quiet'] is not True or abs(u['opacity']-v['opacity'])>.01 or any(abs(u[j]-v[j])>1.5 for j in ['x','y','w','h']):return False
 return all(x['lifecycle'][k]==0 for x in [a,b] for k in ['toast','burst','modal'])
by={}
for r in rows:
 req(re.fullmatch(r'webkit-390-(light|dark)-(47|59)-[AB]-(cardtop|near|mid|below)\.png',r['file']) and h(raw/r['file'])==r['sha256']);k=(r['id'],r['side'],r['pos']);req(k not in by);by[k]=r
for gid in sorted(set(r['id'] for r in rows)):
 for pos in ['cardtop','near','mid','below']:
  a,b=by[gid,'A',pos],by[gid,'B',pos];ia,ib=(Image.open(raw/x['file']).convert('RGB') for x in [a,b]);safe=a['safe'];ar,br=rim(ia,a['geo'],safe),rim(ib,b['geo'],safe);at,bt=textcontrast(ia,a['geo']),textcontrast(ib,b['geo']);avg,mx,gt=difference(ia,ib,0,safe+10,390,safe+60);cmp=geom(a,b)
  print('EZ_FADE_RENDERER_SHOP id='+gid+' pos='+pos+' comparable='+str(int(cmp))+' toast0=1 burst0=1 rim_a='+str(ar['p90'])+' rim_b='+str(br['p90'])+' title_a='+str(at)+' title_b='+str(bt)+' band_mean='+str(avg)+' band_max='+str(mx)+' gt3='+str(gt)+' diagnostic_only=1')
modes=['plain','blur_unmasked','blur_off','mask_a','mask_b','tint_only','tint_a','tint_b'];pby={}
for r in patterns:
 req(re.fullmatch(r'pattern-(light|dark)-(47|59)-(plain|blur_unmasked|blur_off|mask_a|mask_b|tint_only|tint_a|tint_b)\.png',r['file']) and h(raw/r['file'])==r['sha256']);k=(r['theme'],r['safe'],r['mode']);req(k not in pby);pby[k]=r
for theme in ['light','dark']:
 for safe in [47,59]:
  imgs={mode:Image.open(raw/pby[theme,safe,mode]['file']).convert('RGB') for mode in modes}
  for band,lo,hi in [('near',safe+12,safe+22),('mid',safe+22,safe+40),('far',safe+40,safe+57)]:
   # High-frequency contrast witness over known repeated 3px bars. All comparisons
   # are diagnostic, not a substitute for original product pixel gate.
   def contrast(im):
    v=[lum(im.getpixel((x,y))) for y in range(lo,hi) for x in range(60,330)]
    return round(percentile(v,.9)-percentile(v,.1),3)
   c={mode:contrast(imgs[mode]) for mode in modes}
   q1=difference(imgs['mask_a'],imgs['mask_b'],60,lo,330,hi);q2=difference(imgs['tint_a'],imgs['tint_b'],60,lo,330,hi)
   q3=difference(imgs['plain'],imgs['blur_off'],60,lo,330,hi)
   print('EZ_FADE_RENDERER_PATTERN theme='+theme+' safe='+str(safe)+' band='+band+' plain='+str(c['plain'])+' unmasked='+str(c['blur_unmasked'])+' blur_off='+str(c['blur_off'])+' mask_a='+str(c['mask_a'])+' mask_b='+str(c['mask_b'])+' tint_only='+str(c['tint_only'])+' tint_a='+str(c['tint_a'])+' tint_b='+str(c['tint_b'])+' mask_delta_mean='+str(q1[0])+' mask_delta_max='+str(q1[1])+' tint_delta_mean='+str(q2[0])+' tint_delta_max='+str(q2[1])+' negative_delta_max='+str(q3[1])+' diagnostic_only=1')
print('EZ_FADE_RENDERER_COMPLETE shop_pairs=16 pattern_bands=12 diagnostic_only=1 no_candidate_verdict=1 no_deploy=1')
