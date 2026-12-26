#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_GEOMETRY_SINGLE_BUILD result=fail stage=%s\n' "$1"; exit 1; }
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; old="$w/.geom-prior-dist/dist"; candidate="$w/.ez-period-candidate"; historic="$w/.ez-period-historic"
[[ "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_ACTIONS" == true && "$HARK_GEOMETRY_ENGINE" == webkit && "$HARK_GEOMETRY_LANE" == candidate ]] || fail runtime
[[ "$HARK_GEOMETRY_MODE" == normal || "$HARK_GEOMETRY_MODE" == cold-reduced ]] || fail mode
[[ "$(git -C "$w/.geom-prior-dist" rev-parse HEAD)" == 693ed4577efe8ca05bc4d57ca0f6d4cde2f88e83 ]] || fail prior
[[ "$(git -C "$w/.geom-proof" rev-parse HEAD)" == c3f7cdf13e6921867ebf55c4c3610bd3af82c997 ]] || fail proof
[[ "$(cat "$old/SOURCE_COMMIT")" == 30b41888af7080c6dff8793ecd0c6e49819456c1 && "$(cat "$old/BUILD_RUN_ID")" == 51944505187 ]] || fail stamps
[[ "$(git -C "$historic" rev-parse HEAD)" == 87c74b3dcb92dfbcd281ad6d81f67236f0ec4256 ]] || fail historic
for x in "$w/.geom-prior-dist" "$w/.geom-proof" "$candidate" "$historic"; do
 [[ -z "$(git -C "$x" status --porcelain)" ]] || fail dirty_source
 if git -C "$x" config --local --get core.sshCommand >/dev/null 2>&1 ||
    git -C "$x" config --local --get-regexp '^http\..*\.extraheader$' >/dev/null 2>&1; then fail auth_persistence; fi
done
python3 "$w/ci/hark-geometry-prior-proof.py" "$old" "$w/.geom-proof/FILE_SHA256SUMS" stamped
f="$historic/harness/notice-fixture.readonly"
[[ -f "$f" && ! -L "$f" ]] || fail fixture
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$f"|sha256sum --strict --status -c || fail fixture_hash
install -m 600 -T "$f" "$t/notice-deploy-workflow.yml"
[[ "$(node --version)" = v20.20.2 && "$(npm --version)" = 10.8.2 ]] || fail toolchain
python3 "$w/ci/hark-verify-demo-notice-source-snow-b-r4.py" "$candidate" > "$t/period-source-scope-private.log" 2>&1 || fail scope
cd "$candidate"
[[ -z "$(git status --porcelain)" ]] || fail candidate_dirty
timeout 480 npm ci --ignore-scripts --no-audit --no-fund >"$t/period-candidate-npm-private.log" 2>&1 || fail candidate_npm
timeout 420 npm run build -- --outDir "$t/shop-period-after" >"$t/period-after-private.log" 2>&1 || fail after
python3 - "$old" "$t/shop-period-after" <<'PY'
from pathlib import Path
from collections import Counter
import hashlib,re,sys,os,json
def files(root):
 root=Path(root);assert root.is_dir() and not root.is_symlink()
 e=list(root.rglob('*'));assert not any(x.is_symlink() or not(x.is_dir() or x.is_file()) for x in e)
 return {x.relative_to(root).as_posix():hashlib.file_digest(x.open('rb'),'sha256').hexdigest() for x in e if x.is_file()}
a,b=map(files,sys.argv[1:])
assert set(('BUILD_RUN_ID','SOURCE_COMMIT','SMOKE_RESULT.txt')).issubset(a)
for stamp in ('BUILD_RUN_ID','SOURCE_COMMIT','SMOKE_RESULT.txt'): del a[stamp]
assert not any(k in b for k in ('BUILD_RUN_ID','SOURCE_COMMIT','SMOKE_RESULT.txt'))
def identity(k):
 m=re.fullmatch(r'(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)',k)
 return ('compiled',m[1],m[2]) if m else ('stable',k)
assert len(a)==len(b)==413 and Counter(map(identity,a))==Counter(map(identity,b))
assert all(a[k]==b[k] for k in a if identity(k)[0]=='stable' and k != 'index.html')
# Prior30b4 already has the exact holiday assets, now both must be unchanged and Git-pinned.
for name,expected in {'seasonal-pointer-20261210-demo-overlap-r7.js':'81aa976bd446cfa91efe5fa87a3d2b5543ce89e4','landing01.html':'d5a9befcad13eff43c6b67dfe19bc301e12e7048'}.items():
 raw=(Path(sys.argv[2])/name).read_bytes()
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest()==expected
for name in ('landing01.html','index.html'):
 raw=(Path(sys.argv[2])/name).read_bytes()
 assert b'seasonal-pointer-20261210-demo-overlap-r7.js?v=20261230' in raw

assert any(identity(k)[0]=='compiled' and (k not in b or a[k]!=b[k]) for k in a)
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
def digest(vals): return hashlib.sha256(''.join(v+'  ./'+k+'\n' for k,v in sorted(vals.items())).encode()).hexdigest()
am,bm=digest(a),digest(b);aw,bw=wire(a,sys.argv[1]),wire(b,sys.argv[2])
assert (am,a['index.html'],aw)==('1c422f0114524765e31baae47a585d662b00dbf7c12407bac908b88599fe46cd','b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb','eaf0cb4d1b7e5297e7bc80dcef561add204d67f20a9f1eb8ef166c2ee31fec70')
assert bm!=am and (bm,b['index.html'],bw)==('696ccdf78a2cc28398542849b2a48e73c5a604401538851fdff811897a1f4d70','d59a43116a09ce8e09cca7b953e9525c52545281fba40c5ee174f817997a96b7','cdad3fc8d3d8da659c529ead47d786170ec61ac4781d413fdf7f00fe0793012f')
with open(os.environ['GITHUB_OUTPUT'],'a') as out: out.write('manifest='+bm+'\nindex='+b['index.html']+'\nwire='+bw+'\n')
print('HARK_GEOMETRY_SINGLE_MANIFEST '+bm+' index='+b['index.html']+' wire='+bw)
print('HARK_GEOMETRY_SINGLE_BUILD result=pass sealed_prior=413 candidate=413 builds=1 source_diff_paths=6 exact_candidate=1 immutable_authored=1 stable_assets_match=1 production=0')
PY

python3 - "$w/ci/hark-doc-carousel-fixture-r4.json" "$old" "$t/shop-period-after" <<'PY'
import json,sys,hashlib,pathlib
fixture=json.load(open(sys.argv[1]));assets=fixture['assets']
assert len(assets)==18 and len({x['path'] for x in assets})==18
for root in map(pathlib.Path,sys.argv[2:]):
 for obj in assets:
  p=root/obj['path'].lstrip('/');assert p.is_file() and not p.is_symlink()
  d=p.read_bytes();assert d[:4]==b'RIFF' and d[8:12]==b'WEBP' and len(d)==obj['size']
  assert hashlib.sha1(b'blob '+str(len(d)).encode()+b'\0'+d).hexdigest()==obj['git']
print('HARK_DOC_ASSETS real_webp=18 both_bytes_exact=1 production=0')
PY
