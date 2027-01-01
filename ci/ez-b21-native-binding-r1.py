"""Generic B21 fresh native binding. Prior dual map and B20 proof are provenance only."""
import os,json,re,hashlib,importlib.util,urllib.request
from pathlib import Path
spec=importlib.util.spec_from_file_location('map21',Path(__file__).with_name('ez-b21-exact-compiled-map-r2.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);req=m.req
m.W=m.W/'b21-input'
S=m.P/'native-b21-binding.json';SUMMARY=m.P/'native-b21-fresh.json'
def admit(x,parent,prior,provenance):
 z=x.pop('b21_map_scope');p=x.pop('b21_map_provenance');expected=x.pop('b21_expected_digests')
 req(set(z)=={'source_repository','approved_control','approved_trigger','candidate_source','chain','union_numstat_sha256','candidate_parent','candidate_tree','parent_tree','approved_delta','hop_patch_sha256','prior_b18_map','prior_b18_fresh_map','prior_b18_digests','prior_b19_r1_failure','prior_b19_map','prior_b19_digests','prior_topbar_diagnostic_red','prior_b20_map','prior_b20_digests','approved_insertion','approved_light_stops','prior_b20_paired_fullband','prior_b20_paired_s47','prior_b21_r1_failure'})
 req(z['source_repository']==x['source_repository'] and z['approved_control']==x['approved_control'] and z['approved_trigger']==x['approved_trigger'] and z['candidate_parent']==parent and z['prior_b20_digests']==prior)
 q=z['chain'];req(type(q)is list and len(q)==23 and set(q[0])=={'source'} and m.dig(q[0]['source'],40))
 req(all(set(v)=={'source','numstat_sha256'} and m.dig(v['source'],40) and m.dig(v['numstat_sha256'],64) for v in q[1:]))
 req(len({v['source'] for v in q})==23 and q[-2]['source']==z['candidate_parent'] and q[-1]['source']==z['candidate_source'])
 req(set(expected)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and (expected['canonical_count'],expected['wire_count'])==(413,409) and all(m.dig(expected[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')))
 def mask(q):
  if type(q)is str:print('::add-mask::'+q,flush=True)
  elif type(q)is list:
   for v in q:mask(v)
  elif type(q)is dict:
   for k,v in q.items():
    if k not in ('path','approved_light_stops'):mask(v)
 mask(z);mask(p);mask(expected)
 provenance(z['prior_b18_map'],'ez-b18-exact-compiled-map-20261230-r1',{'compile_a':'success','compile_b':'success','verdict':'success'},b'run\n')
 provenance(z['prior_b18_fresh_map'],'ez-b18-fresh-dual-map-20261230-r1',{'compile_a':'success','compile_b':'success','verdict':'success'},b'operation=one-shot-demo-preview\n')
 provenance(z['prior_b19_r1_failure'],'ez-b19-exact-compiled-map-20261230-r1',{'compile_a':'success','compile_b':'failure','verdict':'failure'},b'run\n')
 provenance(z['prior_b19_map'],'ez-b19-exact-compiled-map-20261230-r2',{'compile_a':'success','compile_b':'success','verdict':'success'},b'run\n')
 m.prove_prior_topbar_diagnostic_red(z)
 provenance(z['prior_b20_map'],'ez-b20-exact-compiled-map-20261230-r1',{'compile_a':'success','compile_b':'success','verdict':'success'},b'run\n')
 m.prove_paired(z,'prior_b20_paired_fullband',True);m.prove_paired(z,'prior_b20_paired_s47',False)
 m.validate_light_specs(z['approved_light_stops'])
 r=z['prior_b21_r1_failure'];req(type(r)is dict and set(r)=={'run_id','control','trigger','job_compile_a','job_compile_b','job_verdict'})
 req(all(type(r[k])is int and r[k]>0 for k in ('job_compile_a','job_compile_b','job_verdict')))
 req(r=={'run_id':52924585369,'control':'118c22d792d88cfebdabc5aeee0df4906ff8a934','trigger':'14c81b688fd945b81283038d6646a07afd151dab','job_compile_a':163852515619,'job_compile_b':163852515065,'job_verdict':163853269749})
 m.prove_compiled_map({'compiled_map_provenance':{k:r[k] for k in ('run_id','control','trigger')},'suffix':'ez-b21-exact-compiled-map-20261231-r1','marker':b'run\n','outcomes':{'compile_a':'success','compile_b':'failure','verdict':'failure'},'job_ids':{k:r['job_'+k] for k in ('compile_a','compile_b','verdict')}})
 req(p=={'run_id':52931833849,'control':'0fa857b9eb35345d4c5b03a7130c3658f91d3770','trigger':'fc4c38b1ab0a8de7ae449c9ce2e7557188890bd3','job_compile_a':163876328114,'job_compile_b':163876328562,'job_verdict':163877280045})
 provenance({k:p[k] for k in ('run_id','control','trigger')},'ez-b21-exact-compiled-map-20261231-r2',{'compile_a':'success','compile_b':'success','verdict':'success'},b'run\n')
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError()
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 repo=os.environ['GITHUB_REPOSITORY'];token=os.environ['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 q=urllib.request.Request('https://api.github.com/repos/'+repo+'/actions/runs/'+str(p['run_id'])+'/jobs?filter=latest&per_page=100',headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-b21-native-proof'},method='GET')
 with op.open(q,timeout=15) as f:
  raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);jobs=json.loads(raw,object_pairs_hook=m.unique)
 req(jobs['total_count']==len(jobs['jobs'])==3 and {v['name']:v['id'] for v in jobs['jobs']}=={k:p['job_'+k] for k in ('compile_a','compile_b','verdict')} and all(v['status']=='completed' and v['conclusion']=='success' and v['run_id']==p['run_id'] for v in jobs['jobs']))
 steps={'compile_a':'Exact B20 parent and fresh B21 source-inverse dual map proof','compile_b':'Exact B20 parent and fresh B21 source-inverse closed map proof'}
 req(all(any(u['name']==steps[v['name']] and u['conclusion']=='success' for u in v['steps']) for v in jobs['jobs'] if v['name']!='verdict'))
 print('EZ_B21_NATIVE_MAP_R2 exact_job_ids=1 prior_r1_red=1 no_vote_transfer=1 no_values=1',flush=True)
 m.put(S,dict(scope=z,expected=expected))
def compile(dest,login_contract,expected_shop=None):
 x=json.loads(S.read_text(),object_pairs_hook=m.unique);z=x['scope']
 req(m.source_proof(z));login_contract(m.W/'source')
 if expected_shop is not None:req(m.git(m.W/'source','rev-parse','HEAD:src/views/shop/Shop.vue')==expected_shop)
 result,excluded=m.build(m.W/'source',dest,z['candidate_source'],'native-b21')
 req(result==x['expected'] and len(excluded)==4);m.put(SUMMARY,result);wire(dest)
 print('EZ_B21_NATIVE_FRESH exact4=1 canonical413=1 wire409=1 tutorials107=1 exclusions4=1 prior_map_vote0=1 no_values=1',flush=True)
 return {k:result[k] for k in ('canonical','wire','index1','index2')}
def wire(dest):
 x=json.loads(S.read_text(),object_pairs_hook=m.unique)['expected'];z=json.loads(SUMMARY.read_text(),object_pairs_hook=m.unique);req(z==x)
 data=m.files(dest);rows=[[k,m.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(data.items())];idx=data['index.html'].read_bytes()
 req(len(data)==409 and m.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['wire'] and hashlib.sha1(idx).hexdigest()==z['index1'] and m.h(idx)==z['index2'])
 return {k:z[k] for k in ('canonical','wire','index1','index2')}
