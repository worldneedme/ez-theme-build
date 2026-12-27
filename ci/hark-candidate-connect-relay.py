import asyncio,ipaddress,json,os,re,socket,stat,sys,time
from pathlib import Path
HOST='ez1105-hark-demo-oplh2rowy-tw02.vercel.app'; AUTH=(HOST+':443').encode(); MAX=65536
class Deny(Exception):pass
def need(x,kind='invalid'):
 if not x:raise Deny(kind)
def window():return time.time_ns()//1000000<int(os.environ['HARK_OIDC_EXPIRES_UTC_MS'])
def u16(b,p):need(p+2<=len(b));return int.from_bytes(b[p:p+2],'big')
def vector(b,p,nbytes):
 need(p+nbytes<=len(b));n=int.from_bytes(b[p:p+nbytes],'big');p+=nbytes;need(p+n<=len(b));return b[p:p+n],p+n
def bump(counts,key,value=1):counts[key]=counts.get(key,0)+value
def connect_shape(lines,counts):
 seen=set()
 categories={b'host':'host',b'proxy-connection':'proxy_connection',b'connection':'connection',b'user-agent':'user_agent',b'content-length':'content_length',b'transfer-encoding':'transfer_encoding',b'accept':'accept',b'accept-encoding':'accept_encoding',b'accept-language':'accept_language',b'cache-control':'cache_control',b'pragma':'pragma',b'authorization':'authorization',b'proxy-authorization':'proxy_authorization',b'cookie':'cookie',b'cookie2':'cookie',b'expect':'expect',b'upgrade':'upgrade',b'x-vercel-trusted-oidc-idp-token':'oidc'}
 bump(counts,'connect_observed')
 for l in lines:
  if b':' not in l or l.startswith((b' ',b'\t')):bump(counts,'header_malformed');continue
  k,v=l.split(b':',1);k=k.lower();v=v.strip()
  category=categories.get(k,'other')
  bump(counts,'header_'+category)
  if k in seen:bump(counts,'header_duplicate')
  seen.add(k)
  if k==b'host':
   bump(counts,'host_exact' if v==AUTH else 'host_no_port' if v==HOST.encode() else 'host_other')
  elif k==b'content-length':bump(counts,'content_length_zero' if v==b'0' else 'content_length_other')
  elif k==b'accept-encoding':
   bump(counts,'accept_encoding_known' if v in (b'gzip, deflate',b'gzip, deflate, br',b'gzip,deflate',b'gzip,deflate,br') else 'accept_encoding_other')
  elif k in (b'connection',b'proxy-connection'):
   bump(counts,'conn_keep_alive' if v.lower()==b'keep-alive' else 'conn_close' if v.lower()==b'close' else 'conn_other')
  elif k==b'accept-language':
   bump(counts,'accept_language_bounded_tags' if len(v)<=128 and re.fullmatch(rb'[A-Za-z]{1,8}(?:-[A-Za-z0-9]{1,8})*(?:;q=(?:0(?:\.\d{1,3})?|1(?:\.0{1,3})?))?(?:,\s*[A-Za-z]{1,8}(?:-[A-Za-z0-9]{1,8})*(?:;q=(?:0(?:\.\d{1,3})?|1(?:\.0{1,3})?))?)*',v) else 'accept_language_other')
  elif k==b'accept':bump(counts,'accept_wildcard' if v==b'*/*' else 'accept_other')
  elif k==b'user-agent':bump(counts,'user_agent_nonempty' if bool(v) else 'user_agent_empty')
 if b'host' not in seen:bump(counts,'host_missing')
