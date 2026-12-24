#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_FULL_BUILD result=fail stage=%s\n' "$1"; exit 1; }
w="$GITHUB_WORKSPACE"
src="$w/.ez-full-source"
f="$w/.ez-full-historic-fixture"
p="$RUNNER_TEMP/ez-micro-v2-parity"
sha_actual="$(sha256sum "$w/ci/sg-prod-source.json" | cut -d' ' -f1)"
[[ "$sha_actual" == "6e4d669969403cb9e58e3ae202be289121960c063aa5a199566ed7b2ac701be5" ]] || fail source_manifest_sha
python3 "$w/ci/sg-grid-verify-source.py" "$src" "$w/ci/sg-prod-source.json" >"$RUNNER_TEMP/hark-source-scope-private.log" 2>&1 || fail width_only_source
test "$(git -C "$f" rev-parse HEAD)" = 87c74b3dcb92dfbcd281ad6d81f67236f0ec4256 || fail historic_ref
printf '%s  %s\n' 1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c "$src/public/css/hark-ios-fade.css" | sha256sum --strict --status -c || fail patched_css_sha
for d in "$src" "$f" "$w/.ez-parity-private"; do
 if git -C "$d" config --local --get core.sshCommand >/dev/null 2>&1 || git -C "$d" config --local --get-regexp '^http\..*\.extraheader$' >/dev/null 2>&1; then fail auth_persistence; fi
done
fixture="$f/harness/notice-fixture.readonly"
test -f "$fixture" && test ! -L "$fixture" || fail historic_type
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$fixture" | sha256sum --strict --status -c || fail historic_checksum
test ! -e "$RUNNER_TEMP/notice-deploy-workflow.yml" && test ! -L "$RUNNER_TEMP/notice-deploy-workflow.yml" || fail historic_destination
install -m 0600 -T "$fixture" "$RUNNER_TEMP/notice-deploy-workflow.yml"
test "$(node --version)" = v20.20.2 && test "$(npm --version)" = 10.8.2 || fail build_toolchain
test -f "$src/package-lock.json" && test ! -L "$src/package-lock.json" || fail lockfile
cd "$src"
remain=$(bash "$w/ci/hark-parity-budget.sh") || fail deadline
timeout --signal=KILL "$remain" npm ci --ignore-scripts --no-audit --no-fund >"$RUNNER_TEMP/hark-ci-private.log" 2>&1 || fail npm_ci
remain=$(bash "$w/ci/hark-parity-budget.sh") || fail deadline
timeout --signal=KILL "$remain" npm run build -- --outDir "$p/runner-dist" >"$RUNNER_TEMP/hark-build-private.log" 2>&1 || fail vite
python3 - "$p" "$w/.ez-parity-private/FILE_SHA256SUMS" <<'PY'
import hashlib,re,sys
from pathlib import Path
p,manifest=map(Path,sys.argv[1:]);out=p/'runner-dist'
with manifest.open('rb') as f:
 if hashlib.file_digest(f,'sha256').hexdigest()!='aa2f781166878efcb2e5ed341554354ec9fd822cc9f331e69804ffa91ca2698d':raise SystemExit(1)
expect={}
for line in manifest.read_text().splitlines():
 m=re.fullmatch(r'([a-f0-9]{64})  \./(.+)',line)
 if not m:raise SystemExit(1)
 expect[m[2]]=m[1]
