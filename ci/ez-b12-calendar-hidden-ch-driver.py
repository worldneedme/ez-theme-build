"""Ordinary exact-product background lane: real X11 input and passive same-origin observer."""
import os,subprocess,time,sys,pathlib,json,re,math,signal,urllib.request,urllib.error,tempfile
engine=os.environ['HARK_DOC_ENGINE'];theme=os.environ['ORDINARY_THEME']
assert engine in ('chromium','webkit') and theme in ('light','dark')
work=pathlib.Path('/hark-run/work');port=None;procs=[];stage='admit';channel='B';restore_deadline=None;receipt_window=None;host_handles={};transport={'A':{'commands':0,'max_ack_ms':0,'max_report_ms':0},'B':{'commands':0,'max_ack_ms':0,'max_report_ms':0}}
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
def click_abs(x,y,shift=False):
 out('xdotool','mousemove','--sync',str(round(x)),str(round(y)))
 if shift:
  out('xdotool','keydown','Shift_L')
  try:out('xdotool','click','1')
  finally:out('xdotool','keyup','Shift_L')
 else:out('xdotool','click','1')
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
 global port,stage,channel,restore_deadline,receipt_window
 stage='loopback_server';p=start_proc(['/hark/node','/hark-run/control/server.cjs'],'server.log');host_handles['server']=p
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
 stage='ordinary_observer';baseline=set(windows());host_handles['resource_before']=resource_snapshot();browser=start_proc(argv,'browser.log',env);host_handles['browser']=browser
 ready=wait(lambda:report_kind('ready'),20,'observer_ready')
 need(ready.get('worker') and ready.get('controlled') and ready.get('crossOriginProbe') and not ready.get('webdriver'),'worker_preflight')
 def find_b():
  z=windows();v=[i for i,t in z.items() if i not in baseline and 'EZ_ORDINARY_PRODUCT_OBSERVER' in t];return v[0] if len(v)==1 else None
 B=wait(find_b,10,'observer_window');activate(B);x,y,w,h=xy(B);before=set(windows());click_abs(x+w/2,y+h/2,shift=True)
 opened=wait(lambda:report_kind('open'),5,'open_real_click');need(opened['trusted'] and opened['opened'] and opened['shift'] is True and opened['normalOpener'] is True,'trusted_normal_opener')
 def find_a():
  z=set(windows())-before;return next(iter(z)) if len(z)==1 else None
 A=wait(find_a,12,'product_native_window');host_handles.update(A=A,B=B);need(A!=B and B in windows() and set(windows())-before=={A},'native_two_windows');activate(B);need(active(B),'native_role_B')
 stage='login_anatomy'
 q=wait(lambda:(lambda z:z if z and z['route']=='login' and z['login']['email'] and z['login']['password'] and z['login']['submit'] else None)(snap(True)),20,'login_anatomy')
 need(q['controlled'] and q['searchExact'],'product_fixture_control')
 need(command('attach') is True,'passive_attach_before_mount');activate(A);need(active(A),'native_role_A');channel='A'
 wait(lambda:any(v.get('kind')=='channel' and v.get('role')=='A' for v in reports()),4,'A_channel_ready');q=set_view(A);q=snap()
 need(q['attached'] and q['mount'] is None and q['route']=='login','attach_before_mount')
 need(q['focus'] and not q['actualHidden'] and q['actualVisibility']=='visible' and q['viewport']==[1440,900,1] and active(A),'initial_actual_focus')
 native_initial=classify_focus(A,B);emit('NATIVE_XFOCUS',{'label':'initial_normal_opener',**native_initial});need(native_initial['class'] in ('A','A_child'),'initial_native_focus')
 emit('NORMAL_OPENER_BIND',{'twoIndependentXid':True,'sameOriginOpener':True,'trustedShiftOpen':True,'viewport':q['viewport'],'actualInitialFocus':q['focus']})
 init=rpc('/__driver/login')
 need(init['email'].endswith('@example.test'),'synthetic_login')
 for field in ('email','password'):
  q=snap();trusted_move_click(A,center(q['login'][field]))
  need(snap()['login']['active']==field,'native_focus')
  out('xdotool','key','ctrl+a');out('xdotool','type','--clearmodifiers','--file','-',input=init[field])
 del init
 q=snap();trusted_move_click(A,center(q['login']['submit']))
 stage='calendar_before';dates={'dec_start':('2026-12-09','2026-12-10',False,True),'year_turn':('2026-12-31','2027-01-01',True,True),'jan_end':('2027-01-15','2027-01-16',True,False)}
 case=os.environ['DATE_CASE'];need(case in dates,'case');beforeDay,afterDay,beforeActive,afterActive=dates[case]
 def day_state(day,isactive):
  q=snap();c=q['calendar']
  if not(q['route']=='dashboard' and q['attached'] and q['searchExact'] and q['controlled'] and q['viewport']==[1440,900,1] and q['theme']==theme and q['preferredDark']==(theme=='dark') and not q['reduced'] and q['focus'] and not q['actualHidden'] and q['actualVisibility']=='visible' and c['day']==day and c['tz']==-480 and c['root'] and c['art'] and c['active']==isactive and c['sleigh']==isactive and not c['toast'] and c['bursts']==0):return None
  if isactive and not(c['sleighReady'] and c['stars']>0 and c['flakes']>0 and c['cap']):return None
  if not isactive and c['cap']:return None
  return q
 q=wait(lambda:day_state(beforeDay,beforeActive),25,'before_date_shape')
 count=rpc('/__driver/counts');need(count['login']>0 and count['user']>0 and count['subscribe']>0 and count['fixtureErrors']==0,'exact_fixture_login')
 def click_guard(q,isactive):
  c=q['calendar'];target=command('target');need(target,'calendar_content_target');old=c['burstCount'];start=c['mono']
  trusted_move_click(A,target)
  def click_state():
   v=snap();return v if any(u['trusted'] and u['kind']=='pointerup' and u['ptype']=='mouse' and u['time']>=start for u in v['inputs']) and (v['calendar']['burstCount']>old if isactive else True) else None
  v=wait(click_state,3,'trusted_click_burst')
  if not isactive:
   time.sleep(.35);v=snap();need(v['calendar']['burstCount']==old and not v['calendar']['bursts'],'off_burst')
  return wait(lambda:(lambda z:z if not z['calendar']['bursts'] else None)(snap()),2.4,'burst_cleanup')
 q=click_guard(q,beforeActive);c=q['calendar'];need(c['day']==beforeDay,'before_boundary')
 stage='calendar_hide';since=c['mono'];out('xdotool','windowminimize','--sync',A);activate(B)
 channel='B'
 def hidden():
  q=snap();state=native(A);return q if state['hidden'] and state['map']!='IsViewable' and active(B) and q['actualHidden'] and q['actualVisibility']=='hidden' and any(e['trusted'] and e['hidden'] and e['vis']=='hidden' and e['time']>=since for e in q['visibility']) else None
 q=wait(hidden,3,'real_hidden');c=q['calendar'];need(c['day']==beforeDay,'hidden_before_midnight')
 hidden_event=next(e for e in q['visibility'] if e['trusted'] and e['hidden'] and e['time']>=since)['time'];start=time.monotonic();first=c;samples=1
 stage='calendar_hidden_cross'
 while True:
  q=hidden();need(q and not any(e['trusted'] and not e['hidden'] and e['time']>hidden_event for e in q['visibility']),'hidden_continuity');c=q['calendar'];samples+=1
  need(c['day'] in (beforeDay,afterDay) and c['tz']==-480 and c['mono']>=first['mono'] and c['wall']>=first['wall'],'monotonic_dates')
  if c['day']==afterDay and c['mono']-first['mono']>=1700 and (time.monotonic()-start)*1000>=1700:break
  need(time.monotonic()-start<=115,'midnight_deadline');time.sleep(.25)
 need(abs((c['wall']-first['wall'])-(c['mono']-first['mono']))<=1000 and abs((c['mono']-first['mono'])-(time.monotonic()-start)*1000)<=1000,'native_elapsed')
 emit('CALENDAR_HIDDEN',{'case':case,'before':beforeDay,'after':afterDay,'trustedHidden':True,'nativeHidden':native(A),'hiddenSamples':samples,'hiddenWallMs':c['wall']-first['wall'],'hiddenMonotonicMs':c['mono']-first['mono'],'realElapsedMs':(time.monotonic()-start)*1000,'production':0})
 stage='calendar_restore';since=c['mono'];need(active(B),'native_role_B');out('xdotool','key','alt+Tab')
 start_restore=time.monotonic();restore_deadline=start_restore+3
 receipt_start_epoch_ms=time.time_ns()//1000000;receipt_window=(receipt_start_epoch_ms,receipt_start_epoch_ms+3000)
 observed=[];arrival_order=[];focus_log=[]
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
  last=collect_focus_rows()
  return last if last and last['focus'] and active(A) and native(A)['map']=='IsViewable' and not native(A)['hidden'] else None
 try:
  stage='native_alt_tab_capability'
  def genuine_target():
   return active(A) and native(A)['map']=='IsViewable' and not native(A)['hidden']
  wait(genuine_target,max(0,restore_deadline-time.monotonic()),'native_alt_tab_target_unestablished')
  emit('ALT_TAB_CAPABILITY',{'case':case,'established':True,'actual_A_active':True,'actual_A_viewable':True,'native_key_count':1,'elapsed_ms':round((time.monotonic()-start_restore)*1000,3),'diagnostic_only':True,'product_vote':0})
  stage='calendar_foreground_ready';focus_diag('after_native_activation')
  ready=wait(foreground_ready,max(0,restore_deadline-time.monotonic()),'actual_visible_restore')
  need(time.monotonic()<=restore_deadline,'actual_visible_restore');focus_diag('actual_foreground_ready');need(time.monotonic()<=restore_deadline,'actual_visible_restore');channel='A'
  stage='calendar_restored_snapshot'
  def calendar_restored():
   q=snap();return q if active(A) and native(A)['map']=='IsViewable' and not native(A)['hidden'] and q['focus'] and not q['actualHidden'] and q['actualVisibility']=='visible' and any(v['trusted'] and not v['hidden'] and v['vis']=='visible' and v['time']>=since for v in q['visibility']) else None
  q=wait(calendar_restored,max(0,restore_deadline-time.monotonic()),'actual_visible_restore')
  need(time.monotonic()<=restore_deadline,'actual_visible_restore')
  emit('RESTORE_DRIVER',{'sincePageMs':since,'elapsedWallMs':(time.monotonic()-start_restore)*1000,'foregroundObservation':ready,'arrivalOrder':arrival_order,'intermediate':observed,'nativeFocusAction':False,'nativeFocus':focus_log,'actualSample':True,'originalTotalDeadlineMs':3000})
 except Exception:
  if stage=='native_alt_tab_capability':emit('ALT_TAB_CAPABILITY',{'case':case,'established':False,'actual_A_active':None,'actual_A_viewable':None,'native_key_count':1,'elapsed_ms':round((time.monotonic()-start_restore)*1000,3),'diagnostic_only':True,'product_vote':0})
  emit('CALENDAR_RESTORE_DIAG',{'case':case,'failedStage':stage,'foregroundReports':len(observed),'trustedVisible':any(v['kind']=='foreground' and v.get('event')=='visibilitychange' and v.get('trusted') and not v['hidden'] for v in observed),'foregroundFocus':any(v['focus'] and not v['hidden'] for v in observed),'elapsedWallMs':(time.monotonic()-start_restore)*1000,'originalTotalDeadlineMs':3000})
  emit('RESTORE_DRIVER_FAIL',{'sincePageMs':since,'elapsedWallMs':(time.monotonic()-start_restore)*1000,'arrivalOrder':arrival_order,'intermediate':observed,'nativeFocusAction':False,'nativeFocus':focus_log,'actualSample':False,'originalTotalDeadlineMs':3000});raise
 finally:
  restore_deadline=None
 restorems=(time.monotonic()-start_restore)*1000
 q=wait(lambda:day_state(afterDay,afterActive),7,'after_date_shape')
 q=click_guard(q,afterActive);need(q['calendar']['day']==afterDay and rpc('/__driver/counts')['fixtureErrors']==0,'after_date')
 emit('CALENDAR_RESUME_PASS',{'case':case,'before':beforeDay,'after':afterDay,'beforeActive':beforeActive,'afterActive':afterActive,'trustedHidden':True,'trustedVisible':True,'actualX11':True,'naturalMidnight':True,'restoreMs':restorems,'nativeClicks':True,'syntheticCalendarOnly':True,'full_product_vote':0,'production':0})
 return 0

