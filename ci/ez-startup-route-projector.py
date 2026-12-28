import json,math,re,sys
from pathlib import Path
path=Path(sys.argv[1]);rc=int(sys.argv[2]);variant=sys.argv[3]
assert variant in ('a','b') and path.is_file() and not path.is_symlink() and path.stat().st_size<=4194304
rows=[];shop=[];verdict=0
for line in path.read_text(errors='replace').splitlines():
 if line.startswith('EZ_STARTUP_ROUTE '):
  x=json.loads(line.split(' ',1)[1]);assert set(x)=={'name','ready','frames','maxCenterError','wrapperStarts','wrapperEnds','cardStarts','cardEnds','portal','settled','delta'}
  assert x['name'] in ('login-dashboard','direct-dashboard','site-return-dashboard','shop-return-dashboard')
  assert x['portal'] is True and x['settled'] is True and x['frames']==6
  assert type(x['ready']) in (int,float) and math.isfinite(x['ready']) and 0<=x['ready']<=2500
  assert type(x['maxCenterError']) in (int,float) and math.isfinite(x['maxCenterError']) and 0<=x['maxCenterError']<=.2
  assert len(x['delta'])==3 and all(type(v) in (int,float) and math.isfinite(v) and abs(v)<=.2 for v in x['delta'])
  for k in ('wrapperStarts','wrapperEnds','cardStarts','cardEnds'):assert type(x[k]) is int and 0<=x[k]<=128
  initial=x['name'] in ('login-dashboard','direct-dashboard');assert x['cardStarts']>=1 and x['cardEnds']>=1
  assert (x['wrapperStarts']==0 and x['wrapperEnds']==0) if variant=='b' and initial else (x['wrapperStarts']>=1 and x['wrapperEnds']>=1)
  rows.append(x['name']);print('EZ_STARTUP_ROUTE '+json.dumps(x,separators=(',',':'),allow_nan=False))
 elif line.startswith('EZ_STARTUP_SHOP '):
  x=json.loads(line.split(' ',1)[1]);assert set(x)=={'start','end'} and all(type(v) is int and 1<=v<=128 for v in x.values())
  shop.append(x);print('EZ_STARTUP_SHOP '+json.dumps(x,separators=(',',':')))
 elif line=='EZ_STARTUP_ROUTE_VERDICT pass scenarios=4 shop_initial=1 strict=1 production=0':verdict+=1
 elif re.fullmatch(r'EZ_STARTUP_ROUTE_FAILED kind=(assertion|timeout|other)',line):print(line)
assert rc==0 and rows==['login-dashboard','direct-dashboard','site-return-dashboard','shop-return-dashboard'] and len(shop)==verdict==1
print('EZ_STARTUP_ROUTE_VERDICT pass scenarios=4 shop_initial=1 strict=1 production=0')
