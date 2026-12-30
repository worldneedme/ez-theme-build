"""Generic exact preview stage. No alias write, production or project mutation."""
import base64,hashlib,json,os,re,shutil,subprocess,sys,time,urllib.error,urllib.parse,urllib.request,importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('m',Path(__file__).with_name('ez-b18-fixed-demo-stage-map-r1.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
P=m.P;W=m.W;req=m.req;h=m.h;dig=m.dig
cfg=P/'exact-fixed-demo-stage.json';wire=P/'exact-map-after-wire'
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def mapfiles(root):return m.files(root)
def blocked(k):return bool(re.search(r'(?:^|/)(?:\.env(?:\.[^/]*)?|\.git)(?:/|$)|\.(?:php|zip|rar|7z|tar\.gz|map)$',k,re.I))
def prove_compiled_map(x):
 q=x['compiled_map_provenance'];req(isinstance(q,dict) and set(q)=={'run_id','control','trigger'})
 req(type(q['run_id']) is int and q['run_id']>0 and dig(q['control'],40) and dig(q['trigger'],40) and q['control']!=q['trigger'])
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 suffix='ez-b18-exact-compiled-map-20261230-r1'
 branch='ci/'+suffix;path='.github/workflows/'+suffix+'.yml';marker='ci/'+suffix+'.request';c=q['control'];t=q['trigger'];rid=q['run_id']
 class NoProvenanceRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError('provenance redirect')
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoProvenanceRedirect())
 def get(resource):
  u='https://api.github.com/repos/'+repo+resource
  a=urllib.request.Request(u,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-compiled-map-provenance'},method='GET')
  with op.open(a,timeout=12) as r:
   req(r.status==200);b=r.read(2097153);req(len(b)<=2097152);return json.loads(b)
 r=get('/actions/runs/'+str(rid))
 req(r['id']==rid and r['run_attempt']==1 and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['path'] in (path,path+'@refs/heads/'+branch) and r['status']=='completed' and r['conclusion']=='success')
 req(r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower() and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner)
 a=get('/actions/runs?head_sha='+t+'&per_page=100')
 req(a['total_count']==1 and len(a['workflow_runs'])==1 and a['workflow_runs'][0]['id']==rid)
 wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['id']==r['workflow_id'] and wf['path']==path)
 z=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100')
 req(z['total_count']==3 and len(z['jobs'])==3 and {v['name']:v['conclusion'] for v in z['jobs']}=={'compile_a':'success','compile_b':'success','verdict':'success'} and all(v['status']=='completed' for v in z['jobs']))
 cmp=get('/compare/'+c+'...'+t);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==marker and cmp['files'][0]['status']=='added')
 commit=get('/git/commits/'+t);req([v['sha'] for v in commit['parents']]==[c])
 f=get('/contents/'+marker+'?ref='+t);req(base64.b64decode(f['content'])==b'run\n')
 print('EZ_B18_COMPILED_MAP_PROVENANCE exact=1 dual_success=1 unique_head=1 direct_marker=1 readonly=1 no_values=1',flush=True)

