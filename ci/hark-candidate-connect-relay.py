import asyncio,ipaddress,json,os,socket,stat,sys,time
from pathlib import Path
HOST='ez1105-hark-demo-oplh2rowy-tw02.vercel.app'; AUTH=(HOST+':443').encode(); MAX=65536
class Deny(Exception):pass
def need(x):
 if not x:raise Deny()
def window():return time.time_ns()//1000000<int(os.environ['HARK_OIDC_EXPIRES_UTC_MS'])
def u16(b,p):need(p+2<=len(b));return int.from_bytes(b[p:p+2],'big')
def vector(b,p,nbytes):
 need(p+nbytes<=len(b));n=int.from_bytes(b[p:p+nbytes],'big');p+=nbytes;need(p+n<=len(b));return b[p:p+n],p+n
def hello(body):
 need(len(body)>=35 and body[:1]==b'\x03');p=34
 sess,p=vector(body,p,1);need(len(sess)<=32);cipher,p=vector(body,p,2);need(len(cipher)>=2 and len(cipher)%2==0);comp,p=vector(body,p,1);need(comp==b'\0');ext,p=vector(body,p,2);need(p==len(body));seen={};j=0
 while j<len(ext):
  need(j+4<=len(ext));k=u16(ext,j);v,j=vector(ext,j+2,2);need(k not in seen);seen[k]=v
 need(j==len(ext) and 0 in seen and 16 in seen and 0xfe0d not in seen and 42 not in seen)
 names,z=vector(seen[0],0,2);need(z==len(seen[0]) and names[:1]==b'\0');name,z=vector(names,1,2);need(z==len(names) and name==HOST.encode())
 protocols,z=vector(seen[16],0,2);need(z==len(seen[16]));alpn,z=vector(protocols,0,1);need(z==len(protocols) and alpn==b'http/1.1')
async def clienthello(reader):
 raw=bytearray();h=bytearray()
 while True:
  head=await reader.readexactly(5);need(head[0]==22 and head[1]==3 and head[2] in (1,2,3,4));size=int.from_bytes(head[3:5],'big');need(0<size<=18432 and len(raw)+5+size<=MAX)
  part=await reader.readexactly(size);raw+=head+part;h+=part
  if len(h)>=4:
   n=int.from_bytes(h[1:4],'big');need(h[0]==1 and 0<n<=MAX-4)
   if len(h)>=4+n:need(len(h)==4+n);hello(bytes(h[4:]));return bytes(raw)
async def tunnel(reader,writer,counts,sem,stop):
 up=None;allowed=False
 try:
  await asyncio.wait_for(sem.acquire(),timeout=1);allowed=True
  sock=writer.get_extra_info('socket');pid,uid,gid=__import__('struct').unpack('3i',sock.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12));need(uid==os.getuid() and window())
  h=await asyncio.wait_for(reader.readuntil(b'\r\n\r\n'),5);need(len(h)<=8192);lines=h[:-4].split(b'\r\n');need(lines[0]==b'CONNECT '+AUTH+b' HTTP/1.1' or lines[0]==b'CONNECT '+AUTH+b' HTTP/1.0');headers={}
  for l in lines[1:]:
   need(b':' in l and not l.startswith((b' ',b'\t')));k,v=l.split(b':',1);k=k.lower();v=v.strip();need(k not in headers and k in (b'host',b'proxy-connection',b'connection',b'user-agent'));headers[k]=v
  need(headers.get(b'host')==AUTH);writer.write(b'HTTP/1.1 200 Connection Established\r\n\r\n');await writer.drain()
  first=await asyncio.wait_for(clienthello(reader),8);need(time.monotonic()<stop and window())
  loop=asyncio.get_running_loop();records=await asyncio.wait_for(loop.getaddrinfo(HOST,443,type=socket.SOCK_STREAM),5);ips=[]
  for q in records:
   ip=q[4][0];need(ipaddress.ip_address(ip).is_global);ips.append(ip)
  need(ips);rd,up=await asyncio.wait_for(asyncio.open_connection(ips[0],443),10);need(window());up.write(first);await up.drain();counts['accepted']+=1;counts['sni_h1']+=1
  async def copy(a,b):
   while time.monotonic()<stop and window():
    data=await asyncio.wait_for(a.read(16384),min(60,max(.001,stop-time.monotonic())))
    if not data:return
    need(window());b.write(data);await b.drain()
  tasks=[asyncio.create_task(copy(reader,up)),asyncio.create_task(copy(rd,writer))];done,pending=await asyncio.wait(tasks,return_when=asyncio.FIRST_COMPLETED)
  for task in pending:task.cancel()
  await asyncio.gather(*tasks,return_exceptions=True)
 except (Deny,asyncio.IncompleteReadError,asyncio.LimitOverrunError,TimeoutError,OSError,ValueError):
  counts['denied']+=1
 finally:
  if allowed:sem.release()
  if up:up.close()
  writer.close()
async def main():
 p=Path(sys.argv[1]);ttl=int(sys.argv[2]);expiry=int(os.environ['HARK_OIDC_EXPIRES_UTC_MS']);need(1<=ttl<=min(5400,(expiry-time.time_ns()//1000000)//1000) and not p.exists() and p.parent.is_dir() and not p.parent.is_symlink() and stat.S_IMODE(p.parent.stat().st_mode)==0o700);os.umask(0o077);counts={'accepted':0,'sni_h1':0,'denied':0};stop=time.monotonic()+ttl;sem=asyncio.Semaphore(32);server=await asyncio.start_unix_server(lambda r,w:tunnel(r,w,counts,sem,stop),path=str(p),limit=8192);os.chmod(p,0o600)
 print('HARK_CANDIDATE_RELAY_READY exact_host=1 socket_mode=600 h1_only=1',flush=True)
 try:
  done=asyncio.Event();loop=asyncio.get_running_loop();import signal
  for sig in (signal.SIGTERM,signal.SIGINT):loop.add_signal_handler(sig,done.set)
  try:await asyncio.wait_for(done.wait(),ttl)
  except TimeoutError:pass
 finally:
  server.close();await server.wait_closed();p.unlink(missing_ok=True);print('HARK_CANDIDATE_RELAY_SUMMARY '+json.dumps(counts,separators=(',',':')),flush=True)
if __name__=='__main__':asyncio.run(main())
