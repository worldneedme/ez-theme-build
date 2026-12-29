"""Review-only ordinary WK cold driver. No browser automation connection or product state injection."""
import json,os,pathlib,signal,subprocess,time,urllib.request
WORK=pathlib.Path('/hark-run/work')
ENGINE='/ms-playwright/webkit-2215/pw_run.sh'
procs=[]
port=None
def need(x,label):
 if not x:raise RuntimeError(label)
def out(*args,input=None):
 return subprocess.check_output(args,input=input,stderr=subprocess.DEVNULL,text=True).strip()
def rpc(path,data=None):
 req=urllib.request.Request('http://127.0.0.1:'+str(port)+path,data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json'} if data is not None else {},method='GET' if data is None else 'POST')
 with urllib.request.urlopen(req,timeout=2) as r:return json.load(r)
def wait(fn,seconds,label):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  q=fn()
  if q:return q
  time.sleep(.05)
 raise RuntimeError(label)
def windows():
 rows=out('wmctrl','-l').splitlines()
 return {str(int(x.split()[0],16)):x for x in rows if len(x.split())>=4}
def active(i):return out('xdotool','getactivewindow')==str(i)
def activate(i):out('xdotool','windowactivate','--sync',str(i));need(active(i),'native_focus')
def rect(i):
 q={}
 for l in out('xdotool','getwindowgeometry','--shell',str(i)).splitlines():
  if '=' in l:
   k,v=l.split('=',1)
   if k in ('X','Y','WIDTH','HEIGHT'):q[k]=int(v)
 need(set(q)=={'X','Y','WIDTH','HEIGHT'},'window_geometry')
 return q
def click(x,y,shift=False):
 if shift:out('xdotool','keydown','Shift_L')
 try:out('xdotool','mousemove','--sync',str(round(x)),str(round(y)));out('xdotool','click','1')
 finally:
  if shift:out('xdotool','keyup','Shift_L')
def click_center(i,shift=False):
 q=rect(i);click(q['X']+q['WIDTH']/2,q['Y']+q['HEIGHT']/2,shift)
def click_box(i,q,box):
 need(active(i) and box and box[2]>0 and box[3]>0,'native_input')
 w=rect(i);click(w['X']+box[0]+box[2]/2,w['Y']+w['HEIGHT']-q['viewport'][1]+box[1]+box[3]/2)
def start(argv,label,env=None):
 f=(WORK/(label+'.log')).open('xb')
 try:p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=f,stderr=f,env=env,start_new_session=True)
 finally:f.close()
 procs.append(p);return p
def close(p):
 try:os.killpg(p.pid,signal.SIGTERM)
 except ProcessLookupError:pass
 try:p.wait(5)
 except subprocess.TimeoutExpired:
  try:os.killpg(p.pid,signal.SIGKILL)
  except ProcessLookupError:pass
  p.wait(5)
 try:os.killpg(p.pid,signal.SIGKILL)
 except ProcessLookupError:pass
 need(p.poll() is not None,'process_cleanup')
def browser(label,url,reduced=False):
 profile=pathlib.Path('/tmp')/('ez-cold-review-'+label);profile.mkdir(mode=0o700)
 cfg=profile/'config'/'gtk-3.0';cfg.mkdir(parents=True,mode=0o700)
 # Native GTK preference, not a browser API override. Actual media query is required by sterile observer.
 (cfg/'settings.ini').write_text('[Settings]\ngtk-enable-animations='+('false' if reduced else 'true')+'\n')
 env=dict(os.environ,HOME=str(profile),XDG_CONFIG_HOME=str(profile/'config'),XDG_CACHE_HOME=str(profile/'cache'),XDG_DATA_HOME=str(profile/'data'),TZ='Asia/Shanghai',LANG='zh_CN.UTF-8',LC_ALL='zh_CN.UTF-8',LANGUAGE='zh_CN:zh',GTK_THEME='Adwaita')
 env.pop('WEBKIT_EXECUTABLE',None);env.pop('WK_CHECKOUT_PATH',None)
 before=set(windows());p=start([ENGINE,'--user-data-dir='+str(profile),url],label,env)
 i=wait(lambda:next(iter(set(windows())-before)) if len(set(windows())-before)==1 else None,15,'native_window')
 return p,i
def reports():return rpc('/__driver/reports')
def last(kind,predicate=lambda x:True):return next((x for x in reversed(reports()) if x.get('kind')==kind and predicate(x)),None)
def resize(i,getter,target):
 for _ in range(6):
  q=getter();v=q['viewport'];need(v[2]==1,'viewport_dpr')
  if v[:2]==target:return q
  r=rect(i);out('xdotool','windowsize','--sync',str(i),str(r['WIDTH']+target[0]-v[0]),str(r['HEIGHT']+target[1]-v[1]));time.sleep(.2)
 raise RuntimeError('viewport')
def sterile(base,mode):
 p,i=browser('sterile-'+mode,base+'/__sterile?mode='+mode,mode=='global')
 try:
  activate(i)
  getter=lambda:wait(lambda:last('sterile-view',lambda q:q.get('mode')==mode),5,'sterile_view')
  target=[320,700] if mode=='global' else [1440,900];q=resize(i,getter,target)
  need(q['language']=='zh-CN' and q['timezone']=='Asia/Shanghai' and q['reduced']==(mode=='global') and not q['webdriver'],'sterile_native_profile')
  click_center(i)
  r=wait(lambda:next((x for x in rpc('/__driver/sterile-state') if x['mode']==mode),None),5,'sterile_no_sample')
  need(r['pass'],'sterile_original_gate')
 finally:close(p)
