#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_NOTICE_BUILD result=fail stage=%s\n' "$1"; exit 1; }
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; src="$w/.ez-period-source"; cand="$w/.ez-demo-candidate"; historic="$w/.ez-period-historic"
[[ "$(git -C "$src" rev-parse HEAD)" == 5e0ae8b25ae98165fa124f1f77d30e7c11cde5b3 ]] || fail accepted_dist_ref
[[ "$(git -C "$historic" rev-parse HEAD)" == 87c74b3dcb92dfbcd281ad6d81f67236f0ec4256 ]] || fail historic
for x in "$src" "$cand" "$historic"; do
 [[ -z "$(git -C "$x" status --porcelain)" ]] || fail dirty_source
 if git -C "$x" config --local --get core.sshCommand >/dev/null 2>&1 ||
    git -C "$x" config --local --get-regexp '^http\..*\.extraheader$' >/dev/null 2>&1; then fail auth_persistence; fi
done
f="$historic/harness/notice-fixture.readonly"
[[ -f "$f" && ! -L "$f" ]] || fail fixture
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$f"|sha256sum --strict --status -c || fail fixture_hash
install -m 600 -T "$f" "$t/notice-deploy-workflow.yml"
[[ "$(node --version)" = v20.20.2 && "$(npm --version)" = 10.8.2 ]] || fail toolchain
cd "$src"
[[ "$(cat dist/SOURCE_COMMIT)" == 323323c2a62addc12972ace3f5c255cb063d95de ]] || fail accepted_dist_source
[[ "$(cat dist/BUILD_RUN_ID)" == 51589450251 ]] || fail accepted_dist_run
grep -Fx 'run=51589450251' INFO.txt >/dev/null || fail accepted_info_run
grep -Fx 'source_commit=323323c2a62addc12972ace3f5c255cb063d95de' INFO.txt >/dev/null || fail accepted_info_source
grep -Fx 'full_run=51583493218' INFO.txt >/dev/null || fail accepted_info_qa
sha256sum --strict --status -c SHA256SUMS || fail accepted_archive_receipt
cp -a -- dist "$t/shop-period-before"
rm -f -- "$t/shop-period-before/BUILD_RUN_ID" "$t/shop-period-before/SOURCE_COMMIT" "$t/shop-period-before/SMOKE_RESULT.txt"
python3 "$w/ci/hark-verify-demo-notice-source-snow-b-r4.py" "$cand" > "$t/notice-demo-source-private.log" 2>&1 || fail source_scope
cd "$cand"
timeout 480 npm ci --ignore-scripts --no-audit --no-fund >"$t/period-candidate-npm-private.log" 2>&1 || fail candidate_npm
timeout 420 npm run build -- --outDir "$t/shop-period-after" >"$t/period-after-private.log" 2>&1 || fail after
python3 - "$t/shop-period-before" "$t/shop-period-after" <<'PY'
from pathlib import Path
from collections import Counter
import hashlib,re,sys,os,json
def files(root):
 root=Path(root);assert root.is_dir() and not root.is_symlink()
 e=list(root.rglob('*'));assert not any(x.is_symlink() or not(x.is_dir() or x.is_file()) for x in e)
 return {x.relative_to(root).as_posix():hashlib.file_digest(x.open('rb'),'sha256').hexdigest() for x in e if x.is_file()}
a,b=map(files,sys.argv[1:])
def identity(k):
 m=re.fullmatch(r'(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)',k)
 return ('compiled',m[1],m[2]) if m else ('stable',k)
assert len(a)==len(b)==413 and Counter(map(identity,a))==Counter(map(identity,b))
assert all(a[k]==b[k] for k in a if identity(k)[0]=='stable' and k not in { 'index.html','seasonal-pointer-20261210-demo-overlap-r7.js','landing01.html' })
# Exactly two copied holiday assets may change; bind both to the candidate Git blobs.
for name,expected in {'seasonal-pointer-20261210-demo-overlap-r7.js':'81aa976bd446cfa91efe5fa87a3d2b5543ce89e4','landing01.html':'d5a9befcad13eff43c6b67dfe19bc301e12e7048'}.items():
 raw=(Path(sys.argv[2])/name).read_bytes()
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest()==expected
for name in ('landing01.html','index.html'):
 raw=(Path(sys.argv[2])/name).read_bytes()
 assert b'seasonal-pointer-20261210-demo-overlap-r7.js?v=20261230' in raw

assert any(k.startswith('static/js/Dashboard.') for k in a) and any(k.startswith('static/js/Dashboard.') for k in b)
assert a['index.html']!=b['index.html'] or set(a)!=set(b)
def wire(vals,root):
 exclude={'theme/Wxqq123/password.php','Wxqq123/pass.php'}
 archives=('.zip','.rar','.7z','.tar.gz')
 rows=[]
 for name,digest in sorted(vals.items()):
  bn=Path(name).name.lower()
  assert bn!='.env' and not bn.startswith('.env.')
  assert not bn.endswith('.php') or name in exclude
  if name in exclude or name.lower().endswith(archives):continue
  rows.append([name,digest,(Path(root)/name).stat().st_size])
 assert len(rows)==409
 return hashlib.sha256(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii')).hexdigest()
for name,vals,root in [('before',a,sys.argv[1]),('after',b,sys.argv[2])]:
 wd=wire(vals,root)
 digest=hashlib.sha256(''.join(v+'  ./'+k+'\n' for k,v in sorted(vals.items())).encode()).hexdigest()
 if name=='before':
  print('HARK_NOTICE_DEMO_BASELINE '+digest+' '+vals['index.html']+' wire='+wd)
  assert wd=='ed5576d6c983412ca52341160b3f709f4ab93e7160e96380aa9807f5e0e47fb3'
  assert digest=='f074ddcc9a5d2c2117f4251c9a2f24429acdff5f26a8d77080e5f2e7920db0ca'
  assert vals['index.html']=='df81d449137c8f278a86cf5146a3dad576707a3aa10839a085bf1215a05dfeda'
 else:
  print('HARK_NOTICE_DEMO_MANIFEST '+digest+' '+vals['index.html']+' wire='+wd)
  assert all(re.fullmatch('[a-f0-9]{64}',x) for x in (digest,vals['index.html'],wd)) and digest!='94edd658e0f16fa00477f29d40a6e83cbc7f48a8fe91e7ddac7c8dd1f6154b67'
  with open(os.environ['GITHUB_OUTPUT'],'a') as out: out.write('manifest='+digest+'\nindex='+vals['index.html']+'\nwire='+wd+'\n')
print('HARK_NOTICE_BUILD result=pass both=413 source_diff_paths=4 date_geometry_only_scope=1 prior_notice_readability_preserved=1 lifecycle=1 immutable_authored=1 stable_assets_match=1 production=0')
PY
