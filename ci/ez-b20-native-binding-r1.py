"""Generic B20 fresh native binding. Prior dual map and B19 proof are provenance only."""
import os,json,re,hashlib,importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('map20',Path(__file__).with_name('ez-b20-exact-compiled-map-r1.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);req=m.req
m.W=m.W/'b20-input'
S=m.P/'native-b20-binding.json';SUMMARY=m.P/'native-b20-fresh.json'
def admit(x,parent,prior,provenance):
 z=x.pop('b20_map_scope');p=x.pop('b20_map_provenance');expected=x.pop('b20_expected_digests')
 req(set(z)=={'source_repository','approved_control','approved_trigger','candidate_source','chain','union_numstat_sha256','candidate_parent','candidate_tree','parent_tree','approved_delta','hop_patch_sha256','prior_b18_map','prior_b18_fresh_map','prior_b18_digests','prior_b19_r1_failure','prior_b19_map','prior_b19_digests','prior_topbar_diagnostic_red'})
 req(z['source_repository']==x['source_repository'] and z['approved_control']==x['approved_control'] and z['approved_trigger']==x['approved_trigger'] and z['candidate_parent']==parent and z['prior_b19_digests']==prior)
 q=z['chain'];req(type(q)is list and len(q)==22 and set(q[0])=={'source'} and m.dig(q[0]['source'],40))
 req(all(set(v)=={'source','numstat_sha256'} and m.dig(v['source'],40) and m.dig(v['numstat_sha256'],64) for v in q[1:]))
 req(len({v['source'] for v in q})==22 and q[-2]['source']==z['candidate_parent'] and q[-1]['source']==z['candidate_source'])
 req(set(expected)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and (expected['canonical_count'],expected['wire_count'])==(413,409) and all(m.dig(expected[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')))
 def mask(q):
  if type(q)is str:print('::add-mask::'+q,flush=True)
  elif type(q)is list:
   for v in q:mask(v)
  elif type(q)is dict:
   for k,v in q.items():
    if k!='path':mask(v)
 mask(z);mask(p);mask(expected)
 provenance(z['prior_b18_map'],'ez-b18-exact-compiled-map-20261230-r1',{'compile_a':'success','compile_b':'success','verdict':'success'},b'run\n')
 provenance(z['prior_b18_fresh_map'],'ez-b18-fresh-dual-map-20261230-r1',{'compile_a':'success','compile_b':'success','verdict':'success'},b'operation=one-shot-demo-preview\n')
 provenance(z['prior_b19_r1_failure'],'ez-b19-exact-compiled-map-20261230-r1',{'compile_a':'success','compile_b':'failure','verdict':'failure'},b'run\n')
 provenance(z['prior_b19_map'],'ez-b19-exact-compiled-map-20261230-r2',{'compile_a':'success','compile_b':'success','verdict':'success'},b'run\n')
 m.prove_prior_topbar_diagnostic_red(z)
 provenance(p,'ez-b20-exact-compiled-map-20261230-r1',{'compile_a':'success','compile_b':'success','verdict':'success'},b'run\n')
 m.put(S,dict(scope=z,expected=expected))
def compile(dest,login_contract,expected_shop=None):
 x=json.loads(S.read_text(),object_pairs_hook=m.unique);z=x['scope']
 req(m.source_proof(z));login_contract(m.W/'source')
 if expected_shop is not None:req(m.git(m.W/'source','rev-parse','HEAD:src/views/shop/Shop.vue')==expected_shop)
 result,excluded=m.build(m.W/'source',dest,z['candidate_source'],'native-b20')
 req(result==x['expected'] and len(excluded)==4);m.put(SUMMARY,result);wire(dest)
 print('EZ_B20_NATIVE_FRESH exact4=1 canonical413=1 wire409=1 tutorials107=1 exclusions4=1 prior_map_vote0=1 no_values=1',flush=True)
 return {k:result[k] for k in ('canonical','wire','index1','index2')}
def wire(dest):
 x=json.loads(S.read_text(),object_pairs_hook=m.unique)['expected'];z=json.loads(SUMMARY.read_text(),object_pairs_hook=m.unique);req(z==x)
 data=m.files(dest);rows=[[k,m.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(data.items())];idx=data['index.html'].read_bytes()
 req(len(data)==409 and m.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['wire'] and hashlib.sha1(idx).hexdigest()==z['index1'] and m.h(idx)==z['index2'])
 return {k:z[k] for k in ('canonical','wire','index1','index2')}
