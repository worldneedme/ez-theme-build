import json,sys,re,math,hashlib
from pathlib import Path
path=Path(sys.argv[1])
lines=path.read_text(errors='replace').splitlines()
# Output only fixed runner harness stage tokens and bounded numeric fixture receipts.
# Never forward arbitrary JS/Python error messages, source snippets, URLs or raw logs.
stage=re.compile(r'HARK_SG_PRODUCT_STAGE suite=(notice|snow|grid|(?:chromium|webkit)-(?:classic|width|ui)) stage=(prep|setup|test|static-first) result=(begin|pass|fail)')
snowfail=re.compile(r'HARK_SNOW_FAILURE stage=[a-z0-9-]{1,50} engine=(none|chromium|webkit) viewport=(none|[0-9]{3,4}x[0-9]{3,4}) theme=(none|light|dark) side=(none|before|after) category=(assert|timeout|type|other) line=[0-9]{1,5} column=[0-9]{1,5}')
oci=re.compile(r'HARK_SNOW_OCI stage=[a-z-]{1,40} result=(pass|fail) rc=[0-9]{1,3}')
simple=re.compile(r'HARK_(?:NOTICE_SETUP|NOTICE_CLEANUP|PERIOD_SETUP|SG_PRODUCT_SUITE|UI_BLOCKED|WIDTH_DIAG|PARITY_PHASE|STATIC_ATOMIC_GATE|SNOW_B|SG_CALENDAR_SCRIPT_IDENTITY_ASSERTIONS) [a-zA-Z0-9_ ./=+-]{1,240}')
allowed_str={'engine':{'chromium','webkit'},'theme':{'light','dark'},'side':{'before','after'},'mode':{'paused','running'},'phase':{'hidden-simulation','hidden-resume','offscreen-intersection','offscreen-resume','reduced-resume'}}
keys={
 'HARK_SNOW_FRAME_SAMPLE':set('engine w h theme side frames elapsed firstDelay wallSpan nonpositive timeout fps median p95 max over33 over50 longTaskSupported longTasks'.split()),
 'HARK_SNOW_B_ROW':set('engine w h theme beforeCount afterCount crystals beforeFPS afterFPS p95 over50'.split()),
 'HARK_SNOW_PAUSE_WITNESS':set('phase mode count same finite pending wrong elapsed minDelta maxAbsDelta'.split()),
 'HARK_SNOW_FLAKE_FAILURE':set('engine viewport theme side far crystal w h alpha mid end dur delay anim t framesCount arms easeOK visibilityOK keysOK firstOpacity lastOpacity'.split()),
 'HARK_SNOW_MOTION_SAMPLE':set('engine viewport theme side maxSantaDelta animatedFlakeCount'.split()),
 'HARK_SNOW_SHAPE_SAMPLE':set('engine viewport theme side width count expected roots zones crystals far zone card title button buttonHit santaAnimation paused reduced'.split()),
}
def safe_value(k,v):
 if k=='viewport':return isinstance(v,str) and re.fullmatch(r'[0-9]{3,4}x[0-9]{3,4}',v)
 if k in allowed_str:return isinstance(v,str) and v in allowed_str[k]
 if isinstance(v,list):return k in {'zone','card','title','button'} and len(v)==6 and all(type(n) in (int,float) and math.isfinite(n) and abs(n)<=100000 for n in v)
 return v is None or type(v) is bool or type(v) in (int,float) and math.isfinite(v) and abs(v)<=1e10
def finite(v):return type(v) in (int,float) and math.isfinite(v) and abs(v)<=1e12
def profile(d):
 return isinstance(d,dict) and d.get('engine') in ('chromium','webkit') and d.get('width',0) in (0,320,390,1440) and d.get('theme','none') in ('none','light','dark') and d.get('mode','none') in ('none','cold-reduced','normal','ordinary','live-normal','live-reduced')
def visibility(d):
 return isinstance(d,dict) and set(d)=={'visible','focused'} and all(type(x) is bool for x in d.values())
