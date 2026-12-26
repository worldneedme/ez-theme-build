import base64,json,os,re,socket,ssl,time,urllib.error,urllib.parse,urllib.request
HOST='ez1105-hark-demo-oplh2rowy-tw02.vercel.app';ORIGIN='https://'+HOST;HDR='x-vercel-trusted-oidc-idp-token'
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kw):return None
def token():
 assert time.time_ns()//1000000<int(os.environ['HARK_OIDC_EXPIRES_UTC_MS'])
 p=os.environ['HARK_OIDC_BROKER_SOCKET'];assert p.startswith(os.environ['RUNNER_TEMP']+'/hark-candidate-auth.') and p.endswith('/token.sock')
 try:
  with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as s:
   s.settimeout(5);s.connect(p);s.sendall(b'TOKEN\n');data=bytearray()
   while not data.endswith(b'\n'):
    b=s.recv(4096);assert b;data+=b;assert len(data)<=16385
  t=data[:-1].decode('ascii');assert re.fullmatch(r'[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+',t);v=t.split('.')[1];c=json.loads(base64.urlsafe_b64decode(v+'='*(-len(v)%4)));assert type(c['exp']) is int and c['exp']-time.time()>60;return t
 except Exception:raise RuntimeError('candidate OIDC broker unavailable') from None
def open_candidate(req,timeout=20):
 assert isinstance(req,urllib.request.Request);u=urllib.parse.urlsplit(req.full_url);assert (u.scheme,u.netloc)==('https',HOST) and not u.fragment and not u.username and not u.password and req.get_method() in ('GET','HEAD') and req.data is None
 headers=dict(req.header_items());assert not any(k.lower() in ('authorization','proxy-authorization',HDR) for k in headers)
 # Reject a caller-provided mismatched HTTP authority, then let native TLS/HTTP set Host.
 for k,v in list(headers.items()):
  if k.lower() in ('host',':authority'):
   assert isinstance(v,str) and v.lower() in (HOST,HOST+':443'), 'candidate header authority mismatch'
   del headers[k]
 headers[HDR]=token()
 ctx=ssl.create_default_context();ctx.set_alpn_protocols(['http/1.1']);opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect(),urllib.request.HTTPSHandler(context=ctx));q=urllib.request.Request(req.full_url,headers=headers,method=req.get_method())
 try:
  rem=(int(os.environ['HARK_OIDC_EXPIRES_UTC_MS'])-time.time_ns()//1000000)/1000
  assert rem>0
  r=opener.open(q,timeout=min(timeout,rem))
 except urllib.error.HTTPError as e:
  assert e.geturl()==q.full_url
  if 300<=e.code<400:e.close();raise RuntimeError('candidate protected HTTP redirect') from None
  raise
 except Exception:raise RuntimeError('candidate protected HTTP failed') from None
 if time.time_ns()//1000000>=int(os.environ['HARK_OIDC_EXPIRES_UTC_MS']) or r.geturl()!=q.full_url or not (200<=r.status<300):r.close();raise RuntimeError('candidate protected HTTP response invalid')
 try:assert r.fp.raw._sock.selected_alpn_protocol()=='http/1.1'
 except Exception:r.close();raise RuntimeError('candidate protected HTTP no native H1 proof') from None
 return r
