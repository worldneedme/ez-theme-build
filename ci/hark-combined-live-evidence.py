from pathlib import Path
import json,struct,sys,re
root=Path(sys.argv[1]);pin=sys.argv[2];fixture=json.loads(Path(sys.argv[3]).read_text())
assert re.fullmatch(r'[0-9a-f]{64}',pin)
assert len(fixture['assets'])==18
def readfolder(name): 
 p=root/name;assert p.is_dir() and not p.is_symlink()
 r=json.loads((p/'receipt.json').read_text())
 assert r['host']=='https://ez1105-hark-demo.vercel.app' and r['liveIndex']==pin and r['candidate']=='30b41888af7080c6dff8793ecd0c6e49819456c1' and r['source']=='7b7318f5debc84ae59ad3f319092f1d4b35aea87'
 assert r['physicalIPhone'] is False and r['production'] is False
 return p,r
def files(p,r,sizes):
 assert r['screenshots']==len(sizes)
 assert {x.name for x in p.iterdir()}==set(sizes)|{'receipt.json'}
 for f in p.iterdir():
  assert f.is_file() and not f.is_symlink() and 0<f.stat().st_size<=8388608
  if f.suffix=='.png':
   assert f.stat().st_size<=8388608
   b=f.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==sizes[f.name]
p,r=readfolder('hark-topbar-live-evidence');assert r['syntheticData'] is True and r['forcedIOSRows']==24 and r['normalRows']==16
defs=((1440,900,None),(390,1000,None),(390,1000,0),(390,1000,47),(430,932,59))
cases={(e,w,h,i,t,s) for e in ('chromium','webkit') for w,h,i in defs for t in ('light','dark') for s in ('top','scrolled')}
assert len(r['rows'])==40 and {(x['engine'],x['w'],x['h'],x['inset'],x['theme'],x['phase']) for x in r['rows']}==cases
sizes={}
for row in r['rows']:
 e,w,h,i,t,s=[row[k] for k in ('engine','w','h','inset','theme','phase')]
 assert row['liveIndex']==pin and row['syntheticData'] is True
 z=row['m']['stats'];assert z['edgeMax']<=2 and z['scanMax']<=2
 if i is None: assert row['forced'] is None
 else:
  q=row['forced'];assert q['safeMax']<=2 and q['boundaryMax']<=2 and q['bandMax']<=2 and q['cascade']['plateauMatches'] is True
 n=f"{e}-{w}x{h}-{'normal' if i is None else 'ios'+str(i)}-{t}-{s}"
 sizes[n+'-live.png']=(w,h);sizes[n+'-live-top.png']=(w,row['cropHeight'])
files(p,r,sizes)
for e in ('chromium','webkit'):
 p,r=readfolder('hark-doc-carousel-live-'+e)
 assert r['syntheticAccount'] is True and r['actualWebP']==18 and len(r['rows'])==4 and len(r['desktopRows'])==1
 assert {(x['engine'],x['w'],x['h'],x['theme'],x['delay']) for x in r['rows']}=={(e,390,1000,t,d) for t in ('light','dark') for d in (0,350)}
 sizes={}
 for row in r['rows']:
  a=row['after']
  assert a['ordinary']=={'loading':'lazy','decoding':'async'}
  assert len(a['runs'])==2 and all(len(c['groups'])==7 for c in a['runs'])
  assert all(any(x['path']==asset['path'] and x['status']==200 and x['git']==asset['git'] and x['size']==asset['size'] for x in a['liveRaw']) for asset in fixture['assets'])
  for c in a['runs']:
   for g in c['groups']:
    for s in g['states']:
     assert s['paint']['match'] is True
     if s.get('rawFile'):
      n=s['rawFile'];assert re.fullmatch(r'[A-Za-z0-9_-]+',n);sizes[n+'.png']=(390,1000)
  if row['delay']==0:
   for c in fixture['rows']:
    if c['kind']=='aria-only':
     for idx in (0,len(c['paths'])-1):
      n=f"{e}-390x1000-{row['theme']}-{c['id']}-after-slide{idx}.png"
      assert re.fullmatch(r'[A-Za-z0-9_.-]+',n);sizes[n]=(390,1000)
 files(p,r,sizes)
print('HARK_COMBINED_LIVE_EVIDENCE result=pass topbar=40 carousel_engine_arms=2 exact_index=1 synthetic=1 production=0')
