from pathlib import Path
import json,math,sys,re
p=Path(sys.argv[1]);e,a,physical,rc=sys.argv[2:];rc=int(rc)
arms=('global','320-light','390-dark','390-light','1440-light','1440-dark','ordinary');assert e in ('chromium','webkit') and a in arms and physical in arms and 1<=rc<=255
assert p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024*1024
def n(x):return x if type(x) in (int,float) and math.isfinite(x) and abs(x)<10**9 else None
def ns(x):return [n(v) for v in x[:512]] if isinstance(x,list) else None
d={'engine':e,'arm':a,'physical':physical,'rc':rc,'reason':'unknown'}
for l in p.read_text(errors='replace').splitlines():
 if l.startswith('HARK_STATIC_COLD_FRAME_ENV '):
  try:
   q=json.loads(l.split(' ',1)[1]);d['blank']={k:n(q.get(k)) for k in ('width','height','count','elapsed','firstSix')};d['blank']['gaps']=ns(q.get('gaps'));d['blank']['visible']=q.get('visible') is True;d['blank']['focused']=q.get('focused') is True
  except (ValueError,TypeError):pass
 if l.startswith('HARK_SLEIGH_STATIC result=fail ') and 'static-atomic-ready {' in l:
  try:
   q=json.JSONDecoder().raw_decode(l.split('static-atomic-ready ',1)[1])[0];r=q.get('reason');d['reason']=r if r in ('frame-deadline','deadline','route-or-search','foreground-lost','duplicate-active-sleigh','live-toggle-node-changed','missing-original-shadow','art-violated-static-contract-during-entry','art-drift-during-entry','live-toggle-inactive-or-card-unready') else 'other_atomic'
   d['atomic']={k:n(q.get(k)) for k in ('readyMs','frames','readyFrames','zeroFrames','maxCount','nodeChanges','cardUnreadyFrames')};d['atomic']['gaps']=ns(q.get('rafGaps'))
   x=q.get('lastCard') or {};d['atomic']['card']={k:x.get(k) is True for k in ('loaded','fadeDone','identity','portal','aligned')};d['atomic']['card']['opacity']=n(x.get('opacity'))
   d['atomic']['frames_state']=[{'ms':n(x.get('ms')),'count':n(x.get('count')),'eligible':x.get('eligible') is True,'cardOK':x.get('cardOK') is True} for x in q.get('frameStates',[])[:512]]
   d['hero']=[{k:n(x.get(k)) for k in ('start','request','response','end','duration','transfer','decodedBody')} for x in q.get('heroResources',[])[:16]]
  except (ValueError,TypeError,AttributeError):pass
print('HARK_OLD_SPLIT_FAILURE '+json.dumps(d,separators=(',',':'),allow_nan=False))
