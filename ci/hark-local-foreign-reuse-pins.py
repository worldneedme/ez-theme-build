from pathlib import Path
import os,re,json,sys
# Read already-reviewed immutable R9 worker settings from the checked-out parent;
# no new candidate/private repository metadata in this diagnostic control.
w=Path('v2-control/.github/workflows/hark-demo-date-geometry-immutable-oidc-preflight-20261227-r9-worker.yml').read_text()
def block(name):
 a='      - name: '+name+'\n';assert w.count(a)==1
 return w.split(a,1)[1].split('\n      - name:',1)[0]
def val(name,key):
 a=re.findall(r'(?m)^          '+re.escape(key)+r': ([^\n]+)$',block(name));assert len(a)==1;return a[0].strip("'\"")
d='Checkout private dist branch';f='Checkout verified V2 browser fixtures';repo=val(d,'repository');assert repo==val(f,'repository') and re.fullmatch(r'worldneedme/[A-Za-z0-9_-]+',repo)
p={'repo':repo,'dist':val(d,'ref'),'fixture':val(f,'ref')}
for k in ('dist','fixture'):assert re.fullmatch('[0-9a-f]{40}',p[k])
env=block('Verify fresh private dist integrity and provenance').split('        shell:',1)[0]
for k in ('EXPECTED_SOURCE_COMMIT','EXPECTED_BUILD_RUN_ID','EXPECTED_DIST_INDEX_SHA','EXPECTED_DIST_WIRE_SHA','EXPECTED_DIST_COMMIT'):
 a=re.findall(r"(?m)^          "+k+r": '([0-9a-f]+)'$",env);assert len(a)==1;p[k]=a[0]
assert p['dist']==p['EXPECTED_DIST_COMMIT'] and len(p['EXPECTED_DIST_INDEX_SHA'])==len(p['EXPECTED_DIST_WIRE_SHA'])==64
mode=sys.argv[1];assert mode in ('checkout','verify')
if mode=='checkout':
 with open(os.environ['GITHUB_OUTPUT'],'a') as o:
  for k in ('repo','dist','fixture'):o.write(k+'='+p[k]+'\n')
else:
 import hashlib,subprocess
 def run(*a,cwd=None):return subprocess.check_output(a,cwd=cwd,text=True,stderr=subprocess.DEVNULL).strip()
 assert run('git','rev-parse','HEAD',cwd='v2-dist')==p['dist'] and run('git','rev-parse','HEAD',cwd='v2-proof')==p['fixture']
 for d in ('v2-control','v2-dist','v2-proof'):
  for key in ('core.sshCommand','http.https://github.com/.extraheader'):
   assert subprocess.run(['git','-C',d,'config','--local','--get',key],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode!=0
 r=Path('v2-dist/dist');assert r.is_dir() and not r.is_symlink()
 assert (r/'SOURCE_COMMIT').read_text().strip()==p['EXPECTED_SOURCE_COMMIT'] and (r/'BUILD_RUN_ID').read_text().strip()==p['EXPECTED_BUILD_RUN_ID']
 assert hashlib.sha256((r/'index.html').read_bytes()).hexdigest()==p['EXPECTED_DIST_INDEX_SHA']
 assert run('python3','v2-control/ci/hark-snow-b-release-files.py',str(r),'v2-proof/FILE_SHA256SUMS','stamped','--wire')==p['EXPECTED_DIST_WIRE_SHA']
 subprocess.run(['sha256sum','--strict','-c','SHA256SUMS'],cwd='v2-dist',check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 assert not any(x.is_symlink() for x in r.rglob('*'))
 assert hashlib.sha256(Path('v2-proof/harness/fixture-codec.yml').read_bytes()).hexdigest()=='c779d66fb800c835063a2cf46446da5746fe0113cf55f20ffdbb1e1dedfc5e4d'
 print('HARK_LOCAL_FOREIGN_SEAL exact=1 wire409=1 codec_exact=1 no_raw=1')
