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
entries={'new','current','previous','old','-'}
viewports={'1440x900','390x844','-'}
routes={'dashboard','profile','more','shop','invite','docs','docs-71003','nodes','orders','order-confirm','payment','trafficlog','wallet-deposit','tickets','mobile-tickets','lucky','ios-account'}
guests={'login','register','forgot-password'}
stages={
 'init','init-boundary','http','member-open','login','session-reload','santa-new-atomic-ready','santa-new-atomic-sample','santa-old-atomic','shop-period','width',
 'route-count','fixture-route-contract','network-responses','browser-page-errors','network-inflight','network-asset-count',
 'guest-count','guest-register-consent','guest-register-enabled','guest-register-link','server-missing','server-missing-final',
 'rollback-http-preflight','rollback-negative-preflight','rollback-negative-cold','rollback-negative-omit','rollback-negative-response','rollback-negative-wire','rollback-negative-no-mount','rollback-negative-network','rollback-open','rollback-lane-count','rollback-shop-asset-identity','rollback-warm-prefetch','rollback-warm-loaded','rollback-cold-unfetched','rollback-initial-origin','rollback-initial-index','rollback-preload','rollback-premount','rollback-switch','rollback-http-entry',
 'rollback-first-lazy','rollback-lazy-route','rollback-lazy-witness','rollback-no-document-reload','rollback-refresh','rollback-refresh-status',
 'rollback-refresh-bytes','rollback-refresh-mount','rollback-refresh-route','rollback-session','rollback-fixture','rollback-missing','rollback-network',
 'rollback-page-errors','rollback-inflight','rollback-refresh-witness','settle-pre-reload','settle-post-reload',
 'settle-rollback-before-switch','settle-rollback-lazy','settle-rollback-refreshed','settle-rollback-negative-settle'
}
stages|={'route-'+r for r in routes}
stages|={'settle-'+phase+'-'+r for phase in ('before','after') for r in routes}
stages|={'max-'+v+'-'+x for v in ('1','2') for x in ('exit','route','fixture','title','price','period','recommend','ornament','overflow','copy-0','copy-1','copy-2','copy-3','copy-4')}
stages|={'settle-'+x+'-'+v for x in ('before-max','max-exit','after-max') for v in ('1','2')}
stages|={'guest-'+g+'-'+x for g in guests for x in ('open','mount','route','submit-visible','fixture','network','page-errors','inflight','login')}
stages|={'settle-guest-'+g for g in guests}
shop_phases={'shop-period','rollback-retained','rollback-refreshed'}
stages|={p+'-'+x for p in shop_phases for x in ('visible','fonts','measure','card-count','labels','button-count','active','disabled','aria','overflow','touch-size','check','grid','rows','column-width','legacy-check','legacy-flex','legacy-responsive')}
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
static=[]
shops=[]
lazy=[]
lane_fail=[]
passed=set()
rollback=set()
negative=set()
browser_stages=[]
entry_locations=[]
http=set()
init=collections.Counter()
malformed=0
for line in log.read_text(errors='replace').splitlines():
 m=re.fullmatch(r'HARK_SG_GRID_BROWSER stage=(hosted_scope|engine|view_new|view_current|view_previous|view_old|scope_files|entry_script|playwright|fixture_path|fixture_mode|fixture_sha|image_identity|node_version|host_preflight|container) result=(begin|pass|fail) rc=([0-9]{1,3})',line)
 if m:
  browser_stages.append((m[1],m[2],int(m[3])))
  continue
 m=re.search(r'/sg-grid-compat-entry\.cjs:(\d{1,5}):(\d{1,5})\b',line)
 if m:
  entry_locations.append((int(m[1]),int(m[2])))
  continue
 try:
  if line.startswith('HARK_SG_COMPAT_FAIL '):
   m=re.fullmatch(r'HARK_SG_COMPAT_FAIL engine=(chromium|webkit) side=([a-z-]+) entry=([a-z-]+) viewport=([0-9x-]+) stage=([a-z0-9-]+) kind=(timeout|assert|type|other) detail=([a-z-]+)',line)
   if not m or m[1]!=engine or m[2] not in sides or m[3] not in entries or m[4] not in viewports or m[5] not in stages or m[6] not in kinds or m[7] not in details:
    malformed+=1;continue
   failures[(m[2],m[3],m[4],m[5],m[6],m[7])]+=1
  elif line.startswith('HARK_SG_COMPAT_HTTP '):
   m=re.fullmatch(r'HARK_SG_COMPAT_HTTP engine=(chromium|webkit) side=(new|current) entry=(new|current|previous|old) files=([0-9]{3}) result=pass',line)
   if not m or m[1]!=engine or not 424<=int(m[4])<=700:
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
   if not all(isinstance(r.get(x),dict) for x in ('warm','cold','negative')):
    malformed+=1;continue
   rollback.add(r['viewport'])
   n=r['negative']
   if type(n.get('postSwitch404')) is int and n['postSwitch404']>0 and type(n.get('serverCompleted404')) is int and 0<n['serverCompleted404']<=n['postSwitch404'] and n.get('shopMounted')==0 and n.get('upstreamWrites')==0:
    negative.add(r['viewport'])
  elif line.startswith('HARK_SG_COMPAT_NETWORK '):
   r=json.loads(line.split(' ',1)[1])
   fields=('staticFailures','browserCancelled','pageErrors','fixtureErrors','pending')
   if not isinstance(r,dict) or not ctx(r) or r.get('phase') not in phases or not all(allowed_num(r.get(k)) for k in fields):
    malformed+=1;continue
   if any(r[k] for k in ('staticFailures','pageErrors','fixtureErrors','pending')):
    net.append((key(r),r['phase'],tuple(r[k] for k in fields)))
  elif line.startswith('HARK_SG_GRID_STATIC_DIAG '):
   r=json.loads(line.split(' ',1)[1])
   categories={'entry','shop-js','other-js','hashed-css','css','theme','image','other'}
   request_kinds={'browser-cancelled','browser-failed','timeout','connection','dns','blocked','other','http-status'}
   resources={'document','stylesheet','image','script','font','media','manifest','other','xhr','fetch','texttrack'}
   if not isinstance(r,dict) or not ctx(r) or r.get('phase') not in phases|{'rollback-warm','rollback-cold'} or r.get('category') not in categories or r.get('kind') not in request_kinds or r.get('resource') not in resources or r.get('begin') not in stages|{'unobserved'} or r.get('end') not in stages|{'unobserved'} or not isinstance(r.get('pathHash'),str) or not re.fullmatch('[a-f0-9]{64}',r['pathHash']) or not allowed_num(r.get('status'),0,599) or not allowed_num(r.get('independentStatus'),-1,599) or not all(allowed_num(r.get(k),0,1) for k in ('known','browser200','unloaded')) or not all(allowed_num(r.get(k),-1,1) for k in ('shaMatch','mimeMatch','bytesMatch')) or not all(allowed_num(r.get(k),-1,16777216) for k in ('recheckBytes','serverLastBytes','serverLastExpected')) or not all(allowed_num(r.get(k),0,10000) for k in ('serverCount','serverCompleted')) or not allowed_num(r.get('serverLastStatus'),-1,599) or r.get('serverLastTransport') not in {'completed','closed','pending','not-seen'}:
    malformed+=1;continue
   static.append((key(r),r['phase'],r['category'],r['kind'],r['resource'],r['begin'],r['end'],r['pathHash'],tuple(r[k] for k in ('status','known','browser200','unloaded','independentStatus','shaMatch','mimeMatch','bytesMatch','recheckBytes','serverCount','serverCompleted','serverLastStatus','serverLastBytes','serverLastExpected')),r['serverLastTransport']))
  elif line.startswith('HARK_SG_GRID_SHOP_DIAG '):
   r=json.loads(line.split(' ',1)[1])
   counts=('cards','buttons','active','pressed','disabled','checks','inactiveChecks','xIcons','grid','overflow','ariaMatch','labelMatch')
   nums=('minWidth','maxWidth','minHeight')
   if not isinstance(r,dict) or not ctx(r) or r.get('phase') not in shop_phases or r.get('actualEntry') not in {'new','current','previous'} or not all(allowed_num(r.get(k),-1,1000) for k in counts) or not all(allowed_float(r.get(k)) for k in nums) or not isinstance(r.get('rows'),list) or len(r['rows'])>6 or not all(allowed_num(x,-1,1000) for x in r['rows']):
    malformed+=1;continue
   shops.append((key(r),r['phase'],r['actualEntry'],tuple(r[k] for k in counts),tuple(r[k] for k in nums),tuple(r['rows'])))
  elif line.startswith('HARK_SG_GRID_LANE_FAIL '):
   m=re.fullmatch(r'HARK_SG_GRID_LANE_FAIL engine=(chromium|webkit) viewport=(1440x900|390x844) lane=(warm|cold|negative) stage=([a-z0-9-]+) kind=(timeout|assert|type|other)',line)
   if not m or m[1]!=engine or m[4] not in stages:
    malformed+=1;continue
   lane_fail.append((m[2],m[3],m[4],m[5]))
  elif line.startswith('HARK_SG_GRID_LAZY_DIAG '):
   r=json.loads(line.split(' ',1)[1])
   fields=('documents','shop','mounted','held')
   if not isinstance(r,dict) or r.get('engine')!=engine or r.get('viewport') not in viewports-{'-'} or r.get('lane') not in {'warm','cold'} or r.get('phase') not in {'before-switch','after-lazy','after-refresh'} or not all(allowed_num(r.get(k)) for k in fields):
    malformed+=1;continue
   lazy.append((r['viewport'],r['lane'],r['phase'],tuple(r[k] for k in fields)))
  elif line.startswith(('HARK_SG_COMPAT_INIT ','HARK_SG_COMPAT_INIT_OPAQUE ')):
   m=re.fullmatch(r'HARK_SG_COMPAT_INIT(?:_OPAQUE)? engine=(chromium|webkit)(?: [a-zA-Z]+=[0-9]{1,4})+ result=(pass|fail)',line)
   if m and m[1]==engine:init[m[2]]+=1
   else:malformed+=1
 except (ValueError,TypeError,KeyError,OverflowError):
  malformed+=1
