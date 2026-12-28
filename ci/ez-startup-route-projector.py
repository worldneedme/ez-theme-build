import json,math,re,sys
from pathlib import Path
path=Path(sys.argv[1]);rc=int(sys.argv[2]);variant=sys.argv[3]
assert variant=='c' and path.is_file() and not path.is_symlink() and path.stat().st_size<=4194304
rows=[];shop=[];verdict=0;stages={'launch','login-open','auth-state','direct-dashboard-open','site-shop-nav','site-shop-settled','direct-shop-open','direct-shop-settled','site-return-nav','shop-return-nav','logout-nav','relogin-nav','hard-reload-nav'}|{n+'-'+s for n in ('login-dashboard','direct-dashboard','site-return-dashboard','relogin-dashboard','reload-dashboard','shop-return-dashboard') for s in ('probe','snapshot','events')};seen=[];diagnostics=[]
for line in path.read_text(errors='replace').splitlines():
 if line.startswith('EZ_STARTUP_ROUTE '):
  x=json.loads(line.split(' ',1)[1]);assert set(x)=={'name','ready','frames','maxCenterError','wrapperStarts','wrapperEnds','cardStarts','cardEnds','portal','settled','delta'}
  assert x['name'] in ('login-dashboard','direct-dashboard','site-return-dashboard','relogin-dashboard','reload-dashboard','shop-return-dashboard')
  assert x['portal'] is True and x['settled'] is True and x['frames']==6
  assert type(x['ready']) in (int,float) and math.isfinite(x['ready']) and 0<=x['ready']<=2500
  assert type(x['maxCenterError']) in (int,float) and math.isfinite(x['maxCenterError']) and 0<=x['maxCenterError']<=.2
  assert len(x['delta'])==3 and all(type(v) in (int,float) and math.isfinite(v) and abs(v)<=.2 for v in x['delta'])
  for k in ('wrapperStarts','wrapperEnds','cardStarts','cardEnds'):assert type(x[k]) is int and 0<=x[k]<=128
  initial=x['name'] in ('login-dashboard','direct-dashboard','reload-dashboard');assert x['cardStarts']>=1 and x['cardEnds']>=1
  assert (x['wrapperStarts']==0 and x['wrapperEnds']==0) if initial else (x['wrapperStarts']>=1 and x['wrapperEnds']>=1)
  rows.append(x['name']);print('EZ_STARTUP_ROUTE '+json.dumps(x,separators=(',',':'),allow_nan=False))
 elif line.startswith('EZ_STARTUP_ROUTE_STAGE '):
  x=line.split(' ',1)[1];assert x in stages;seen.append(x);print(line)
 elif line.startswith('EZ_STARTUP_ROUTE_DIAG '):
  x=json.loads(line.split(' ',1)[1]);stage=x['stage'];assert stage in stages
  if stage.endswith('-probe'):
   assert set(x)=={'stage','reason','ready','frames'} and x['reason'] in ('other','route-or-search','foreground-lost','duplicate-active-sleigh','missing-original-shadow','art-violated-static-contract-during-entry','art-drift-during-entry','frame-deadline','deadline','static-pose','settle-deadline')
   assert x['ready'] is None or type(x['ready']) in (int,float) and math.isfinite(x['ready']) and 0<=x['ready']<=30000
   assert x['frames'] is None or type(x['frames']) is int and 0<=x['frames']<=512
  elif stage.endswith('-snapshot'):
   assert set(x)=={'stage','align','portal','settled','opacity','cardFade','ledger'} and all(type(v) is bool for k,v in x.items() if k!='stage')
  elif stage.endswith('-events'):
   assert set(x)=={'stage','wrapperStarts','wrapperEnds','cardStarts','cardEnds','expected','wrapperTrusted','cardTrusted'}
   assert all(type(x[k]) is int and 0<=x[k]<=128 for k in ('wrapperStarts','wrapperEnds','cardStarts','cardEnds'))
   assert all(type(x[k]) is bool for k in ('expected','wrapperTrusted','cardTrusted'))
  else:
   assert stage in ('site-shop-settled','direct-shop-settled') and set(x)=={'stage','start','end','trusted','settled','ledger','withinDeadline'}
   assert all(type(x[k]) is int and 0<=x[k]<=128 for k in ('start','end')) and all(type(x[k]) is bool for k in ('trusted','settled','ledger','withinDeadline'))
  diagnostics.append(x);print('EZ_STARTUP_ROUTE_DIAG '+json.dumps(x,separators=(',',':'),allow_nan=False))
 elif line.startswith('EZ_STARTUP_SHOP '):
  x=json.loads(line.split(' ',1)[1]);assert set(x)=={'start','end'} and all(type(v) is int and 1<=v<=128 for v in x.values())
  shop.append(x);print('EZ_STARTUP_SHOP '+json.dumps(x,separators=(',',':')))
 elif line=='EZ_STARTUP_ROUTE_VERDICT pass scenarios=6 shop_initial=1 strict=1 production=0':verdict+=1
 elif (m:=re.fullmatch(r'EZ_STARTUP_ROUTE_FAILED stage=([a-z-]{1,40}) kind=(assertion|timeout|other)',line)):
  assert m[1] in stages;print(line)
assert [x['stage'] for x in diagnostics if x['stage'] in ('site-shop-settled','direct-shop-settled')]==['site-shop-settled','direct-shop-settled']
assert all(x['start']>=1 and x['end']>=1 and x['trusted'] and x['settled'] and x['ledger'] and x['withinDeadline'] for x in diagnostics if x['stage'] in ('site-shop-settled','direct-shop-settled'))
assert rc==0 and rows==['login-dashboard','direct-dashboard','site-return-dashboard','relogin-dashboard','reload-dashboard','shop-return-dashboard'] and len(shop)==verdict==1
print('EZ_STARTUP_ROUTE_VERDICT pass scenarios=6 shop_initial=1 strict=1 production=0')