def resource_snapshot():
 # Container-local read-only counters. Never expose cgroup path or process identifiers.
 out={'memory_events':None,'memory_current':None,'memory_max':None,'pids_current':None,'pids_max':None,'pressure_us':None,'shm_total':None,'shm_available':None}
 def scalar(p):
  v=p.read_text().strip()
  if v=='max':return None
  need(re.fullmatch(r'[0-9]{1,19}',v) and int(v)<2**63,'counter');return int(v)
 try:
  lines=pathlib.Path('/proc/self/cgroup').read_text().splitlines();row=next(v for v in lines if v.startswith('0::/'));rel=row[4:]
  need(not any(x in ('.','..') for x in rel.split('/')),'cgroup_path')
  root=pathlib.Path('/sys/fs/cgroup')/rel
  events={}
  for line in (root/'memory.events').read_text().splitlines():
   k,v=line.split()
   if k in ('low','high','max','oom','oom_kill','oom_group_kill'):
    need(re.fullmatch(r'[0-9]{1,19}',v) and int(v)<2**63,'counter');events[k]=int(v)
  need({'low','high','max','oom','oom_kill'}<=set(events),'memory_events');out['memory_events']=events
  for k,p in [('memory_current','memory.current'),('memory_max','memory.max'),('pids_current','pids.current'),('pids_max','pids.max')]:
   try:out[k]=scalar(root/p)
   except Exception:pass
  try:
   pressure={}
   for line in (root/'memory.pressure').read_text().splitlines():
    m=re.fullmatch(r'(some|full) avg10=[0-9.]+ avg60=[0-9.]+ avg300=[0-9.]+ total=([0-9]{1,19})',line)
    need(m and int(m[2])<2**63,'pressure');pressure[m[1]]=int(m[2])
   need(set(pressure)=={'some','full'},'pressure');out['pressure_us']=pressure
  except Exception:pass
 except Exception:pass
 try:
  x=os.statvfs('/dev/shm');out['shm_total']=x.f_frsize*x.f_blocks;out['shm_available']=x.f_frsize*x.f_bavail
 except Exception:pass
 return out
