"""Ordinary pinned browser visibility capability: loopback fixture and real X11 only."""
import http.server,json,os,re,subprocess,sys,tempfile,threading,time,signal
from pathlib import Path
engine=os.environ['HARK_DOC_ENGINE'];assert engine in ('chromium','webkit')
root=Path('/hark/ipc');assert root.is_dir() and not root.is_symlink()
records={'A':[],'B':[]};lock=threading.Lock()
seq=0
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def reply(self,code,body=b''):
  self.send_response(code);self.send_header('Content-Length',str(len(body)));self.send_header('Content-Type','text/html; charset=utf-8')
  self.send_header('Cache-Control','no-store')
  self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; object-src 'none'")
  self.end_headers()
  if body:self.wfile.write(body)
 def do_GET(self):
  if self.client_address[0]!='127.0.0.1':return self.reply(403)
  if self.path not in ('/A','/B'):return self.reply(404)
  key=self.path[-1]
  html="""<!doctype html><meta charset="utf-8"><title>EZ_NATIVE_WINDOW_KEY_CAPABILITY</title><h1>Ordinary window KEY</h1><script>
const report=(kind,e)=>{const row={kind,hidden:document.hidden,visibility:document.visibilityState,focus:document.hasFocus(),time:performance.now(),trusted:e?e.isTrusted:null,webdriver:navigator.webdriver===true};
const body=JSON.stringify(row);if(!navigator.sendBeacon('/report/KEY',body))fetch('/report/KEY',{method:'POST',body,keepalive:true}).catch(()=>{});};
document.addEventListener('visibilitychange',e=>report('event',e),{capture:true,passive:true});
report('initial',null);setInterval(()=>report('heartbeat',null),250);
</script>""".replace('KEY',key)
  self.reply(200,html.encode())
 def do_POST(self):
  if self.client_address[0]!='127.0.0.1' or self.path not in ('/report/A','/report/B'):return self.reply(403)
  try:
   n=int(self.headers['Content-Length']);assert 0<n<=1024
   row=json.loads(self.rfile.read(n))
   assert set(row)=={'kind','hidden','visibility','focus','time','trusted','webdriver'}
   assert row['kind'] in ('event','initial','heartbeat') and row['visibility'] in ('visible','hidden','prerender') and all(type(row[k]) is bool for k in ('hidden','focus','webdriver'))
   assert type(row['time']) in (int,float) and 0<=row['time']<=120000 and (type(row['trusted']) is bool if row['kind']=='event' else row['trusted'] is None)
   assert row['hidden']==(row['visibility']!='visible')
   with lock:
    a=records[self.path[-1]];assert len(a)<240
    a.append({'received':time.monotonic(),'row':row})
  except Exception:return self.reply(400)
  self.reply(204)
def emit(label,row):print('EZ_ORDINARY_WM_'+label+' '+json.dumps(row,separators=(',',':'),sort_keys=True),flush=True)
def native(op):
 global seq
 seq+=1
 req=root/'request.json';reply=root/'reply.json';tmp=root/'request.tmp'
 assert not req.exists() and not reply.exists() and not tmp.exists()
 with tmp.open('x') as f:json.dump({'seq':seq,'op':op},f)
 tmp.replace(req)
 if op=='quit':return None
 end=time.monotonic()+7.5
 while time.monotonic()<end:
  if reply.exists():
   assert not reply.is_symlink() and reply.stat().st_size<=8192
   d=json.loads(reply.read_text());reply.unlink()
   assert d['seq']==seq and d['ok']
   return d['native']
  time.sleep(.04)
 raise RuntimeError('native_deadline')
def latest(key):
 with lock:
  return records[key][-1] if records[key] else None
def events(key,start):
 with lock:return [r for r in records[key] if r['received']>=start and r['row']['kind']=='event']
def bounded(key):
 with lock:
  rr=records[key];return {'latest':rr[-1]['row'] if rr else None,'events':[r['row'] for r in rr if r['row']['kind']=='event'][-12:],'samples':len(rr)}
def start_browser(key,port,work):
 prof=work/('profile-'+key);prof.mkdir(mode=0o700)
 url=f'http://127.0.0.1:{port}/{key}'
 if engine=='chromium':
  # Retain existing isolated-container sandbox compatibility; no debugger,
  # automation, background-throttling/visibility emulation flags.
  argv=['/ms-playwright/chromium-1194/chrome-linux/chrome','--no-sandbox','--user-data-dir='+str(prof),'--no-first-run','--no-default-browser-check','--new-window',url]
 else:
  argv=['/ms-playwright/webkit-2215/pw_run.sh','--user-data-dir='+str(prof),url]
 assert Path(argv[0]).is_file()
 env=os.environ.copy();env['HOME']=str(prof);env['XDG_CACHE_HOME']=str(prof/'cache');env['XDG_CONFIG_HOME']=str(prof/'config');env['XDG_DATA_HOME']=str(prof/'data')
 env.pop('WEBKIT_EXECUTABLE',None);env.pop('WK_CHECKOUT_PATH',None)
 with (work/(key+'.log')).open('wb') as log:
  return subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=log,stderr=log,env=env,start_new_session=True)