# Compact fixed-vocabulary only. Never emit raw log lines.
out=['HARK_SG_GRID_DIAG engine='+engine+' http_pass='+str(len(http))+'/8 matrix_pass='+str(len(passed))+'/16 rollback_triplets='+str(len(rollback))+'/2 negative_pass='+str(len(negative))+'/2 init_pass='+str(init['pass'])+' init_fail='+str(init['fail'])+' failure_events='+str(sum(failures.values()))+' malformed='+str(malformed)]
for st,res,rc in browser_stages[:16]:
 out.append('HARK_SG_GRID_DIAG_STARTUP '+engine+' stage='+st+' result='+res+' rc='+str(rc))
for line,col in entry_locations[:8]:
 out.append('HARK_SG_GRID_DIAG_ENTRY_LOCATION '+engine+' line='+str(line)+' column='+str(col))
for k,n in sorted(failures.items())[:32]:
 out.append('HARK_SG_GRID_DIAG_FAIL '+engine+' '+' '.join(k)+' count='+str(n))
for k,phase,counts in net[:12]:
 out.append('HARK_SG_GRID_DIAG_NET '+engine+' '+' '.join(k)+' '+phase+' static/cancel/page/fixture/pending='+','.join(map(str,counts)))
for k,phase,category,kind,resource,begin,end,pathhash,nums,transport in static[:16]:
 out.append('HARK_SG_GRID_DIAG_STATIC '+engine+' '+' '.join(k)+' '+phase+' '+category+' '+kind+' '+resource+' begin='+begin+' end='+end+' path_sha='+pathhash+' status/known/browser200/unloaded/recheckStatus/sha/mime/bytes/recheckBytes/serverCount/completed/lastStatus/lastBytes/expected='+','.join(map(str,nums))+' transport='+transport)
