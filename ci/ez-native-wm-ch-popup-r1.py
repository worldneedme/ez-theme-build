"""Independent ordinary Chromium window capability only; no site, source or credentials."""
import http.server,json,os,re,subprocess,sys,tempfile,threading,time,signal,math
from pathlib import Path
mode=os.environ['CAP_WINDOW_MODE'];assert mode in ('independent','popup','normal_opener')
records={'A':[],'B':[]};invalid=0;lock=threading.Lock();deadline=None;stage='admit';procs=[]
def need(v,msg):
 if not v:raise RuntimeError(msg)
def emit(k,v):print('EZ_CH_POPUP_CAP_'+k+' '+json.dumps({'mode':mode,**v},separators=(',',':'),sort_keys=True),flush=True)
html="""<!doctype html><meta charset="utf-8"><title>EZ_CAP_WINDOW_ROLE</title><style>html,body{margin:0;height:100%;font:24px sans-serif}#hit{position:fixed;inset:0;display:grid;place-items:center;background:#eee;color:#222;border:0;font:inherit}</style><button id="hit" type="button">Local inert window ROLE</button><script>
'use strict';
const role='ROLE',mode='MODE';let child=null,seq=0,opened=false;
const basic=()=>({hidden:document.hidden,visibility:document.visibilityState,focus:document.hasFocus(),time:performance.now(),viewport:[innerWidth,innerHeight,devicePixelRatio],webdriver:navigator.webdriver===true});
function relation(){
 try{
  if(role==='A'){const w=window.opener;return {opener:!!w,linked:!!w&&!w.closed&&w.location.origin===location.origin&&w.location.pathname==='/B'};}
  if(child&&!child.closed&&child.location.origin===location.origin&&child.location.pathname==='/A'&&child.opener===window)return {opener:false,linked:true,childHidden:child.document.hidden,childVisibility:child.document.visibilityState,childFocus:child.document.hasFocus(),childTime:child.performance.now()};
 }catch(e){}
 return {opener:false,linked:false};
}
function report(kind,event=null,extra={}){
 const row={kind,seq:++seq,...basic(),trusted:event?event.isTrusted:null,...relation(),...extra};
 const raw=JSON.stringify(row);if(!navigator.sendBeacon('/report/'+role,raw))fetch('/report/'+role,{method:'POST',body:raw,keepalive:true}).catch(()=>{});
}
document.addEventListener('visibilitychange',e=>report('visibility',e),{capture:true,passive:true});
window.addEventListener('focus',e=>{if(e.target===window||e.target===document)report('focus',e);},{capture:true,passive:true});
window.addEventListener('blur',e=>{if(e.target===window||e.target===document)report('blur',e);},{capture:true,passive:true});
document.getElementById('hit').addEventListener('click',e=>{
 if(!e.isTrusted||e.button!==0||e.ctrlKey||e.altKey||e.metaKey)return;
 report('click',e,{shift:e.shiftKey});
 if(role!=='B'||mode==='independent'||opened)return;
 if(e.shiftKey!==(mode==='normal_opener'))return;
 opened=true;
 child=mode==='popup'?window.open('/A','ez_cap_linked_A','popup,width=1440,height=900,left=50,top=40'):window.open('/A','ez_cap_linked_A');
 report('open',e,{shift:e.shiftKey,opened:!!child});
});
report('initial');setInterval(()=>report('heartbeat'),100);
</script>"""
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def reply(self,code,body=b''):
  self.send_response(code);self.send_header('Content-Length',str(len(body)));self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Cache-Control','no-store')
  self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; object-src 'none'")
  self.end_headers()
  if body:self.wfile.write(body)
 def do_GET(self):
  if self.client_address[0]!='127.0.0.1':return self.reply(403)
  if self.path not in ('/A','/B'):return self.reply(404)
  return self.reply(200,html.replace('ROLE',self.path[-1]).replace('MODE',mode).encode())
 def do_POST(self):
  global invalid
  if self.client_address[0]!='127.0.0.1' or self.path not in ('/report/A','/report/B'):return self.reply(403)
  try:
   n=int(self.headers['Content-Length']);assert 0<n<=2048
   row=json.loads(self.rfile.read(n));role=self.path[-1]
   mandatory={'kind','seq','hidden','visibility','focus','time','viewport','webdriver','trusted','opener','linked'}
   optional=set()
   if row['kind'] in ('click','open'):optional.add('shift')
   if row['kind']=='open':optional.add('opened')
   if role=='B' and row['linked']:optional|={'childHidden','childVisibility','childFocus','childTime'}
   assert set(row)==mandatory|optional and row['kind'] in ('initial','heartbeat','visibility','focus','blur','click','open')
   assert type(row['seq']) is int and 1<=row['seq']<=800 and all(type(row[k]) is bool for k in ('hidden','focus','webdriver','opener','linked'))
   assert row['visibility'] in ('hidden','visible') and row['hidden']==(row['visibility']=='hidden') and type(row['time']) in (int,float) and math.isfinite(row['time']) and 0<=row['time']<=120000
   assert len(row['viewport'])==3 and all(type(v) in (int,float) and math.isfinite(v) and 0<v<=4000 for v in row['viewport'])
   assert row['trusted'] is None if row['kind'] in ('initial','heartbeat') else type(row['trusted']) is bool
   if 'shift' in row:assert type(row['shift']) is bool
   if 'opened' in row:assert role=='B' and type(row['opened']) is bool
   if 'childTime' in row:assert isinstance(row['childTime'],(float,int)) and math.isfinite(row['childTime']) and all(type(row[k]) is bool for k in ('childHidden','childFocus')) and row['childVisibility'] in ('hidden','visible') and row['childHidden']==(row['childVisibility']=='hidden')
   with lock:
    a=records[role];assert len(a)<800 and not any(v['row']['seq']==row['seq'] for v in a);a.append({'received':time.monotonic(),'row':row})
  except Exception:
   with lock:invalid+=1
   return self.reply(400)
  return self.reply(204)