# Compatibility is restricted to the four observed WebKit/libsoup CONNECT headers.
# The CONNECT line remains exact host:443. Header values are consumed locally;
# only the strictly parsed native H1 TLS ClientHello and subsequent TLS records
# are sent to the already scoped candidate.
LANG_TAGS=re.compile(rb'[A-Za-z]{1,8}(?:-[A-Za-z0-9]{1,8})*(?:;q=(?:0(?:\.\d{1,3})?|1(?:\.0{1,3})?))?(?:, *[A-Za-z]{1,8}(?:-[A-Za-z0-9]{1,8})*(?:;q=(?:0(?:\.\d{1,3})?|1(?:\.0{1,3})?))?)*')
def validate_connect(lines):
 need(lines and lines[0] in (b'CONNECT '+AUTH+b' HTTP/1.1',b'CONNECT '+AUTH+b' HTTP/1.0'),'connect_target')
 headers={}
 for l in lines[1:]:
  need(b':' in l and not l.startswith((b' ',b'\t')),'connect_malformed')
  k,v=l.split(b':',1);k=k.lower();v=v.strip(b' ')
  need(k in (b'host',b'connection',b'accept-encoding',b'accept-language'),'connect_unknown_or_body_or_auth')
  need(k not in headers,'connect_duplicate')
  need(all(32<=c<=126 for c in v),'connect_nonvisible')
  headers[k]=v
 need(set(headers)=={b'host',b'connection',b'accept-encoding',b'accept-language'},'connect_header_set')
 need(headers[b'host'] in (HOST.encode(),AUTH),'connect_host')
 need(headers[b'connection'].lower()==b'keep-alive','connect_connection')
 need(headers[b'accept-encoding'] in (b'gzip, deflate',b'gzip, deflate, br',b'gzip,deflate',b'gzip,deflate,br'),'connect_encoding')
 lang=headers[b'accept-language'];need(1<=len(lang)<=128 and LANG_TAGS.fullmatch(lang),'connect_language')
 return True

def validate_old_connect(lines):
 # Exact original R8 CONNECT predicate; same destination, no credentials/body.
 need(lines and lines[0] in (b'CONNECT '+AUTH+b' HTTP/1.1',b'CONNECT '+AUTH+b' HTTP/1.0'),'connect_target')
 headers={}
 for l in lines[1:]:
  need(b':' in l and not l.startswith((b' ',b'\t')));k,v=l.split(b':',1);k=k.lower();v=v.strip();need(k not in headers and k in (b'host',b'proxy-connection',b'connection',b'user-agent'));headers[k]=v
 need(headers.get(b'host')==AUTH)
 return True
def validate_engine_connect(engine,lines):
 need(engine in ('webkit','chromium'))
 wk_hint=any(b':' in l and l.split(b':',1)[0].lower() in (b'accept-encoding',b'accept-language') for l in lines[1:])
 if engine=='webkit' and wk_hint:validate_connect(lines);return 'webkit'
 validate_old_connect(lines);return 'old'
def profile_selftest(engine):
 old=[b'CONNECT '+AUTH+b' HTTP/1.1',b'Host: '+AUTH,b'Proxy-Connection: Keep-Alive']
 wk=[b'CONNECT '+AUTH+b' HTTP/1.1',b'Host: '+HOST.encode(),b'Connection: keep-alive',b'Accept-Encoding: gzip, deflate',b'Accept-Language: zh-CN, zh;q=0.9']
 assert validate_engine_connect(engine,old)=='old'
 if engine=='webkit':assert validate_engine_connect(engine,wk)=='webkit'
 else:
  try:validate_engine_connect(engine,wk);raise AssertionError('Chromium admitted WebKit-only form')
  except Deny:pass
 # The old and WK header shapes are disjoint. Mixed headers, wrong authority,
 # missing half of WK form, credentials and body are never alternate fallbacks.
 bad=[old+[b'Accept-Encoding: gzip, deflate'],old+[b'Accept-Language: en-US'],
  old+[b'Accept-Encoding: gzip, deflate',b'Accept-Language: en-US'],wk+[b'Proxy-Connection: keep-alive'],wk+[b'User-Agent: dummy'],
  wk[:3]+wk[4:],wk[:4],old+[b'Authorization: dummy'],old+[b'Proxy-Authorization: dummy'],old+[b'Cookie: dummy'],
  old+[b'Content-Length: 0'],old+[b'Transfer-Encoding: chunked'],old+[b'X-Unknown: dummy'],old+[b'Host: '+AUTH],
  [old[0],b'Host: '+HOST.encode(),old[2]],[b'CONNECT '+HOST.encode()+b':444 HTTP/1.1']+old[1:]]
 for fixture in bad:
  try:validate_engine_connect(engine,fixture);raise AssertionError('Disjoint profile negative unexpectedly admitted')
  except Deny:pass
 print('HARK_CANDIDATE_CONNECT_PROFILE_SELFTEST '+json.dumps({'engine':engine,'negative':len(bad)+(engine=='chromium'),'positive':2 if engine=='webkit' else 1,'old_form_preserved':1,'webkit_exact_only':1,'mixed_reject':1,'network':0},separators=(',',':')),flush=True)