def fatal_summary(raw,pid):
 # Closed signature classes from bounded existing Chromium stderr, no text/paths/PIDs returned.
 kinds=('fatal','check','dcheck','signal','other_crash')
 categories=('focus_visibility','x11_window','gpu_viz','network','mojo_ipc','renderer_blink','sequence_thread','shared_memory','memory','sandbox_zygote','unknown')
 roles=('browser_pid','other_pid','unknown_pid')
 counts={k:0 for k in kinds};cats={k:0 for k in categories};procs={k:0 for k in roles};first=None
 lines=raw[:1024*1024].decode('utf8','replace').splitlines();truncated=len(raw)>1024*1024 or len(lines)>4096
 for line in lines[:4096]:
  z=line.lower();m=re.search(r'\[(\d{1,10}):\d{1,10}:',line)
  if 'dcheck failed' in z:kind='dcheck'
  elif 'check failed' in z:kind='check'
  elif re.search(r'\bfatal(?:[: _-]| error)',z):kind='fatal'
  elif re.search(r'\bsigtrap\b|trace/breakpoint trap|fatal signal|received signal|segmentation fault',z):kind='signal'
  elif re.search(r'renderer.*crash|render process gone|crashpad.*crash',z):kind='other_crash'
  else:continue
  cat='unknown'
  for k,pat in [('focus_visibility',r'focus|visibility|activation'),('x11_window',r'x11|wayland|window_tree|\bxcb\b|window_manager'),('gpu_viz',r'\bgpu\b|\bviz\b|compositor'),('network',r'network_service|net::|network process|socket'),('mojo_ipc',r'mojo|\bipc\b'),('renderer_blink',r'renderer|blink|render_process'),('sequence_thread',r'sequence_checker|thread_checker|task_runner|message_loop|thread'),('shared_memory',r'shared.memory|/dev/shm|shmem'),('memory',r'out of memory|allocation|oom'),('sandbox_zygote',r'sandbox|zygote')]:
   if re.search(pat,z):cat=k;break
  role='unknown_pid' if m is None else 'browser_pid' if int(m[1])==pid else 'other_pid'
  counts[kind]+=1;cats[cat]+=1;procs[role]+=1
  if first is None:first={'kind':kind,'category':cat,'process':role}
 return {'kinds':counts,'categories':cats,'processes':procs,'first':first,'truncated':truncated}
