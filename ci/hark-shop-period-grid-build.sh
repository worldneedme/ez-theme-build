#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_PERIOD_BUILD result=fail stage=%s\n' "$1"; exit 1; }
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; src="$w/.ez-period-source"; historic="$w/.ez-period-historic"
[[ "$(git -C "$src" rev-parse HEAD)" == 304eed04dfa6ab646cf27b639011cab85539c996 ]] || fail source
[[ "$(git -C "$historic" rev-parse HEAD)" == 87c74b3dcb92dfbcd281ad6d81f67236f0ec4256 ]] || fail historic
for x in "$src" "$historic"; do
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
file=src/views/shop/Shop.vue
test "$(git hash-object "$file")" = 3f064f1801b0c6bd5478c9069f17f02ec42c9144 || fail exact_before_blob
timeout 480 npm ci --ignore-scripts --no-audit --no-fund >"$t/period-npm-private.log" 2>&1 || fail npm
timeout 420 npm run build -- --outDir "$t/shop-period-before" >"$t/period-before-private.log" 2>&1 || fail before
python3 - "$file" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);old=p.read_bytes()
rows=old.splitlines(keepends=True)
hits=[i for i,line in enumerate(rows) if b'<IconCheck ' in line and b'tag-icon check' in line]
assert len(hits)==1
i=hits[0];assert b'v-if="price !== null"' in rows[i] and b'<IconX ' in rows[i+1] and b'v-else ' in rows[i+1] and b'tag-icon error' in rows[i+1]
rows[i]=rows[i].replace(b'v-if="price !== null"',b'v-if="price !== null && getDisplayPriceType(plan) === type"',1)
rows[i+1]=rows[i+1].replace(b'v-else ',b'v-else-if="price === null" ',1)
new=b''.join(rows);assert len(new.splitlines())==len(old.splitlines())
assert sum(a!=b for a,b in zip(new.splitlines(),old.splitlines()))==2
old_grid=b'        .period-labels {\n          display: flex;\n          justify-content: center;\n          flex-wrap: wrap;\n          gap: 6px;'
new_grid=b'        .period-labels {\n          display: grid;\n          grid-template-columns: repeat(3, minmax(64px, 1fr));\n          gap: 6px;'
assert new.count(old_grid)==1
new=new.replace(old_grid,new_grid,1)
assert len(new.splitlines())==len(old.splitlines())-1
p.write_bytes(new)
PY
[[ "$(git diff --name-only)" == "$file" ]] || fail diff_paths
[[ "$(git diff --numstat -- "$file" | cut -f1,2)" == $'4\t5' ]] || fail diff_lines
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
assert any(k.startswith('static/js/Shop.') for k in a) and any(k.startswith('static/js/Shop.') for k in b)
assert a['index.html']!=b['index.html'] or set(a)!=set(b)
print('HARK_PERIOD_BUILD result=pass both=412 source_diff_paths=1 source_diff_added=4 source_diff_deleted=5 layout_grid=1 stable_assets_match=1 production=0')
PY
