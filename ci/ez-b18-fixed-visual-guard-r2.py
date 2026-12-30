import json,os,re,subprocess,sys,urllib.request,urllib.parse
from pathlib import Path
def git(*a): return subprocess.check_output(['git',*a],stderr=subprocess.DEVNULL,text=True).strip()
def main():
 raw=os.environ['SCOPE'];assert 0<len(raw.encode())<=4096
 def unique(items):
  d={}
  for k,v in items:assert k not in d;d[k]=v
  return d
 s=json.loads(raw,object_pairs_hook=unique);assert set(s)=={'source_repository','candidate_source','proof_ref','historical_ref','deployment','index_sha1','index_sha256','control','trigger'}
 assert re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',s['source_repository']) and s['source_repository']!=os.environ['GITHUB_REPOSITORY'] and s['source_repository'].split('/')[0]==os.environ['GITHUB_REPOSITORY_OWNER']
 for k,v in s.items():
  if k in ('candidate_source','proof_ref','historical_ref','index_sha1','control','trigger'):assert re.fullmatch('[0-9a-f]{40}',v)
  elif k=='index_sha256':assert re.fullmatch('[0-9a-f]{64}',v)
  elif k=='deployment':assert re.fullmatch('dpl_[A-Za-z0-9]+',v)
  print('::add-mask::'+v,flush=True)
 assert os.environ['GITHUB_RUN_ATTEMPT']=='1' and re.fullmatch('[1-9][0-9]*',os.environ['GITHUB_RUN_NUMBER'])
 assert os.environ['RUNNER_ENVIRONMENT']=='github-hosted' and os.environ['GITHUB_EVENT_NAME']=='push' and os.environ['GITHUB_REF']=='refs/heads/ci/ez-b18-fixed-visual-20261230-r2'
 assert os.environ['GITHUB_ACTOR']==os.environ['GITHUB_REPOSITORY_OWNER']==os.environ['GITHUB_TRIGGERING_ACTOR']
 ev=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
 assert ev['before']==s['control'] and ev['after']==s['trigger'] and not ev['created'] and not ev['forced'] and not ev['deleted']
 assert os.environ['GITHUB_SHA']==git('rev-parse','HEAD')==s['trigger'] and git('show','-s','--format=%P','HEAD')==s['control']
 m='ci/ez-b18-fixed-visual-20261230-r2.request';assert git('diff','--name-status','--no-renames','HEAD^','HEAD')=='A\t'+m and Path(m).read_bytes()==b'operation=one-shot-demo-preview\n'
 # GitHub can reuse a workflow run number allocator. Bind to authoritative run ID
 # and a single exact workflow/branch/head execution instead of assuming number 1.
 repo=os.environ['GITHUB_REPOSITORY'];assert re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo)
 rid=os.environ['GITHUB_RUN_ID'];assert re.fullmatch('[1-9][0-9]*',rid)
 branch=os.environ['GITHUB_REF'].removeprefix('refs/heads/')
 wf='.github/workflows/ez-b18-fixed-visual-20261230-r2.yml'
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):return None
 opener=urllib.request.build_opener(NoRedirect())
 def api(suffix):
  req=urllib.request.Request('https://api.github.com/repos/'+repo+'/actions/runs'+suffix,headers={'Authorization':'Bearer '+os.environ['RUN_METADATA_TOKEN'],'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-b18-fixed-visual-ci'})
  with opener.open(req,timeout=15) as resp:
   assert resp.status==200
   raw=resp.read(2097153);assert len(raw)<=2097152
   return json.loads(raw)
 r=api('/'+rid)
 assert r['id']==int(rid) and r['head_sha']==s['trigger'] and r['head_branch']==branch and r['event']=='push' and r['run_attempt']==1 and r['run_number']==int(os.environ['GITHUB_RUN_NUMBER'])
 assert r['path']==wf and r['repository']['full_name'].lower()==repo.lower()
 x=api('?'+urllib.parse.urlencode({'head_sha':s['trigger'],'event':'push','per_page':100}))
 assert x['total_count']<=100
 same=[v for v in x['workflow_runs'] if v['path']==wf and v['head_branch']==branch and v['head_sha']==s['trigger']]
 assert len(same)==1 and same[0]['id']==int(rid) and same[0]['run_attempt']==1
 with open(os.environ['GITHUB_ENV'],'a') as f:
  for k,v in s.items():f.write('PREVIEW_'+k.upper()+'='+v+'\n')
 print('EZ_B18_FIXED_VISUAL_ADMIT exact=1 no_values=1')
try:main()
except Exception:print('EZ_B18_FIXED_VISUAL_ADMIT rejected');sys.exit(78)
