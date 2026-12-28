"""Finite native X11 driver for isolated capability only; no arbitrary commands."""
import json,os,re,subprocess,sys,time
from pathlib import Path
root=Path(sys.argv[1])
assert root.is_dir() and not root.is_symlink()
def out(*args):
 p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=3,check=True)
 assert len(p.stdout)<=65536
 return p.stdout
bound={'A':None,'B':None}
baseline=None
def clients():
 rows=out("wmctrl","-lp").splitlines();result={}
 for row in rows:
  bits=row.split(None,4)
  if len(bits)==5 and re.fullmatch(r'0x[0-9a-fA-F]+',bits[0]):result[bits[0]]=bits[4]
 return result
def ids():
 windows=clients()
 return {k:v if v in windows else None for k,v in bound.items()}
def identify(key):
 assert baseline is not None and bound[key] is None
 current=clients()
 new=set(current)-baseline-{v for v in bound.values() if v}
 # Dedicated isolated display, only the explicitly created browser window can add an XID.
 if len(new)==1:bound[key]=next(iter(new))
 return state()
def state():
 z=ids();unique=bool(z['A'] and z['B'] and z['A']!=z['B'])
 wm=out('xprop','-root','_NET_SUPPORTING_WM_CHECK')
 wm_live=bool(re.search(r'window id # 0x[0-9a-fA-F]+',wm) and not wm.rstrip().endswith('0x0'))
 windows=clients()
 result={'unique':unique,'wm':wm_live,'boundA':bool(z['A']),'boundB':bool(z['B']),'titleA':bool(z['A'] and re.search(r'\\bEZ_NATIVE_WINDOW_A_CAPABILITY\\b',windows[z['A']])),'titleB':bool(z['B'] and re.search(r'\\bEZ_NATIVE_WINDOW_B_CAPABILITY\\b',windows[z['B']])),'A':None,'B':None,'active':None}
 if not unique:return result
 active=out('xprop','-root','_NET_ACTIVE_WINDOW')
 m=re.search(r'window id # (0x[0-9a-fA-F]+)',active)
 result['active']=next((k for k,v in z.items() if m and int(m[1],16)==int(v,16)),None)
 for k,v in z.items():
  prop=out('xprop','-id',v,'_NET_WM_STATE')
  info=out('xwininfo','-id',v)
  mm=re.search(r'Map State:\s*(IsViewable|IsUnviewable|IsUnMapped)',info)
  assert mm
  result[k]={'hidden':'_NET_WM_STATE_HIDDEN' in prop,'map':mm[1]}
 return result
def act(op):
 global baseline
 if op=='baseline':
  assert baseline is None;baseline=set(clients());return state()
 if op in ('bindA','bindB'):return identify(op[-1])
 if op=='state':return state()
 z=ids()
 assert z['A'] and z['B'] and z['A']!=z['B']
 if op=='frontA':out('xdotool','windowactivate','--sync',z['A'])
 elif op=='minimizeA':out('xdotool','windowminimize','--sync',z['A']);out('xdotool','windowactivate','--sync',z['B'])
 elif op=='restoreA':out('xdotool','windowmap','--sync',z['A']);out('xdotool','windowactivate','--sync',z['A'])
 else:raise ValueError()
 return state()
end=time.monotonic()+100
seq=0
while time.monotonic()<end:
 p=root/'request.json'
 if not p.is_file():time.sleep(.04);continue
 try:
  assert not p.is_symlink() and p.stat().st_size<=256
  d=json.loads(p.read_text());p.unlink()
  assert set(d)=={'seq','op'} and type(d['seq']) is int and d['seq']==seq+1 and d['op'] in ('baseline','bindA','bindB','state','frontA','minimizeA','restoreA','quit')
  seq=d['seq']
  if d['op']=='quit':break
  try:reply={'seq':seq,'ok':True,'native':act(d['op'])}
  except (AssertionError,ValueError,subprocess.SubprocessError,OSError):reply={'seq':seq,'ok':False,'native':None}
  target=root/'reply.json';tmp=root/'reply.tmp'
  assert not target.exists() and not tmp.exists()
  tmp.write_text(json.dumps(reply,separators=(',',':')));os.replace(tmp,target)
 except Exception:
  raise SystemExit(78)
