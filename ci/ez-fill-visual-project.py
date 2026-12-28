"""Private runner only: compare actual settled reduced-motion pixels, computed normal states."""
import sys,json,math,re,struct,zlib
from pathlib import Path
def req(v):
 if not v:raise AssertionError()
def num(v):
 req(type(v) in (int,float) and math.isfinite(v) and abs(v)<=100000);return v
def png(p):
 req(p.is_file() and not p.is_symlink() and p.stat().st_size<=20*1024*1024)
 raw=p.read_bytes();req(raw[:8]==b'\x89PNG\r\n\x1a\n');i=8;head=None;parts=[]
 while i<len(raw):
  req(i+12<=len(raw));n=struct.unpack('>I',raw[i:i+4])[0];tag=raw[i+4:i+8];req(i+12+n<=len(raw));data=raw[i+8:i+8+n]
  req(zlib.crc32(tag+data)&0xffffffff==struct.unpack('>I',raw[i+8+n:i+12+n])[0]);i+=12+n
  if tag==b'IHDR':req(head is None);head=struct.unpack('>IIBBBBB',data)
  elif tag==b'IDAT':parts.append(data)
  elif tag==b'IEND':break
 req(head is not None and i==len(raw) and parts)
 w,h,depth,colour,comp,filt,inter=head;req(0<w<=1600 and 0<h<=1200 and depth==8 and colour in (2,6) and comp==filt==inter==0)
 n=3 if colour==2 else 4;row=w*n;d=zlib.decompress(b''.join(parts));req(len(d)==h*(row+1))
 out=bytearray();prior=bytearray(row)
 def paeth(a,b,c):
  p=a+b-c;pa,pb,pc=abs(p-a),abs(p-b),abs(p-c)
  return a if pa<=pb and pa<=pc else b if pb<=pc else c
 for y in range(h):
  q=d[y*(row+1)];req(0<=q<=4);r=bytearray(d[y*(row+1)+1:(y+1)*(row+1)])
  for x in range(row):
   a=r[x-n] if x>=n else 0;b=prior[x];c=prior[x-n] if x>=n else 0
   pred=(0,a,b,(a+b)//2,paeth(a,b,c))[q]
   r[x]=(r[x]+pred)&255
  out.extend(r);prior=r
 return (w,h,n),bytes(out)
def read(path,engine,role):
 p=path/'receipt.json';req(p.is_file() and not p.is_symlink() and p.stat().st_size<=65536);z=json.loads(p.read_text())
 req(z['engine']==engine and z['role']==role and len(z['rows'])==8)
 expected=[(w,h,t,m) for w,h,t in ((1440,900,'light'),(1440,900,'dark'),(390,844,'light'),(390,844,'dark')) for m in ('no-preference','reduce')]
 rows=z['rows'];req([(x['width'],x['height'],x['theme'],x['motion']) for x in rows]==expected)
 names={'receipt.json'}
 for r in rows:
  req(r['identity'] is True and r['opacity']==1 and r['portal'] is True and r['zeroOverlap'] is True and r['hit'] is True and r['artInert'] is True and r['buttonEnabled'] is True and r['clicked'] is True and r['lost']==0)
  if role=='C':req(r['transformNone'] is True)
  req(type(r['delta']) is list and len(r['delta'])==3 and all(abs(num(x))<=.2 for x in r['delta']))
  for k in ('card','button','title','anchor'):req(type(r[k]) is list and len(r[k])==4 and all(abs(num(x))<=100000 for x in r[k]))
  duration=num(r['duration'])
  if r['motion']=='no-preference':
   req(r['fill']==('both' if role=='B' else 'backwards') and r['name']=='cardFadeUp' and r['easing']=='ease')
   req(abs(duration-.35)<=.00001 and r['png'] is None)
   e=r['events'];req(type(e)is list and 2<=len(e)<=16 and all(v['trusted'] is True and v['event'] in ('animationstart','animationend') for v in e))
   start=[v for v in e if v['event']=='animationstart'];end=[v for v in e if v['event']=='animationend'];req(len(start)==len(end)>=1 and all(abs(num(v['elapsed'])-.35)<=.001 for v in end))
  else:
   if r['name']!='none':req(r['name']=='cardFadeUp' and r['fill']==('both' if role=='B' else 'backwards') and 0<=duration<=.00002)
   name=engine+'-'+str(r['width'])+'-'+r['theme']+'.png';req(r['png']==name);names.add(name)
 req({p.name for p in path.iterdir()}==names)
 return rows
def main():
 root=Path(sys.argv[1]);engine=sys.argv[2];req(engine in ('chromium','webkit'))
 a=read(root/'B',engine,'B');b=read(root/'C',engine,'C');pixels=0
 for x,y in zip(a,b):
  req(x['motion']==y['motion'] and x['name']==y['name'])
  if x['motion']=='no-preference' or x['name']!='none':req(abs(num(x['duration'])-num(y['duration']))<=.00001)
  for k in ('card','button','title','anchor','delta'):
   req(all(abs(num(p)-num(q))<=.2 for p,q in zip(x[k],y[k])))
  if x['motion']=='reduce':
   h1,p1=png(root/'B'/x['png']);h2,p2=png(root/'C'/y['png']);req(h1==h2 and len(p1)==len(p2))
   if p1!=p2:
    count=sum(a!=b for a,b in zip(p1,p2));mx=max(abs(a-b) for a,b in zip(p1,p2))
    print('EZ_FILL_VISUAL_PIXEL_MISMATCH count='+str(count)+' max='+str(mx)+' production=0')
    raise AssertionError()
   pixels+=1
 req(pixels==4)
 print('EZ_FILL_VISUAL_PASS engine='+engine+' profiles=4 normal_events=8 zero_overlap=16 hit_targets=16 reduced_pixels_exact=4 production=0')
if __name__=='__main__':
 try:main()
 except Exception:print('EZ_FILL_VISUAL_FAIL no_values=1 production=0',flush=True);sys.exit(78)
