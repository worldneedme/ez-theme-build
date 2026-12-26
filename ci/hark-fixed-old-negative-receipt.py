import math

def num(v):
 assert type(v) in (int,float) and math.isfinite(v) and abs(v)<10**9;return v
def boolean(v):assert type(v) is bool;return v
def pick(x,keys,f):assert isinstance(x,dict) and set(keys)<=x.keys();return {k:f(k,x[k]) for k in keys}
def negative(x,e,a):
 assert e=='webkit' and a in ('1440-light','1440-dark');w,theme=a.split('-')
 keys=('engine','width','theme','mode','reason','readyStart','failureT','readyMs','frames','readyFrames','maxCount','nodeChanges','lastCard','independentDOM','event','pre','tail','pose');assert set(keys)<=x.keys()
 assert (x['engine'],x['width'],x['theme'],x['mode'])==(e,1440,theme,'cold-reduced') and x['reason'] in ('deadline','frame-deadline')
 r={k:x[k] for k in ('engine','width','theme','mode','reason')}
 r.update({k:num(x[k]) for k in ('readyStart','failureT','readyMs','frames','readyFrames','maxCount','nodeChanges')})
 assert all(type(r[k]) is int for k in ('frames','readyFrames','maxCount','nodeChanges')) and r['frames']>=7 and 0<=r['readyFrames']<6 and r['maxCount']==1 and r['nodeChanges']==0
 assert 2500<=r['readyMs']<=2600 and abs((r['failureT']-r['readyStart'])-r['readyMs'])<=5
 flags=('loaded','fadeDone','identity','portal','opacity','eligible','visible','focused','routeExact','staticArt')
 r['lastCard']=pick(x['lastCard'],('loaded','fadeDone','identity','portal','opacity','aligned'),lambda k,v:num(v) if k=='opacity' else boolean(v));c=r['lastCard'];assert all(c[k] is True for k in ('loaded','fadeDone','identity','portal')) and c['opacity']>=.99 and c['aligned'] is False
 d=pick(x['independentDOM'],('documentVisible','focused','routeExact','cardCount','originCount','paperCount','activeCount','allArt'),lambda k,v:boolean(v) if k in ('documentVisible','focused','routeExact') else num(v));assert all(d[k] is True for k in ('documentVisible','focused','routeExact')) and all(d[k]==1 for k in ('cardCount','originCount','paperCount','activeCount','allArt'));r['independentDOM']=d
 ids=('w','c','a','o','i');geom=('t','cy','ay','cx','ax','cw','aw','by','iy','wy')
 def g(v,tail=False):
  z=pick(v,geom+ids+('k','ok'),lambda k,x:boolean(x) if k=='ok' else (None if k=='k' and x is None else num(x)))
  assert all(type(z[k]) is int and z[k]>0 for k in ids)
  f=pick(v['flags'],flags,lambda k,x:None if x is None and not tail else (num(x) if k=='opacity' else boolean(x)));z['flags']=f
  ar=v['art'];assert ar is None or (type(ar) is list and len(ar)==4 and type(ar[0]) is bool and type(ar[3]) is bool and all(type(q) is int and q>=0 for q in ar[1:3]));z['art']=ar
  if tail:assert z['ok'] is True and all(f[k] is True for k in flags if k!='opacity') and f['opacity']>=.99 and ar==[True,220,114,True] and type(z['k']) is int
  return z
 p=x['pre'];assert p['source'] in ('transitionrun','transitionstart','frame');r['pre']={**g(p),'source':p['source']};p=r['pre']
 ev=x['event'];assert ev['kind']=='transitionend' and ev['trusted'] is True;r['event']={'kind':'transitionend','trusted':True,'g':g(ev['g'])};ev=r['event']['g']
 assert type(x['tail']) is list and len(x['tail'])==6;r['tail']=[g(q,True) for q in x['tail']];tail=r['tail'];last=tail[-1]
 assert all(tuple(q[k] for k in ids)==tuple(p[k] for k in ids) for q in [ev,*tail])
 assert p['t']<ev['t']<tail[0]['t'] and r['readyStart']<=tail[0]['t']<last['t']<=r['failureT'] and r['failureT']-last['t']<=100
 assert [q['k'] for q in tail]==list(range(r['frames']-5,r['frames']+1)) and all(0<b['t']-a['t']<=100 for a,b in zip(tail,tail[1:])) and last['t']-tail[0]['t']>=50
 assert abs(p['wy']-3)<=.2 and abs(p['ay']-p['cy'])<=.2 and abs(ev['wy'])<=.05 and abs(p['ax']-p['cx'])<=.2 and abs(p['aw']-p['cw'])<=.2 and abs((p['ay']-p['by'])-p['iy'])<=.2
 assert abs(ev['iy']-tail[0]['iy'])<=.05 and abs(p['ay']-tail[0]['ay'])<=.05
 assert all(abs(q['wy'])<=.05 and abs((q['ay']-q['cy'])-3)<=.2 and abs(q['ax']-q['cx'])<=.2 and abs(q['aw']-q['cw'])<=.2 and abs((q['ay']-q['by'])-q['iy'])<=.2 and abs(q['iy']-p['iy'])<=.05 and abs(q['ay']-tail[0]['ay'])<=.05 for q in tail)
 pose=pick(x['pose'],('frames','ms','settleFrames','settleMs','settleAbsolute','settleRelative','settleShadow','maxAbsolute','maxRelative','maxShadow','minCenter','maxCenter','static','wrappers','geometryOnly'),lambda k,v:boolean(v) if k=='static' else num(v));assert pose['geometryOnly']==1 and pose['frames']>=3 and pose['ms']>=180 and pose['settleFrames']>=7 and pose['settleMs']<=2500 and pose['settleRelative']<.2 and pose['settleShadow']<.2 and pose['maxAbsolute']<.2 and pose['maxRelative']<.2 and pose['maxShadow']<.2 and pose['minCenter']>.49 and pose['maxCenter']<.55 and pose['static'] is True and pose['wrappers']==0
 r['pose']=pose;return r
