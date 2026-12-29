"""Ordinary exact-product background lane: real X11 input and passive same-origin observer."""
import os,subprocess,time,sys,pathlib,json,re,math,signal,urllib.request,urllib.error,tempfile
engine=os.environ['HARK_DOC_ENGINE'];theme=os.environ['ORDINARY_THEME']
assert engine in ('chromium','webkit') and theme in ('light','dark')
work=pathlib.Path('/hark-run/work');port=None;procs=[];stage='admit';channel='B';restore_deadline=None;transport={'A':{'commands':0,'max_ack_ms':0,'max_report_ms':0},'B':{'commands':0,'max_ack_ms':0,'max_report_ms':0}}
def need(v,msg):
 if not v:raise RuntimeError(msg)
def emit(k,v):print('EZ_ORDINARY_PRODUCT_'+k+' '+json.dumps({'engine':engine,'theme':theme,**v},separators=(',',':'),sort_keys=True),flush=True)
def out(*a,input=None):
 timeout=5
 if restore_deadline is not None:timeout=min(timeout,restore_deadline-time.monotonic());need(timeout>0,'actual_visible_restore')
 p=subprocess.run(a,input=input,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=timeout,check=True);need(len(p.stdout)<65536,'native_output');need(restore_deadline is None or time.monotonic()<=restore_deadline,'actual_visible_restore');return p.stdout
def rpc(path,data=None):
 timeout=5
 if restore_deadline is not None:
  timeout=min(timeout,restore_deadline-time.monotonic());need(timeout>0,'actual_visible_restore')
 req=urllib.request.Request('http://127.0.0.1:'+str(port)+path,data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=timeout) as r:
  raw=r.read(8*1024*1024+1);need(r.status==200 and len(raw)<=8*1024*1024,'rpc');v=json.loads(raw);need(restore_deadline is None or time.monotonic()<=restore_deadline,'actual_visible_restore');return v
def reports():return rpc('/__driver/reports')
def wait(fn,secs,msg,interval=.1):
 end=time.monotonic()+secs
 while time.monotonic()<end:
  v=fn()
  if v is not None and v is not False:
   need(time.monotonic()<=end,msg)
   return v
  time.sleep(interval)
 raise RuntimeError(msg)
def report_kind(k):
 r=reports();need(not any(v.get('kind')=='fail' for v in r),'worker_or_observer')
 return next((v for v in r if v.get('kind')==k),None)
def command(op,secs=4):
 global transport
 diagnose=stage=='settled' and op=='snapshot' and channel=='A'
 sent=rpc('/__driver/command',{'op':op,'role':channel,'diag':diagnose});id=sent['id'];last={'ack':None,'report':None}
 def row():
  rr=reports()
  for k,target in (('ack','ack'),('command','report')):
   x=next((q for q in rr if q.get('kind')==k and q.get('id')==id),None)
   if x:
    need(x['role']==channel,'transport_role');last[target]=x
  x=last['report']
  if x:need('error' not in x,'observer_guard')
  if not x or not last['ack']:return None
  for q in (last['ack'],x):
   need(q['vis']['visibility']=='visible' and not q['vis']['hidden'] and q['vis']['focus'],'transport_not_foreground')
  return x
 if restore_deadline is not None:secs=min(secs,restore_deadline-time.monotonic());need(secs>0,'actual_visible_restore')
 try:v=wait(row,secs,'observer_deadline')
 except Exception:
  emit('TRANSPORT_FAIL',{'stage':stage,'op':op,'role':channel,'sent':True,'ack':last['ack'] is not None,'report':last['report'] is not None,'reply_vis':{k:v['vis'] for k,v in last.items() if v is not None}})
  if diagnose:
   try:emit('DIAG_DEADLINE',rpc('/__driver/diag?id='+str(id)));emit('DIAG_AGGREGATE',rpc('/__driver/diag-summary'));emit('DIAG_FIXTURE_COUNTS',rpc('/__driver/counts'))
   except Exception:emit('DIAG_UNAVAILABLE',{'stage':stage,'readback':False})
  raise
 a=transport[channel];a['commands']+=1;a['max_ack_ms']=max(a['max_ack_ms'],last['ack']['received']-sent['sent']);a['max_report_ms']=max(a['max_report_ms'],v['received']-sent['sent'])
 return v.get('value')