def compatibility_selftest():
 base=[b'CONNECT '+AUTH+b' HTTP/1.1',b'Host: '+HOST.encode(),b'Connection: keep-alive',b'Accept-Encoding: gzip, deflate',b'Accept-Language: zh-CN, zh;q=0.9']
 tests=[
  ('foreign_target',[b'CONNECT example.invalid:443 HTTP/1.1']+base[1:]),
  ('wrong_port',[b'CONNECT '+HOST.encode()+b':444 HTTP/1.1']+base[1:]),
  ('unknown',base+[b'X-Unknown: test']),('authorization',base+[b'Authorization: dummy']),
  ('proxy_authorization',base+[b'Proxy-Authorization: dummy']),('cookie',base+[b'Cookie: dummy']),
  ('oidc',base+[b'X-Vercel-Trusted-Oidc-Idp-Token: dummy']),
  ('content_length',base+[b'Content-Length: 0']),('transfer_encoding',base+[b'Transfer-Encoding: chunked']),
  ('duplicate',base+[b'Host: '+HOST.encode()]),('wrong_host',[base[0],b'Host: example.invalid']+base[2:]),
  ('wrong_encoding',base[:3]+[b'Accept-Encoding: gzip, deflate, zstd']+base[4:]),
  ('bad_language',base[:4]+[b'Accept-Language: en\tUS']),('bad_connection',base[:2]+[b'Connection: close']+base[3:]),
  ('missing_language',base[:4]),('malformed',base+[b' folded'])]
 for _,fixture in tests:
  try:validate_connect(fixture);raise AssertionError('Negative CONNECT control unexpectedly admitted')
  except Deny:pass
 assert validate_connect(base);assert validate_connect([base[0],b'Host: '+AUTH,base[2],b'Accept-Encoding: gzip, deflate, br',b'Accept-Language: en-US'])
 v=lambda b:len(b).to_bytes(2,'big')+b
 ext=lambda k,b:k.to_bytes(2,'big')+v(b)
 prefix=b'\x03\x03'+b'\x00'*32+b'\x00'+v(b'\x13\x01')+b'\x01\x00'
 def tls(name=HOST.encode(),alpn=b'http/1.1',ech=False,early=False):
  e=ext(0,v(b'\x00'+v(name)))+ext(16,v(bytes([len(alpn)])+alpn))
  if ech:e+=ext(0xfe0d,b'\x00'+b'\x00'*31)
  if early:e+=ext(42,b'')
  return prefix+v(e)
 for fixture in (tls(name=b'example.invalid'),tls(alpn=b'h2'),tls(ech=True),tls(early=True)):
  try:hello(fixture,{});raise AssertionError('Negative TLS control unexpectedly admitted')
  except Deny:pass
 hello(tls(),{})
 print('HARK_TRANSPORT_DIAG_COMPAT_SELFTEST '+json.dumps({'negative_connect':len(tests),'negative_tls':4,'positive_connect':2,'positive_tls':1,'body_reject':1,'auth_reject':1,'unknown_reject':1,'duplicate_reject':1,'wrong_host_reject':1,'wrong_sni_reject':1,'ech_reject':1,'network':0},separators=(',',':')),flush=True)
