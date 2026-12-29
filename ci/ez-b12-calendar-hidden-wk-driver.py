"""Ordinary exact-product background lane: real X11 input and passive same-origin observer."""
import os,subprocess,time,sys,pathlib,json,re,math,signal,urllib.request,urllib.error,tempfile
engine=os.environ['HARK_DOC_ENGINE'];theme=os.environ['ORDINARY_THEME']
assert engine in ('chromium','webkit') and theme in ('light','dark')
work=pathlib.Path('/hark-run/work');port=None;procs=[];stage='admit'
def need(v,msg):
 if not v:raise RuntimeError(msg)
def emit(k,v):print('EZ_ORDINARY_PRODUCT_'+k+' '+json.dumps({'engine':engine,'theme':theme,**v},separators=(',',':'),sort_keys=True),flush=True)
def out(*a,input=None):
 p=subprocess.run(a,input=input,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=5,check=True);need(len(p.stdout)<65536,'native_output');return p.stdout
def rpc(path,data=None):
 req=urllib.request.Request('http://127.0.0.1:'+str(port)+path,data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=5) as r:
  raw=r.read(8*1024*1024+1);need(r.status==200 and len(raw)<=8*1024*1024,'rpc');return json.loads(raw)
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
 id=rpc('/__driver/command',{'op':op})['id']
 def row():
  x=next((q for q in reports() if q.get('kind')=='command' and q.get('id')==id),None)
  if x:need('error' not in x,'observer_guard')
  return x
 v=wait(row,secs,'observer_deadline');return v.get('value')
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
 global port,stage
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
 A=wait(find_a,12,'product_native_window');need(A!=B,'native_two_windows');activate(A)
 stage='login_anatomy'
 q=wait(lambda:(lambda z:z if z and z['route']=='login' and z['login']['email'] and z['login']['password'] and z['login']['submit'] else None)(snap(True)),20,'login_anatomy')
 need(q['controlled'] and q['searchExact'],'product_fixture_control')
 q=set_view(A);need(command('attach') is True,'passive_attach_before_mount');q=snap()
 need(q['attached'] and q['mount'] is None and q['route']=='login','attach_before_mount')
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
 pass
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
 stage='calendar_restore';since=c['mono'];out('xdotool','windowmap','--sync',A);activate(A);need(active(A),'native_role_A')
 start_restore=time.monotonic()
 pass
 def restoration():
  q=snap();return q if active(A) and native(A)['map']=='IsViewable' and not native(A)['hidden'] and q['focus'] and not q['actualHidden'] and q['actualVisibility']=='visible' and any(e['trusted'] and not e['hidden'] and e['vis']=='visible' and e['time']>=since for e in q['visibility']) else None
 try:
  q=wait(restoration,max(0,3-(time.monotonic()-start_restore)),'actual_visible_restore')
  need(time.monotonic()-start_restore<=3,'actual_visible_restore')
 finally:
  pass
 restorems=(time.monotonic()-start_restore)*1000
 q=wait(lambda:day_state(afterDay,afterActive),7,'after_date_shape')
 q=click_guard(q,afterActive);need(q['calendar']['day']==afterDay and rpc('/__driver/counts')['fixtureErrors']==0,'after_date')
 emit('CALENDAR_RESUME_PASS',{'case':case,'before':beforeDay,'after':afterDay,'beforeActive':beforeActive,'afterActive':afterActive,'trustedHidden':True,'trustedVisible':True,'actualX11':True,'naturalMidnight':True,'restoreMs':restorems,'nativeClicks':True,'syntheticCalendarOnly':True,'full_product_vote':0,'production':0})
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
  emit('CLEANUP',{'all_processes_ended':all(p.poll() is not None for p in procs),'production':0})
 sys.exit(rc)
