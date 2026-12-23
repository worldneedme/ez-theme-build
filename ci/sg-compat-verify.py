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
universe={(s,e,v) for s in ('new','old') for e in ('new','old') for v in ('1440x900','390x844')}
phases={'member','guest-login','guest-register','guest-forgot-password'}
def sha(v):return isinstance(v,str) and bool(re.fullmatch('[a-f0-9]{64}',v))
def substage(v):return isinstance(v,str) and bool(re.fullmatch('[a-z0-9-]{1,80}',v))
def count(x):return type(x) is int and 0<=x<=10000000
def boolean(x):return type(x) is bool
def key(r):return (r['side'],r['entry'],r['viewport'])
def schema(r,engine):
 assert r['engine']==engine and key(r) in universe
for path,engine in zip(paths,('chromium','webkit')):
 lines=Path(path).read_text().splitlines()
 def read(prefix):return [json.loads(l[len(prefix):]) for l in lines if l.startswith(prefix)]
 init=[re.fullmatch(r'HARK_SG_COMPAT_INIT engine=(chromium|webkit) baselineErrors=([0-9]{1,4}) exactOpaque=([0-9]{1,4}) directDenial=([01]) directExact=([01]) fixtureReady=([012]) baselineStored=([01]) guardedErrors=([0-9]{1,4}) guardedStored=([01]) theme=([01]) notice=([01]) result=(pass|fail)',l) for l in lines if l.startswith('HARK_SG_COMPAT_INIT ')]
 assert len(init)<=1 and all(init)
 if not partial:assert len(init)==1
 for m in init:
  assert m[1]==engine and int(m[2])>=int(m[3])
  if m[12]=='pass':assert int(m[6])>=1 and int(m[8])==0 and m[9]==m[10]==m[11]=='1'
  if not partial:assert m[12]=='pass'
  print(m[0])
 opaque=[re.fullmatch(r'HARK_SG_COMPAT_INIT_OPAQUE engine=(chromium|webkit) bare=([0-9]{1,4}) challenge=([0-9]{1,4}) exactMatch=([01]) result=(pass|fail)',l) for l in lines if l.startswith('HARK_SG_COMPAT_INIT_OPAQUE ')]
 assert len(opaque)<=1 and all(opaque)
 if not partial:assert len(opaque)==1 and opaque[0][5]=='pass'
 for o in opaque:
  assert o[1]==engine
  if o[5]=='pass':assert int(o[3])==0 or (o[4]=='1' and o[2]==o[3])
  print(o[0])
 for l in lines:
  if l.startswith('HARK_SG_COMPAT_INIT_EVENT '):
   assert re.fullmatch(r'HARK_SG_COMPAT_INIT_EVENT engine=(chromium|webkit) mode=(baseline|bare-opaque|guarded-opaque|guarded) stage=[a-z-]{1,50} kind=(opaque-storage|sandbox-storage|insecure|script-error|other) sha=[0-9a-f]{64} len=[0-9]{1,8} stack=[0-9a-f]{64} stacklen=[0-9]{1,8}',l)
   print(l)
  if l.startswith('HARK_SG_COMPAT_INIT_CHECK '):
   assert re.fullmatch(r'HARK_SG_COMPAT_INIT_CHECK engine=(chromium|webkit) mode=(guarded|baseline|bare-opaque|guarded-opaque) stage=(context|page-create|empty-document|top-document|opaque-document|frame-direct-probe|event-drain|top-state) result=fail kind=(timeout|assert|other)',l)
   print(l)
 rs=read('HARK_SG_COMPAT ')
 events=read('HARK_SG_COMPAT_EVENT ')
 nets=read('HARK_SG_COMPAT_NETWORK ')
 subcases=read('HARK_SG_COMPAT_SUBCASE ')
 seen={key(r) for r in rs}
 assert len(rs)==len(seen) and seen<=universe
 if not partial:assert len(rs)==8 and seen==universe
 for e in events:
  schema(e,engine);assert e['phase'] in phases
  common={'engine','side','entry','viewport','phase','event'}
  if e['event']=='request-failed':
   assert set(e)==common|{'pathHash','kind','status','rawSha','resource','begin','end','known','independent','unloaded','browser200','normal'}
   assert sha(e['pathHash']) and (e['rawSha']=='none' or sha(e['rawSha']))
   assert e['kind'] in {'browser-cancelled','browser-failed','timeout','connection','dns','blocked','other','http-status'} and type(e['status']) is int and 0<=e['status']<=599
   assert e['resource'] in {'document','stylesheet','image','script','font','media','manifest','other','xhr','fetch','texttrack'} and substage(e['begin']) and substage(e['end'])
   assert all(boolean(e[k]) for k in ('known','unloaded','browser200','normal')) and e['independent'] in (0,200)
   if e['normal']:assert e['kind']=='browser-cancelled' and e['status']==0 and e['known'] and e['independent']==200 and e['unloaded'] and e['begin']!='unobserved'
  elif e['event']=='page-error':
   assert set(e)==common|{'name','cause','msgSha','msgLength','assetHash','method','line','column','when'}
   assert e['name'] in {'Error','TypeError','ReferenceError','SyntaxError','RangeError','EvalError','URIError','AbortError','DOMException','AggregateError','UnhandledPromiseRejection','TimeoutError','other'}
   assert e['cause'] in {'dynamic-import','resize-observer','undefined-property','fetch','primitive','navigation-cancel','script-error','opaque-storage-denied','other'}
   assert sha(e['msgSha']) and count(e['msgLength']) and (e['assetHash']=='none' or sha(e['assetHash'])) and re.fullmatch('[A-Za-z_$][A-Za-z0-9_$.]{0,20}',e['method'])
   assert count(e['line']) and count(e['column']) and substage(e['when'])
  else:raise AssertionError('event')
  print('HARK_SG_COMPAT_EVENT_EVIDENCE '+json.dumps(e,separators=(',',':')))
 for n in nets:
  schema(n,engine);assert n['phase'] in phases
  assert set(n)=={'engine','side','entry','viewport','phase','staticFailures','browserCancelled','pageErrors','fixtureErrors','pending'}
  assert all(count(n[k]) for k in ('staticFailures','browserCancelled','pageErrors','fixtureErrors','pending'))
  ev=[e for e in events if key(e)==key(n) and e['phase']==n['phase']]
  assert n['browserCancelled']==sum(e['event']=='request-failed' and e['normal'] for e in ev)
  assert n['staticFailures']==sum(e['event']=='request-failed' and not e['normal'] for e in ev)
  assert n['pageErrors']==sum(e['event']=='page-error' for e in ev)
  print('HARK_SG_COMPAT_NETWORK_EVIDENCE '+json.dumps(n,separators=(',',':')))
 for s in subcases:
  schema(s,engine)
  if s['phase']=='member':
   assert set(s)=={'engine','side','entry','viewport','phase','routes','max','sessionLogin','assets'}
   assert all(count(s[k]) for k in ('routes','max','sessionLogin','assets')) and s['routes']<=17 and s['max']<=2
  elif s['phase']=='guest':
   assert set(s)=={'engine','side','entry','viewport','phase','guest'} and count(s['guest']) and s['guest']<=3
  else:raise AssertionError('subcase')
  print('HARK_SG_COMPAT_SUBCASE_EVIDENCE '+json.dumps(s,separators=(',',':')))
 for r in rs:
  assert set(r)=={'engine','side','entry','viewport','httpFiles','index','css','routes','guest','max','sessionReload','assets','failures','upstreamWrites','cancelled'}
  assert r['engine']==engine and r['httpFiles']==357 and r['index']==(old_index if r['entry']=='old' else new_index) and r['css']==(old_css if r['side']=='old' else new_css)
  assert r['routes']==17 and r['guest']==3 and r['max']==2 and r['sessionReload']==1 and r['assets']>=10 and r['failures']==0 and r['upstreamWrites']==0 and count(r['cancelled'])
  ctx=[n for n in nets if key(n)==key(r)]
  assert len(ctx)==4 and {n['phase'] for n in ctx}==phases and all(n['staticFailures']==n['pageErrors']==n['fixtureErrors']==n['pending']==0 for n in ctx)
  assert r['cancelled']==sum(n['browserCancelled'] for n in ctx)
  print(('HARK_SG_COMPAT_PARTIAL ' if partial else 'HARK_SG_COMPAT_EVIDENCE ')+json.dumps(r,separators=(',',':')))
 if partial:print('HARK_SG_COMPAT_PARTIAL_COUNT engine='+engine+' pass='+str(len(rs))+' planned=8')
if not partial:print('HARK_SG_COMPAT_VERDICT result=pass r3=51368277341 artifact=17681351981 roots=2 entries=2 engines=2 viewports=2 rows=16 old_extra=91 new_extra=91 production=0 upstreamWrites=0')
