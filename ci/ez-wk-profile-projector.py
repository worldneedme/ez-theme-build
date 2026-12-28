import json,math,sys,hashlib,re
from pathlib import Path
p=Path(sys.argv[1]);rc=int(sys.argv[2]);order=sys.argv[3]
assert order in ('normal-first','reduced-first') and p.is_file() and not p.is_symlink() and p.stat().st_size<=4194304
def n(v,hi=10**15,integer=False):
 assert (type(v)is int if integer else type(v) in (int,float)) and math.isfinite(v) and 0<=v<=hi
def nullable(v,hi=10**15,integer=False):
 if v is not None:n(v,hi,integer)
def exact(x,keys):assert type(x)is dict and set(x)==set(keys.split())
def stats(x):
 exact(x,'n max p50 p90');n(x['n'],512,True)
 for k in ('max','p50','p90'):nullable(x[k],30000)
 assert all(x[k] is None for k in ('max','p50','p90')) if x['n']==0 else all(x[k] is not None for k in ('max','p50','p90'))
 if x['n']:assert x['p50']<=x['p90']<=x['max']
groups=set('frame paint composite layout style script raf observer event timer marker other unknown'.split())
reasons=set('transform3D backfaceVisibilityHidden clipsCompositingDescendants animation filters positionFixed positionSticky stacking overlap negativeZIndexChildren transformWithCompositedDescendants opacityWithCompositedDescendants maskWithCompositedDescendants filterWithCompositedDescendants blendingWithCompositedDescendants isolatesCompositedBlendingDescendants perspective preserve3D willChange root blending backdropRoot'.split())
roles=set('snowFlakes snowStar paperArt snowAnchor sky cards header root'.split())
def base(x,key):
 exact(x,'mode '+key+' diagnosticOnly releaseEligible');assert x['mode'] in ('normal','cold-reduced') and x['diagnosticOnly'] is True and x['releaseEligible'] is False
def cold(x):
 base(x,'cold');c=x['cold'];exact(c,'passed reason ready frames total clock');assert type(c['passed']) is bool and c['reason'] in ('pass','other','route-or-search','foreground-lost','duplicate-active-sleigh','missing-original-shadow','art-violated-static-contract-during-entry','art-drift-during-entry','frame-deadline','deadline','static-pose','settle-deadline')
 assert c['passed']==(c['reason']=='pass')
 nullable(c['ready'],30000);nullable(c['frames'],512,True);nullable(c['total'],512,True)
 if c['frames'] is not None and c['total'] is not None:assert c['frames']<=c['total']
 if c['clock'] is not None:
  exact(c['clock'],'work wait deadlineWait')
  for v in c['clock'].values():stats(v)
 return x
def timing(x):
 base(x,'timing');t=x['timing'];exact(t,'seen dropped layerChanges windowBound markerStart markerEnd windowMs groups')
 n(t['seen'],2048,True);n(t['dropped'],1000000,True);n(t['layerChanges'],100000,True);n(t['markerStart'],2048,True);n(t['markerEnd'],2048,True);assert type(t['windowBound'])is bool
 nullable(t['windowMs'],10000)
 assert (t['windowMs'] is not None)==t['windowBound']
 if t['windowBound']:assert t['markerStart']==t['markerEnd']==1
 assert set(t['groups'])==groups
 for v in t['groups'].values():
  exact(v,'n timed unionMs');n(v['n'],2048,True);n(v['timed'],2048,True);assert v['timed']<=v['n'];nullable(v['unionMs'],300000);assert (v['unionMs'] is not None)==(v['timed']>0)
 assert sum(v['n'] for v in t['groups'].values())==t['seen']
 return x
def role_record(v,mode,role):
 assert type(v) is dict and v.get('status') in ('observed','not_applicable','unknown')
 if v['status']!='observed':
  exact(v,'status hidden noRenderer nodeCountMatch');assert mode=='cold-reduced' and role in ('snowFlakes','snowStar')
  h=v['hidden'];exact(h,'total contractHidden rectless reduced');n(h['total'],128,True);n(h['contractHidden'],h['total'],True);n(h['rectless'],h['total'],True)
  assert type(h['reduced']) is bool and type(v['noRenderer']) is bool and type(v['nodeCountMatch']) is bool
  assert (v['status']=='not_applicable')==v['noRenderer']
  if v['noRenderer']:assert h['reduced'] and h['total']>0 and h['contractHidden']==h['rectless']==h['total'] and v['nodeCountMatch']
  return v
 exact(v,'status attributionCertain nodes layers memory area paintCount reasons reasonUnavailable');assert type(v['attributionCertain']) is bool
 n(v['nodes'],128,True);n(v['layers'],128,True);n(v['memory']);n(v['area']);n(v['paintCount'],128000000,True);n(v['reasonUnavailable'],v['layers'],True)
 assert set(v['reasons'])==reasons
 for z in v['reasons'].values():n(z,v['layers'],True)
 return v
def layers(x):
 base(x,'layers');l=x['layers'];exact(l,'uniqueObserved dropped attributionComplete roles');n(l['uniqueObserved'],128,True);n(l['dropped'],1000000,True);assert type(l['attributionComplete']) is bool and set(l['roles'])==roles
 for role,v in l['roles'].items():role_record(v,x['mode'],role)
 observed=[v for v in l['roles'].values() if v['status']=='observed']
 assert sum(v['layers'] for v in observed)==l['uniqueObserved']
 assert l['attributionComplete']==(all(v['status']!='unknown' for v in l['roles'].values()) and all(v['attributionCertain'] for v in observed))
 return x
