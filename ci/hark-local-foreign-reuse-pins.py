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
d='Checkout private dist branch';f='Checkout verified V2 browser fixtures';h='Checkout immutable historical notice fixture';repo=val(d,'repository');assert repo==val(f,'repository')==val(h,'repository') and re.fullmatch(r'worldneedme/[A-Za-z0-9_-]+',repo)
p={'repo':repo,'dist':val(d,'ref'),'fixture':val(f,'ref'),'historical':val(h,'ref')}
for k in ('dist','fixture','historical'):assert re.fullmatch('[0-9a-f]{40}',p[k])
env=block('Verify fresh private dist integrity and provenance').split('        shell:',1)[0]
for k in ('EXPECTED_SOURCE_COMMIT','EXPECTED_BUILD_RUN_ID','EXPECTED_DIST_INDEX_SHA','EXPECTED_DIST_WIRE_SHA','EXPECTED_DIST_COMMIT'):
 a=re.findall(r"(?m)^          "+k+r": '([0-9a-f]+)'$",env);assert len(a)==1;p[k]=a[0]
assert p['dist']==p['EXPECTED_DIST_COMMIT'] and len(p['EXPECTED_DIST_INDEX_SHA'])==len(p['EXPECTED_DIST_WIRE_SHA'])==64
mode=sys.argv[1];assert mode in ('checkout','verify','stage')
if mode=='checkout':
 with open(os.environ['GITHUB_OUTPUT'],'a') as o:
  for k in ('repo','dist','fixture','historical'):o.write(k+'='+p[k]+'\n')
else:
 import hashlib,subprocess
 def run(*a,cwd=None):return subprocess.check_output(a,cwd=cwd,text=True,stderr=subprocess.DEVNULL).strip()
 assert run('git','rev-parse','HEAD',cwd='v2-dist')==p['dist'] and run('git','rev-parse','HEAD',cwd='v2-proof')==p['fixture'] and run('git','rev-parse','HEAD',cwd='v2-historic')==p['historical']
 for d in ('v2-control','v2-dist','v2-proof','v2-historic'):
  for key in ('core.sshCommand','http.https://github.com/.extraheader'):
   assert subprocess.run(['git','-C',d,'config','--local','--get',key],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode!=0
 r=Path('v2-dist/dist');assert r.is_dir() and not r.is_symlink()
 assert (r/'SOURCE_COMMIT').read_text().strip()==p['EXPECTED_SOURCE_COMMIT'] and (r/'BUILD_RUN_ID').read_text().strip()==p['EXPECTED_BUILD_RUN_ID']
 assert hashlib.sha256((r/'index.html').read_bytes()).hexdigest()==p['EXPECTED_DIST_INDEX_SHA']
 assert run('python3','v2-control/ci/hark-snow-b-release-files.py',str(r),'v2-proof/FILE_SHA256SUMS','stamped','--wire')==p['EXPECTED_DIST_WIRE_SHA']
 subprocess.run(['sha256sum','--strict','-c','SHA256SUMS'],cwd='v2-dist',check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 assert not any(x.is_symlink() for x in r.rglob('*'))
 assert hashlib.sha256(Path('v2-proof/harness/fixture-codec.yml').read_bytes()).hexdigest()=='c779d66fb800c835063a2cf46446da5746fe0113cf55f20ffdbb1e1dedfc5e4d'
 assert hashlib.sha256(Path('v2-historic/harness/notice-fixture.readonly').read_bytes()).hexdigest()=='1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3'
 if mode=='stage':
  import shutil,stat
  dst=Path(sys.argv[2]);t=Path(os.environ['RUNNER_TEMP']);assert dst.name=='wire' and dst.parent.parent==t and dst.parent.name.startswith('hark-local-foreign.') and not dst.exists() and not dst.parent.is_symlink()
  dst.mkdir(mode=0o700);rows=[]
  for src in sorted(p for p in r.rglob('*') if p.is_file()):
   rel=src.relative_to(r).as_posix();bn=src.name.lower()
   assert not src.is_symlink() and bn!='.env' and not bn.startswith('.env.')
   if rel in ('BUILD_RUN_ID','SOURCE_COMMIT','SMOKE_RESULT.txt') or bn.endswith('.php') or rel.lower().endswith(('.zip','.rar','.7z','.tar.gz')):continue
   target=dst/rel;target.parent.mkdir(mode=0o700,parents=True,exist_ok=True);shutil.copyfile(src,target);target.chmod(0o400)
   rows.append([rel,hashlib.sha256(target.read_bytes()).hexdigest(),target.stat().st_size])
  assert len(rows)==409 and hashlib.sha256(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii')).hexdigest()==p['EXPECTED_DIST_WIRE_SHA']
 print('HARK_LOCAL_FOREIGN_SEAL exact=1 wire409=1 codec_exact=1 historical_exact=1 no_raw=1')
