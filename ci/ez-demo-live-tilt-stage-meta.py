import json,os,re,sys,urllib.request,urllib.parse,urllib.error

def req(x):
 if not x:raise ValueError('verification rejected')

class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):raise ValueError('redirect rejected')

def main():
 phase=sys.argv[1] if len(sys.argv)==2 else ''
 req(phase in ('before','after'))
 e=os.environ
 token=e['VERCEL_TOKEN'];req(bool(token.strip()))
 x={k:e['TILT_'+k.upper()] for k in ('mode','project_name','project','team','alias','baseline_deployment','candidate_deployment','candidate_source')}
 req(x['mode'] in ('preflight','postflight'))
 req(x['alias']==x['project_name']+'.vercel.app'=='ez1105-hark-demo.vercel.app')
 req(re.fullmatch(r'prj_[A-Za-z0-9]+',x['project']) and re.fullmatch(r'team_[A-Za-z0-9]+',x['team']))
 req(all(re.fullmatch(r'dpl_[A-Za-z0-9]+',x[k]) for k in ('baseline_deployment','candidate_deployment')))
 req(re.fullmatch('[a-f0-9]{40}',x['candidate_source']))
 base='https://api.vercel.com'
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def get(path):
  q=urllib.request.Request(base+path+'?'+urllib.parse.urlencode({'teamId':x['team']}),headers={'Authorization':'Bearer '+token,'Accept':'application/json','User-Agent':'ez-demo-ci'},method='GET')
  with opener.open(q,timeout=30) as r:
   req(r.status==200);b=r.read(8*1024*1024+1);req(len(b)<=8*1024*1024);return json.loads(b)
 def ident(d):return d.get('id') or d.get('uid')
 def project(d):return d.get('projectId') or (d.get('project') or {}).get('id')
 def anchor():
  d=get('/v13/deployments/'+x['alias'])
  expected=x['baseline_deployment'] if x['mode']=='preflight' else x['candidate_deployment']
  req(ident(d)==expected and project(d)==x['project'] and d.get('readyState')=='READY')
 anchor()
 p=get('/v9/projects/'+x['project']);req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and (p.get('ssoProtection') or {}).get('deploymentType')=='all_except_custom_domains')
 d=get('/v13/deployments/'+x['candidate_deployment'])
 req(ident(d)==x['candidate_deployment'] and project(d)==x['project'] and d.get('target') in (None,'preview') and d.get('readyState')=='READY')
 meta=d.get('meta') or {};req(meta.get('ezDirectSource')==x['candidate_source'])
 idx=meta.get('ezDirectIndex');wire=meta.get('ezDirectWire')
 req(isinstance(idx,str) and re.fullmatch('[a-f0-9]{64}',idx))
 req(isinstance(wire,str) and re.fullmatch('[a-f0-9]{64}',wire))
 req(idx!=e['TILT_BASELINE_INDEX_SHA256'])
 t=get('/v6/deployments/'+x['candidate_deployment']+'/files')
 if isinstance(t,dict):t=t.get('files',t.get('fileTree'))
 actual={}
 def walk(nodes,prefix=''):
  req(isinstance(nodes,list))
  for n in nodes:
   name=n['name'];req(isinstance(name,str) and name not in ('','.','..') and '/' not in name and '\\' not in name and not any(ord(ch)<32 or ord(ch)==127 for ch in name))
   k=prefix+name
   if n['type']=='directory':walk(n['children'],k+'/')
   else:
    req(n['type']=='file');k=k[4:] if k.startswith('src/') else k;uid=n.get('uid')
    req(k not in actual and isinstance(uid,str) and re.fullmatch('[a-f0-9]{40}',uid))
    req(not re.search(r'(?:^|/)(?:\.env(?:\.[^/]*)?|\.git)(?:/|$)|\.(?:php|zip|rar|7z|tar\.gz|map)$',k,re.I));actual[k]=uid
 walk(t);req(len(actual)==409 and 'index.html' in actual)
 req(sum(bool(re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)) for k in actual)==107)
 uid=actual['index.html'];req(uid!=e['TILT_BASELINE_INDEX_SHA1'])
 anchor()
 values={'TILT_CANDIDATE_INDEX_SHA1':uid,'TILT_CANDIDATE_INDEX_SHA256':idx,'TILT_CANDIDATE_WIRE':wire}
 for v in values.values():print('::add-mask::'+v,flush=True)
 if phase=='before':
  with open(e['GITHUB_ENV'],'a') as f:
   for k,v in values.items():f.write(k+'='+v+'\n')
 else:req(all(e.get(k)==v for k,v in values.items()))
 print('EZ_TILT_STAGE_METADATA result=pass phase='+phase+' files=409 tutorial=107 exact_alias=1 exact_source=1 sso_unchanged=1 readonly=1',flush=True)

if __name__=='__main__':
 try:main()
 except Exception as ex:
  print('EZ_TILT_STAGE_METADATA result=fail category='+('http_'+str(ex.code) if isinstance(ex,urllib.error.HTTPError) else 'validation_or_transport')+' readonly=1',flush=True)
  sys.exit(78)
