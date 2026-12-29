"""Sterile ordinary native window transport capability. No product/date vote."""
import os,sys,json,time,pathlib,subprocess,urllib.request,re,signal,threading,math
work=pathlib.Path('/hark-run/work');processes=[];observations=[];spy_errors=[];port=None;stage='start'
marker=re.compile(r'^EZ_B_ACK_1_R1_S([nboe]{2})_P([npore]{2})_I([u01]{2})_V([u01]{2})_E([nisto]{2})(?: - Chromium)?$')
closed={'POST_accepted','POST_rejected','B_projection_closed_error','B_projected_no_POST_receipt','SSE_not_acked_unresolved','B_received_projection_pending'}
def need(v,reason):
 if not v:raise RuntimeError(reason)
def parse_title(line):
 m=re.fullmatch(r'_NET_WM_NAME\(UTF8_STRING\) = "([^"]{1,120})"\s*',line)
 if not m:return None
 z=marker.fullmatch(m[1])
 if not z:return None
 return dict(zip(('sample','post','identity','visible','error'),z.groups()))
def category(trace,host):
 if trace['projection_accepted']>0:return 'POST_accepted'
 if trace['projection_rejected']>0:return 'POST_rejected'
 if not host:return 'SSE_not_acked_unresolved'
 x=host[-1]['row']
 if 'e' in x['sample']:return 'B_projection_closed_error'
 if 'o' in x['sample']:return 'B_projected_no_POST_receipt'
 return 'B_received_projection_pending'
def selftest():
 a=parse_title('_NET_WM_NAME(UTF8_STRING) = "EZ_B_ACK_1_R1_Son_Ppn_I1u_V0u_Enn - Chromium"')
 need(a and a['sample']=='on' and a['post']=='pn','title_positive');need(parse_title('_NET_WM_NAME(UTF8_STRING) = "other"') is None,'title_negative')
 tr={'projection_accepted':0,'projection_rejected':0};need(category(tr,[])=='SSE_not_acked_unresolved','category_unresolved');need(category(tr,[{'row':a}])=='B_projected_no_POST_receipt','category_projected')
 need(category(tr,[{'row':{**a,'sample':'en'}}])=='B_projection_closed_error','category_error');need(category(tr,[{'row':{**a,'sample':'nn'}}])=='B_received_projection_pending','category_pending');need(category({'projection_accepted':1,'projection_rejected':0},[])=='POST_accepted','category_ACCEPT');need(category({'projection_accepted':0,'projection_rejected':1},[])=='POST_rejected','category_REJECT')
 print('EZ_STERILE_HOST_SELFTEST pass=1')
def emit(kind,obj):print('EZ_STERILE_'+kind+' '+json.dumps(obj,sort_keys=True,separators=(',',':')),flush=True)
def out(*args,timeout=4):
 r=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,check=True,timeout=timeout);need(len(r.stdout)<65536,'native_output');return r.stdout
def start(args,name,env=None):
 with (work/name).open('wb') as f:p=subprocess.Popen(args,stdout=f,stderr=f,stdin=subprocess.DEVNULL,env=env,start_new_session=True)
 processes.append(p);return p
def rpc(path,data=None,limit=4):
 req=urllib.request.Request('http://127.0.0.1:'+str(port)+path,data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=limit) as r:
  raw=r.read(1048577);need(r.status==200 and len(raw)<=1048576,'rpc');return json.loads(raw)
def wait(fn,secs,reason,interval=.1):
 end=time.monotonic()+secs
 while time.monotonic()<end:
  v=fn()
  if v:need(time.monotonic()<=end,reason);return v
  time.sleep(interval)
 raise RuntimeError(reason)
def windows():
 x={}
 for line in out('wmctrl','-lp').splitlines():
  a=line.split(None,4)
  if len(a)==5 and re.fullmatch(r'0x[0-9a-fA-F]+',a[0]):x[a[0]]=a[4]
 return x
def active(i,timeout=4):
 m=re.search(r'window id # (0x[0-9a-fA-F]+)',out('xprop','-root','_NET_ACTIVE_WINDOW',timeout=timeout));return bool(m and int(m[1],16)==int(i,16))
def native(i,timeout=4):
 p=out('xprop','-id',i,'_NET_WM_STATE',timeout=timeout);r=out('xwininfo','-id',i,timeout=timeout);m=re.search(r'Map State:\s*(IsViewable|IsUnviewable|IsUnMapped)',r);need(m,'map')
 return {'hidden':'_NET_WM_STATE_HIDDEN' in p,'map':m[1]}
