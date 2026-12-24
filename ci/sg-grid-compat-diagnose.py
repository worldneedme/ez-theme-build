#!/usr/bin/env python3
"""Bounded, allowlisted diagnostics for disposable SG browser log.
Never copy arbitrary exception messages, URLs, fixture strings, source, or logs.
This is diagnostic-only: no verdict override; workflow must fail on browser rc.
"""
import collections,json,math,os,re,sys
from pathlib import Path

assert len(sys.argv)==3
engine=sys.argv[2]
assert engine in {'chromium','webkit'}
runner=Path(os.environ['RUNNER_TEMP']).resolve(strict=True)
log=Path(sys.argv[1])
assert not log.is_symlink() and log.resolve(strict=True)==runner/('sg-compat-'+engine+'-private.log')
assert log.is_file() and log.stat().st_size<=16*1024*1024
sides={'new','current','-'}
entries={'new','current','old','-'}
viewports={'1440x900','390x844','-'}
routes={'dashboard','profile','more','shop','invite','docs','docs-71003','nodes','orders','order-confirm','payment','trafficlog','wallet-deposit','tickets','mobile-tickets','lucky','ios-account'}
guests={'login','register','forgot-password'}
stages={
 'init','init-boundary','http','member-open','login','session-reload','santa-new-atomic-ready','santa-new-atomic-sample','santa-old-atomic','shop-period','width',
 'route-count','fixture-route-contract','network-responses','browser-page-errors','network-inflight','network-asset-count',
 'guest-count','guest-register-consent','guest-register-enabled','guest-register-link','server-missing','server-missing-final',
 'rollback-open','rollback-initial-origin','rollback-initial-index','rollback-preload','rollback-premount','rollback-switch','rollback-http-entry',
 'rollback-first-lazy','rollback-lazy-route','rollback-lazy-witness','rollback-no-document-reload','rollback-refresh','rollback-refresh-status',
 'rollback-refresh-bytes','rollback-refresh-mount','rollback-refresh-route','rollback-session','rollback-fixture','rollback-missing','rollback-network',
 'rollback-page-errors','rollback-inflight','rollback-refresh-witness','settle-pre-reload','settle-post-reload',
 'settle-rollback-before-switch','settle-rollback-lazy','settle-rollback-refreshed'
}
stages|={'route-'+r for r in routes}
stages|={'settle-'+phase+'-'+r for phase in ('before','after') for r in routes}
stages|={'max-'+v+'-'+x for v in ('1','2') for x in ('exit','route','fixture','title','price','period','recommend','ornament','overflow','copy-0','copy-1','copy-2','copy-3','copy-4')}
stages|={'settle-'+x+'-'+v for x in ('before-max','max-exit','after-max') for v in ('1','2')}
stages|={'guest-'+g+'-'+x for g in guests for x in ('open','mount','route','submit-visible','fixture','network','page-errors','inflight','login')}
stages|={'settle-guest-'+g for g in guests}
shop_phases={'shop-period','rollback-retained','rollback-refreshed'}
stages|={p+'-'+x for p in shop_phases for x in ('visible','fonts','measure','card-count','labels','button-count','active','disabled','aria','overflow','touch-size','check','grid','rows','column-width','legacy-check','legacy-flex')}
details={
 'none','route-or-search','duplicate-active-sleigh','live-toggle-node-changed','missing-original-shadow',
 'art-violated-static-contract-during-entry','art-drift-during-entry','live-toggle-inactive-or-card-unready','deadline','frame-deadline',
 'old-static-deadline','old-static-route','old-static-duplicate','old-static-motion','old-static-changed','old-static-drift','entrance-contract','sample-contract'
}
kinds={'timeout','assert','type','other'}
phases={'member','guest-login','guest-register','guest-forgot-password'}
def allowed_num(v,lo=0,hi=100000):
 return type(v) is int and lo<=v<=hi
def allowed_float(v):
 return type(v) in (float,int) and math.isfinite(v) and -1<=v<=1000
def ctx(r):
 return r.get('engine')==engine and r.get('side') in sides and r.get('entry') in entries and r.get('viewport') in viewports
def key(r):
 return (r['side'],r['entry'],r['viewport'])
