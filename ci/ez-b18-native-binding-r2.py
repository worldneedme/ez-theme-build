"""Generic fresh B18 native binding, prior dual compilation is not a native vote."""
import os,json,re,hashlib,base64,importlib.util,urllib.request
from pathlib import Path
spec=importlib.util.spec_from_file_location('map18',Path(__file__).with_name('ez-b18-exact-compiled-map-r1.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);req=m.req
m.W=m.W/'b18-input'
S=m.P/'native-b18-binding.json';SUMMARY=m.P/'native-b18-fresh.json'
def provenance(z,suffix,expected,marker_bytes=b'run\n'):
 req(set(z)=={'run_id','control','trigger'} and type(z['run_id'])is int and m.dig(z['control'],40) and m.dig(z['trigger'],40))
 token=os.environ['GH_ADMISSION_TOKEN'];req(bool(token.strip()));repo=os.environ['GITHUB_REPOSITORY'];owner=os.environ['GITHUB_REPOSITORY_OWNER'].lower()
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*a,**k):raise RuntimeError()
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def get(path):
  q=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-b16-native-proof'},method='GET')
  with op.open(q,timeout=15) as f:raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);return json.loads(raw)
 rid=z['run_id'];c=z['control'];t=z['trigger'];r=get('/actions/runs/'+str(rid));branch='ci/'+suffix;path='.github/workflows/'+suffix+'.yml';marker=branch+'.request'
 req(r['id']==rid and r['head_sha']==t and r['head_branch']==branch and r['path'].split('@')[0]==path and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed')
 req(r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner and r['repository']['full_name'].lower()==repo.lower())
 req(r['conclusion']==('success' if all(v=='success' for v in expected.values()) else 'failure'))
 z0=get('/actions/runs?head_sha='+t+'&per_page=100');req(z0['total_count']==len(z0['workflow_runs'])==1 and z0['workflow_runs'][0]['id']==rid)
 jobs=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100');req(jobs['total_count']==len(jobs['jobs'])==len(expected) and {v['name']:v['conclusion'] for v in jobs['jobs']}==expected and all(v['status']=='completed' and v['run_id']==rid for v in jobs['jobs']))
 diff=get('/compare/'+c+'...'+t);req(diff['ahead_by']==1 and diff['behind_by']==0 and len(diff['files'])==1 and diff['files'][0]['filename']==marker and diff['files'][0]['status']=='added')
 req([v['sha'] for v in get('/git/commits/'+t)['parents']]==[c] and base64.b64decode(get('/contents/'+marker+'?ref='+t)['content'])==marker_bytes)
 print('EZ_B18_NATIVE_PRIOR exact=1 prior_vote0=1 no_values=1',flush=True)
def chain_shape(z):
 q=z.get('chain')
 req(type(q)is list and len(q)==20 and all(type(v)is dict for v in q))
 req(set(q[0])=={'source'} and m.dig(q[0]['source'],40))
 req(all(set(v)=={'source','numstat_sha256'} and m.dig(v['source'],40) and m.dig(v['numstat_sha256'],64) for v in q[1:]))
 req(len({v['source'] for v in q})==20 and q[-3]['source']==z['candidate_parent'] and q[-1]['source']==z['candidate_source'])
 return True
def admit(x,parent,prior):
 z=x.pop('b18_map_scope');p=x.pop('b18_map_provenance');expected=x.pop('b18_expected_digests')
 req(set(z)=={'source_repository','approved_control','approved_trigger','candidate_source','chain','union_numstat_sha256','candidate_parent','candidate_tree','parent_tree','approved_delta','hop_patch_sha256','prior_b17_map','prior_b17_digests'})
 req(z['source_repository']==x['source_repository'] and z['approved_control']==x['approved_control'] and z['approved_trigger']==x['approved_trigger'] and z['candidate_parent']==parent and z['prior_b17_digests']==prior)
 req(chain_shape(z))
 req(set(expected)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and (expected['canonical_count'],expected['wire_count'])==(413,409) and all(m.dig(expected[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')))
 def mask(q):
  if type(q)is str:print('::add-mask::'+q,flush=True)
  elif type(q)is list:
   for v in q:mask(v)
  elif type(q)is dict:
   for k,v in q.items():
    if k!='path':mask(v)
 mask(z);mask(p);mask(expected)
 m.prove_compiled_map({'compiled_map_provenance':z['prior_b17_map']})
 provenance(p,'ez-b18-exact-compiled-map-20261230-r1',{'compile_a':'success','compile_b':'success','verdict':'success'})
 req(not S.exists());m.put(S,dict(scope=z,expected=expected))
def login_contract(src):
 app=(src/'src/App.vue').read_text()
 toast=(src/'src/components/common/Toast.vue').read_text()
 req(len(re.findall(r':login-entrance\s*=\s*"\$route\.name\s*===\s*\'Login\'"',app))==1)
 req(len(re.findall(r'loginEntrance\s*:\s*\{\s*type:\s*Boolean,\s*default:\s*false\s*\}',toast))==1)
 req(toast.count('toast-login-entrance')==2 and len(re.findall(r'\x27toast-login-entrance\x27\s*:\s*loginEntrance',toast))==1)
 sel='.toast-container.toast-login-entrance .toast.toast-show:not(.toast-list-leave-active):not(.toast-list-leave-to)'
 req(toast.count(sel)==1)
 block=toast.split(sel,1)[1]
 req(block.lstrip().startswith('{'));block=block.split('}',1)[0]
 for rx in (r'opacity:\s*1\s*;',r'transition-property:\s*all,\s*opacity\s*;',r'transition-duration:\s*0\.4s,\s*0s\s*;',r'transition-delay:\s*0s,\s*0s\s*;',r'\.toast-list-enter-active\s*\{\s*transition-delay:\s*0\.1s,\s*0s\s*;'):
  req(len(re.findall(rx,block))==1)
 req('!important' not in block and 'transform:' not in block)
 print('EZ_B18_LOGIN_CONTRACT shown_only=1 nonleave=1 login_only=1 default_false=1 opacity_zero_timing=1 other_transition_retained=1 no_values=1',flush=True)
def compile(dest,expected_shop=None):
 x=json.loads(S.read_text(),object_pairs_hook=m.unique);z=x['scope']
 m.source_proof(z);login_contract(m.W/'source')
 if expected_shop is not None:req(m.git(m.W/'source','rev-parse','HEAD:src/views/shop/Shop.vue')==expected_shop)
 result,excluded=m.build(m.W/'source',dest,z['candidate_source'],'native-b18')
 req(result==x['expected'] and len(excluded)==4);m.put(SUMMARY,result);wire(dest)
 print('EZ_B18_NATIVE_FRESH exact4=1 canonical413=1 wire409=1 tutorials107=1 exclusions4=1 prior_map_vote0=1 no_values=1',flush=True)
 return {k:result[k] for k in ('canonical','wire','index1','index2')}
def wire(dest):
 x=json.loads(S.read_text(),object_pairs_hook=m.unique)['expected'];z=json.loads(SUMMARY.read_text(),object_pairs_hook=m.unique);req(z==x)
 data=m.files(dest);rows=[[k,m.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(data.items())];idx=data['index.html'].read_bytes()
 req(len(data)==409 and m.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['wire'] and hashlib.sha1(idx).hexdigest()==z['index1'] and m.h(idx)==z['index2'])
 return {k:z[k] for k in ('canonical','wire','index1','index2')}