def windows():
 r={}
 for l in out('wmctrl','-lp').splitlines():
  bits=l.split(None,4)
  if len(bits)==5 and re.fullmatch(r'0x[0-9a-fA-F]+',bits[0]):r[bits[0]]=bits[4]
 return r
def native(i):
 prop=out('xprop','-id',i,'_NET_WM_STATE')
 info=out('xwininfo','-id',i)
 state=re.search(r'Map State:\s*(IsViewable|IsUnviewable|IsUnMapped)',info)
 need(state,'native_map')
 return {'hidden':'_NET_WM_STATE_HIDDEN' in prop,'map':state[1]}
def active(i):
 x=re.search(r'window id # (0x[0-9a-fA-F]+)',out('xprop','-root','_NET_ACTIVE_WINDOW'))
 return bool(x and int(x[1],16)==int(i,16))
def focus_chain(start):
 # Read only real X11 hierarchy. -children includes the direct parent without
 # recursively listing unrelated window trees. Never print names or properties.
 cur=start;chain=[];root=None
 for _ in range(16):
  need(cur>1 and cur not in chain,'native_focus_chain_invalid')
  chain.append(cur)
  raw=out('xwininfo','-id',hex(cur),'-children')
  self_id=re.findall(r'^\s*xwininfo: Window id:\s*(0x[0-9a-fA-F]+)',raw,re.M)
  root_id=re.findall(r'^\s*Root window id:\s*(0x[0-9a-fA-F]+)',raw,re.M)
  parent_id=re.findall(r'^\s*Parent window id:\s*(0x[0-9a-fA-F]+)',raw,re.M)
  need(len(self_id)==len(root_id)==1 and int(self_id[0],16)==cur,'native_focus_chain_parse')
  rr=int(root_id[0],16);need(rr>1 and (root is None or root==rr),'native_focus_root')
  root=rr
  if cur==root:return chain,root
  need(len(parent_id)==1,'native_focus_parent')
  cur=int(parent_id[0],16)
 raise RuntimeError('native_focus_chain_bound')
def raw_focus():
 raw=out('xdotool','getwindowfocus','-f').strip()
 need(re.fullmatch(r'[0-9]{1,10}',raw),'native_focus_raw')
 v=int(raw);need(v<=0xffffffff,'native_focus_raw');return v
def classify_focus(A,B):
 a,b=int(A,16),int(B,16);detail={'class':'invalid','raw':None,'focusChain':[],'aChain':[],'bChain':[],'root':None}
 try:
  f=raw_focus();detail['raw']=hex(f)
  if f<=1:detail['special']='none' if f==0 else 'pointer_root';return detail
  ac,ar=focus_chain(a);bc,br=focus_chain(b);fc,fr=focus_chain(f)
  detail.update(aChain=[hex(v) for v in ac],bChain=[hex(v) for v in bc],focusChain=[hex(v) for v in fc],root=hex(fr))
  need(ar==br==fr and a!=b and not(a in bc or b in ac),'native_focus_hierarchy')
  if a in fc:k='A' if f==a else 'A_child'
  elif b in fc:k='B' if f==b else 'B_child'
  elif f==fr:k='root'
  elif f in ac[1:-1] or f in bc[1:-1]:k='WM_frame'
  else:k='other'
  detail['class']=k
 except Exception as e:
  detail['error']=str(e) if re.fullmatch(r'native_focus_[a-z_]+',str(e)) else type(e).__name__
 return detail
def activate(i):out('xdotool','windowactivate','--sync',i)
def xy(i):
 s=out('xwininfo','-id',i)
 def get(field):
  m=re.search(field+r':\s*(-?\d+)',s);need(m,'native_geometry');return int(m[1])
 return tuple(get(k) for k in ('Absolute upper-left X','Absolute upper-left Y','Width','Height'))