def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=m.unique)
 req(set(x)=={'map','compiled_map_provenance','expected','project_name','project','team','alias','previous_deployment','nonce','other_alias','previous_other_deployment'})
 req(type(x['map']) is dict and type(x['expected']) is dict)
 req(set(x['expected'])=={'canonical','wire','index1','index2','canonical_count','wire_count'} and all(dig(x['expected'][k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')) and (x['expected']['canonical_count'],x['expected']['wire_count'])==(413,409))
 for k,pattern in [('project_name',r'[a-z0-9-]+'),('project',r'prj_[A-Za-z0-9]+'),('team',r'team_[A-Za-z0-9]+'),('alias',r'[a-z0-9-]+\.vercel\.app'),('previous_deployment',r'dpl_[A-Za-z0-9]+'),('other_alias',r'[a-z0-9-]+\.vercel\.app'),('previous_other_deployment',r'dpl_[A-Za-z0-9]+'),('nonce',r'[a-f0-9]{64}')]:
  req(type(x[k])is str and re.fullmatch(pattern,x[k]));print('::add-mask::'+x[k],flush=True)
 req(x['alias']==x['project_name']+'.vercel.app' and 'demo' in x['project_name'] and x['other_alias']!=x['alias'] and x['other_alias'].startswith(x['project_name']+'-') and x['previous_other_deployment']!=x['previous_deployment'])
 for k in ('canonical','wire','index1','index2'):print('::add-mask::'+x['expected'][k],flush=True)
 for k in ('control','trigger'):req(dig(x['compiled_map_provenance'][k],40));print('::add-mask::'+x['compiled_map_provenance'][k],flush=True)
 os.environ['INPUT_JSON']=canon(x['map']);m.admit();prove_compiled_map(x)
 m.put(cfg,x);print('EZ_B18_STAGE_ADMIT exact=1 prior_map_closed=1 no_values=1 production=0',flush=True)
def build():
 x=json.loads(cfg.read_text());req(m.source_proof(x['map']))
 result,excluded=m.build(W/'source',wire,x['map']['candidate_source'],'candidate')
 req(result==x['expected'] and len(excluded)==4)
 for p in (W/'source',W/'before'):shutil.rmtree(p)
 print('EZ_B18_STAGE_BUILD exact_expected4=1 canonical413=1 wire409=1 tutorials107=1 source_inverse=1 source_cleanup=1 production=0 no_values=1',flush=True)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kw):return None
def stage():
 x=json.loads(cfg.read_text());x['candidate_source']=x['map']['candidate_source'];req(not (W/'source').exists() and not (W/'before').exists());tok=os.environ['VERCEL_TOKEN'];req(bool(tok.strip()))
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
  o=dep(x['other_alias']);req(ident(o)==x['previous_other_deployment'] and project(o)==x['project'] and o.get('readyState')=='READY')
 anchor();p=call('/v9/projects/'+x['project']);req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and type(p.get('ssoProtection')) is dict and p['ssoProtection'].get('deploymentType')=='all_except_custom_domains' and ('enabled' not in p['ssoProtection'] or p['ssoProtection']['enabled'] is True))
 z=mapfiles(wire);req(len(z)==409 and not any(blocked(k) for k in z));rows=[[k,h(p.read_bytes()),p.stat().st_size] for k,p in sorted(z.items())];req(h(canon(rows).encode())==x['expected']['wire'] and hashlib.sha1(z['index.html'].read_bytes()).hexdigest()==x['expected']['index1'] and h(z['index.html'].read_bytes())==x['expected']['index2']);files=[];manifest=[];uploaded=set();expected={}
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
 anchor();wh=h(json.dumps(manifest,ensure_ascii=True,separators=(',',':')).encode());meta={'ezDirectSource':x['candidate_source'],'ezDirectWire':wh,'ezDirectIndex':h(z['index.html'].read_bytes()),'ezDirectRelease':h((x['nonce']+os.environ['GITHUB_RUN_ID']).encode())}
 # Exactly one create. Never retry a create or write an alias.
 obj=call('/v13/deployments',{'name':x['project_name'],'project':x['project'],'autoAssignCustomDomains':False,'files':files,'projectSettings':{'framework':None,'buildCommand':None,'installCommand':None,'outputDirectory':'.'},'meta':meta})
 did=ident(obj);req(isinstance(did,str) and re.fullmatch(r'dpl_[A-Za-z0-9]+',did) and did not in (x['previous_deployment'],x['previous_other_deployment']));print('EZ_DIRECT_STAGE_CREATED id_sha256='+h(did.encode())+' alias_write=0 no_values=1',flush=True)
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
 walk(t);req(actual==expected)
 # Official documented v8 GET, raw readback of precisely one content-addressed index file,
 # no content/logs or new mutation. Metadata and actual uploaded bytes must all agree.
 response=call('/v8/deployments/'+did+'/files/'+expected['index.html'])
 req(isinstance(response,dict) and isinstance(response.get('data'),str) and len(response['data'])<=131072)
 raw_index=base64.b64decode(response['data'],validate=True)
 req(raw_index==z['index.html'].read_bytes() and hashlib.sha1(raw_index).hexdigest()==expected['index.html'] and h(raw_index)==meta['ezDirectIndex'])
 anchor();p=call('/v9/projects/'+x['project']);req(p.get('id')==x['project'] and p.get('name')==x['project_name'] and p.get('accountId')==x['team'] and type(p.get('ssoProtection')) is dict and p['ssoProtection'].get('deploymentType')=='all_except_custom_domains' and ('enabled' not in p['ssoProtection'] or p['ssoProtection']['enabled'] is True))
 final=dep(did);req(ident(final)==did and project(final)==x['project'] and final.get('readyState')=='READY' and final.get('target') is None and final.get('alias')==[] and all((final.get('meta')or{}).get(k)==v for k,v in meta.items()))
 settings=final.get('projectSettings');req(not isinstance(settings,dict) or 'outputDirectory' not in settings or settings['outputDirectory']=='.')
 print('EZ_DIRECT_STAGE result=pass files=409 source_bound=1 index_raw_exact=1 target_null=1 alias_empty=1 alias_write=0 production=0 no_values=1',flush=True)
 print('EZ_B18_FIXED_STAGE expected4=1 remote409=1 alias_unchanged=1 other_alias_unchanged=1 raw_index=1 production=0 no_values=1',flush=True)

if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','build','stage'));{'admit':admit,'build':build,'stage':stage}[sys.argv[1]]()
 except Exception as e:
  import traceback
  for row in traceback.extract_tb(e.__traceback__)[-4:]:print('EZ_STAGE_FAILURE function='+row.name+' line='+str(row.lineno)+' no_values=1',flush=True)
  print('EZ_STAGE_BLOCK class='+type(e).__name__+' production=0 no_values=1',flush=True);raise SystemExit(78)