def hello(body,counts):
 need(len(body)>=35 and body[:1]==b'\x03');p=34
 sess,p=vector(body,p,1);need(len(sess)<=32);cipher,p=vector(body,p,2);need(len(cipher)>=2 and len(cipher)%2==0);comp,p=vector(body,p,1);need(comp==b'\0');ext,p=vector(body,p,2);need(p==len(body));seen={};j=0
 while j<len(ext):
  need(j+4<=len(ext));k=u16(ext,j);v,j=vector(ext,j+2,2);need(k not in seen);seen[k]=v
 # Passive classification only; no on-wire bytes or unknown names leave this process.
 bump(counts,'tls_hello_observed')
 if 0xfe0d in seen:
  v=seen[0xfe0d];bump(counts,'ech_seen')
  counts['ech_length_min']=min(counts.get('ech_length_min',len(v)),len(v));counts['ech_length_max']=max(counts.get('ech_length_max',len(v)),len(v))
  bump(counts,'ech_type_outer' if v[:1]==b'\x00' else 'ech_type_inner' if v[:1]==b'\x01' else 'ech_type_other')
  try:
   names,z=vector(seen[0],0,2);name,n=vector(names,1,2)
   bump(counts,'ech_sni_exact' if z==len(seen[0]) and names[:1]==b'\x00' and n==len(names) and name==HOST.encode() else 'ech_sni_other')
  except (Deny,KeyError):bump(counts,'ech_sni_invalid')
  try:
   protocols,z=vector(seen[16],0,2);alpn,n=vector(protocols,0,1)
   bump(counts,'ech_alpn_h1_only' if z==len(seen[16]) and n==len(protocols) and alpn==b'http/1.1' else 'ech_alpn_h2_present' if b'h2' in protocols else 'ech_alpn_other')
  except (Deny,KeyError):bump(counts,'ech_alpn_invalid')
 need(j==len(ext),'tls_extension_length');need(0 in seen,'tls_sni_missing');need(16 in seen,'tls_alpn_missing');need(0xfe0d not in seen,'tls_ech');need(42 not in seen,'tls_early_data')
 names,z=vector(seen[0],0,2);need(z==len(seen[0]) and names[:1]==b'\0');name,z=vector(names,1,2);need(z==len(names) and name==HOST.encode(),'tls_sni_mismatch')
 protocols,z=vector(seen[16],0,2);need(z==len(seen[16]));alpn,z=vector(protocols,0,1);need(z==len(protocols) and alpn==b'http/1.1','tls_alpn_h2_or_multi' if b'h2' in protocols else 'tls_alpn_other')
async def clienthello(reader,counts):
 raw=bytearray();h=bytearray()
 while True:
  head=await reader.readexactly(5);need(head[0]==22 and head[1]==3 and head[2] in (1,2,3,4));size=int.from_bytes(head[3:5],'big');need(0<size<=18432 and len(raw)+5+size<=MAX)
  part=await reader.readexactly(size);raw+=head+part;h+=part
  if len(h)>=4:
   n=int.from_bytes(h[1:4],'big');need(h[0]==1 and 0<n<=MAX-4)
   if len(h)>=4+n:need(len(h)==4+n);hello(bytes(h[4:]),counts);return bytes(raw)
