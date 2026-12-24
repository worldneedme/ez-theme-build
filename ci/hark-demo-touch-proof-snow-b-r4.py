import json,sys
from pathlib import Path
rows={'HARK_NOTICE_TOUCH_NEUTRAL ':[],'HARK_NOTICE_TOUCH_NATIVE ':[]}
for line in Path(sys.argv[1]).read_text().splitlines():
 for tag,records in rows.items():
  if line.startswith(tag):
   assert len(line)<2048
   records.append(json.loads(line[len(tag):]))
keys={(w,h,t) for w,h in ((320,700),(390,844),(430,932)) for t in ('dark','light')}
seen=set()
for d in rows['HARK_NOTICE_TOUCH_NEUTRAL ']:
 assert set(d)=={'engine','width','height','theme','selected','stage','capMs'}
 key=(d['width'],d['height'],d['theme'])
 assert key in keys and d['engine']=='chromium' and d['selected']==int(d['theme']=='dark') and d['stage'] in ('before','ready') and d['capMs']==1800 and (key,d['stage']) not in seen
 seen.add((key,d['stage']))
 print('HARK_NOTICE_TOUCH_NEUTRAL '+json.dumps(d,separators=(',',':')))
native=set()
for d in rows['HARK_NOTICE_TOUCH_NATIVE ']:
 assert set(d)=={'engine','width','height','theme','selected','taps','matched','events'}
 key=(d['width'],d['height'],d['theme'])
 assert key in keys and key not in native and d['engine']=='chromium' and d['selected']==int(d['theme']=='dark') and d['taps']==1 and d['matched']==3
 assert type(d['events']) is list and len(d['events'])<=16
 seq=[]
 for e in d['events']:
  assert type(e) is list and len(e)==3 and e[0] in ('pointerdown','pointerup','pointercancel','lostpointercapture','click') and e[1] in (-1,0,1) and e[2] in ('touch','mouse','pen','other')
  if e[1]==d['selected'] and e[2]=='touch': seq.append(e[0])
 j=0
 for x in seq:
  if j<3 and x==('pointerdown','pointerup','click')[j]:j+=1
 assert j==3 and all((key,stage) in seen for stage in ('before','ready'))
 native.add(key)
 print('HARK_NOTICE_TOUCH_NATIVE '+json.dumps(d,separators=(',',':')))
if int(sys.argv[2])==0:
 assert seen=={(key,stage) for key in keys for stage in ('before','ready')} and native==keys
 print('HARK_NOTICE_TOUCH_GATE cases=6 bounded_neutral=6 trusted_native_tap=6 retries=0')
else:
 print('HARK_NOTICE_TOUCH_GATE cases='+str(len(native))+' runner_failed=1')
 sys.exit(1)