def out(*a):
 timeout=5
 if deadline is not None:timeout=min(timeout,deadline-time.monotonic());need(timeout>0,'restore_deadline')
 p=subprocess.run(a,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=timeout,check=True)
 need(len(p.stdout)<=65536 and (deadline is None or time.monotonic()<=deadline),'native_or_restore_deadline');return p.stdout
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

def windows():
 result={}
 for l in out('wmctrl','-lp').splitlines():
  v=l.split(None,4)
  if len(v)==5 and re.fullmatch(r'0x[0-9a-fA-F]+',v[0]):result[v[0]]=v[4]
 return result
def active(i):
 x=re.search(r'window id # (0x[0-9a-fA-F]+)',out('xprop','-root','_NET_ACTIVE_WINDOW'));return bool(x and int(x[1],16)==int(i,16))
def native(i):
 w=out('xprop','-id',i,'_NET_WM_STATE');s=out('xwininfo','-id',i);m=re.search(r'Map State:\s*(IsViewable|IsUnviewable|IsUnMapped)',s);need(m,'native_map')
 return {'hidden':'_NET_WM_STATE_HIDDEN' in w,'map':m[1]}
def activate(i):out('xdotool','windowactivate','--sync',i)
def geometry(i):
 s=out('xwininfo','-id',i)
 def f(k):
  x=re.search(k+r':\s*(-?\d+)',s);need(x,'native_geometry');return int(x[1])
 return [f(k) for k in ('Absolute upper-left X','Absolute upper-left Y','Width','Height')]
def rowset(k):
 with lock:
  r=list(records[k]);bad=invalid
 need(bad==0,'fixture_record_invalid');return sorted(r,key=lambda v:v['row']['seq'])
def latest(k):
 r=rowset(k);return r[-1] if r else None
def events(k,kind,since):
 return [x for x in rowset(k) if x['received']>=since and x['row']['kind']==kind and x['row']['trusted'] is True]
def wait(fn,secs,msg):
 end=time.monotonic()+secs
 while time.monotonic()<end:
  v=fn()
  if v is not None and v is not False:
   need(time.monotonic()<=end and (deadline is None or time.monotonic()<=deadline),msg);return v
  time.sleep(.05)
 raise RuntimeError(msg)
def start_browser(role,port,work):
 p=work/('profile-'+role);p.mkdir(mode=0o700);browser='/ms-playwright/chromium-1194/chrome-linux/chrome'
 need(Path(browser).is_file(),'browser_binary')
 args=[browser,'--no-sandbox','--user-data-dir='+str(p),'--no-first-run','--no-default-browser-check','--new-window',f'http://127.0.0.1:{port}/{role}']
 env=dict(os.environ,HOME=str(p),XDG_CONFIG_HOME=str(p/'config'),XDG_CACHE_HOME=str(p/'cache'),XDG_DATA_HOME=str(p/'data'))
 with (work/(role+'.log')).open('wb') as f:proc=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=f,stderr=f,env=env,start_new_session=True)
 procs.append(proc);return proc
