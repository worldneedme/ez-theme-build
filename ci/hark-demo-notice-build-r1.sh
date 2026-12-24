#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_NOTICE_BUILD result=fail stage=%s\n' "$1"; exit 1; }
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; src="$w/.ez-period-source"; cand="$w/.ez-demo-candidate"; historic="$w/.ez-period-historic"
[[ "$(git -C "$src" rev-parse HEAD)" == e576d9ebaa8473ed5166ff199e1a25415aa2b616 ]] || fail source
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
file=src/views/dashboard/Dashboard.vue
test "$(git hash-object "$file")" = b9c80dfb244cc0afafa88286845efd948e6c4115 || fail exact_before_blob
timeout 480 npm ci --ignore-scripts --no-audit --no-fund >"$t/period-npm-private.log" 2>&1 || fail npm
timeout 420 npm run build -- --outDir "$t/shop-period-before" >"$t/period-before-private.log" 2>&1 || fail before
python3 "$w/ci/hark-verify-demo-notice-source.py" "$cand" > "$t/notice-demo-source-private.log" 2>&1 || fail source_scope
cd "$cand"
timeout 480 npm ci --ignore-scripts --no-audit --no-fund >"$t/period-candidate-npm-private.log" 2>&1 || fail candidate_npm
timeout 420 npm run build -- --outDir "$t/shop-period-after" >"$t/period-after-private.log" 2>&1 || fail after
python3 - "$t/shop-period-before" "$t/shop-period-after" <<'PY'
from pathlib import Path
from collections import Counter
import hashlib,re,sys,os
def files(root):
 root=Path(root);assert root.is_dir() and not root.is_symlink()
 e=list(root.rglob('*'));assert not any(x.is_symlink() or not(x.is_dir() or x.is_file()) for x in e)
 return {x.relative_to(root).as_posix():hashlib.file_digest(x.open('rb'),'sha256').hexdigest() for x in e if x.is_file()}
a,b=map(files,sys.argv[1:])
def identity(k):
 m=re.fullmatch(r'(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)',k)
 return ('compiled',m[1],m[2]) if m else ('stable',k)
assert len(a)==len(b)==413 and Counter(map(identity,a))==Counter(map(identity,b))
assert all(a[k]==b[k] for k in a if identity(k)[0]=='stable' and k!='index.html')
assert any(k.startswith('static/js/Dashboard.') for k in a) and any(k.startswith('static/js/Dashboard.') for k in b)
assert a['index.html']!=b['index.html'] or set(a)!=set(b)
for name,vals in [('before',a),('after',b)]:
 digest=hashlib.sha256(''.join(v+'  ./'+k+'\n' for k,v in sorted(vals.items())).encode()).hexdigest()
 if name=='before': assert digest=='a28579700f1deb80a9c9d421fdcadb80e6e725b799a7f7aa2f579e380b44ecca'
 else:
  print('HARK_NOTICE_DEMO_MANIFEST '+digest+' '+vals['index.html'])
  with open(os.environ['GITHUB_OUTPUT'],'a') as out: out.write('manifest='+digest+'\nindex='+vals['index.html']+'\n')
print('HARK_NOTICE_BUILD result=pass both=413 source_diff_paths=2 light_ink_only=1 lifecycle=1 immutable_authored=1 stable_assets_match=1 production=0')
PY