def static_projection(line):
 head,sep,body=line.partition(' ')
 if head not in ('HARK_STATIC_FRAME_ENV','HARK_STATIC_COLD_FRAME_ENV','HARK_STATIC_RUNNER_LOAD','HARK_STATIC_FOREGROUND','HARK_STATIC_ATOMIC_READY'):return None
 try:d=json.loads(body)
 except Exception:return None
 if head=='HARK_STATIC_FOREGROUND':
  if isinstance(d,dict) and set(d)=={'before','after'} and visibility(d['before']) and visibility(d['after']):return head+' '+json.dumps(d,separators=(',',':'))
  return None
 if not profile(d):return None
 p={k:d[k] for k in ('engine','width','theme','mode') if k in d}
 if head in ('HARK_STATIC_FRAME_ENV','HARK_STATIC_COLD_FRAME_ENV'):
  where=d.get('where');g=d.get('gaps')
  if where not in ('same-engine-sterile-before-cold-contexts','same-profile-sterile-before-fresh-context') or type(d.get('count')) is not int or not 0<=d['count']<=1000 or not finite(d.get('elapsed')) or not isinstance(g,list) or len(g)>1000 or not all(finite(x) and x>=0 for x in g) or type(d.get('visible')) is not bool or type(d.get('focused')) is not bool:return None
  p.update(where=where,count=d['count'],elapsed=d['elapsed'],gap_count=len(g),max_gap=max(g,default=0),span=sum(g),visible=d['visible'],focused=d['focused'])
 elif head=='HARK_STATIC_RUNNER_LOAD':
  where=d.get('where');cpu=d.get('cpu');pressure=d.get('pressure')
  if where not in ('before-product-open','after-cold-reduced','after-profile','profile-finally','before-engine-sterile','after-engine-sterile','before-profile-sterile','after-profile-sterile') or not isinstance(cpu,dict) or not set(cpu)<={'nr_periods','nr_throttled','throttled_usec','usage_usec'} or not all(finite(x) and x>=0 for x in cpu.values()):return None
  if pressure is not None and (not isinstance(pressure,dict) or set(pressure)!={'avg10','total'} or not all(finite(x) and x>=0 for x in pressure.values())):return None
  p.update(where=where,cpu=cpu,pressure=pressure)
 else:
  for k in ('readyMs','readyFrames','initialCount','zeroFrames','nodeChanges','maxCount','frames','cardUnreadyFrames'):
   if k in d and finite(d[k]) and d[k]>=0:p[k]=d[k]
 return head+' '+json.dumps(p,separators=(',',':'),sort_keys=True)
out=[]
for line in lines:
 static=static_projection(line)
 if static:out.append(static);continue
 if line=='HARK_SLEIGH_STATIC result=fail reason=sterile foreground native rAF readiness failed':
  out.append('HARK_SG_DIAG static_failure=sterile_foreground_native_raf');continue
 if line.startswith('HARK_SLEIGH_STATIC result=fail '):
  out.append('HARK_SG_DIAG static_failure_sha256='+hashlib.sha256(line.encode()).hexdigest());continue
 if stage.fullmatch(line) or snowfail.fullmatch(line) or oci.fullmatch(line):out.append(line);continue
 if simple.fullmatch(line) and ('result=fail' in line or 'HARK_UI_BLOCKED' in line or 'HARK_WIDTH_DIAG' in line or 'HARK_PARITY_PHASE' in line or 'HARK_SG_CALENDAR_SCRIPT_IDENTITY_ASSERTIONS' in line):out.append(line);continue
 for prefix,ks in keys.items():
  if not line.startswith(prefix+' '):continue
  try:r=json.loads(line[len(prefix)+1:])
  except Exception:break
  if isinstance(r,dict) and set(r)==ks and all(safe_value(k,v) for k,v in r.items()):out.append(prefix+' '+json.dumps(r,separators=(',',':'),sort_keys=True))
  break
 # Python/bash/JS failure locations are safe only as numbers in pinned fixtures.
 m=re.match(r'\s*File "(?:<stdin>|<string>|[^"]*/(?:sg-notice-snow-proof|hark-snow-gif-r4)\.py)", line (\d{1,5})',line)
 if m:out.append('HARK_SG_DIAG python_line='+m[1])
 m=re.search(r'/hark/period\.cjs:(\d{1,5}):(\d{1,5})\b',line)
 if m:out.append('HARK_SG_DIAG javascript_line='+m[1]+' column='+m[2])
 if line.startswith('HARK_SNOW_B_FAILED '):out.append('HARK_SG_DIAG snow_failure_message_sha256='+hashlib.sha256(line.encode()).hexdigest())
for line in out[-60:]:print(line)
print('HARK_SG_DIAG filtered_rows='+str(len(out))+' log_lines='+str(len(lines)))