def bind(role,baseline):
 def check():
  ws=windows();new=set(ws)-baseline
  if len(new)!=1:return None
  i=next(iter(new));v=latest(role)
  return i if 'EZ_CAP_WINDOW_'+role in ws[i] and v and not v['row']['webdriver'] else None
 return wait(check,12,'independent_xid_'+role)
def resize(i,role):
 activate(i);need(active(i),'native_activate')
 for _ in range(6):
  r=latest(role)['row'];v=r['viewport'];need(v[2]==1,'dpr')
  if v[:2]==[1440,900]:return
  _,_,w,h=geometry(i);out('xdotool','windowsize','--sync',i,str(w+1440-v[0]),str(h+900-v[1]));time.sleep(.25)
 raise RuntimeError('viewport')
def click_inert(i,shift=False):
 need(active(i),'native_click_active');x,y,w,h=geometry(i)
 out('xdotool','mousemove','--sync',str(round(x+w/2)),str(round(y+h/2)))
 if shift:
  out('xdotool','keydown','Shift_L')
  try:out('xdotool','click','1')
  finally:out('xdotool','keyup','Shift_L')
 else:out('xdotool','click','1')
def view_focus(role,i):
 x=latest(role);return bool(x and not x['row']['webdriver'] and x['row']['viewport']==[1440,900,1] and x['row']['visibility']=='visible' and not x['row']['hidden'] and x['row']['focus'] and active(i))
def focused_x(A,B,tag):
 v=classify_focus(A,B);emit('XFOCUS',{'stage':tag,**v});return v
def stream_integrity(k):
 rr=rowset(k);seqs=[v['row']['seq'] for v in rr];times=[v['row']['time'] for v in rr];return bool(seqs and seqs==list(range(1,seqs[-1]+1)) and all(a<=b for a,b in zip(times,times[1:])))
def samples_since(k,t):
 with lock:rr=[x for x in records[k] if x['received']>=t]
 arrival=[x['row']['seq'] for x in rr];rr.sort(key=lambda x:x['row']['seq'])
 return {'arrivalOrder':arrival,'rows':[x['row'] for x in rr]}
