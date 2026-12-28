import json,os,re,subprocess,sys
from pathlib import Path
def git(*a): return subprocess.check_output(['git',*a],stderr=subprocess.DEVNULL,text=True).strip()
def main():
 raw=os.environ['SCOPE'];assert 0<len(raw.encode())<=4096
 def unique(items):
  d={}
  for k,v in items:assert k not in d;d[k]=v
  return d
 s=json.loads(raw,object_pairs_hook=unique);assert set(s)=={'source_repository','before','after','historical','before_blob','after_blob','control','trigger'}
 assert re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',s['source_repository']) and s['source_repository']!=os.environ['GITHUB_REPOSITORY'] and s['source_repository'].split('/')[0]==os.environ['GITHUB_REPOSITORY_OWNER']
 for k,v in s.items():
  if k!='source_repository':assert re.fullmatch('[0-9a-f]{40}',v)
  print('::add-mask::'+v,flush=True)
 assert os.environ['GITHUB_RUN_ATTEMPT']==os.environ['GITHUB_RUN_NUMBER']=='1'
 assert os.environ['RUNNER_ENVIRONMENT']=='github-hosted' and os.environ['GITHUB_EVENT_NAME']=='push' and os.environ['GITHUB_REF']=='refs/heads/ci/ez-shop-stock-preview-20261228-r1'
 assert os.environ['GITHUB_ACTOR']==os.environ['GITHUB_REPOSITORY_OWNER']==os.environ['GITHUB_TRIGGERING_ACTOR']
 ev=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
 assert ev['before']==s['control'] and ev['after']==s['trigger'] and not ev['created'] and not ev['forced'] and not ev['deleted']
 assert os.environ['GITHUB_SHA']==git('rev-parse','HEAD')==s['trigger'] and git('show','-s','--format=%P','HEAD')==s['control']
 m='ci/ez-shop-stock-preview-20261228-r1.request';assert git('diff','--name-status','--no-renames','HEAD^','HEAD')=='A\t'+m and Path(m).read_bytes()==b'run\n'
 with open(os.environ['GITHUB_ENV'],'a') as f:
  for k,v in s.items():f.write('STOCK_'+k.upper()+'='+v+'\n')
 print('EZ_SHOP_STOCK_ADMIT exact=1 no_values=1')
try:main()
except Exception:print('EZ_SHOP_STOCK_ADMIT rejected');sys.exit(78)
