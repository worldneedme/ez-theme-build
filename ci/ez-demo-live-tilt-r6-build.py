import hashlib,json,os,re,shutil,subprocess,sys,tempfile
from pathlib import Path
P=Path(os.environ['RUNNER_TEMP']);W=Path(os.environ['GITHUB_WORKSPACE'])
private=P/'ez-tilt-raw';wire=P/'ez-tilt-wire';src=W/'.tilt-source'
EXCLUDED={'Wxqq123/pass.php','theme/Wxqq123/password.php','theme/metron/img/tutorial.tar.gz','theme/metron/img/tutorial/img.zip'}
def req(v):
 if not v:raise RuntimeError()
def h(b):return hashlib.sha256(b).hexdigest()
def git(p,*args):return subprocess.check_output(['git','-C',str(p),*args],stderr=subprocess.DEVNULL,text=True).strip()
def mapfiles(root):
 req(root.is_dir() and not root.is_symlink());paths=list(root.rglob('*'))
 req(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths))
 z={p.relative_to(root).as_posix():p for p in paths if p.is_file()}
 req(all(not any(ord(c)<32 for c in k) and '..' not in k.split('/') for k in z));return z
def blocked(k):return bool(re.search(r'(?:^|/)(?:\.env(?:\.[^/]*)?|\.git)(?:/|$)|\.(?:php|zip|rar|7z|tar\.gz|map)$',k,re.I))
# Generic review-only chain guard snippet; use existing req/git/P/subprocess/tempfile.
def prove_chain(src,x):
 a,b,c,d=(x[k] for k in ('previous_source','candidate_grandparent','candidate_parent','candidate_source'))
 req(len({a,b,c,d})==4 and git(src,'rev-parse','HEAD')==d and not git(src,'status','--porcelain'))
 req(git(src,'show','-s','--format=%P',d)==c and git(src,'show','-s','--format=%P',c)==b and git(src,'show','-s','--format=%P',b)==a)
 req(git(src,'merge-base',a,d)==a and git(src,'rev-list','--count',a+'..'+d)=='3')
 js,css=sorted(['src/views/dashboard/noticeTactileRelease.js','src/views/layout/MainBoard.vue'])
 def exact(parent,child,rows):
  req(git(src,'diff','--name-status','--no-renames',parent,child).splitlines()==['M\t'+k for _,_,k in rows])
  req(git(src,'diff','--numstat','--no-renames',parent,child).splitlines()==[str(ad)+'\t'+str(de)+'\t'+k for ad,de,k in rows])
 exact(a,b,[(2,2,js),(2,2,css)])
 exact(b,c,[(8,2,css)])
 exact(c,d,[(1,0,css)])
 exact(a,d,[(2,2,js),(11,4,css)])
 with tempfile.TemporaryDirectory(prefix='ez-tilt-reverse-',dir=P) as tmp:
  env=dict(os.environ);env['GIT_INDEX_FILE']=str(Path(tmp)/'index')
  def idx(*args,payload=None):
   q=subprocess.run(['git','-C',str(src),*args],input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env);req(q.returncode==0);return q.stdout
  idx('read-tree',d)
  for parent,child in ((c,d),(b,c),(a,b)):
   patch=idx('diff','--binary','--full-index','--no-ext-diff','--no-renames',parent,child);req(bool(patch))
   idx('apply','--cached','--reverse','--check','-',payload=patch)
   idx('apply','--cached','--reverse','-',payload=patch)
   req(not idx('diff','--cached','--no-ext-diff','--exit-code',parent))
 req(not git(src,'status','--porcelain'))
 print('EZ_TILT_SOURCE_CHAIN pass hops=3 exact_diff=1 reverse_index=1 no_values=1',flush=True)

def build():
 x={k:os.environ['TILT_'+k.upper()] for k in ('previous_source','candidate_grandparent','candidate_parent','candidate_source')}
 req(os.environ['TILT_MODE']=='preflight' and os.environ['EZ_TILT_SIDE']=='candidate')
 req(all(re.fullmatch('[a-f0-9]{40}',v) for v in x.values()))
 prove_chain(src,x)
 for a in [('--get','core.sshCommand'),('--get-regexp',r'^http\..*\.extraheader$')]:
  q=subprocess.run(['git','-C',str(src),'config','--local',*a],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 private.mkdir(mode=0o700);(private/'home').mkdir(mode=0o700);wire.mkdir(mode=0o700)
 env={k:v for k,v in os.environ.items() if k in ('PATH','HOME','LANG','LC_ALL','TZ','CI','GITHUB_ACTIONS','RUNNER_ENVIRONMENT','RUNNER_TEMP','NODE_PATH')};env['HOME']=str(private/'home');env['npm_config_cache']=str(private/'cache');out=private/'dist'
 for n,cmd in enumerate([['npm','ci','--ignore-scripts','--no-audit','--no-fund'],['npm','run','build','--','--outDir',str(out)]]):
  with (private/f'log{n}').open('xb') as f:
   os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,cwd=src,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=480).returncode
  req(rc==0)
 z=mapfiles(out);req(len(z)==413 and {k for k in z if blocked(k)}==EXCLUDED and 'index.html' in z)
 tutorials=[k for k in z if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];req(len(tutorials)==107)
 for k in tutorials:
  b=z[k].read_bytes();prior=subprocess.check_output(['git','-C',str(src),'show',x['previous_source']+':public/'+k],stderr=subprocess.DEVNULL)
  req(b[:4]==b'RIFF' and b[8:12]==b'WEBP' and b==(src/'public'/k).read_bytes()==prior)
 for k,p in z.items():
  if k in EXCLUDED:continue
  dest=wire/k;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
 z=mapfiles(wire);req(len(z)==409 and not any(blocked(k) for k in z))
 rows=[[k,h(p.read_bytes()),p.stat().st_size] for k,p in sorted(z.items())]
 i=z['index.html'].read_bytes();wh=h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode())
 values={'TILT_CANDIDATE_WIRE':wh,'TILT_CANDIDATE_INDEX_SHA256':h(i),'TILT_CANDIDATE_INDEX_SHA1':hashlib.sha1(i).hexdigest()}
 req(values['TILT_CANDIDATE_INDEX_SHA256']!=os.environ['TILT_BASELINE_INDEX_SHA256'] and values['TILT_CANDIDATE_INDEX_SHA1']!=os.environ['TILT_BASELINE_INDEX_SHA1'])
 shutil.rmtree(src);shutil.rmtree(private)
 for v in values.values():print('::add-mask::'+v,flush=True)
 with open(os.environ['GITHUB_ENV'],'a') as f:
  for k,v in values.items():f.write(k+'='+v+'\n')
 print('EZ_TILT_BUILD result=pass canonical=413 wire=409 tutorial=107 exact_chain=3 reverse_index=1 source_cleaned=1 no_values=1',flush=True)
if __name__=='__main__':
 try:os.umask(0o077);build()
 except Exception:
  print('EZ_TILT_BUILD result=fail no_values=1',flush=True);sys.exit(78)