def crash_post():
 before=host_handles.get('resource_before');after=resource_snapshot();delta={}
 for k in ('memory_events','pressure_us'):
  a=before.get(k) if before else None;b=after.get(k)
  delta[k]={v:b[v]-a[v] for v in sorted(a)} if isinstance(a,dict) and isinstance(b,dict) and set(a)==set(b) and all(b[v]>=a[v] for v in a) else None
 raw=b'';available=False
 try:
  path=work/'browser.log';need(path.is_file() and not path.is_symlink(),'host_log')
  with path.open('rb') as fd:raw=fd.read(1024*1024+1)
  available=True
 except Exception:pass
 p=host_handles.get('browser');fatal=fatal_summary(raw,p.pid if p else -1);rc=p.poll() if p else None
 emit('CH_CRASH_CLASS_POST',{'case':os.environ['DATE_CASE'],'browser_exit':rc if rc is None or -255<=rc<=255 else None,'stderr_available':available,'fatal':fatal,'resource_before':before,'resource_after':after,'counter_delta':delta,'post_original_gate':True,'pre_sigterm':True,'diagnostic_only':True,'product_vote':0})
def crash_selftest():
 x=fatal_summary(b'[123:7:1212:FATAL:private] Check failed: focus\n[456:8:1212:FATAL:private] GPU issue\nTrace/breakpoint trap\nunrelated\n',123)
 need(x['kinds']['check']==1 and x['kinds']['fatal']==1 and x['kinds']['signal']==1 and x['processes']['browser_pid']==1 and x['processes']['other_pid']==1 and x['processes']['unknown_pid']==1 and x['categories']['focus_visibility']==1 and x['categories']['gpu_viz']==1 and x['first']=={'kind':'check','category':'focus_visibility','process':'browser_pid'},'fatal_selftest')
 print('EZ_CH_CRASH_CLASS_SELFTEST closed_sig=1 no_raw=1')