def layer_role(x):
 exact(x,'mode role record diagnosticOnly releaseEligible');assert x['mode'] in ('normal','cold-reduced') and x['role'] in roles and x['diagnosticOnly'] is True and x['releaseEligible'] is False
 role_record(x['record'],x['mode'],x['role']);return x
feature=[];records={'COLD':[],'TIMING':[],'LAYERS':[]};unavailable=[];done=0;roleReceipts={}
stages=set('launch open login-session login-layer-enable login-timeline-enable login-timeline-start login-click session-after-login native-cold session-after-cold timeline-stop timeline-summary layer-document layer-selector layer-hidden-witness layer-hidden-query layer-hidden-unproven layer-query layer-identity layer-bounds layer-memory layer-paint-count'.split())
for line in p.read_text(errors='replace').splitlines():
 if line.startswith('EZ_PROFILE_FEATURE '):
  x=json.loads(line.split(' ',1)[1]);exact(x,'timeline layerTree dom records layerCount');assert x['timeline'] is x['layerTree'] is x['dom'] is True;n(x['records'],2048,True);assert x['records']>0;n(x['layerCount'],512,True);feature.append(x);print('EZ_PROFILE_FEATURE '+json.dumps(x,separators=(',',':')))
 elif line.startswith('EZ_PROFILE_LAYER_ROLE '):
  x=layer_role(json.loads(line.split(' ',1)[1]));k=(x['mode'],x['role']);assert k not in roleReceipts;roleReceipts[k]=x['record'];print('EZ_PROFILE_LAYER_ROLE '+json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False))
 elif any(line.startswith('EZ_PROFILE_'+k+' ') for k in records):
  k=line.split(' ',1)[0].removeprefix('EZ_PROFILE_');x={'COLD':cold,'TIMING':timing,'LAYERS':layers}[k](json.loads(line.split(' ',1)[1]));records[k].append(x)
  data=json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False);print('EZ_PROFILE_'+k+' '+data);print('EZ_PROFILE_RECORD_DIGEST kind='+k+' mode='+x['mode']+' sha256='+hashlib.sha256(data.encode()).hexdigest()+' diagnostic_only=1 release_eligible=0')
 elif line=='EZ_PROFILE_UNAVAILABLE feature=protocol':unavailable.append(('feature','protocol','none'));print(line)
 elif line.startswith('EZ_PROFILE_UNAVAILABLE mode='):
  m=re.fullmatch(r'EZ_PROFILE_UNAVAILABLE mode=(normal|cold-reduced) stage=([a-z-]+) role=([A-Za-z]+)',line);assert m and m[2] in stages and m[3] in roles|{'none'}
  assert (m[3]!='none')==m[2].startswith('layer-') if m[2]!='layer-document' else m[3]=='none'
  unavailable.append(m.groups());print(line)
 elif line=='EZ_PROFILE_COMPLETE diagnostic_only=1 release_eligible=0 production=0':done+=1
 elif line=='EZ_PROFILE_FAILURE diagnostic_only=1 release_eligible=0 production=0':print(line)
expected=['normal','cold-reduced'] if order=='normal-first' else ['cold-reduced','normal']
for rs in records.values():
 modes=[x['mode'] for x in rs];assert len(modes)==len(set(modes)) and modes==[m for m in expected if m in modes]
assert set(x['mode'] for x in records['LAYERS'])<=set(x['mode'] for x in records['TIMING'])<=set(x['mode'] for x in records['COLD'])
assert len(unavailable)<=2
for x in records['LAYERS']:
 assert all(roleReceipts.get((x['mode'],k))==v for k,v in x['layers']['roles'].items())
layerPair={x['mode']:x['layers'] for x in records['LAYERS']}
pairGood=len(layerPair)==2 and all(not x['dropped'] and x['attributionComplete'] for x in layerPair.values())
coverage={'paired':0,'not_applicable_reduced':0,'unknown':0}
for role in sorted(roles):
 a=roleReceipts.get(('normal',role));b=roleReceipts.get(('cold-reduced',role));status='unknown'
 if pairGood and a and b:
  if role=='snowFlakes' and a['status']=='observed' and b['status']=='not_applicable':status='not_applicable_reduced'
  elif a['status']==b['status']=='observed' and a['attributionCertain'] and b['attributionCertain'] and not a['reasonUnavailable'] and not b['reasonUnavailable']:status='paired'
 coverage[status]+=1;print('EZ_PROFILE_ROLE_COMPARISON role='+role+' status='+status+' diagnostic_only=1 release_eligible=0')
print('EZ_PROFILE_LAYER_COVERAGE paired='+str(coverage['paired'])+' not_applicable='+str(coverage['not_applicable_reduced'])+' unknown='+str(coverage['unknown'])+' diagnostic_only=1 release_eligible=0')
print('EZ_PROFILE_COMPARISON cold_pair='+str(int(len(records['COLD'])==2))+' timing_pair='+str(int(len(records['TIMING'])==2 and all(x['timing']['windowBound'] and not x['timing']['dropped'] for x in records['TIMING'])))+' layer_pair='+str(int(pairGood and all(v['status']=='observed' and not v['reasonUnavailable'] for x in layerPair.values() for v in x['roles'].values())))+' diagnostic_only=1 release_eligible=0')
assert rc==0 and len(feature)==1 and done==1 and not unavailable and all([x['mode'] for x in rs]==expected for rs in records.values())
digest=hashlib.sha256(json.dumps({'feature':feature[0],'records':records},sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
print('EZ_PROFILE_DIGEST sha256='+digest+' profiles=2 diagnostic_only=1 release_eligible=0 production=0')
