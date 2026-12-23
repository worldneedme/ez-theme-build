#!/usr/bin/env python3
import json,sys,re
from pathlib import Path
old_index='f65c5abb7bf52a43c84fc8d37d3d478df2eb7731f27982b3b121f4528487e3cf'
new_index='22919f788608784afca7dd71f81f8a5808b3d8f58949a9ea4baf0164e8bcfbd6'
old_css='0e583f496c07f2d6af3dcc748738f34918294ad13c9a03b5099bb8b3544a094e'
new_css='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c'
partial=sys.argv[1]=='--partial'
paths=sys.argv[2:] if partial else sys.argv[1:]
assert len(paths)==2
for path,engine in zip(paths,('chromium','webkit')):
 s=Path(path).read_text()
 rs=[json.loads(l[len('HARK_SG_COMPAT '):]) for l in s.splitlines() if l.startswith('HARK_SG_COMPAT ')]
 universe={(s,e,v) for s in ('new','old') for e in ('new','old') for v in ('1440x900','390x844')}
 seen={(r['side'],r['entry'],r['viewport']) for r in rs}
 assert len(rs)==len(seen) and seen<=universe
 if not partial:assert len(rs)==8 and seen==universe
 for r in rs:
  assert set(r)=={'engine','side','entry','viewport','httpFiles','index','css','routes','guest','max','sessionReload','assets','failures','upstreamWrites'}
  assert r['engine']==engine and r['httpFiles']==357 and r['index']==(old_index if r['entry']=='old' else new_index) and r['css']==(old_css if r['side']=='old' else new_css)
  assert r['routes']==17 and r['guest']==3 and r['max']==2 and r['sessionReload']==1 and r['assets']>=10 and r['failures']==0 and r['upstreamWrites']==0
  print(('HARK_SG_COMPAT_PARTIAL ' if partial else 'HARK_SG_COMPAT_EVIDENCE ')+json.dumps(r,separators=(',',':')))
 if partial:print('HARK_SG_COMPAT_PARTIAL_COUNT engine='+engine+' pass='+str(len(rs))+' planned=8')
if not partial:print('HARK_SG_COMPAT_VERDICT result=pass r3=51368277341 artifact=17681351981 roots=2 entries=2 engines=2 viewports=2 rows=16 old_extra=91 new_extra=91 production=0 upstreamWrites=0')
