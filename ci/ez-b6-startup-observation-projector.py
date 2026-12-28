"""Safe diagnostic projection. No release or strict gate vote."""
import json,math,sys
from pathlib import Path
EVENTS={1:'i18n_initial',2:'reload',3:'locale_load',4:'locale_import',5:'site_name_inject',6:'locale_merge',7:'route_guard',8:'auth_timer500',9:'app_timer10',10:'app_mount',11:'dashboard_mount',12:'config_request',13:'info_request',14:'config_response',15:'info_response',16:'info_ready',17:'winter_schedule',18:'winter_idle',19:'winter_import',20:'winter_mount',21:'api_idle',22:'auth_check',23:'config_applied'}
ORIGINS={0:'unknown',1:'initial',2:'router',3:'auth500',4:'app10',5:'language'}
def req(q):
 if not q:raise ValueError()
def num(x,lo=0,hi=600000):
 req(type(x) in (int,float) and math.isfinite(x) and lo<=x<=hi);return x
def rnd(x):return round(x,3)
def stats(xs):
 req(type(xs)is list and len(xs)<=512)
 a=sorted(num(x,0,30000) for x in xs)
 return {'count':len(a),'max':rnd(a[-1]) if a else None,'p50':rnd(a[math.ceil(.5*len(a))-1]) if a else None,'p90':rnd(a[math.ceil(.9*len(a))-1]) if a else None}
def cold(q):
 req(q.get('lane')=='candidate' and q.get('engine')=='webkit' and q.get('mode') in ('normal','cold-reduced') and q.get('phase')=='cold')
 passed=q.get('passed');req(type(passed)is int and passed in (0,1))
 ready=num(q.get('ready') if passed else q.get('readyMs'),0,30000)
 qualified=q.get('frames') if passed else q.get('readyFrames');req(type(qualified)is int and 0<=qualified<=512)
 s=q.get('startupObservation');req(type(s)is dict and set(s)=={'readyStart','observation'});start=num(s['readyStart'])
 o=s['observation'];req(type(o)is dict and set(o)=={'schema','rows','dropped','keys'} and o['schema']==1 and type(o['dropped'])is int and 0<=o['dropped']<=10**6 and type(o['keys'])is int and 0<=o['keys']<=24)
 raw=o['rows'];req(type(raw)is list and len(raw)<=256)
 opened={};closed={};points=[];times=[]
 for row in raw:
  req(type(row)is list and len(row)==8)
  event,edge,id,parent,origin,key,flag,t=row
  req(all(type(x)is int for x in row[:7]) and event in EVENTS and edge in (0,1,2) and 0<=id<=128 and 0<=parent<=128 and origin in ORIGINS and 0<=key<=o['keys'] and 0<=flag<=3)
  num(t);times.append(t);req(len(times)==1 or times[-1]>=times[-2])
  if edge==0:
   req(id>0 and id not in opened and id not in closed);opened[id]=(event,parent,origin,key,flag,t)
  elif edge==1:
   req(id in opened and id not in closed and opened[id][0]==event and parent==origin==key==0 and t>=opened[id][-1]);closed[id]=(flag,t)
  else:
   req(id==0 and key==0);points.append({'event':EVENTS[event],'parent':parent,'origin':ORIGINS[origin],'flag':flag,'relative_ms':rnd(t-start)})
 spans=[]
 for id,(event,parent,origin,key,flag,t) in opened.items():
  if parent: req(parent in opened or o['dropped']>0)
  e=closed.get(id)
  spans.append({'id':id,'event':EVENTS[event],'parent':parent,'origin':ORIGINS[origin],'key':key,'flag':flag,'start_relative_ms':rnd(t-start),'end_relative_ms':rnd(e[1]-start) if e else None,'elapsed_ms':rnd(e[1]-t) if e else None,'end_flag':e[0] if e else None})
 merge_by_parent={}
 for z in spans:
  if z['event']=='locale_merge' and z['elapsed_ms'] is not None and z['end_flag']==1:merge_by_parent.setdefault(z['parent'],[]).append(z['elapsed_ms'])
 locale_keys={}
 for z in spans:
  if z['event']=='locale_load' and z['key']:
   merge=merge_by_parent.get(z['parent'],[])
   locale_keys.setdefault(z['key'],[]).append({'load_id':z['id'],'parent':z['parent'],'origin':z['origin'],'full_mode':z['flag']==1,'complete':z['elapsed_ms'] is not None and z['end_flag']==1,'load_elapsed_ms':z['elapsed_ms'],'import_outcomes':[w['end_flag'] for w in spans if w['event']=='locale_import' and w['parent']==z['id']],'merge_count':len(merge),'merge_elapsed_ms':rnd(sum(merge))})
 fs=q.get('frameStates');req(type(fs)is list and 1<=len(fs)<=512);frames=[]
 for z in fs:
  req(type(z)is dict and type(z.get('count'))is int and 0<=z['count']<=512 and all(type(z.get(k))is bool for k in ('eligible','cardOK')))
  card=z.get('card');req(type(card)is dict);art=z.get('art')
  d={'relative_ms':rnd(num(z.get('ms'),0,30000)),'active_count':z['count'],'eligible':z['eligible'],'cardOK':z['cardOK'],'art_present':type(art)is dict}
  for k in ('loaded','fadeDone','identity','portal','aligned'):
   if type(card.get(k))is bool:d[k]=card[k]
  frames.append(d)
 resources={};r=q.get('resourceSummary')
 if r is not None:
  req(type(r)is dict and type(r.get('groups'))is dict);num(r.get('now'))
  for k,v in r['groups'].items():
   req(k in ('script','css','img','fetch','xmlhttprequest','link','other') and type(v)is dict and type(v.get('count'))is int and 0<=v['count']<=10000)
   resources[k]={'count':v['count'],'last_end_relative_ms':rnd(num(v.get('lastEnd'))-start),'max_duration_ms':rnd(num(v.get('maxDuration')))}
 return {'schema':1,'mode':q['mode'],'original_cold_passed':passed==1,'original_ready_ms':rnd(ready),'original_ready_frames':qualified,'frame_states':frames,'raf_gaps':stats(q.get('rafGaps')),'spans':spans,'points':points,'locale_keys':locale_keys,'resource_groups':resources,'same_document_boot_marker':any(z['event']=='i18n_initial' for z in spans) and any(z['event']=='app_mount' for z in spans),'dropped':o['dropped'],'incomplete_spans':len(opened)-len(closed),'diagnostic_only':True,'release_eligible':False,'strict_gate_vote':False}
def project(p):
 req(p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024*1024);found=[]
 for line in p.read_text(errors='replace').splitlines():
  if line.startswith('HARK_GEOMETRY_REGRESSION '):
   q=json.loads(line.split(' ',1)[1])
   if q.get('phase')=='cold':found.append(cold(q))
 req(len(found)==1);return found[0]
if __name__=='__main__':
 try:print('EZ_B6_STARTUP_OBSERVATION '+json.dumps(project(Path(sys.argv[1])),separators=(',',':'),allow_nan=False),flush=True)
 except Exception:print('EZ_B6_STARTUP_OBSERVATION_UNAVAILABLE diagnostic_only=1 strict_gate_vote=0 release_eligible=0',flush=True);sys.exit(78)