def click_abs(x,y):out('xdotool','mousemove','--sync',str(round(x)),str(round(y)));out('xdotool','click','1')
def snap(allow_pending=False):
 q=command('snapshot')
 if allow_pending and isinstance(q,dict) and q.get('same') is False:return None
 need(isinstance(q,dict) and q.get('same') is True and q.get('originMatch') and q.get('openerMatch') and not q.get('webdriver'),'same_origin_opener')
 return q
def wait_shape(fn,secs,msg):
 def check():
  q=snap();r=q.get('shape')
  return q if r and not r.get('missing') and fn(q,r) else None
 return wait(check,secs,msg)
def center(b):need(b and b[2]>0 and b[3]>0,'visible_target');return (b[0]+b[2]/2,b[1]+b[3]/2)
def trusted_move_click(i,point,click=True):
 activate(i);q=snap();xx,yy,w,h=xy(i)
 # Initial estimate then calibrate from real native pointermove client coordinates;
 # no synthetic DOM event and no JS click. Avoid stale old pointer sample.
 x=round(xx+point[0]);y=round(yy+h-q['viewport'][1]+point[1]);old=q.get('move')
 out('xdotool','mousemove','--sync',str(x+4),str(y+4))
 time.sleep(.05);old=snap().get('move')
 for attempt in range(5):
  out('xdotool','mousemove','--sync',str(x),str(y))
  def actual():
   z=snap().get('move');return z if z and z!=old and z['trusted'] and z['ptype']=='mouse' else None
  m=wait(actual,2,'native_pointer_move')
  dx=point[0]-m['x'];dy=point[1]-m['y']
  if abs(dx)<=1 and abs(dy)<=1:
   if click:out('xdotool','click','1')
   return m
  old=m;x+=round(dx);y+=round(dy)
 raise RuntimeError('native_pointer_calibration')
def paint(r):
 need(r and math.isfinite(r['level']) and -.02<=r['level']<=1.02 and 1.35<=r['thickness']<=5.25 and .46<=r['alpha']<=.80 and r['events']=='none' and r['aria']=='true' and len(r['art'])==4,'layer_semantics')
 need(1<=len(r['paths'])<=16 and all(math.isfinite(p['opacity']) and 0<=p['opacity']<=1 for p in r['paths']),'paint_path_set')
 cx,cy,cw,_=r['card']
 for p in r['paths']:
  if p['fill']=='none' or p['opacity']<=.02:continue
  x,y,w,h=p['box'];need(x>=cx-.25 and x+w<=cx+cw+.25 and y>=cy-6 and y+h<=cy+4,'paint_bounds')
def layout(a,b):
 aa=[a['card'],a['bank'],*a['art']];bb=[b['card'],b['bank'],*b['art']]
 need(len(aa)==len(bb)==6,'layout_nodes');d=max(abs(x-y) for x0,y0 in zip(aa,bb) for x,y in zip(x0,y0));need(d<=.25,'layout_moved');return d
def signature(r):return [(p['d'],p['box'][3]) for p in r['paths']]
def phase(q,k):return next((p for p in q['phases'] if p['phase']==k),None)
def start_proc(argv,log,env=None):
 with (work/log).open('wb') as f: p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=f,stderr=f,env=env,start_new_session=True)
 procs.append(p);return p
def set_view(i):
 for _ in range(6):
  z=snap();v=z['viewport'];need(v[2]==1,'dpr')
  if v[:2]==[1440,900]:return z
  x,y,w,h=xy(i);out('xdotool','windowsize','--sync',i,str(w+1440-v[0]),str(h+900-v[1]));time.sleep(.2)
 raise RuntimeError('viewport')