def activate(i):out('xdotool','windowactivate','--sync',i)
def center(i):
 q=out('xwininfo','-id',i)
 def k(f):m=re.search(f+r':\s*(-?\d+)',q);need(m,'geometry');return int(m[1])
 return (k('Absolute upper-left X')+k('Width')//2,k('Absolute upper-left Y')+k('Height')//2)
def status():return rpc('/driver/status')
def event(rows,kind):return next((r for r in rows if r['kind']==kind),None)
def spy(B):
 p=subprocess.Popen(['stdbuf','-oL','-eL','xprop','-spy','-id',B,'_NET_WM_NAME'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1,start_new_session=True);processes.append(p)
 def read():
  try:
   for line in p.stdout:
    row=parse_title(line)
    if row and len(observations)<64:observations.append({'at':time.monotonic(),'row':row})
  except Exception:spy_errors.append('spy_read')
 t=threading.Thread(target=read,daemon=True);t.start();return p,t
def main():
 global stage,port
 stage='server';p=start(['/hark/node','/hark-run/control/server.cjs'],'server.log')
 def getport():
  f=work/'port';return int(f.read_text()) if f.exists() and p.poll() is None else None
 port=wait(getport,10,'server_ready');need(1<=port<=65535,'port')
 prof=pathlib.Path('/tmp/ez-sterile-profile');prof.mkdir(mode=0o700)
 env=dict(os.environ,HOME=str(prof),XDG_CONFIG_HOME=str(prof/'config'),XDG_CACHE_HOME=str(prof/'cache'),XDG_DATA_HOME=str(prof/'data'),GTK_THEME='Adwaita')
 env.pop('WEBKIT_EXECUTABLE',None);env.pop('WK_CHECKOUT_PATH',None)
 base='http://127.0.0.1:'+str(port)
 stage='native_B';before=set(windows());chrome=start(['/ms-playwright/chromium-1194/chrome-linux/chrome','--no-sandbox','--user-data-dir='+str(prof),'--no-first-run','--no-default-browser-check','--new-window',base+'/b'],'browser.log',env)
 need(wait(lambda:event(status()['events'],'ready'),20,'observer_ready'),'observer_ready')
 def find_b():
  ii=[i for i,t in windows().items() if i not in before and 'EZ_STERILE_B' in t];return ii[0] if len(ii)==1 else None
 B=wait(find_b,10,'B_XID');activate(B);need(active(B),'B_active');sp,th=spy(B);x,y=center(B);old=set(windows());out('xdotool','mousemove','--sync',str(x),str(y));out('xdotool','keydown','Shift_L')
 try:out('xdotool','click','1')
 finally:out('xdotool','keyup','Shift_L')
 stage='native_A';o=wait(lambda:event(status()['events'],'opened'),5,'native_open');need(o['trusted'] and o['shift'] and o['opened'],'trusted_shift')
 def find_a():
  z=windows();ii=[i for i,t in z.items() if i not in old and 'EZ_STERILE_A' in t];return ii[0] if len(ii)==1 else None
 A=wait(find_a,12,'A_XID');need(A!=B,'two_independent_windows')
 activate(B);need(active(B),'observer_active_attach')
 q=wait(lambda:event(status()['events'],'attached'),10,'actual_A_attach');need(q['same'] and q['count']==1,'A_document_identity')
 activate(A);need(active(A) and native(A)['map']=='IsViewable','A_active')
 def initial_visible():
  rows=[e for e in status()['events'] if e['kind']=='A_event'];last=rows[-1] if rows else None
  return last if last and last['trusted'] and last['focus'] and not last['hidden'] and last['visibility']=='visible' else None
 wait(initial_visible,3,'initial_actual_focus')
 stage='native_hide';out('xdotool','windowminimize','--sync',A);activate(B)
 def hidden():
  z=status();q=native(A)
  a=next((e for e in reversed(z['events']) if e['kind']=='A_event' and e['event']=='visibilitychange' and e['trusted'] and e['hidden'] and e['visibility']=='hidden'),None)
  b=next((e for e in reversed(z['events']) if e['kind']=='B_event' and e['event']=='visibilitychange' and e['trusted'] and e['hidden'] and e['visibility']=='hidden'),None)
  return (z,a,b) if q['hidden'] and q['map']!='IsViewable' and active(B) and a and b else None
 z,a,b=wait(hidden,3,'actual_hidden');hold=time.monotonic();samples=0
 while time.monotonic()-hold<1.7:
  v=hidden();need(v and not any(e['kind'] in ('A_event','B_event') and e['event']=='visibilitychange' and e['trusted'] and not e['hidden'] and e['time']>=min(a['time'],b['time']) for e in v[0]['events']),'hidden_continuity')
  samples+=1;time.sleep(.1)
 holdms=(time.monotonic()-hold)*1000;need(holdms>=1700 and samples>=2,'hidden_elapsed')
 stage='issued';transition=time.monotonic();cmd=rpc('/driver/command',{'op':'ring'});need(cmd=={'id':1},'single_command')
 stage='restore';out('xdotool','windowmap','--sync',A);activate(A);need(active(A),'native_activation');restore=time.monotonic();deadline=restore+3
 last=None;primary=None
 while time.monotonic()<deadline:
  remaining=deadline-time.monotonic()
  if remaining<=.02:break
  try:z=rpc('/driver/status',limit=min(remaining,1))
  except Exception:break
  if time.monotonic()>deadline:break
  last=z
  rows=sorted([e for e in z['events'] if e['kind'] in ('A_event','A_sample')],key=lambda x:x['seq'])
  if not rows:continue
  visible=next((e for e in reversed(rows) if e['kind']=='A_event' and e['event']=='visibilitychange' and e['trusted'] and not e['hidden'] and e['visibility']=='visible' and e['time']>=a['time']),None)
  if primary is None and visible:
   post=[r for r in rows if r['seq']>=visible['seq']];tail=post[-1]
   ordered=[r['seq'] for r in post]==list(range(visible['seq'],tail['seq']+1)) and all(q['time']<=w['time'] for q,w in zip(post,post[1:]))
   linked=(tail['kind']=='A_sample' and tail['visibleSeq']==visible['seq'] and tail['visibleTime']==visible['time']) or (tail['kind']=='A_event' and tail['trusted'] and tail['event'] in ('focus','visibilitychange'))
   if ordered and linked and tail['focus'] and not tail['hidden'] and tail['visibility']=='visible':
    try:
     rem=deadline-time.monotonic();q=native(A,min(rem,.5));rem=deadline-time.monotonic();ok=active(A,min(rem,.5))
     if time.monotonic()<=deadline and ok and q['map']=='IsViewable' and not q['hidden']:primary=(time.monotonic()-restore)*1000
    except Exception:pass
  time.sleep(min(.075,max(0,deadline-time.monotonic())))
 # Snapshot only already-collected data, never late poll.
 host=[o for o in observations if transition<=o['at']<=deadline];need(last is not None,'no_server_status')
 tr=last['trace'];need(tr['issued']==1 and tr['stream_present'] and type(tr['write_return'])is bool,'issued_trace')
 k=category(tr,host);need(k in closed,'category')
 ring=last['projections'];need(len(ring)<=2 and len({r['sample'] for r in ring})==len(ring),'projection_bound')
 emit('TRANSPORT',{'native_hidden':True,'hidden_wall_ms':round(holdms,3),'hidden_samples':samples,'native_activation':True,'window_deadline_ms':3000,'primary_real_visible_focus':primary is not None,'primary_elapsed_ms':round(primary,3) if primary is not None else None,'server_trace':tr,'B_title_ack_count':len(host),'B_title_last':host[-1]['row'] if host else None,'B_title_last_elapsed_ms':round((host[-1]['at']-restore)*1000,3) if host else None,'B_ring_projections':[{key:r[key] for key in ('sample','documentSame','ringFull','ringCount','hiddenAnchor','trustedVisibleAfterHidden','actualHidden','actualVisibility','actualFocus')} for r in ring],'category':k,'no_late_poll':True,'product_vote':0,'production':0})
 need(not spy_errors and sp.poll() is None and host,'host_ack_capability_incomplete')
 emit('CAPABILITY_OBSERVED',{'native_two_XID':True,'trusted_shift':True,'native_hidden':True,'actual_B_host_ack':True,'server_trace':True,'primary_gate_observed':primary is not None,'diagnostic_only':1,'no_product_vote':1,'production':0})
 return 0
if __name__=='__main__':
 if '--selftest' in sys.argv:selftest();sys.exit(0)
 rc=78
 try:rc=main()
 except Exception as e:emit('BLOCK',{'stage':stage,'reason':str(e) if re.fullmatch(r'[a-z0-9_]{1,60}',str(e)) else type(e).__name__,'product_vote':0,'production':0})
 finally:
  for p in reversed(processes):
   try:os.killpg(p.pid,signal.SIGTERM)
   except ProcessLookupError:pass
  for p in reversed(processes):
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    p.wait(timeout=5)
  emit('CLEANUP',{'all_processes_ended':all(p.poll() is not None for p in processes),'production':0})
 sys.exit(rc)