def bind(key,p):
 end=time.monotonic()+15;found=False
 while time.monotonic()<end:
  assert p.poll() is None
  if not found:
   n=native('bind'+key);found=n['bound'+key]
  else:n=native('state')
  # A-only state cannot prove title while B is absent in helper? It provides
  # per-window titles independently even before unique=true.
  sample=latest(key)
  if found and n['title'+key] and sample and not sample['row']['webdriver']:
   return n
  time.sleep(.1)
 raise RuntimeError('ordinary_window_binding')
def stage(label,op,goal):
 start=time.monotonic()
 native(op)
 end=time.monotonic()+3
 qualified=False;n=None
 while time.monotonic()<end:
  n=native('state')
  a,b=latest('A'),latest('B')
  if a and b and not a['row']['webdriver'] and not b['row']['webdriver'] and goal(n,a,b,start):
   qualified=True;break
  time.sleep(.1)
 emit('VISIBILITY',{'engine':engine,'stage':label,'elapsed_ms':round((time.monotonic()-start)*1000),'native':n,'A':bounded('A'),'B':bounded('B'),'qualified':qualified})
 return qualified,start,n
def current_visible(x,start):return x['received']>=start and not x['row']['hidden'] and x['row']['visibility']=='visible'
def event_state(hidden,start):
 return any(r['row']['trusted'] and r['row']['hidden']==hidden and r['row']['visibility']==('hidden' if hidden else 'visible') for r in events('A',start))
def main():
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
 procs=[]
 with tempfile.TemporaryDirectory(prefix='ez-native-browser-',dir='/tmp') as td:
  work=Path(td)
  try:
   native('baseline')
   for key in ('A','B'):
    procs.append(start_browser(key,server.server_port,work));w=bind(key,procs[-1])
   assert w['unique'] and w['wm'] and w['titleA'] and w['titleB']
   emit('WINDOWS',{'engine':engine,'ordinary_direct':True,'no_automation_connection':True,'loopback_only':True,'unique':True,'titleA':True,'titleB':True,'differentialBinding':True})
   first,t1,n1=stage('first_front','frontA',lambda n,a,b,s:n['unique'] and n['wm'] and n['active']=='A' and n['A']['map']=='IsViewable' and not n['A']['hidden'] and current_visible(a,s))
   hidden,t2,n2=stage('minimized','minimizeA',lambda n,a,b,s:n['unique'] and n['wm'] and n['active']=='B' and n['A']['hidden'] and n['A']['map']!='IsViewable' and n['B']['map']=='IsViewable' and a['row']['hidden'] and a['row']['visibility']=='hidden' and event_state(True,s) and current_visible(b,s))
   restored,t3,n3=stage('restored','restoreA',lambda n,a,b,s:n['unique'] and n['wm'] and n['active']=='A' and n['A']['map']=='IsViewable' and not n['A']['hidden'] and current_visible(a,s) and event_state(False,s))
   order=event_state(True,t2) and event_state(False,t3) and t2<t3
   passed=first and hidden and restored and order
   emit('CAPABILITY',{'engine':engine,'ordinary_direct':True,'real_two_windows':True,'real_os_minimize_restore':bool(n2 and n3 and n2['unique'] and n3['unique'] and n2['A']['hidden'] and n2['A']['map']!='IsViewable' and n2['active']=='B' and not n3['A']['hidden'] and n3['A']['map']=='IsViewable' and n3['active']=='A'),'first':first,'hidden':hidden,'restored':restored,'trusted_event_order':order,'pass':passed,'product_pass':0,'site_access':0})
   return 0 if passed else 1
  finally:
   for proc in procs:
    try:os.killpg(proc.pid,signal.SIGTERM)
    except ProcessLookupError:pass
   for proc in procs:
    try:proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
     try:os.killpg(proc.pid,signal.SIGKILL)
     except ProcessLookupError:pass
     proc.wait(timeout=5)
   try:native('quit')
   except Exception:pass
   server.shutdown();server.server_close()
   emit('CLEANUP',{'browser_processes_ended':all(p.poll() is not None for p in procs),'loopback_closed':True,'product_pass':0})
if __name__=='__main__':
 try:sys.exit(main())
 except Exception as e:emit('FAIL',{'engine':engine,'error':type(e).__name__,'product_pass':0,'site_access':0});sys.exit(78)