failures=collections.Counter()
net=[]
shops=[]
lazy=[]
passed=set()
rollback=set()
http=set()
init=collections.Counter()
malformed=0
for line in log.read_text(errors='replace').splitlines():
 try:
  if line.startswith('HARK_SG_COMPAT_FAIL '):
   m=re.fullmatch(r'HARK_SG_COMPAT_FAIL engine=(chromium|webkit) side=([a-z-]+) entry=([a-z-]+) viewport=([0-9x-]+) stage=([a-z0-9-]+) kind=(timeout|assert|type|other) detail=([a-z-]+)',line)
   if not m or m[1]!=engine or m[2] not in sides or m[3] not in entries or m[4] not in viewports or m[5] not in stages or m[6] not in kinds or m[7] not in details:
    malformed+=1;continue
   failures[(m[2],m[3],m[4],m[5],m[6],m[7])]+=1
  elif line.startswith('HARK_SG_COMPAT_HTTP '):
   m=re.fullmatch(r'HARK_SG_COMPAT_HTTP engine=(chromium|webkit) side=(new|current) entry=(new|current|old) files=([0-9]{3}) result=pass',line)
   if not m or m[1]!=engine or not 357<=int(m[4])<=700:
    malformed+=1;continue
   http.add((m[2],m[3]))
  elif line.startswith('HARK_SG_COMPAT '):
   r=json.loads(line.split(' ',1)[1])
   if not isinstance(r,dict) or not ctx(r) or r['side']=='-' or r['entry']=='-' or r['viewport']=='-' or r.get('failures')!=0:
    malformed+=1;continue
   passed.add(key(r))
  elif line.startswith('HARK_SG_GRID_ROLLBACK '):
   r=json.loads(line.split(' ',1)[1])
   if not isinstance(r,dict) or r.get('engine')!=engine or r.get('viewport') not in viewports-{'-'}:
    malformed+=1;continue
   rollback.add(r['viewport'])
  elif line.startswith('HARK_SG_COMPAT_NETWORK '):
   r=json.loads(line.split(' ',1)[1])
   fields=('staticFailures','browserCancelled','pageErrors','fixtureErrors','pending')
   if not isinstance(r,dict) or not ctx(r) or r.get('phase') not in phases or not all(allowed_num(r.get(k)) for k in fields):
    malformed+=1;continue
   if any(r[k] for k in ('staticFailures','pageErrors','fixtureErrors','pending')):
    net.append((key(r),r['phase'],tuple(r[k] for k in fields)))
  elif line.startswith('HARK_SG_GRID_SHOP_DIAG '):
   r=json.loads(line.split(' ',1)[1])
   counts=('cards','buttons','active','pressed','disabled','checks','inactiveChecks','xIcons','grid','overflow','ariaMatch','labelMatch')
   nums=('minWidth','maxWidth','minHeight')
   if not isinstance(r,dict) or not ctx(r) or r.get('phase') not in shop_phases or r.get('actualEntry') not in {'new','current'} or not all(allowed_num(r.get(k),-1,1000) for k in counts) or not all(allowed_float(r.get(k)) for k in nums) or not isinstance(r.get('rows'),list) or len(r['rows'])>6 or not all(allowed_num(x,-1,1000) for x in r['rows']):
    malformed+=1;continue
   shops.append((key(r),r['phase'],r['actualEntry'],tuple(r[k] for k in counts),tuple(r[k] for k in nums),tuple(r['rows'])))
  elif line.startswith('HARK_SG_GRID_LAZY_DIAG '):
   r=json.loads(line.split(' ',1)[1])
   fields=('documents','shop','mounted')
   if not isinstance(r,dict) or r.get('engine')!=engine or r.get('viewport') not in viewports-{'-'} or r.get('phase') not in {'before-switch','after-lazy','after-refresh'} or not all(allowed_num(r.get(k)) for k in fields):
    malformed+=1;continue
   lazy.append((r['viewport'],r['phase'],tuple(r[k] for k in fields)))
  elif line.startswith(('HARK_SG_COMPAT_INIT ','HARK_SG_COMPAT_INIT_OPAQUE ')):
   m=re.fullmatch(r'HARK_SG_COMPAT_INIT(?:_OPAQUE)? engine=(chromium|webkit)(?: [a-zA-Z]+=[0-9]{1,4})+ result=(pass|fail)',line)
   if m and m[1]==engine:init[m[2]]+=1
   else:malformed+=1
 except (ValueError,TypeError,KeyError,OverflowError):
  malformed+=1
# Compact fixed-vocabulary only. Never emit raw log lines.
out=['HARK_SG_GRID_DIAG engine='+engine+' http_pass='+str(len(http))+'/6 matrix_pass='+str(len(passed))+'/12 rollback_pass='+str(len(rollback))+'/2 init_pass='+str(init['pass'])+' init_fail='+str(init['fail'])+' failure_events='+str(sum(failures.values()))+' malformed='+str(malformed)]
for k,n in sorted(failures.items())[:32]:
 out.append('HARK_SG_GRID_DIAG_FAIL '+engine+' '+' '.join(k)+' count='+str(n))
for k,phase,counts in net[:12]:
 out.append('HARK_SG_GRID_DIAG_NET '+engine+' '+' '.join(k)+' '+phase+' static/cancel/page/fixture/pending='+','.join(map(str,counts)))
for k,phase,actual,counts,nums,rows in shops[:16]:
 if counts[0]!=1 or counts[1]!=6 or counts[2]!=1 or counts[3]!=1 or counts[4]!=0 or counts[7]!=0 or counts[9]!=0 or counts[10]!=1 or counts[11]!=1 or nums[0]<63.85 or nums[2]<43.85 or (actual=='new' and (counts[5]!=1 or counts[6]!=0 or counts[8]!=1 or rows!=(3,3) or nums[1]-nums[0]>1)) or (actual=='current' and (counts[5]!=6 or counts[6]!=5 or counts[8]!=0)):
  out.append('HARK_SG_GRID_DIAG_SHOP '+engine+' '+' '.join(k)+' '+phase+' '+actual+' cards/buttons/active/pressed/disabled/checks/inactive/x/grid/overflow/aria/labels='+','.join(map(str,counts))+' widthMin/widthMax/heightMin='+','.join(map(str,nums))+' rows='+','.join(map(str,rows)))
for viewport,phase,counts in lazy[:8]:
 out.append('HARK_SG_GRID_DIAG_LAZY '+engine+' '+viewport+' '+phase+' index/shop/mounted='+','.join(map(str,counts)))
for k in sorted({(s,e,v) for s in ('new','current') for e in ('new','current','old') for v in ('1440x900','390x844')}-passed):
 out.append('HARK_SG_GRID_DIAG_MISSING '+engine+' '+' '.join(k))
length=0
for x in out:
 n=len(x.encode())+1
 if length+n>7500:
  print('HARK_SG_GRID_DIAG_TRUNCATED engine='+engine);break
 print(x);length+=n
