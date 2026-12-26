from pathlib import Path
import json,sys,re,math
log,lane,engine,idx,rc=sys.argv[1:];rc=int(rc);idx=int(idx)
assert lane in ('old-https','loop-old','loop-candidate') and engine in ('chromium','webkit') and 0<=idx<=6
path=Path(log);assert path.is_file() and not path.is_symlink() and 0<=path.stat().st_size<=4*1024*1024
allow={'HARK_STATIC_FRAME_ENV','HARK_STATIC_COLD_FRAME_ENV','HARK_STATIC_RUNNER_LOAD','HARK_STATIC_HERO_NETWORK','HARK_STATIC_ATOMIC_READY','HARK_DIAG_BYTES','HARK_DIAG_TIMELINE','HARK_DIAG_NATIVE_ENGINE','HARK_DIAG_BYTE_OR_TRACE_FAILURE','HARK_DIAG_HOST_SNAPSHOT'}
safe_strings={'font-ready','wrapper','anchor','origin','window','document','mutation','scroll','resize','transitionrun','transitionstart','transitionend','transitioncancel','animationstart','animationend','animationcancel','chromium','webkit','light','dark','prealias','same-engine-sterile-before-cold-contexts','same-profile-sterile-before-fresh-context','before-product-open','after-cold-reduced','profile-finally','cold-reduced','normal','reduce','no-preference','old-https','loop-old','loop-candidate','request','response','finished','failed','HIT','MISS','STALE','BYPASS','PRERENDER','REVALIDATED','unknown','load','error','visible','block','relative','static','card','board','body','other','frame-deadline','deadline','route-or-search','foreground-lost','duplicate-active-sleigh','missing-original-shadow','art-violated-static-contract-during-entry','art-drift-during-entry','live-toggle-node-changed','live-toggle-inactive-or-card-unready','WinterCardSnow','MainBoard','Dashboard','B-hero','assertion','normal','26.0','141.0.7390.37'}
def clean(x,depth=0):
 assert depth<20
 if x is None or type(x) is bool:return x
 if type(x) in (int,float):
  assert math.isfinite(x) and abs(x)<=10**16
  return x
 if type(x) is str:
  return x if x in safe_strings or re.fullmatch(r'[a-f0-9]{64}',x) else 'redacted-enum'
 if type(x) is list:
  assert len(x)<=2000
  return [clean(v,depth+1) for v in x]
 assert type(x) is dict and len(x)<=128
 return {k:clean(v,depth+1) for k,v in x.items() if re.fullmatch(r'[a-zA-Z0-9_-]{1,70}',k)}
ready=bytes_seen=0
geometry_seen={}
def emit_geometry(rows):
 assert type(rows) is list and len(rows)<=2000
 for i,row in enumerate(rows):
  g=row.get('geometry')
  if g is None:continue
  out=clean(row)
  key=(i,g.get('stamp'))
  if key in geometry_seen:
   assert geometry_seen[key]==out
   continue
  geometry_seen[key]=out
  print('HARK_GEOMETRY_FRAME '+json.dumps({'lane':lane,'engine':engine,'trial':idx,'ordinal':i,'data':out},separators=(',',':'),allow_nan=False))
def summarize(d):
 rows=d.get('frameStates')
 if rows is not None:
  emit_geometry(rows)
  d['frameStates']=[{k:v for k,v in row.items() if k!='geometry'} for row in rows]
 rows=d.pop('geometryFrames',None)
 if rows is not None:
  emit_geometry(rows)
  d['geometryFrameCount']=len(rows)
 return d
for line in path.read_text(errors='replace').splitlines():
 tag,sep,body=line.partition(' ')
 if tag in allow and sep:
  try:d=json.loads(body)
  except ValueError:continue
  if tag=='HARK_STATIC_ATOMIC_READY':
   ready+=1
   assert (d.get('profile',d)['mode']==('normal' if idx==1 else 'cold-reduced'))
   assert d['readyMs']<=2500 and d['readyFrames']>=6
  if tag=='HARK_DIAG_BYTES':
   bytes_seen+=1
  print(tag+' '+json.dumps({'lane':lane,'engine':engine,'trial':idx,'data':clean(summarize(d))},separators=(',',':'),allow_nan=False))
 elif line.startswith('HARK_SLEIGH_STATIC result=fail'):
  m=re.search(r'static-atomic-ready (\{.*\})$',line)
  if m:
   try:d=json.loads(m.group(1))
   except ValueError:d=None
   if d is not None:print('HARK_DIAG_ATOMIC_FAILURE '+json.dumps({'lane':lane,'engine':engine,'trial':idx,'data':clean(summarize(d))},separators=(',',':'),allow_nan=False))
  else:print('HARK_DIAG_LIMITED_FAILURE '+json.dumps({'lane':lane,'engine':engine,'trial':idx,'kind':'other'}))
if rc==0:assert ready==1 and bytes_seen==1 and len(geometry_seen)>=6 and 'HARK_DIAG_TARGET result=pass gate_ms=2500 consecutive_frames=6 pose_gate=1 deployment=0' in path.read_text(errors='replace')
print('HARK_COLD_DIAG_ARM '+json.dumps({'lane':lane,'engine':engine,'trial':idx,'rc':rc,'ready':ready,'exact_browser_bytes':bytes_seen,'geometryFrames':len(geometry_seen),'deployment':0,'production':0},separators=(',',':')))
