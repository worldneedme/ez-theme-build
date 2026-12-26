import base64,hashlib,json,os,re,ssl,time,urllib.error,urllib.parse,urllib.request
HOST='ez1105-hark-demo-oplh2rowy-tw02.vercel.app';URL='https://'+HOST+'/';AUD='urn:worldneedme:ez-hark:dpl_4C4B6MqFG5nG5nJ6y9cbY4DdJR2j:r6';INDEX='a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47';REPO='worldneedme/ez-theme-build';WF='hark-demo-date-geometry-immutable-oidc-preflight-20261227-r6';REF='refs/heads/ci/'+WF;WR=REPO+'/.github/workflows/'+WF+'.yml@'+REF;JWR=REPO+'/.github/workflows/'+WF+'-worker.yml@'+REF
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
ctx=ssl.create_default_context();ctx.set_alpn_protocols(['http/1.1']);opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect(),urllib.request.HTTPSHandler(context=ctx))
def window():assert time.time_ns()//1000000<int(os.environ['HARK_OIDC_EXPIRES_UTC_MS'])
def mint(aud):
 window();assert aud in (AUD,AUD+':negative-control');u=urllib.parse.urlsplit(os.environ['ACTIONS_ID_TOKEN_REQUEST_URL']);assert u.scheme=='https' and u.hostname and u.hostname.endswith('.actions.githubusercontent.com') and not u.username and not u.password and u.port in (None,443) and not u.fragment
 ps=urllib.parse.parse_qsl(u.query,keep_blank_values=True);assert not any(k=='audience' for k,v in ps);url=urllib.parse.urlunsplit((u.scheme,u.netloc,u.path,urllib.parse.urlencode(ps+[('audience',aud)]),''));req=urllib.request.Request(url,headers={'Authorization':'Bearer '+os.environ['ACTIONS_ID_TOKEN_REQUEST_TOKEN'],'Accept':'application/json'})
 with opener.open(req,timeout=10) as r:assert r.status==200 and r.geturl()==url;buf=r.read(65537);assert len(buf)<=65536
 t=json.loads(buf)['value'];assert isinstance(t,str) and len(t)<=16384 and re.fullmatch(r'[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+',t);v=t.split('.')[1];c=json.loads(base64.urlsafe_b64decode(v+'='*(-len(v)%4)))
 ex={'iss':'https://token.actions.githubusercontent.com','aud':aud,'repository':REPO,'repository_id':'1472863925','repository_owner_id':'32259095','ref':REF,'ref_type':'branch','workflow_ref':WR,'workflow_sha':os.environ['GITHUB_SHA'],'sha':os.environ['GITHUB_SHA'],'job_workflow_ref':JWR,'job_workflow_sha':os.environ['GITHUB_SHA'],'event_name':'push','run_attempt':'1','run_number':'1','runner_environment':'github-hosted','run_id':os.environ['GITHUB_RUN_ID']}
 assert all(c.get(k)==v for k,v in ex.items());now=int(time.time());assert type(c['exp']) is type(c['iat']) is type(c['nbf']) is int and c['iat']<=now+5 and c['nbf']<=now+5 and 60<c['exp']-now<=600;return t
def request(t,positive):
 window();h={'Accept-Encoding':'identity','Cache-Control':'no-cache','User-Agent':'hark-candidate-auth-control/1'}
 if t is not None:h['x-vercel-trusted-oidc-idp-token']=t
 req=urllib.request.Request(URL,headers=h)
 try:
  remaining=(int(os.environ['HARK_OIDC_EXPIRES_UTC_MS'])-time.time_ns()//1000000)/1000;assert remaining>0
  with opener.open(req,timeout=min(20,remaining)) as r:
   assert positive and r.geturl()==URL and r.status==200 and r.fp.raw._sock.selected_alpn_protocol()=='http/1.1' and r.headers.get('Content-Encoding','identity').lower()=='identity';body=r.read(2*1024*1024+1);assert len(body)<=2*1024*1024 and hashlib.sha256(body).hexdigest()==INDEX;window();return 200
 except urllib.error.HTTPError as e:
  assert not positive and e.geturl()==URL;loc=e.headers.get('Location','');z=urllib.parse.urlsplit(loc);known=z.scheme=='https' and z.netloc=='vercel.com' and (z.path=='/sso-api' or z.path.startswith('/sso-api/') or z.path=='/login');assert (e.code in (401,403) and (not loc or known)) or (e.code in (302,303,307,308) and known);status=e.code;e.close();return status
def main():
 assert os.environ['HARK_CANDIDATE_ACCESS_ONLY']=='1' and os.environ['GITHUB_JOB']=='arm' and os.environ['GITHUB_ACTIONS']=='true' and os.environ['RUNNER_ENVIRONMENT']=='github-hosted' and os.environ['GITHUB_REPOSITORY']==REPO and os.environ['GITHUB_REF']==REF and os.environ['GITHUB_WORKFLOW_REF']==WR and os.environ['GITHUB_EVENT_NAME']=='push' and os.environ['GITHUB_RUN_ATTEMPT']=='1' and os.environ['GITHUB_RUN_NUMBER']=='1' and re.fullmatch('[0-9a-f]{40}',os.environ['GITHUB_SHA'])
 a=request(None,False);wrong=mint(AUD+':negative-control');b=request(wrong,False);del wrong;good=mint(AUD);c=request(good,True);del good;window()
 print(f'HARK_CANDIDATE_OIDC_ACCESS anonymous_status={a} wrong_aud_status={b} correct_aud_status={c} index={INDEX} actual_signed_wrong_aud=1 exact_host=1 no_redirect=1 native_h1=1 alias_write=0 production=0',flush=True)
if __name__=='__main__':
 try:main()
 except Exception:print('HARK_CANDIDATE_OIDC_ACCESS result=fail scope_or_http=1',flush=True);raise SystemExit(1)
