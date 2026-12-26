#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_DOC_BUILD result=fail stage=%s\n' "$1"; exit 1; }
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; src="$w/.ez-period-source"; historic="$w/.ez-period-historic"
[[ "$(git -C "$src" rev-parse HEAD)" == 7b7318f5debc84ae59ad3f319092f1d4b35aea87 ]] || fail source
[[ "$(git -C "$historic" rev-parse HEAD)" == 87c74b3dcb92dfbcd281ad6d81f67236f0ec4256 ]] || fail historic
for x in "$src" "$historic" "$w/.ez-period-candidate"; do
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
file=src/views/docs/DocDetail.vue
test "$(git hash-object "$file")" = cac9da67fd10b11ecea295a364eecb310ebeb3df || fail exact_before_blob
timeout 480 npm ci --ignore-scripts --no-audit --no-fund >"$t/period-npm-private.log" 2>&1 || fail npm
timeout 420 npm run build -- --outDir "$t/shop-period-before" >"$t/period-before-private.log" 2>&1 || fail before
candidate="$w/.ez-period-candidate"
python3 "$w/ci/hark-verify-demo-notice-source-snow-b-r4.py" "$candidate" > "$t/period-source-scope-private.log" 2>&1 || fail scope
[[ "$(git -C "$candidate" rev-parse HEAD)" == "dab8256f0402ef71d8c7e6f498f5d8901d7b1b0f" ]] || fail exact_candidate
[[ "$(git -C "$candidate" cat-file -p HEAD | sed -n 's/^parent //p')" == "30b41888af7080c6dff8793ecd0c6e49819456c1" ]] || fail parent
git -C "$candidate" ls-tree -r HEAD >"$t/period-candidate-private.log"
git -C "$src" ls-tree -r HEAD >"$t/period-base-private.log"
python3 - "$t/period-base-private.log" "$t/period-candidate-private.log" <<'PY'
from pathlib import Path
import sys
def parse(f):
 out={}
 for line in Path(f).read_text().splitlines():
  a,b=line.split('\t',1)
  out[b]=a
 return out
a,b=map(parse,sys.argv[1:])
assert a.keys()==b.keys()
assert {k for k in a if a[k]!=b[k]}=={'src/views/docs/DocDetail.vue','src/views/layout/MainBoard.vue','src/components/common/WinterCardSnow.vue','public/seasonal-pointer-20261210-demo-overlap-r7.js','index.html','public/landing01.html'}
PY
test "$(git -C "$candidate" hash-object "$file")" = 83729e80c17e7334b22cca803fe7d958295c0a83 || fail exact_candidate_blob
test "$(git hash-object src/views/layout/MainBoard.vue)" = 8903e245ce15539e8f175cdf0e88ccf82ba5d0d4 || fail exact_before_topbar_blob
test "$(git -C "$candidate" hash-object src/views/layout/MainBoard.vue)" = 8d688b2989eff9ba411aecf31a9dbcbc4023971e || fail exact_candidate_topbar_blob
cd "$candidate"
[[ -z "$(git status --porcelain)" ]] || fail candidate_dirty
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
assert (am,a['index.html'],aw)==('94edd658e0f16fa00477f29d40a6e83cbc7f48a8fe91e7ddac7c8dd1f6154b67','915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2','ad2f0a83509d8093aab85326de9eec431c235caa99f9c2571d2606ec2bd628bc')
assert bm!=am and all(re.fullmatch('[a-f0-9]{64}',x) for x in (bm,b['index.html'],bw))
with open(os.environ['GITHUB_OUTPUT'],'a') as out: out.write('manifest='+bm+'\nindex='+b['index.html']+'\nwire='+bw+'\n')
print('HARK_COMBINED_COMPARE_MANIFEST '+bm+' index='+b['index.html']+' wire='+bw)
print('HARK_DOC_BUILD result=pass both=413 source_diff_paths=6 exact_candidate=1 doc_scope=1 lifecycle=1 immutable_authored=1 stable_assets_match=1 production=0')
PY

python3 - "$w/ci/hark-doc-carousel-fixture-r4.json" "$t/shop-period-before" "$t/shop-period-after" <<'PY'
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