for k,phase,actual,counts,nums,rows in shops[:32]:
 mobile=k[2]=='390x844'
 grid=(actual in ('new','current') or mobile)
 expect_rows=(3,3) if grid else (4,2)
 if counts[0]!=1 or counts[1]!=6 or counts[2]!=1 or counts[3]!=1 or counts[4]!=0 or counts[7]!=0 or counts[9]!=0 or counts[10]!=1 or counts[11]!=1 or nums[0]<63.85 or nums[2]<43.85 or (actual in ('new','current') and (counts[5]!=1 or counts[6]!=0)) or (actual=='previous' and (counts[5]!=6 or counts[6]!=5)) or counts[8]!=int(grid) or rows!=expect_rows or (grid and nums[1]-nums[0]>1):
  out.append('HARK_SG_GRID_DIAG_SHOP '+engine+' '+' '.join(k)+' '+phase+' '+actual+' cards/buttons/active/pressed/disabled/checks/inactive/x/grid/overflow/aria/labels='+','.join(map(str,counts))+' widthMin/widthMax/heightMin='+','.join(map(str,nums))+' rows='+','.join(map(str,rows)))
for viewport,lane,st,kind in lane_fail[:8]:
 out.append('HARK_SG_GRID_DIAG_LANE_FAIL '+engine+' '+viewport+' '+lane+' '+st+' '+kind)
for viewport,lane,phase,counts in lazy[:16]:
 out.append('HARK_SG_GRID_DIAG_LAZY '+engine+' '+viewport+' '+lane+' '+phase+' index/shop/mounted/held='+','.join(map(str,counts)))
for k in sorted({(s,e,v) for s in ('new','current') for e in ('new','current','previous','old') for v in ('1440x900','390x844')}-passed):
 out.append('HARK_SG_GRID_DIAG_MISSING '+engine+' '+' '.join(k))
length=0
for x in out:
 n=len(x.encode())+1
 if length+n>7500:
  print('HARK_SG_GRID_DIAG_TRUNCATED engine='+engine);break
 print(x);length+=n