def lifecycle_sample():
 # Called once after the original browser result, before any explicit process termination.
 def proc(p):
  if p is None:return {'state':'unknown','exit':None}
  rc=p.poll();return {'state':'running' if rc is None else 'exited','exit':rc if rc is None or -255<=rc<=255 else None}
 def host_count(name):
  try:
   v=subprocess.run(['pgrep','-x',name],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=2)
   if v.returncode==1:return 0
   if v.returncode!=0 or len(v.stdout)>1024:return None
   ids=v.stdout.splitlines();return len(ids) if len(ids)<=32 and all(re.fullmatch(r'[0-9]{1,10}',x) for x in ids) else None
  except Exception:return None
 def state(i):
  if not i:return {'exists':None,'map':None,'hidden':None,'active':None}
  try:
   probe=subprocess.run(['xwininfo','-id',i],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=2)
   if probe.returncode!=0:
    missing=bool(re.search(r'BadWindow|No such window',probe.stderr,re.I));return {'exists':False if missing else None,'map':None,'hidden':None,'active':None}
   need(len(probe.stdout)<65536,'host_xid_bound');n=native(i);return {'exists':True,'map':n['map'],'hidden':n['hidden'],'active':active(i)}
  except Exception:return {'exists':None,'map':None,'hidden':None,'active':None}
 counts={'crash':0,'oom':0,'x_disconnect':0,'unknown_lines':0};available=False;truncated=False
 try:
  path=work/'browser.log';need(path.is_file() and not path.is_symlink(),'host_log')
  with path.open('rb') as fd:raw=fd.read(1024*1024+1)
  truncated=len(raw)>1024*1024;available=True
  lines=raw[:1024*1024].decode('utf8','replace').splitlines();truncated=truncated or len(lines)>4096
  for line in lines[:4096]:
   if re.search(r'(?i)out of memory|oom.kill|oom killer|memory allocation failed',line):counts['oom']+=1
   elif re.search(r'(?i)x connection (?:lost|broken)|x server (?:lost|disconnected)|fatal io error.*x server',line):counts['x_disconnect']+=1
   elif re.search(r'(?i)renderer.*crash|render process gone|segmentation fault|fatal signal|crashpad.*crash',line):counts['crash']+=1
   elif line.strip():counts['unknown_lines']+=1
 except Exception:pass
 emit('HOST_LIFECYCLE_POST',{'case':os.environ['DATE_CASE'],'browser':proc(host_handles.get('browser')),'server':proc(host_handles.get('server')),'xvfb_count':host_count('Xvfb'),'openbox_count':host_count('openbox'),'A':state(host_handles.get('A')),'B':state(host_handles.get('B')),'browser_log_counts':counts,'browser_log_available':available,'browser_log_truncated':truncated,'post_original_gate':True,'pre_sigterm':True,'diagnostic_only':True,'product_vote':0})