assert len(expect)==413
assert expect.pop('seasonal-pointer-20261210-demo-overlap-r7.js')=='d0a4dc644a451cd16ea823f7781d57bacfe88042528c80c8b0be3dc97f5947f7'
assert expect.pop('seasonal-pointer-20261210-demo-overlap.js')=='873ff30b3184765456e12ba009658ff4e618c4a4da1014558f014ed648a6cadc'
assert 'seasonal-pointer-20261210-sg-tilt-r9.js' not in expect
expect['seasonal-pointer-20261210-sg-tilt-r9.js']='d0a4dc644a451cd16ea823f7781d57bacfe88042528c80c8b0be3dc97f5947f7'
assert expect['seasonal-pointer.js']=='6dc757610f128de336775657db35be4bb02fb5d07c9007240df3c94a67e14620'
expect['seasonal-pointer.js']='0491f52e532f9e8175c84c480534bea29f0938f2e201ca3854684064c3d7c308'
assert expect['landing01.html']=='c726b6f177b91357d1263b54abeb8048d500c71b16666ab91bff5071104d5b1e'
expect['landing01.html']='930e898a7d2deed79413da54ccc512ee11fe5133c9e7af9518b84e3a0e4ac4e5'
assert len(expect)==412
print('HARK_SG_IDENTITY_MAP demo=413 removed_demo_only=2 restored_prod=1 expected=412')
entries=list(out.rglob('*'))
if any(x.is_symlink() or not(x.is_dir() or x.is_file()) for x in entries):raise SystemExit(1)
have={x.relative_to(out).as_posix():x for x in entries if x.is_file()}
# Vite chunk hashes and their import graph may change for Vue/SCSS, but
# number, logical chunk identities, and all copied or binary assets cannot.
from collections import Counter
pat=re.compile(r'(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)')
def logical(k):
 match=pat.fullmatch(k)
 return ('compiled',match.group(1),match.group(2)) if match else ('stable',k)
if len(expect)!=412 or Counter(logical(k) for k in have)!=Counter(logical(k) for k in expect):
 missing=Counter(logical(k) for k in expect)-Counter(logical(k) for k in have)
 extra=Counter(logical(k) for k in have)-Counter(logical(k) for k in expect)
 print('HARK_HEADER_SLEIGH_BUILD files_expected=412 actual='+str(len(have)))
 for label,entries in [('missing',missing),('extra',extra)]:
  print('HARK_LOGICAL_MISMATCH side='+label+' count='+str(sum(entries.values())))
  for key,n in sorted(entries.items())[:16]:
   print('HARK_LOGICAL_DIGEST side='+label+' kind='+key[0]+' count='+str(n)+' sha256='+hashlib.sha256(repr(key).encode()).hexdigest())
 raise SystemExit(1)
actual={}
for key,x in have.items():
 with x.open('rb') as f: actual[key]=hashlib.file_digest(f,'sha256').hexdigest()
patch='css/hark-ios-fade.css'
if actual.get(patch)!='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c':
 print('HARK_HEADER_SLEIGH_BUILD bad_header_css');raise SystemExit(1)
copied=[k for k in expect if logical(k)[0]=='stable' and k not in {patch,'index.html'}]
if any(actual.get(k)!=expect[k] for k in copied):
 print('HARK_HEADER_SLEIGH_BUILD unrelated_stable_asset_changed');raise SystemExit(1)
global_styles=[f for f in have if f.startswith('static/css/appInit.') and f.endswith('.css')]
if len(global_styles)!=1:
 print('HARK_HEADER_SLEIGH_BUILD missing_global_styles');raise SystemExit(1)
styles=have[global_styles[0]].read_text()
if 'wxPaperSleighWestToEast' in styles or 'winter-paper-scene' not in styles or 'winter-paper-art' not in styles:
 print('HARK_HEADER_SLEIGH_BUILD static_scene_css_invalid');raise SystemExit(1)
assert 'seasonal-pointer-20261210-sg-tilt-r9.js' in have['index.html'].read_text() and 'demo-overlap' not in have['index.html'].read_text()
assert 'HARK_DEMO_HOST' not in have['seasonal-pointer.js'].read_text()
print('HARK_HEADER_SLEIGH_BUILD unchanged_copied='+str(len(copied)))
lines=[digest+'  ./'+key+'\n' for key,digest in sorted(actual.items())]
(p/'candidate-manifest.sha').write_text(hashlib.sha256(''.join(lines).encode()).hexdigest()+'\n')

PY
mv -- "$p/dist" "$p/sealed-local-reference"
mv -- "$p/runner-dist" "$p/dist"
printf 'HARK_FULL_BUILD result=pass source=54f55ad9146dbf16a9d2552875ab79fd7452670a exact_files=412 scoped_width_only=pass manifest=%s\n' "$(cat "$p/candidate-manifest.sha")"
