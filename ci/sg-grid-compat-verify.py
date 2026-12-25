#!/usr/bin/env python3
import json,sys,re
from pathlib import Path
partial=sys.argv[1]=='--partial'
paths=sys.argv[2:] if partial else sys.argv[1:]
assert len(paths)==2
scope_path=Path(paths[0]).parent/'sg-compat/views/compat-scope.json'
scope=json.loads(scope_path.read_text())
assert set(scope['index'])=={'old','previous','current','new'}
assert set(scope['indexBytes'])=={'old','previous','current','new'}
assert set(scope['css'])=={'current','new'}
assert type(scope['files']) is int and 424<=scope['files']<=700
assert all(isinstance(v,str) and re.fullmatch('[a-f0-9]{64}',v) for v in list(scope['index'].values())+list(scope['css'].values()))
assert all(type(v) is int and 0<v<=131072 for v in scope['indexBytes'].values())
assert scope['index']['old']=='f65c5abb7bf52a43c84fc8d37d3d478df2eb7731f27982b3b121f4528487e3cf'
assert scope['index']['previous']=='22919f788608784afca7dd71f81f8a5808b3d8f58949a9ea4baf0164e8bcfbd6'
assert scope['index']['current']=='000ff4c7c70220e87338210c6c6c58e37086a8f02fe7afe1300ee7d2248f0231'
assert scope['index']['new']!=scope['index']['current']
assert scope['css']['new']==scope['css']['current']=='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c'
universe={(s,e,v) for s in ('new','current') for e in ('new','current','previous','old') for v in ('1440x900','390x844')}
phases={'member','guest-login','guest-register','guest-forgot-password'}
def sha(v):return isinstance(v,str) and bool(re.fullmatch('[a-f0-9]{64}',v))
def substage(v):return isinstance(v,str) and bool(re.fullmatch('[a-z0-9-]{1,80}',v))
def count(x):return type(x) is int and 0<=x<=10000000
def boolean(x):return type(x) is bool
def key(r):return (r['side'],r['entry'],r['viewport'])
def schema(r,engine):
 assert r['engine']==engine and key(r) in universe
