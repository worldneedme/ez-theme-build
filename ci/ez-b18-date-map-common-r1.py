"""B18 date controls: exact common immutable compiled-map module, private scope only."""
import base64,hashlib,importlib.util,json,os,re,sys,urllib.parse,urllib.request
from pathlib import Path
spec=importlib.util.spec_from_file_location('immutable_b18_map',Path(__file__).with_name('ez-b18-exact-compiled-map-r1.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
req=m.req
scope=m.P/'b18-date-map-private.json';summary=m.P/'b18-date-wire-private.json'
def admit_scope(x):
 a=x.pop('b18_map');p=x.pop('b18_map_actual');d=x.pop('b18_actual_digests')
 req(set(a)=={'source_repository','approved_control','approved_trigger','candidate_source','chain','union_numstat_sha256','candidate_parent','candidate_tree','parent_tree','approved_delta','hop_patch_sha256','prior_b17_map','prior_b17_digests'})
 for k in ('approved_control','approved_trigger','candidate_source','candidate_parent','candidate_tree','parent_tree'):req(m.dig(a[k],40))
 req(a['source_repository']==x['source_repository'] and a['approved_control']==x['approved_control'] and a['approved_trigger']==x['approved_trigger'] and a['candidate_parent']!=x['b12_source'] and m.dig(a['union_numstat_sha256'],64))
 q=a['chain'];req(type(q)is list and len(q)==20 and set(q[0])=={'source'} and m.dig(q[0]['source'],40))
 for v in q[1:]:req(set(v)=={'source','numstat_sha256'} and m.dig(v['source'],40) and m.dig(v['numstat_sha256'],64))
 req(len({v['source'] for v in q})==20 and q[-8]['source']==x['b12_source'] and q[-3]['source']==a['candidate_parent'] and q[-1]['source']==a['candidate_source'])
 delta=a['approved_delta'];req(type(delta)is list and len(delta)==2 and {u['path'] for u in delta}==m.PATHS and [u['path'] for u in delta]==sorted(m.PATHS) and m.dig(a['hop_patch_sha256'],64))
 for u in delta:
  req(set(u)=={'path','before_blob','after_blob','before_sha256','after_sha256','additions','deletions','patch_sha256'})
  req(all(m.dig(u[k],40 if 'blob' in k else 64) for k in ('before_blob','after_blob','before_sha256','after_sha256','patch_sha256')) and u['before_blob']!=u['after_blob'] and u['before_sha256']!=u['after_sha256'])
  req(all(type(u[k])is int and 0<=u[k]<=32 for k in ('additions','deletions')) and u['additions']+u['deletions']>0)
 for v in (a['prior_b17_digests'],d):
  req(set(v)=={'canonical','wire','index1','index2','canonical_count','wire_count'} and all(m.dig(v[k],40 if k=='index1' else 64) for k in ('canonical','wire','index1','index2')) and (v['canonical_count'],v['wire_count'])==(413,409))
 pp=a['prior_b17_map'];req(set(pp)=={'run_id','control','trigger'} and type(pp['run_id'])is int and pp['run_id']>0 and m.dig(pp['control'],40) and m.dig(pp['trigger'],40))
 req(set(p)=={'run_id','control','trigger','job_compile_a','job_compile_b','job_verdict'} and type(p['run_id']) is int and p['run_id']>0 and m.dig(p['control'],40) and m.dig(p['trigger'],40) and p['control']!=p['trigger'] and all(type(p[k])is int and p[k]>0 for k in ('job_compile_a','job_compile_b','job_verdict')))
 def mask(v):
  if isinstance(v,str):print('::add-mask::'+v,flush=True)
  elif isinstance(v,list):
   for z in v:mask(z)
  elif isinstance(v,dict):
   for k,z in v.items():
    if k!='path':mask(z)
 mask(a);mask(p);mask(d)
 # Prior proof metadata read only; no raw log or scope data.
 m.prove_compiled_map({'compiled_map_provenance':pp})
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();token=e['GH_ADMISSION_TOKEN'];req(bool(token.strip()))
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError()
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def get(path):
  q=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-b18-date-provenance'},method='GET')
  with op.open(q,timeout=12) as r:
   raw=r.read(2097153);req(r.status==200 and len(raw)<=2097152);return json.loads(raw)
 suffix='ez-b18-exact-compiled-map-20261230-r1';branch='ci/'+suffix;path='.github/workflows/'+suffix+'.yml';marker='ci/'+suffix+'.request';c=p['control'];t=p['trigger'];rid=p['run_id']
 r=get('/actions/runs/'+str(rid));req(r['id']==rid and r['run_attempt']==1 and r['head_sha']==t and r['head_branch']==branch and r['event']=='push' and r['path'] in (path,path+'@refs/heads/'+branch) and r['status']=='completed' and r['conclusion']=='success' and r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower() and r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner)
 runs=get('/actions/runs?head_sha='+t+'&per_page=100');req(runs['total_count']==len(runs['workflow_runs'])==1 and runs['workflow_runs'][0]['id']==rid)
 wf=get('/actions/workflows/'+str(r['workflow_id']));req(wf['path']==path)
 jobs=get('/actions/runs/'+str(rid)+'/jobs?filter=latest&per_page=100');req(jobs['total_count']==len(jobs['jobs'])==3 and {j['name']:j['id'] for j in jobs['jobs']}=={'compile_a':p['job_compile_a'],'compile_b':p['job_compile_b'],'verdict':p['job_verdict']} and all(j['status']=='completed' and j['conclusion']=='success' and j['run_id']==rid for j in jobs['jobs']))
 expected_steps={'compile_a':'Exact B17 parent and fresh B18 source-inverse dual map proof','compile_b':'Exact B17 parent and fresh B18 source-inverse closed map proof'}
 req(all(any(s['name']==expected_steps[j['name']] and s['conclusion']=='success' for s in j['steps']) for j in jobs['jobs'] if j['name']!='verdict'))
 cmp=get('/compare/'+c+'...'+t);req(cmp['ahead_by']==1 and cmp['behind_by']==0 and len(cmp['files'])==1 and cmp['files'][0]['filename']==marker and cmp['files'][0]['status']=='added')
 commit=get('/git/commits/'+t);req([v['sha'] for v in commit['parents']]==[c])
 f=get('/contents/'+marker+'?ref='+t);req(base64.b64decode(f['content'])==b'run\n')
 m.put(scope,{'map':a,'actual':p,'digests':d});print('EZ_B18_DATE_MAP_PRIOR exact_dual_success=1 direct_marker=1 no_prior_native_vote=1 no_values=1',flush=True)
 return x
def data():return json.loads(scope.read_text(),object_pairs_hook=m.unique)
def prepare(wire):
 z=data();x=z['map'];req(m.source_proof(x) is True)
 after=m.P/'exact-map-after-wire'
 b,e1=m.build(m.W/'source',after,x['candidate_source'],'candidate');req(b==z['digests'] and len(e1)==4 and {v[0] for v in e1}==m.EXCLUDE)
 req(not wire.exists() and not wire.is_symlink());after.rename(wire);m.put(summary,b);exact(wire)
 print('EZ_B18_DATE_FRESH_BYTES exact_expected4=1 canonical413=1 wire409=1 tutorials107=1 prior_dual_closed_map409=1 no_prior_native_vote=1',flush=True)
 out=Path(os.environ['GITHUB_OUTPUT']);req(out.is_file() and not out.is_symlink())
 with out.open('a') as f:f.write('exact_expected=1\n')
def exact(wire):
 z=data()['digests'];r=json.loads(summary.read_text(),object_pairs_hook=m.unique);req(r==z)
 f=m.files(wire);req(len(f)==409 and not any(k in m.EXCLUDE for k in f))
 rows=[[k,m.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(f.items())];w=m.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'));i=f['index.html'].read_bytes()
 req(w==z['wire'] and hashlib.sha1(i).hexdigest()==z['index1'] and m.h(i)==z['index2'])
 return z
