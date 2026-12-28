"""Exact local geometry experiment preview stage, never promote or assign an alias."""
import os,sys,json,time,re,hashlib,urllib.request,urllib.parse,urllib.error,importlib.util,shutil
from pathlib import Path
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('exact_ab_control',here/'ez-sync-ab-control.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
b=m.b
b.BRANCH='refs/heads/ci/ez-demo-direct-geometry-sync-stage-20261228-r1'
b.MARKER='ci/ez-demo-direct-geometry-sync-stage-20261228-r1.request'
def req(v):b.req(v)
def stage():
 x=b.cfgread();ref=b.read(b.D/'candidate.json')
 z=b.maps(b.P/'shop-period-after')
 req(len(z)==413 and {k for k in z if b.blocked(k)}==b.EXCLUDED)
 req(b.canonical(z)==ref['manifest'] and b.wire(z)==ref['wire'] and b.H(z['index.html'].read_bytes())==ref['index'])
 tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def call(path,body=None,extra=None,raw=False):
  url='https://api.vercel.com'+path+'?'+urllib.parse.urlencode({'teamId':x['team']})
  headers={'Authorization':'Bearer '+tok,'Accept':'application/json','User-Agent':'ez-demo-geometry-stage'}
  headers.update(extra or {})
  if body is not None and not raw:headers['Content-Type']='application/json';body=b.J(body).encode()
  q=urllib.request.Request(url,data=body,headers=headers,method='POST' if body is not None else 'GET')
  with opener.open(q,timeout=30) as r:
   data=r.read(8*1024*1024+1);req(len(data)<=8*1024*1024)
   return {} if raw or not data else json.loads(data,object_pairs_hook=b.uniq)
 def dep(id):return call('/v13/deployments/'+id)
 def ident(p):return p.get('id') or p.get('uid')
 def project(p):return p.get('projectId') or (p.get('project') or {}).get('id')
 def anchor():
  p=dep(x['alias']);req(ident(p)==x['deployment'] and project(p)==x['project'] and p.get('readyState')=='READY')
 anchor();p=call('/v9/projects/'+x['project'])
 req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and (p.get('ssoProtection')or{}).get('deploymentType')=='all_except_custom_domains')
 files=[];expected={};rows=[];uploaded=set()
 for k,path in sorted(z.items()):
  if k in b.EXCLUDED:continue
  req(not b.blocked(k));data=path.read_bytes();sha=b.S(data);size=len(data)
  if sha not in uploaded:
   for attempt in range(4):
    try:
     call('/v2/files',data,{'Content-Type':'application/octet-stream','x-vercel-digest':sha,'Content-Length':str(size)},True);break
    except urllib.error.HTTPError as e:
     if e.code not in (408,429,500,502,503,504) or attempt==3:raise
     time.sleep(2**attempt)
   uploaded.add(sha)
  files.append({'file':k,'sha':sha,'size':size});expected[k]=sha;rows.append([k,b.H(data),size])
 req(len(files)==len(expected)==409 and b.H(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==ref['wire'])
 anchor()
 # Only one create, preview target omitted, explicit static output root, no alias calls.
 # Private source/project/deployment IDs stay in protected API metadata or masked runner memory.
 meta={'ezDirectSource':x['experimental_source'],'ezDirectWire':ref['wire'],'ezDirectIndex':ref['index'],'ezDirectRelease':b.H((x['approved_trigger']+os.environ['GITHUB_RUN_ID']).encode())}
 payload={'name':x['project_name'],'project':x['project'],'autoAssignCustomDomains':False,'files':files,'meta':meta,'projectSettings':{'framework':None,'buildCommand':None,'installCommand':None,'outputDirectory':'.'}}
 new=call('/v13/deployments',payload)
 did=ident(new);req(isinstance(did,str) and re.fullmatch(r'dpl_[A-Za-z0-9]+',did) and did not in (x['deployment'],x['stage_deployment']))
 # Commitment lets operator identify the exact preview via private Vercel connector.
 print('EZ_GEOMETRY_STAGE_PREVIEW_CREATED id_sha256='+b.H(did.encode())+' alias_write=0',flush=True)
 for _ in range(30):
  p=dep(did);req(ident(p)==did and project(p)==x['project'] and p.get('target') in (None,'preview') and all((p.get('meta')or{}).get(k)==v for k,v in meta.items()))
  if p.get('readyState')=='READY':break
  req(p.get('readyState') not in ('ERROR','CANCELED','BLOCKED'));time.sleep(5)
 else:raise RuntimeError()
 settings=p.get('projectSettings')
 # If deployment details include settings, require exact static output. The create payload is pinned regardless.
 settings_readback=isinstance(settings,dict) and 'outputDirectory' in settings
 if settings_readback:req(settings['outputDirectory']=='.')
 tree=call('/v6/deployments/'+did+'/files')
 if isinstance(tree,dict):tree=tree.get('files',tree.get('fileTree'))
 actual={}
 def walk(nodes,prefix=''):
  req(isinstance(nodes,list))
  for n in nodes:
   name=n['name'];req(isinstance(name,str) and name not in ('','.','..') and '/' not in name and not any(ord(c)<32 for c in name));k=prefix+name
   if n['type']=='directory':walk(n['children'],k+'/')
   else:
    req(n['type']=='file');k=k[4:] if k.startswith('src/') else k
    req(k not in actual and re.fullmatch('[a-f0-9]{40}',n.get('uid','')));actual[k]=n['uid']
 walk(tree);req(actual==expected)
 anchor();p=call('/v9/projects/'+x['project'])
 req((p.get('ssoProtection')or{}).get('deploymentType')=='all_except_custom_domains')
 # The separate fixed readback repeats original A metadata/wire+public GET without alias mutation.
 print('EZ_GEOMETRY_STAGE result=pass protected_preview=1 exact409=1 canonical413=1 tutorials107=1 static_output_dot_requested=1 static_output_dot_readback='+str(int(settings_readback))+' metadata_exact=1 alias_unchanged=1 live_verified=0 release_eligible=0 production=0',flush=True)
if __name__=='__main__':
 try:
  os.umask(0o077);m.validate_inputs();req((m.ROLE,m.ARM)==('B','b1'))
  action=sys.argv[1];{'admit':b.admit,'remote':b.remotecheck,'prepare':m.prepare,'stage':stage}[action]()
 except Exception as e:print('EZ_GEOMETRY_STAGE_FAIL class='+('http_'+str(e.code) if isinstance(e,urllib.error.HTTPError) else type(e).__name__)+' alias_write=0 production=0 no_values=1',flush=True);sys.exit(78)
