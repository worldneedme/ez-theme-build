"""Generic protected preview stage. Call only in token-isolated step after strict native CH/WK receipt validation."""
import hashlib,json,os,re,stat,sys,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
P=Path(os.environ['RUNNER_TEMP'])
WIRE=P/'ez-tilt-wire'
STAGE_RECEIPT=P/'ez-tilt-stage-receipt.json'

def req(v):
 if not v:raise RuntimeError()

def h(b):return hashlib.sha256(b).hexdigest()
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True)

def mapfiles(root):
 req(root.is_dir() and not root.is_symlink())
 paths=list(root.rglob('*'))
 req(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths))
 z={p.relative_to(root).as_posix():p for p in paths if p.is_file()}
 req(all(not any(ord(c)<32 for c in k) and '..' not in k.split('/') for k in z))
 return z
def blocked(k):
 return bool(re.search(r'(?:^|/)(?:\.env(?:\.[^/]*)?|\.git)(?:/|$)|\.(?:php|zip|rar|7z|tar\.gz|map)$',k,re.I))

def safe_map():
 z=mapfiles(WIRE)
 req(len(z)==409 and 'index.html' in z and not any(blocked(k) for k in z))
 req(sum(bool(re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)) for k in z)==107)
 manifest=[[k,h(p.read_bytes()),p.stat().st_size] for k,p in sorted(z.items())]
 wh=h(json.dumps(manifest,ensure_ascii=True,separators=(',',':')).encode())
 i=z['index.html'].read_bytes()
 return z,wh,h(i),hashlib.sha1(i).hexdigest()

def load_binding():
 e=os.environ
 aliases={'source':'TILT_CANDIDATE_SOURCE','previous_deployment':'TILT_BASELINE_DEPLOYMENT','project_name':'TILT_PROJECT_NAME','project':'TILT_PROJECT','team':'TILT_TEAM','alias':'TILT_ALIAS','wire_sha256':'TILT_CANDIDATE_WIRE','index_sha256':'TILT_CANDIDATE_INDEX_SHA256','index_sha1':'TILT_CANDIDATE_INDEX_SHA1','nonce':'TILT_NONCE'}
 x={k:e[v] for k,v in aliases.items()}
 pats={'source':r'[a-f0-9]{40}','previous_deployment':r'dpl_[A-Za-z0-9]+','project_name':r'[a-z0-9-]+','project':r'prj_[A-Za-z0-9]+','team':r'team_[A-Za-z0-9]+','alias':r'[a-z0-9-]+\.vercel\.app','wire_sha256':r'[a-f0-9]{64}','index_sha256':r'[a-f0-9]{64}','index_sha1':r'[a-f0-9]{40}','nonce':r'[a-f0-9]{64}'}
 req(all(re.fullmatch(pats[k],v) for k,v in x.items()))
 req(x['alias']==x['project_name']+'.vercel.app' and 'demo' in x['project_name'])
 req(e['GITHUB_RUN_ATTEMPT']=='1' and re.fullmatch(r'[1-9][0-9]*',e['GITHUB_RUN_ID']))
 return x
def read_private(p,limit):
 req(p.is_file() and not p.is_symlink() and stat.S_IMODE(p.stat().st_mode)==0o600 and 0<p.stat().st_size<=limit)
 return p.read_bytes()

def validate_native_binding(x):
 # Trusted native validation writes per-engine private proofs only after checking
 # every strict assertion. Rehash the original receipt along with wire/index.
 receipt_hashes=[]
 for engine in ('chromium','webkit'):
  p=P/('ez-tilt-proof-'+engine+'.json')
  raw=read_private(p,4096);r=json.loads(raw)
  req(set(r)=={'schema','engine','strict_pass','index_sha256','wire_sha256','receipt_sha256','run_id'})
  req(type(r['schema']) is int and r['schema']==1 and r['engine']==engine and r['strict_pass'] is True and r['run_id']==os.environ['GITHUB_RUN_ID'])
  req(r['wire_sha256']==x['wire_sha256'] and r['index_sha256']==x['index_sha256'])
  actual=P/('hark-real-notice-screenshots-'+engine)/'receipt.json'
  req(re.fullmatch(r'[a-f0-9]{64}',r['receipt_sha256']) and h(read_private(actual,2*1024*1024))==r['receipt_sha256'])
  receipt_hashes.append(h(raw))
 return h(canon(receipt_hashes).encode())

class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kw):return None

