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
def layers(x):
 base(x,'layers');l=x['layers'];exact(l,'unique dropped roles');n(l['unique'],128,True);n(l['dropped'],1000000,True);assert set(l['roles'])==roles
 for v in l['roles'].values():
  exact(v,'nodes layers memory area paintCount reasons reasonUnavailable');n(v['nodes'],128,True);n(v['layers'],128,True);n(v['memory']);n(v['area']);n(v['paintCount'],128000000,True);n(v['reasonUnavailable'],v['layers'],True)
  assert set(v['reasons'])==reasons
  for z in v['reasons'].values():n(z,v['layers'],True)
 assert sum(v['layers'] for v in l['roles'].values())==l['unique']
 return x
feature=[];records={'COLD':[],'TIMING':[],'LAYERS':[]};unavailable=[];done=0
stages=set('launch open login-session login-layer-enable login-timeline-enable login-timeline-start login-click session-after-login native-cold session-after-cold timeline-stop timeline-summary layer-document layer-selector layer-query layer-identity layer-bounds layer-memory layer-paint-count'.split())
for line in p.read_text(errors='replace').splitlines():
 if line.startswith('EZ_PROFILE_FEATURE '):
  x=json.loads(line.split(' ',1)[1]);exact(x,'timeline layerTree dom records layerCount');assert x['timeline'] is x['layerTree'] is x['dom'] is True;n(x['records'],2048,True);assert x['records']>0;n(x['layerCount'],512,True);feature.append(x);print('EZ_PROFILE_FEATURE '+json.dumps(x,separators=(',',':')))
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
print('EZ_PROFILE_COMPARISON cold_pair='+str(int(len(records['COLD'])==2))+' timing_pair='+str(int(len(records['TIMING'])==2 and all(x['timing']['windowBound'] and not x['timing']['dropped'] for x in records['TIMING'])))+' layer_pair='+str(int(len(records['LAYERS'])==2 and all(not x['layers']['dropped'] and not any(v['reasonUnavailable'] for v in x['layers']['roles'].values()) for x in records['LAYERS'])))+' diagnostic_only=1 release_eligible=0')
assert rc==0 and len(feature)==1 and done==1 and not unavailable and all([x['mode'] for x in rs]==expected for rs in records.values())
digest=hashlib.sha256(json.dumps({'feature':feature[0],'records':records},sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
print('EZ_PROFILE_DIGEST sha256='+digest+' profiles=2 diagnostic_only=1 release_eligible=0 production=0')