def shop(r,entry,viewport):
 if entry=='old':
  assert r is None
  return
 assert set(r)=={'buttons','active','pressed','checks','inactiveChecks','grid','rows','minWidth','maxWidth','minHeight','overflow','ariaMatch'}
 assert r['buttons']==6 and r['active']==r['pressed']==1 and r['overflow'] is False and r['ariaMatch'] is True
 assert isinstance(r['rows'],list) and sum(r['rows'])==6 and all(type(n) is int and 1<=n<=6 for n in r['rows'])
 assert all(type(r[k]) in (float,int) and 0<r[k]<1000 for k in ('minWidth','maxWidth','minHeight'))
 assert r['minWidth']>=63.85 and r['minHeight']>=43.85 and r['maxWidth']>=r['minWidth']
 if entry in ('new','current'):
  assert r['checks']==1 and r['inactiveChecks']==0 and r['grid'] is True and r['rows']==[3,3] and r['maxWidth']-r['minWidth']<=1
 else:
  assert entry=='previous' and r['checks']==6 and r['inactiveChecks']==5
  if viewport=='390x844':assert r['grid'] is True and r['rows']==[3,3] and r['maxWidth']-r['minWidth']<=1
  else:assert viewport=='1440x900' and r['grid'] is False and r['rows']==[4,2]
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

  if l.startswith('HARK_SG_COMPAT_INIT_CHECK '):
   assert re.fullmatch(r'HARK_SG_COMPAT_INIT_CHECK engine=(chromium|webkit) mode=(guarded|baseline|bare-opaque|guarded-opaque) stage=(context|page-create|empty-document|top-document|opaque-document|frame-direct-probe|event-drain|top-state) result=fail kind=(timeout|assert|other)',l)

 rs=read('HARK_SG_COMPAT ')
 events=read('HARK_SG_COMPAT_EVENT ')
 nets=read('HARK_SG_COMPAT_NETWORK ')
 subcases=read('HARK_SG_COMPAT_SUBCASE ')
 seen={key(r) for r in rs}
 assert len(rs)==len(seen) and seen<=universe
 if not partial:assert len(rs)==16 and seen==universe
 http_rows=[re.fullmatch(r'HARK_SG_COMPAT_HTTP engine=(chromium|webkit) side=(new|current) entry=(new|current|previous|old) files=([0-9]+) result=pass',l) for l in lines if l.startswith('HARK_SG_COMPAT_HTTP ')]
 assert all(http_rows)
 http_seen={(m[2],m[3]) for m in http_rows}
 assert len(http_rows)==len(http_seen) and all(m[1]==engine and int(m[4])==scope['files'] for m in http_rows)
 if not partial:assert http_seen=={(s,e) for s in ('new','current') for e in ('new','current','previous','old')}
 lazy=read('HARK_SG_GRID_ROLLBACK ')
 lazy_seen={r['viewport'] for r in lazy}
 assert len(lazy)==len(lazy_seen) and lazy_seen<={'1440x900','390x844'}
 if not partial:assert lazy_seen=={'1440x900','390x844'}
 for r in lazy:
  assert set(r)=={'engine','viewport','initialIndex','refreshIndex','warm','cold','negative'}
  assert r['engine']==engine and r['initialIndex']==scope['index']['new'] and r['refreshIndex']==scope['index']['current']
  for lane in ('warm','cold'):
   b=r[lane]
   assert set(b)=={'heldPrefetch','warmMode','preSwitchServerShopRequests','postSwitchServerShopRequests','sameOrigin','retained','refreshed','staticFailures','pageErrors','fixtureErrors','pending','upstreamWrites','login'}
   assert b['sameOrigin'] is True and b['login']==1 and count(b['preSwitchServerShopRequests']) and count(b['postSwitchServerShopRequests'])
   assert all(b[k]==0 for k in ('staticFailures','pageErrors','fixtureErrors','pending','upstreamWrites'))
   if lane=='warm':
    assert b['warmMode'] in (1,2) and b['heldPrefetch']==0 and b['preSwitchServerShopRequests']>0 and b['postSwitchServerShopRequests']==b['preSwitchServerShopRequests']
   else:
    assert b['warmMode']==0 and type(b['heldPrefetch']) is int and 0<=b['heldPrefetch']<=3 and b['preSwitchServerShopRequests']==0 and b['postSwitchServerShopRequests']>0
   shop(b['retained'],'new',r['viewport']);shop(b['refreshed'],'current',r['viewport'])
  n=r['negative']
  assert set(n)=={'heldPrefetch','preSwitchServerShopRequests','postSwitch404','serverCompleted404','serverResponseBytes','shopMounted','unexpectedStatic','expectedDynamicErrors','upstreamWrites'}
  assert type(n['heldPrefetch']) is int and 0<=n['heldPrefetch']<=3
  assert count(n['postSwitch404']) and count(n['serverCompleted404']) and 0<n['serverCompleted404']<=n['postSwitch404']
  assert count(n['expectedDynamicErrors']) and all(n[k]==0 for k in ('preSwitchServerShopRequests','serverResponseBytes','shopMounted','unexpectedStatic','upstreamWrites'))
  print('HARK_SG_GRID_ROLLBACK_EVIDENCE engine='+engine+' viewport='+r['viewport']+' warm_cache=1 warm_mode='+str(r['warm']['warmMode'])+' cold_lazy_on_E1=1 held_prefetch='+str(r['cold']['heldPrefetch'])+' cold_server_before=0 cold_server_after='+str(r['cold']['postSwitchServerShopRequests'])+' negative_actual404='+str(n['postSwitch404'])+' negative_completed='+str(n['serverCompleted404'])+' negative_mount=0 both_refresh_E1=1 same_origin=1 network_errors=0 upstreamWrites=0')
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

 for n in nets:
  schema(n,engine);assert n['phase'] in phases
  assert set(n)=={'engine','side','entry','viewport','phase','staticFailures','browserCancelled','pageErrors','fixtureErrors','pending'}
  assert all(count(n[k]) for k in ('staticFailures','browserCancelled','pageErrors','fixtureErrors','pending'))
  ev=[e for e in events if key(e)==key(n) and e['phase']==n['phase']]
  assert n['browserCancelled']==sum(e['event']=='request-failed' and e['normal'] for e in ev)
  assert n['staticFailures']==sum(e['event']=='request-failed' and not e['normal'] for e in ev)
  assert n['pageErrors']==sum(e['event']=='page-error' for e in ev)

 for s in subcases:
  schema(s,engine)
  if s['phase']=='member':
   assert set(s)=={'engine','side','entry','viewport','phase','routes','max','sessionLogin','assets'}
   assert all(count(s[k]) for k in ('routes','max','sessionLogin','assets')) and s['routes']<=17 and s['max']<=2
  elif s['phase']=='guest':
   assert set(s)=={'engine','side','entry','viewport','phase','guest'} and count(s['guest']) and s['guest']<=3
  else:raise AssertionError('subcase')

 for r in rs:
  assert set(r)=={'engine','side','entry','viewport','httpFiles','index','css','routes','guest','max','sessionReload','assets','failures','upstreamWrites','cancelled','shop'}
  assert r['engine']==engine and r['httpFiles']==scope['files'] and r['index']==scope['index'][r['entry']] and r['css']==scope['css'][r['side']]
  shop(r['shop'],r['entry'],r['viewport'])
  assert r['routes']==17 and r['guest']==3 and r['max']==2 and r['sessionReload']==1 and r['assets']>=10 and r['failures']==0 and r['upstreamWrites']==0 and count(r['cancelled'])
  ctx=[n for n in nets if key(n)==key(r)]
  assert len(ctx)==4 and {n['phase'] for n in ctx}==phases and all(n['staticFailures']==n['pageErrors']==n['fixtureErrors']==n['pending']==0 for n in ctx)
  assert r['cancelled']==sum(n['browserCancelled'] for n in ctx)
  print(('HARK_SG_COMPAT_PARTIAL ' if partial else 'HARK_SG_COMPAT_EVIDENCE ')+'engine='+engine+' side='+r['side']+' entry='+r['entry']+' viewport='+r['viewport']+' routes=17 guest=3 max=2 reload=1 assets='+str(r['assets'])+' files='+str(r['httpFiles'])+' shop_checks='+str(r['shop']['checks'] if r['shop'] is not None else -1)+' failures=0 upstreamWrites=0')
 if partial:print('HARK_SG_COMPAT_PARTIAL_COUNT engine='+engine+' pass='+str(len(rs))+' planned=16')
if not partial:print('HARK_SG_COMPAT_VERDICT result=pass roots=2 entries=4 engines=2 viewports=2 rows=32 lazy_rollback=4 warm_cache=4 cold_lazy=4 missing_chunk_negative=4 files_per_root='+str(scope['files'])+' production=0 upstreamWrites=0')
