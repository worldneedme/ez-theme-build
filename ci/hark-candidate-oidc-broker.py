import asyncio,base64,json,os,re,stat,struct,sys,time,urllib.request,urllib.parse
from pathlib import Path
HOST='ez1105-hark-demo-oplh2rowy-tw02.vercel.app'; REPO='worldneedme/ez-theme-build';WF='hark-demo-date-geometry-immutable-oidc-preflight-20261227-r7';REF='refs/heads/ci/'+WF;WR=REPO+'/.github/workflows/'+WF+'.yml@'+REF;JWR=REPO+'/.github/workflows/'+WF+'-worker.yml@'+REF
AUD='urn:worldneedme:ez-hark:dpl_4C4B6MqFG5nG5nJ6y9cbY4DdJR2j:r7'
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kw):return None
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
def dec(s):return json.loads(base64.urlsafe_b64decode(s+'='*(-len(s)%4)))
def window():return time.time_ns()//1000000<int(os.environ['HARK_OIDC_EXPIRES_UTC_MS'])
def obtain():
 assert int(os.environ['HARK_OIDC_EXPIRES_UTC_MS'])-time.time_ns()//1000000>=60000
 raw=os.environ['ACTIONS_ID_TOKEN_REQUEST_URL'];cap=os.environ['ACTIONS_ID_TOKEN_REQUEST_TOKEN'];u=urllib.parse.urlsplit(raw);assert u.scheme=='https' and u.hostname and u.hostname.endswith('.actions.githubusercontent.com') and not u.username and not u.password and u.port in (None,443) and not u.fragment
 aud=os.environ['HARK_OIDC_AUD'];assert aud==AUD;params=urllib.parse.parse_qsl(u.query,keep_blank_values=True);assert not any(k=='audience' for k,v in params)
 url=urllib.parse.urlunsplit((u.scheme,u.netloc,u.path,urllib.parse.urlencode(params+[('audience',aud)]),''));req=urllib.request.Request(url,headers={'Authorization':'Bearer '+cap,'Accept':'application/json'})
 with opener.open(req,timeout=10) as r:assert r.status==200 and r.geturl()==url;data=r.read(65537);assert len(data)<=65536
 t=json.loads(data)['value'];assert isinstance(t,str) and len(t)<=16384 and re.fullmatch(r'[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+',t)
 c=dec(t.split('.')[1]);expected={'iss':'https://token.actions.githubusercontent.com','aud':aud,'repository':REPO,'repository_id':'1472863925','repository_owner_id':'32259095','ref':REF,'ref_type':'branch','workflow_ref':WR,'workflow_sha':os.environ['GITHUB_SHA'],'sha':os.environ['GITHUB_SHA'],'event_name':'push','run_attempt':'1','run_number':'1','runner_environment':'github-hosted','run_id':os.environ['GITHUB_RUN_ID'],'job_workflow_ref':JWR,'job_workflow_sha':os.environ['GITHUB_SHA']}
 assert all(c.get(k)==v for k,v in expected.items());now=int(time.time());assert type(c['exp']) is type(c['iat']) is type(c['nbf']) is int and c['iat']<=now+5 and c['nbf']<=now+5 and 60<c['exp']-now<=600 and window()
 return t,c['exp']
async def main():
 p=Path(sys.argv[1]);ttl=int(sys.argv[2]);expiry=int(os.environ['HARK_OIDC_EXPIRES_UTC_MS']);assert 1<=ttl<=min(5400,(expiry-time.time_ns()//1000000)//1000) and not p.exists() and p.parent.is_dir() and not p.parent.is_symlink() and stat.S_IMODE(p.parent.stat().st_mode)==0o700
 assert os.environ['GITHUB_ACTIONS']=='true' and os.environ['RUNNER_ENVIRONMENT']=='github-hosted' and os.environ['GITHUB_REPOSITORY']==REPO and os.environ['GITHUB_REF']==REF and os.environ['GITHUB_WORKFLOW_REF']==WR and os.environ['GITHUB_EVENT_NAME']=='push' and os.environ['GITHUB_RUN_ATTEMPT']=='1' and os.environ['GITHUB_RUN_NUMBER']=='1' and re.fullmatch('[0-9a-f]{40}',os.environ['GITHUB_SHA'])
 os.umask(0o077);cache=None;lock=asyncio.Lock();counts={'issued':0,'served':0,'denied':0};stop=time.monotonic()+ttl
 async def serve(r,w):
  nonlocal cache
  try:
   s=w.get_extra_info('socket');_,uid,_=struct.unpack('3i',s.getsockopt(__import__('socket').SOL_SOCKET,__import__('socket').SO_PEERCRED,12));assert uid==os.getuid() and time.monotonic()<stop and window()
   assert await asyncio.wait_for(r.readline(),2)==b'TOKEN\n'
   async with lock:
    if cache is None or cache[1]-int(time.time())<=60:cache=await asyncio.to_thread(obtain);counts['issued']+=1
    t,exp=cache;assert window() and time.monotonic()<stop
   w.write((t+'\n').encode());await w.drain();counts['served']+=1
  except Exception:counts['denied']+=1
  finally:w.close()
 server=await asyncio.start_unix_server(serve,path=str(p),limit=16);os.chmod(p,0o600);print('HARK_CANDIDATE_OIDC_BROKER ready=1 memory_only=1',flush=True)
 try:
  done=asyncio.Event();loop=asyncio.get_running_loop();import signal
  for sig in (signal.SIGINT,signal.SIGTERM):loop.add_signal_handler(sig,done.set)
  try:await asyncio.wait_for(done.wait(),ttl)
  except TimeoutError:pass
 finally:server.close();await server.wait_closed();cache=None;p.unlink(missing_ok=True);print('HARK_CANDIDATE_OIDC_BROKER_SUMMARY '+json.dumps(counts,separators=(',',':')),flush=True)
if __name__=='__main__':
 try:asyncio.run(main())
 except Exception:print('HARK_CANDIDATE_OIDC_BROKER result=fail scope_or_transport=1',flush=True);raise SystemExit(1)
