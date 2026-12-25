#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_NOTICE_BUILD result=fail stage=%s\n' "$1"; exit 1; }
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; src="$w/.ez-period-source"; historic="$w/.ez-period-historic"
[[ "$(git -C "$src" rev-parse HEAD)" == 2afa1e2e92ea78de552cabcb848e5b036c9f4680 ]] || fail source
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
file=src/views/dashboard/Dashboard.vue
test "$(git hash-object "$file")" = eba25b4cf1553d0ee0c4502839a8243804fe1394 || fail exact_before_blob
timeout 480 npm ci --ignore-scripts --no-audit --no-fund >"$t/period-npm-private.log" 2>&1 || fail npm
timeout 420 npm run build -- --outDir "$t/shop-period-before" >"$t/period-before-private.log" 2>&1 || fail before
candidate="$w/.ez-period-candidate"
[[ "$(git -C "$candidate" rev-parse HEAD)" == "704a721aec77ff2e814f5d8108feaf3779d4e9e3" ]] || fail exact_candidate
[[ "$(git -C "$candidate" cat-file -p HEAD | sed -n 's/^parent //p')" == "2afa1e2e92ea78de552cabcb848e5b036c9f4680" ]] || fail parent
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
assert [k for k in a if a[k]!=b[k]]==['src/views/dashboard/Dashboard.vue']
PY
test "$(git -C "$candidate" hash-object "$file")" = ccf8415b4666a9e2d3b554c907419e609a5ad9d0 || fail exact_candidate_blob
cp -- "$candidate/$file" "$file"
test "$(git hash-object "$file")" = ccf8415b4666a9e2d3b554c907419e609a5ad9d0 || fail exact_working_blob
[[ "$(git diff --name-only)" == "$file" ]] || fail diff_paths
git diff --check || fail whitespace
timeout 420 npm run build -- --outDir "$t/shop-period-after" >"$t/period-after-private.log" 2>&1 || fail after
python3 - "$t/shop-period-before" "$t/shop-period-after" <<'PY'
from pathlib import Path
from collections import Counter
import hashlib,re,sys
def files(root):
 root=Path(root);assert root.is_dir() and not root.is_symlink()
 e=list(root.rglob('*'));assert not any(x.is_symlink() or not(x.is_dir() or x.is_file()) for x in e)
 return {x.relative_to(root).as_posix():hashlib.file_digest(x.open('rb'),'sha256').hexdigest() for x in e if x.is_file()}
a,b=map(files,sys.argv[1:])
def identity(k):
 m=re.fullmatch(r'(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)',k)
 return ('compiled',m[1],m[2]) if m else ('stable',k)
assert len(a)==len(b)==412 and Counter(map(identity,a))==Counter(map(identity,b))
assert all(a[k]==b[k] for k in a if identity(k)[0]=='stable' and k!='index.html')
assert any(k.startswith('static/js/Dashboard.') for k in a) and any(k.startswith('static/js/Dashboard.') for k in b)
assert a['index.html']!=b['index.html'] or set(a)!=set(b)
print('HARK_NOTICE_BUILD result=pass both=412 source_diff_paths=1 exact_candidate=1 guide_scope=1 lifecycle=1 immutable_authored=1 stable_assets_match=1 production=0')
PY