def stage(x,z,proof):
 # Read token only after source/proof/digest checks above.
 tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
 headers={'Authorization':'Bearer '+tok,'Accept':'application/json','User-Agent':'ez-demo-ci'}
 def call(path,body=None,extra=None,raw=False):
  url='https://api.vercel.com'+path+'?'+urllib.parse.urlencode({'teamId':x['team']});hd=dict(headers);hd.update(extra or {})
  if body is not None and not raw:hd['Content-Type']='application/json';body=canon(body).encode()
  q=urllib.request.Request(url,data=body,headers=hd,method='POST' if body is not None else 'GET')
  with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(q,timeout=30) as r:
   b=r.read(8*1024*1024+1);req(len(b)<=8*1024*1024);return {} if raw or not b else json.loads(b)
 def dep(id):return call('/v13/deployments/'+id)
 def ident(obj):return obj.get('id') or obj.get('uid')
 def project(obj):return obj.get('projectId') or (obj.get('project') or {}).get('id')
 def anchor():
  t=dep(x['alias']);req(ident(t)==x['previous_deployment'] and project(t)==x['project'] and t.get('readyState')=='READY')
 anchor();p=call('/v9/projects/'+x['project'])
 req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and (p.get('ssoProtection')or{}).get('deploymentType')=='all_except_custom_domains')
 files=[];manifest=[];uploaded=set();expected={}
 for k,path in sorted(z.items()):
  b=path.read_bytes();digest=hashlib.sha1(b).hexdigest();size=len(b)
  if digest not in uploaded:
   for a in range(4):
    try:call('/v2/files',b,{'Content-Type':'application/octet-stream','x-vercel-digest':digest,'Content-Length':str(size)},True);break
    except urllib.error.HTTPError as e:
     if e.code not in (408,429,500,502,503,504) or a==3:raise
     time.sleep(2**a)
   uploaded.add(digest)
  files.append({'file':k,'sha':digest,'size':size});expected[k]=digest;manifest.append([k,h(b),size])
 wh=h(json.dumps(manifest,ensure_ascii=True,separators=(',',':')).encode())
 req(wh==x['wire_sha256'] and h(z['index.html'].read_bytes())==x['index_sha256'] and hashlib.sha1(z['index.html'].read_bytes()).hexdigest()==x['index_sha1'])
 anchor()
 meta={'ezDirectSource':x['source'],'ezDirectWire':wh,'ezDirectIndex':x['index_sha256'],'ezDirectRelease':h((x['nonce']+os.environ['GITHUB_RUN_ID']).encode()),'ezDirectNativeProof':proof}
 # Exactly one create (no retry, no alias or promotion). Preview target omitted.
 obj=call('/v13/deployments',{'name':x['project_name'],'project':x['project'],'files':files,'projectSettings':{'framework':None,'outputDirectory':'.'},'meta':meta})
 did=ident(obj);req(isinstance(did,str) and re.fullmatch(r'dpl_[A-Za-z0-9]+',did) and did!=x['previous_deployment'])
 print('EZ_DIRECT_STAGE_CREATED created=1 alias_write=0 no_values=1',flush=True)
 for _ in range(30):
  st=dep(did);req(ident(st)==did and project(st)==x['project'] and st.get('target') in (None,'preview') and all((st.get('meta')or{}).get(k)==v for k,v in meta.items()))
  if st.get('readyState')=='READY':break
  req(st.get('readyState') not in ('ERROR','CANCELED','BLOCKED'));time.sleep(5)
 else:raise RuntimeError()
 t=call('/v6/deployments/'+did+'/files')
 if isinstance(t,dict):t=t.get('files',t.get('fileTree'))
 actual={}
 def walk(nodes,prefix=''):
  req(isinstance(nodes,list))
  for n in nodes:
   name=n['name'];req(isinstance(name,str) and name not in ('','.','..') and '/' not in name);k=prefix+name
   if n['type']=='directory':walk(n['children'],k+'/')
   else:
    req(n['type']=='file');k=k[4:] if k.startswith('src/') else k;req(k not in actual);actual[k]=n.get('uid')
 walk(t);req(actual==expected);anchor()
 # Receipt is runner-local only and never uploaded to Public.
 receipt={'schema':1,'run_id':os.environ['GITHUB_RUN_ID'],'source':x['source'],'baseline_deployment':x['previous_deployment'],'deployment':did,'index_sha1':x['index_sha1'],'index_sha256':x['index_sha256'],'wire_sha256':wh,'files':409,'preview':True,'alias_unchanged':True,'production':False}
 fd=os.open(STAGE_RECEIPT,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(canon(receipt))
 req(stat.S_IMODE(STAGE_RECEIPT.stat().st_mode)==0o600)
 print('EZ_DIRECT_STAGE result=pass files=409 source_bound=1 native_bound=1 alias_write=0 production=0 no_values=1',flush=True)

def main():
 os.umask(0o077);req(not STAGE_RECEIPT.exists())
 x=load_binding();z,wh,ih,i1=safe_map()
 req((wh,ih,i1)==(x['wire_sha256'],x['index_sha256'],x['index_sha1']))
 proof=validate_native_binding(x)
 print('EZ_DIRECT_STAGE_ADMISSION pass native_2=1 wire_exact=1 no_values=1',flush=True)
 stage(x,z,proof)
if __name__=='__main__':
 try:main()
 except Exception as e:
  print('EZ_DIRECT_STAGE result=fail class='+('http_'+str(e.code) if isinstance(e,urllib.error.HTTPError) else type(e).__name__)+' alias_write=0 production=0 no_values=1',flush=True);sys.exit(78)