async def tunnel(reader,writer,counts,sem,stop,engine):
 up=None;allowed=False;phase='sem'
 try:
  await asyncio.wait_for(sem.acquire(),timeout=1);allowed=True
  phase='peer';sock=writer.get_extra_info('socket');pid,uid,gid=__import__('struct').unpack('3i',sock.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12));need(uid==os.getuid() and window())
  phase='connect_read';h=await asyncio.wait_for(reader.readuntil(b'\r\n\r\n'),5);need(len(h)<=8192);lines=h[:-4].split(b'\r\n');phase='connect_target';need(lines[0]==b'CONNECT '+AUTH+b' HTTP/1.1' or lines[0]==b'CONNECT '+AUTH+b' HTTP/1.0');phase='connect_headers';connect_shape(lines[1:],counts)
  profile=validate_engine_connect(engine,lines);bump(counts,'connect_profile_'+profile)
  phase='connect_reply';writer.write(b'HTTP/1.1 200 Connection Established\r\n\r\n');await writer.drain()
  phase='tls_hello';first=await asyncio.wait_for(clienthello(reader,counts),8);need(time.monotonic()<stop and window())
  phase='dns';loop=asyncio.get_running_loop();records=await asyncio.wait_for(loop.getaddrinfo(HOST,443,type=socket.SOCK_STREAM),5);ips=[]
  for q in records:
   ip=q[4][0];need(ipaddress.ip_address(ip).is_global);ips.append(ip)
  need(ips);phase='upstream';rd,up=await asyncio.wait_for(asyncio.open_connection(ips[0],443),10);need(window());up.write(first);await up.drain();counts['accepted']+=1;counts['sni_h1']+=1;bump(counts,'profile_accepted_'+profile);phase='traffic'
  async def copy(a,b,direction):
   while time.monotonic()<stop and window():
    data=await asyncio.wait_for(a.read(16384),min(60,max(.001,stop-time.monotonic())))
    if not data:
     counts['eof_'+direction]=counts.get('eof_'+direction,0)+1;return
    need(window());b.write(data);await b.drain();counts['bytes_'+direction]=counts.get('bytes_'+direction,0)+len(data)
  tasks=[asyncio.create_task(copy(reader,up,'client_to_server')),asyncio.create_task(copy(rd,writer,'server_to_client'))];done,pending=await asyncio.wait(tasks,return_when=asyncio.FIRST_COMPLETED)
  for task in pending:task.cancel()
  results=await asyncio.gather(*tasks,return_exceptions=True)
  for result in results:
   if isinstance(result,Exception) and not isinstance(result,asyncio.CancelledError):counts['traffic_error']=counts.get('traffic_error',0)+1
 except (Deny,asyncio.IncompleteReadError,asyncio.LimitOverrunError,TimeoutError,OSError,ValueError) as exc:
  counts['denied']+=1
  kind=exc.args[0] if isinstance(exc,Deny) and len(exc.args)==1 and exc.args[0] in ('tls_extension_length','tls_sni_missing','tls_alpn_missing','tls_ech','tls_early_data','tls_sni_mismatch','tls_alpn_h2_or_multi','tls_alpn_other') else phase
  counts['phase_'+kind]=counts.get('phase_'+kind,0)+1
 finally:
  if allowed:sem.release()
  if up:up.close()
  writer.close()
async def main():
 p=Path(sys.argv[1]);ttl=int(sys.argv[2]);engine=sys.argv[3];need(engine in ('webkit','chromium'));expiry=int(os.environ['HARK_OIDC_EXPIRES_UTC_MS']);need(1<=ttl<=min(5400,(expiry-time.time_ns()//1000000)//1000) and not p.exists() and p.parent.is_dir() and not p.parent.is_symlink() and stat.S_IMODE(p.parent.stat().st_mode)==0o700);os.umask(0o077);counts={'accepted':0,'sni_h1':0,'denied':0};stop=time.monotonic()+ttl;sem=asyncio.Semaphore(32);server=await asyncio.start_unix_server(lambda r,w:tunnel(r,w,counts,sem,stop,engine),path=str(p),limit=8192);os.chmod(p,0o600)
 print('HARK_CANDIDATE_RELAY_READY exact_host=1 socket_mode=600 h1_only=1',flush=True)
 try:
  done=asyncio.Event();loop=asyncio.get_running_loop();import signal
  for sig in (signal.SIGTERM,signal.SIGINT):loop.add_signal_handler(sig,done.set)
  try:await asyncio.wait_for(done.wait(),ttl)
  except TimeoutError:pass
 finally:
  server.close();await server.wait_closed();p.unlink(missing_ok=True);print('HARK_CANDIDATE_RELAY_SUMMARY '+json.dumps(counts,separators=(',',':')),flush=True)
if __name__=='__main__':
 if len(sys.argv)==4:
  profile_selftest(sys.argv[3])
  if sys.argv[3]=='webkit':compatibility_selftest()
 asyncio.run(main())