if __name__=='__main__':
 if '--crash-selftest' in sys.argv:crash_selftest();sys.exit(0)
 rc=78
 try:rc=main()
 except Exception as e:emit('FAIL',{'stage':stage,'reason':str(e) if re.fullmatch(r'[a-z0-9_]{1,60}',str(e)) else type(e).__name__,'product_full_pass':0,'production':0})
 finally:
  if receipt_window is not None:
   try:
    start,end=receipt_window;delay=(end-time.time_ns()//1000000)/1000
    if delay>0:time.sleep(min(3,delay+.002))
    v=rpc('/__driver/receipt-window?start='+str(start)+'&end='+str(end));emit('CH_RECEIPT_WINDOW',{'case':os.environ['DATE_CASE'],'window_ms':3000,'counts':v,'diagnostic_only':True,'product_vote':0})
   except Exception:emit('CH_RECEIPT_WINDOW_UNAVAILABLE',{'case':os.environ['DATE_CASE'],'diagnostic_only':True,'product_vote':0})
  if receipt_window is not None:
   try:crash_post()
   except Exception:emit('CH_CRASH_CLASS_UNAVAILABLE',{'case':os.environ['DATE_CASE'],'diagnostic_only':True,'product_vote':0})
   try:lifecycle_sample()
   except Exception:emit('HOST_LIFECYCLE_UNAVAILABLE',{'case':os.environ['DATE_CASE'],'post_original_gate':True,'pre_sigterm':True,'diagnostic_only':True,'product_vote':0})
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