def main():
 global stage,deadline
 need('141.0.7390.37' in out('/ms-playwright/chromium-1194/chrome-linux/chrome','--version'),'browser_version')
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();base_time=None
 td=tempfile.TemporaryDirectory(prefix='ez-ch-popup-cap-',dir='/tmp')
 try:
  work=Path(td.name)
  stage='window_binding';base_time=time.monotonic();baseline=set(windows());start_browser('B',server.server_port,work);B=bind('B',baseline);resize(B,'B')
  before=set(windows())
  if mode=='independent':start_browser('A',server.server_port,work)
  else:
   activate(B);need(active(B),'native_B_active');start=time.monotonic()
   click_inert(B,mode=='normal_opener')
   opened=wait(lambda:next((x for x in events('B','open',start) if x['row']['opened'] and x['row']['shift']==(mode=='normal_opener')),None),4,'actual_trusted_open')
   emit('OPEN',{'trusted':True,'shift':opened['row']['shift'],'popupFeatures':mode=='popup','noPopupFeatures':mode=='normal_opener'})
  A=bind('A',before);need(A!=B and len(set(windows())-baseline)==2,'true_two_xid');resize(A,'A')
  if mode=='independent':
   need(not latest('A')['row']['opener'] and not latest('A')['row']['linked'],'independent_no_opener')
  else:
   wait(lambda:latest('A')['row']['linked'] and latest('A')['row']['opener'] and latest('B')['row']['linked'],4,'same_origin_opener')
  emit('BIND',{'twoIndependentXid':True,'openerLinked':mode!='independent','actualA':A,'actualB':B,'browser':'141.0.7390.37','viewportA':[1440,900,1],'viewportB':[1440,900,1],'noAutomation':True})
  stage='initial_focus';activate(B);activate(A);need(active(A),'native_A_active');initial_click_time=time.monotonic();click_inert(A)
  wait(lambda:bool(events('A','click',initial_click_time)) and view_focus('A',A),3,'initial_real_focus')
  need(focused_x(A,B,'initial')['class'] in ('A','A_child'),'initial_x_focus')
  stage='hidden';before_hide=time.monotonic();out('xdotool','windowminimize','--sync',A);activate(B);need(active(B),'native_B_active')
  def actual_hidden():
   a=latest('A');b=latest('B');h=events('A','visibility',before_hide)
   valid=a and b and a['row']['hidden'] and a['row']['visibility']=='hidden' and b['row']['visibility']=='visible' and not b['row']['hidden'] and b['row']['focus'] and native(A)['hidden'] and native(A)['map']!='IsViewable' and active(B) and native(B)['map']=='IsViewable' and any(x['row']['hidden'] and x['row']['visibility']=='hidden' for x in h)
   if mode!='independent':valid=valid and b['row']['linked'] and b['row']['childHidden'] and b['row']['childVisibility']=='hidden'
   return valid
  wait(actual_hidden,3,'actual_hidden');need(focused_x(A,B,'hidden')['class'] in ('B','B_child'),'hidden_x_focus')
  hidden_event=next(x['row'] for x in events('A','visibility',before_hide) if x['row']['hidden'])
  freeze_start=time.monotonic();freeze_end=freeze_start+1.7;count=0
  while time.monotonic()<freeze_end:
   need(actual_hidden() and not any(not x['row']['hidden'] and x['row']['time']>hidden_event['time'] for x in events('A','visibility',before_hide)),'hidden_continuity');count+=1;time.sleep(.08)
  need(actual_hidden(),'hidden_end');wall=(time.monotonic()-freeze_start)*1000;need(wall>=1700,'hidden_wall')
  # Same restoration sequence and original cutoff as the actual product witness.
  stage='restore';since=latest('A')['row']['time'];out('xdotool','windowmap','--sync',A);activate(A);need(active(A),'native_A_active')
  start_restore=time.monotonic();deadline=start_restore+3;xf=focused_x(A,B,'restore_initial')
  def restore():
   a=latest('A')['row'];h=[x['row'] for x in events('A','visibility',before_hide) if x['row']['time']>=since and not x['row']['hidden'] and x['row']['visibility']=='visible']
   if not(h and view_focus('A',A) and not native(A)['hidden'] and native(A)['map']=='IsViewable'):return None
   if mode!='independent' and not(a['linked'] and a['opener']):return None
   f=focused_x(A,B,'restore_actual')
   if f['class'] not in ('A','A_child'):return None
   return {'row':a,'visibleEvent':h[-1],'xfocus':f}
  try:
   actual=wait(restore,max(0,deadline-time.monotonic()),'actual_visible_focus_restore')
   need(time.monotonic()<=deadline,'actual_visible_focus_restore');need(actual['visibleEvent']['time']-hidden_event['time']>=1700,'hidden_page_duration');need(stream_integrity('A') and stream_integrity('B'),'sample_integrity');need(time.monotonic()<=deadline,'actual_visible_focus_restore')
   elapsed=(time.monotonic()-start_restore)*1000;deadline=None
   emit('RESULT',{'pass':True,'actualTwoWindows':True,'trustedHiddenVisible':True,'nativeFocusAndDomFocus':True,'restoreElapsedMs':elapsed,'hiddenWallMs':wall,'hiddenPageMs':actual['visibleEvent']['time']-hidden_event['time'],'hiddenSamples':count,'restored':actual,'product_pass':0,'site_access':0});return 0
  except Exception:
   elapsed=(time.monotonic()-start_restore)*1000;deadline=None
   focused_x(A,B,'restore_after_deadline_diagnostic')
   late=[x['row'] for x in events('A','visibility',before_hide) if x['row']['time']>=since and not x['row']['hidden'] and x['row']['visibility']=='visible'];last=latest('A');emit('RESULT',{'pass':False,'restoreElapsedMs':elapsed,'hiddenWallMs':wall,'hiddenSamples':count,'actualVisibleEvents':late,'latestActualA':last['row'] if last else None,'initialRestoreXfocus':xf,'product_pass':0,'site_access':0});raise
 finally:
  deadline=None
  if base_time is not None:
   emit('SAMPLES',{'A':samples_since('A',base_time),'B':samples_since('B',base_time),'invalid':invalid})
  for p in reversed(procs):
   try:os.killpg(p.pid,signal.SIGTERM)
   except ProcessLookupError:pass
  for p in reversed(procs):
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    p.wait(timeout=5)
  server.shutdown();server.server_close();td.cleanup()
  emit('CLEANUP',{'browserProcessesEnded':all(p.poll() is not None for p in procs),'loopbackClosed':True,'privateProfileRemoved':not Path(td.name).exists(),'product_pass':0,'site_access':0})
if __name__=='__main__':
 try:sys.exit(main())
 except Exception as e:emit('FAIL',{'stage':stage,'reason':str(e) if re.fullmatch(r'[a-zA-Z0-9_]{1,60}',str(e)) else type(e).__name__,'product_pass':0,'site_access':0});sys.exit(78)