def main():
 global port,stage,channel,restore_deadline
 stage='loopback_server';p=start_proc(['/hark/node','/hark-run/control/server.cjs'],'server.log')
 def getport():
  f=work/'port'
  return int(f.read_text()) if f.exists() and p.poll() is None else None
 port=wait(getport,10,'server_ready');need(1<=port<=65535,'port')
 base='http://127.0.0.1:'+str(port);profile=pathlib.Path('/tmp/ez-b6-profile');profile.mkdir(mode=0o700)
 env=dict(os.environ,HOME=str(profile),XDG_CONFIG_HOME=str(profile/'config'),XDG_CACHE_HOME=str(profile/'cache'),XDG_DATA_HOME=str(profile/'data'),GTK_THEME='Adwaita:dark' if theme=='dark' else 'Adwaita')
 env.pop('WEBKIT_EXECUTABLE',None);env.pop('WK_CHECKOUT_PATH',None)
 if engine=='chromium':
  argv=['/ms-playwright/chromium-1194/chrome-linux/chrome','--no-sandbox','--user-data-dir='+str(profile),'--no-first-run','--no-default-browser-check','--new-window']+(['--force-dark-mode'] if theme=='dark' else [])+[base+'/__observer']
 else:
  argv=['/ms-playwright/webkit-2215/pw_run.sh','--user-data-dir='+str(profile)]+(['--dark-mode'] if theme=='dark' else [])+[base+'/__observer']
 stage='ordinary_observer';baseline=set(windows());browser=start_proc(argv,'browser.log',env)
 ready=wait(lambda:report_kind('ready'),20,'observer_ready')
 need(ready.get('worker') and ready.get('controlled') and ready.get('crossOriginProbe') and not ready.get('webdriver'),'worker_preflight')
 def find_b():
  z=windows();v=[i for i,t in z.items() if i not in baseline and 'EZ_ORDINARY_PRODUCT_OBSERVER' in t];return v[0] if len(v)==1 else None
 B=wait(find_b,10,'observer_window');activate(B);x,y,w,h=xy(B);before=set(windows());click_abs(x+w/2,y+h/2)
 opened=wait(lambda:report_kind('open'),5,'open_real_click');need(opened['trusted'] and opened['opened'],'trusted_open')
 def find_a():
  z=set(windows())-before;return next(iter(z)) if len(z)==1 else None
 A=wait(find_a,12,'product_native_window');need(A!=B,'native_two_windows');activate(B);need(active(B),'native_role_B')
 stage='login_anatomy'
 q=wait(lambda:(lambda z:z if z and z['route']=='login' and z['login']['email'] and z['login']['password'] and z['login']['submit'] else None)(snap(True)),20,'login_anatomy')
 need(q['controlled'] and q['searchExact'],'product_fixture_control')
 need(command('attach') is True,'passive_attach_before_mount');activate(A);need(active(A),'native_role_A');channel='A'
 wait(lambda:any(v.get('kind')=='channel' and v.get('role')=='A' for v in reports()),4,'A_channel_ready');q=set_view(A);q=snap()
 need(q['attached'] and q['mount'] is None and q['route']=='login','attach_before_mount')
 init=rpc('/__driver/login')
 need(init['email'].endswith('@example.test'),'synthetic_login')
 for field in ('email','password'):
  q=snap();trusted_move_click(A,center(q['login'][field]))
  need(snap()['login']['active']==field,'native_focus')
  out('xdotool','key','ctrl+a');out('xdotool','type','--clearmodifiers','--file','-',input=init[field])
 del init
 q=snap();trusted_move_click(A,center(q['login']['submit']))
 stage='mount'
 q=wait_shape(lambda q,r:q['route']=='dashboard' and q['attached'] and q['mount'] is not None,25,'real_dashboard');r=q['shape'];paint(r)
 need(q['searchExact'] and q['controlled'] and q['viewport']==[1440,900,1] and q['theme']==theme and q['preferredDark']==(theme=='dark') and not q['reduced'],'theme_viewport')
 need(q['mount']['level']<=.05 and q['mount']['phase'] in ('thin','growing') and not q['actualHidden'],'mount_thin')
 count=rpc('/__driver/counts');emit('FIXTURE_COUNTS_BEFORE_ASSERT',count);need(count['login']>0 and count['user']>0 and count['subscribe']>0 and count['fixtureErrors']==0,'exact_fixture_login')
 emit('ADMIT',{'worker':True,'cross_origin_fixture_probe':True,'same_origin_opener':True,'actual_trusted_login':True,'viewport':q['viewport'],'preferredDark':q['preferredDark'],'fixture_login_count':count['login'],'fixture_user_count':count['user'],'fixture_subscribe_count':count['subscribe'],'fixture_errors':count['fixtureErrors'],'production':0})
 stage='settled';q=wait_shape(lambda q,r:not r['entrance'] and q['settled'],7,'entrance_not_settled');a=q['shape'];paint(a)
 # Actual stable six-rect samples (no forcing route/clock).
 b=wait_shape(lambda q,r:not r['entrance'],7,'entrance_not_settled')['shape'];layout(a,b);initial=b
 stage='middle';q=wait_shape(lambda q,r:r['thickness']>=3.1,18,'middle_deadline');mid=q['shape'];paint(mid);layout(initial,mid);need(mid['thickness']<=3.35 and .60<=mid['alpha']<=.70,'middle_shape')
 stage='full';q=wait_shape(lambda q,r:r['phase']=='full',18,'full_deadline');full=q['shape'];paint(full);layout(initial,full)
 need(abs(full['thickness']-5.2)<=.04 and abs(full['alpha']-.78)<=.025 and signature(initial)!=signature(full) and full['upper'][3]>initial['upper'][3]+1,'full_shape')
 t=phase(q,'full');need(t,'full_phase_missing');grow=t['time']-q['mount']['time'];need(20000<=grow<=30000,'grow_wall_time')
 stage='native_click';target=command('target');need(target,'snow_hit_missing');before=q['shape']['t']
 trusted_move_click(A,target)
 q=wait_shape(lambda q,r:phase(q,'shedding') is not None and phase(q,'rest') is not None,3,'shed_deadline');sh=phase(q,'shedding');rest=phase(q,'rest')
 up=next((e for e in q['inputs'] if e['kind']=='pointerup' and e['trusted'] and e['ptype']=='mouse' and e['time']>=before),None);down=next((e for e in q['inputs'] if e['kind']=='pointerdown' and e['trusted'] and e['ptype']=='mouse' and e['time']>=before),None)
 need(up and down and down['time']<=up['time'] and abs(up['x']-target[0])<=1 and abs(up['y']-target[1])<=1,'trusted_pointer')
 response=sh['time']-up['time'];shed=rest['time']-sh['time'];need(0<=response<=100 and 170<=shed<=270,'shed_timing')
 thin=q['shape'];paint(thin);layout(full,thin);need(abs(thin['thickness']-1.4)<=.08 and abs(thin['alpha']-.48)<=.04 and full['upper'][3]>thin['upper'][3]+1 and signature(full)!=signature(thin),'thin_no_return')
 q=wait_shape(lambda q,r:r['level']>thin['level']+.015,3.5,'regrowth');r=q['shape'];paint(r);layout(full,r)
 emit('INTERACTION',{'grow_ms':grow,'response_ms':response,'shed_ms':shed,'thin_level':thin['level'],'regrowth_level':r['level'],'trusted_mouse':True})
 stage='real_background';since=q['shape']['t'];out('xdotool','windowminimize','--sync',A);activate(B);need(active(B),'native_role_B');channel='B'
 def hidden(q,r):return native(A)['hidden'] and native(A)['map']!='IsViewable' and active(B) and q['actualHidden'] and q['actualVisibility']=='hidden' and r['paused']=='true' and any(v['trusted'] and v['hidden'] and v['vis']=='hidden' and v['time']>=since for v in q['visibility'])
 q=wait_shape(hidden,3,'actual_hidden_pause');f1=q['shape'];native_hidden=native(A);paint(f1);need(f1['phase']=='growing' and f1['level']<.8 and f1['capVisible'],'background_regrowth')
 hidden_event=next(v for v in q['visibility'] if v['trusted'] and v['hidden'] and v['time']>=since)['time'];start=time.monotonic();end=start+1.7
 # Repeated real samples capture hidden continuity, not merely two endpoints.
 n=0;maxdelta=0
 while time.monotonic()<end:
  v=snap();r=v['shape'];need(hidden(v,r) and not any(e['trusted'] and not e['hidden'] and e['time']>hidden_event for e in v['visibility']),'hidden_continuity');need(r['phase']==f1['phase'],'hidden_phase');maxdelta=max(maxdelta,abs(r['level']-f1['level']));need(maxdelta<=.007,'hidden_pause');n+=1;time.sleep(.05)
 q=snap();f2=q['shape'];need(hidden(q,f2) and not any(e['trusted'] and not e['hidden'] and e['time']>hidden_event for e in q['visibility']) and abs(f1['level']-f2['level'])<=.007,'hidden_pause')
 duration=(time.monotonic()-start)*1000;need(duration>=1700 and f2['t']-f1['t']>=1700,'hidden_real_time')
 emit('BACKGROUND_FREEZE',{'actualHidden':True,'nativeHidden':native_hidden,'trustedHiddenEvent':hidden_event,'frozenWallMs':duration,'frozenPageMs':f2['t']-f1['t'],'hiddenSamples':n+2,'pausedA':f1['level'],'pausedB':f2['level'],'maxDelta':max(maxdelta,abs(f2['level']-f1['level'])),'production':0,'restorePending':True})
 stage='real_restore';since=f2['t'];out('xdotool','windowmap','--sync',A);activate(A);need(active(A),'native_role_A')
 # Exact original start: immediately after native map/activate/active guard.
 # One total 3 s deadline, not a new wait followed by a new 3 s snapshot window.
 start_restore=time.monotonic();restore_deadline=start_restore+3
 observed=[];arrival_order=[];focus_action=False;focus_decided=False;focus_log=[]
 def collect_focus_rows():
  nonlocal observed,arrival_order
  rows=reports()
  observed=[{k:v[k] for k in ('kind','seq','event','trusted','time','hidden','visibility','focus','visibleSeq','visibleTime','received') if k in v} for v in rows if v.get('kind') in ('foreground','foreground_sample') and v.get('role')=='A']
  arrival_order=[v['seq'] for v in observed];observed.sort(key=lambda v:v['seq'])
  need(len({v['seq'] for v in observed})==len(observed) and all(x['time']<=y['time'] for x,y in zip(observed,observed[1:])),'foreground_order')
  last=observed[-1] if observed else None
  vis=next((v for v in reversed(observed) if v['kind']=='foreground' and v['event']=='visibilitychange' and v['trusted']),None)
  if not(last and vis and vis['time']>=since and not vis['hidden'] and vis['visibility']=='visible'):return None
  if [v['seq'] for v in observed if v['seq']>=vis['seq']]!=list(range(vis['seq'],last['seq']+1)):return None
  if last['kind']=='foreground_sample':
   linked=last['visibleSeq']==vis['seq'] and last['visibleTime']==vis['time']
  else:
   linked=last['trusted'] and last['event'] in ('visibilitychange','focus')
  return last if linked and last['time']>=since and not last['hidden'] and last['visibility']=='visible' else None
 def focus_diag(label):
  value=classify_focus(A,B);value.update(label=label,elapsedWallMs=(time.monotonic()-start_restore)*1000);focus_log.append(value);emit('NATIVE_XFOCUS',value);return value
 def foreground_ready():
  nonlocal focus_action,focus_decided
  last=collect_focus_rows()
  if last and last['focus'] and active(A) and native(A)['map']=='IsViewable' and not native(A)['hidden']:return last
  if not(last and last['kind']=='foreground_sample' and not last['focus']) or focus_decided:return None
  # Once only; no click, key, DOM focus or synthetic event, no new timeout.
  # Classification may take time; re-read the latest real browser observation
  # and actual X input focus before issuing a conditional native request.
  focus_decided=True
  xf=focus_diag('decision')
  if xf['class'] not in ('B','B_child','root','WM_frame','other'):return None
  latest=collect_focus_rows()
  if latest and latest['focus'] and active(A) and native(A)['map']=='IsViewable' and not native(A)['hidden']:return latest
  if not(latest and latest['kind']=='foreground_sample' and not latest['focus'] and active(A) and native(A)['map']=='IsViewable' and not native(A)['hidden']):return None
  current=raw_focus();need(time.monotonic()<restore_deadline,'actual_visible_restore')
  if hex(current)!=xf['raw']:
   emit('NATIVE_XFOCUS_SKIPPED',{'reason':'changed_before_action','raw':hex(current),'elapsedWallMs':(time.monotonic()-start_restore)*1000});return None
  focus_action=True
  emit('NATIVE_XFOCUS_ACTION',{'actualNativeOnly':True,'attempt':1,'previousClass':xf['class'],'latestPageMs':latest['time'],'latestSequence':latest['seq'],'elapsedWallMs':(time.monotonic()-start_restore)*1000})
  out('xdotool','windowfocus',A)
  focus_diag('after_action')
  return None
 try:
  focus_diag('after_native_activation')
  ready=wait(foreground_ready,max(0,restore_deadline-time.monotonic()),'actual_visible_restore')
  need(time.monotonic()<=restore_deadline,'actual_visible_restore');channel='A'
  q=wait_shape(lambda q,r:active(A) and native(A)['map']=='IsViewable' and not native(A)['hidden'] and not q['actualHidden'] and q['actualVisibility']=='visible' and any(v['trusted'] and not v['hidden'] and v['vis']=='visible' and v['time']>=since for v in q['visibility']),max(0,restore_deadline-time.monotonic()),'actual_visible_restore')
  need(time.monotonic()<=restore_deadline,'actual_visible_restore')
  emit('RESTORE_DRIVER',{'sincePageMs':since,'elapsedWallMs':(time.monotonic()-start_restore)*1000,'foregroundObservation':ready,'arrivalOrder':arrival_order,'intermediate':observed,'nativeFocusAction':focus_action,'nativeFocusDecision':focus_decided,'nativeFocus':focus_log,'actualSample':True,'originalTotalDeadlineMs':3000})
 except Exception:
  emit('RESTORE_DRIVER_FAIL',{'sincePageMs':since,'elapsedWallMs':(time.monotonic()-start_restore)*1000,'arrivalOrder':arrival_order,'intermediate':observed,'nativeFocusAction':focus_action,'nativeFocusDecision':focus_decided,'nativeFocus':focus_log,'actualSample':False,'originalTotalDeadlineMs':3000});raise
 finally:
  restore_deadline=None
 q=wait_shape(lambda q,r:r['level']>f2['level']+.015 and r['paused']=='false',3.5,'restore_regrowth');r=q['shape'];paint(r);layout(full,r)
 count=rpc('/__driver/counts');need(count['fixtureErrors']==0,'fixture_errors')
 emit('BACKGROUND',{'actualHidden':True,'nativeHidden':native_hidden,'nativeRestored':native(A),'trustedEvents':[{'hidden':e['hidden'],'vis':e['vis'],'time':e['time'],'trusted':e['trusted']} for e in q['visibility'] if e['trusted'] and e['time']>=hidden_event][-12:],'focusRestored':q['focus'],'visibleState':q['actualVisibility'],'trustedHiddenRestore':True,'nativeMinimizeRestore':True,'frozenWallMs':duration,'frozenPageMs':f2['t']-f1['t'],'hiddenSamples':n+2,'pausedA':f1['level'],'pausedB':f2['level'],'maxDelta':max(maxdelta,abs(f2['level']-f1['level'])),'after':r['level'],'actualVisible':True,'strictBackgroundPass':True,'product_full_pass':0,'production':0})
 diag=rpc('/__driver/diag-summary');emit('DIAG_AGGREGATE',diag);need(diag['total']>0 and diag['complete']==diag['total'] and diag['resolved']==diag['total'] and diag['serverReports']==diag['total'] and diag['diagFailures']==0 and diag['reportParseFailures']==0,'diagnostic_incomplete')
 return 0
if __name__=='__main__':
 rc=78
 try:rc=main()
 except Exception as e:emit('FAIL',{'stage':stage,'reason':str(e) if re.fullmatch(r'[a-z0-9_]{1,60}',str(e)) else type(e).__name__,'product_full_pass':0,'production':0})
 finally:
  for p in reversed(procs):
   try:os.killpg(p.pid,signal.SIGTERM)
   except ProcessLookupError:pass
  for p in reversed(procs):
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    p.wait(timeout=5)
  emit('TRANSPORT_AGGREGATE',transport)
  emit('CLEANUP',{'all_processes_ended':all(p.poll() is not None for p in procs),'production':0})
 sys.exit(rc)