def command(op):
 q=rpc('/__driver/command',{'op':op,'role':'B','diag':False})
 row=wait(lambda:last('command',lambda v:v.get('id')==q['id']),4,'observer_transport')
 need(not row.get('error'),'observer_guard');return row['value']
def snap():
 q=command('snapshot');need(q.get('same') and q.get('originMatch') and q.get('openerMatch') and not q.get('webdriver'),'same_origin');return q
def target_ready(q,route):
 return q.get('route')==route and q.get('viewport')==[1440,900,1] and q.get('focus') and not q.get('hidden') and q.get('visibility')=='visible' and q.get('language')=='zh-CN' and q.get('timezone')=='Asia/Shanghai' and not q.get('reduced') and not q.get('dark') and q.get('controlled')
def product(base):
 p,B=browser('product',base+'/__observer')
 try:
  ready=wait(lambda:last('ready'),20,'observer_ready');need(ready['worker'] and ready['controlled'] and not ready['webdriver'],'fixture_worker')
  activate(B);before=set(windows());click_center(B,True)
  op=wait(lambda:last('open'),5,'trusted_open');need(op['trusted'] and op['opened'] and op['shift'] and op['normalOpener'],'trusted_open')
  A=wait(lambda:next(iter(set(windows())-before)) if len(set(windows())-before)==1 else None,12,'entry_window')
  need(A!=B,'entry_independent');activate(A)
  q=resize(A,snap,[1440,900]);need(target_ready(q,'entry') and active(A),'entry_native_profile')
  state=rpc('/__driver/cold-state');need(not state['firstArmed'] and all(state[k]==0 for k in ('productAttempts','productFiles','productApi','productNavigation')),'cold_ledger')
  need(rpc('/__driver/arm',{})['armed'],'cold_first_nav')
  click_box(A,q,q['entry'])
  def login():
   v=snap();return v if target_ready(v,'login') and v['searchExact'] and all(v['login'][k] for k in ('email','password','submit')) else None
  q=wait(login,20,'login_first_route')
  need(active(A) and rpc('/__driver/cold-state')['productNavigation']==1,'first_nav_native')
  credentials=rpc('/__driver/login')
  need(set(credentials)=={'email','password'},'synthetic_fixture')
  for field in ('email','password'):
   q=snap();click_box(A,q,q['login'][field]);need(snap()['login']['active']==field,'trusted_login_focus')
   out('xdotool','key','ctrl+a');out('xdotool','type','--clearmodifiers','--file','-',input=credentials[field])
  del credentials
  q=snap();need(q['route']=='login' and target_ready(q,'login') and command('attach') is True,'route_prearm')
  # No browser snapshot/command/extra CPU in target after trusted submit; server-only result wait.
  click_box(A,q,q['login']['submit'])
  result=wait(lambda:rpc('/__driver/cold-state').get('cold'),63,'route_event_missing')
  count=rpc('/__driver/counts');state=rpc('/__driver/cold-state')
  need(count['login']==1 and count['fixtureErrors']==0 and count['rejected']==0 and state['productNavigation']==1 and state['productAttempts']==0,'fixture_exact')
  print('EZ_ORDINARY_COLD_DIAGNOSTIC '+json.dumps({'result':result,'fixture':{k:count[k] for k in ('login','user','subscribe','fixtureErrors','rejected')},'first_product_navigation':1,'diagnostic_vote':0,'strict_vote':0,'production':0},separators=(',',':')),flush=True)
  need(result.get('available') is True,'diagnostic_unavailable')
 finally:close(p)
def main():
 global port
 need(os.environ.get('GITHUB_ACTIONS')=='true','actions_only')
 need('zh_cn.utf8' in out('locale','-a').lower().replace('-',''),'locale_unavailable')
 server=start(['/hark/node','/hark-run/control/server.cjs'],'server')
 port=wait(lambda:int((WORK/'port').read_text()) if (WORK/'port').exists() and server.poll() is None else None,10,'loopback_server')
 need(1<=port<=65535,'port')
 base='http://127.0.0.1:'+str(port)
 sterile(base,'global');sterile(base,'profile');product(base)
if __name__=='__main__':
 try:main()
 except Exception as e:
  allowed={'actions_only','locale_unavailable','native_window','sterile_view','sterile_native_profile','sterile_no_sample','sterile_original_gate','viewport','viewport_dpr','native_focus','entry_native_profile','cold_ledger','cold_first_nav','login_first_route','first_nav_native','route_prearm','route_event_missing','fixture_exact','observer_ready','fixture_worker','trusted_open','entry_window','entry_independent','observer_transport','observer_guard','same_origin','native_input','trusted_login_focus','synthetic_fixture','loopback_server','port','window_geometry','process_cleanup','diagnostic_unavailable'}
  print('EZ_ORDINARY_COLD_UNAVAILABLE reason='+(str(e) if str(e) in allowed else 'other')+' diagnostic_vote=0 strict_vote=0 production=0',flush=True);raise SystemExit(78)
 finally:
  clean=True
  for proc in reversed(procs):
   try:close(proc)
   except Exception:clean=False
  print('EZ_ORDINARY_COLD_CLEANUP all_processes_ended='+str(int(clean))+' diagnostic_vote=0 production=0',flush=True)
  if not clean:raise SystemExit(78)
