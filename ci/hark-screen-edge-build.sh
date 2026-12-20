#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_FULL_BUILD result=fail stage=%s\n' "$1"; exit 1; }
w="$GITHUB_WORKSPACE"
src="$w/.ez-full-source"
f="$w/.ez-full-historic-fixture"
p="$RUNNER_TEMP/ez-micro-v2-parity"
test "$(git -C "$src" rev-parse HEAD)" = dca3c11be4f29ef2c7da47241ea0d51ef2468a9a || fail source
test "$(git -C "$f" rev-parse HEAD)" = 87c74b3dcb92dfbcd281ad6d81f67236f0ec4256 || fail historic_ref
test "$(git -C "$src" rev-list --first-parent -n4 HEAD | paste -sd' ')" = 'dca3c11be4f29ef2c7da47241ea0d51ef2468a9a baff41316a854d0709434330bd19e5daac0cb8b9 84b5d896e26bbb177c1fa28dadcd54fa1c723804 badf95133ef8003c10396c4da36592aaf2a38b36' || fail source_parent
test "$(git -C "$src" diff --name-status --no-renames badf95133ef8003c10396c4da36592aaf2a38b36 HEAD)" = "$(printf 'M\tpublic/css/hark-ios-fade.css\nM\tsrc/assets/styles/components/_winter-snow.scss\nM\tsrc/components/common/WinterCardSnow.vue\nM\tsrc/components/common/winterPaperScene.js\n')" || fail source_scope
delta=$(git -C "$src" diff --name-status --no-renames baff41316a854d0709434330bd19e5daac0cb8b9 HEAD)
test -n "$delta" || fail edge_no_change
while IFS= read -r line; do
 printf '%s\n' "$line" | grep -Pq '^M[\t](src/assets/styles/components/_winter-snow\.scss|src/components/common/(WinterCardSnow\.vue|winterPaperScene\.js))$' || fail unrelated_edge_delta
done <<< "$delta"
printf '%s  %s\n' 66439dcabef789a52d5df5cb70b8bb5510e351a5aa05d3ea1f060ea162390d40 "$src/src/assets/styles/components/_winter-snow.scss" | sha256sum --strict --status -c || fail combined_source_digest
printf '%s  %s\n' 4a34cfd11b076654a32ce31515057bef9f54ae8c9466d644cfa5ef6affca9131 "$src/src/components/common/WinterCardSnow.vue" | sha256sum --strict --status -c || fail combined_source_digest
printf '%s  %s\n' 7d4f792d6e2e152d78a2576f57e2429cd4d35923fc70a8a0a06a76fd21e5759c "$src/src/components/common/winterPaperScene.js" | sha256sum --strict --status -c || fail combined_source_digest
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
if len(expect)!=413 or Counter(logical(k) for k in have)!=Counter(logical(k) for k in expect):
 print('HARK_HEADER_SLEIGH_BUILD files_expected=413 actual='+str(len(have)));raise SystemExit(1)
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
if len(global_styles)!=1 or 'wxPaperSleighWestToEast' not in have[global_styles[0]].read_text():
 print('HARK_HEADER_SLEIGH_BUILD missing_global_sleigh_css');raise SystemExit(1)
print('HARK_HEADER_SLEIGH_BUILD unchanged_copied='+str(len(copied)))
lines=[digest+'  ./'+key+'\n' for key,digest in sorted(actual.items())]
(p/'candidate-manifest.sha').write_text(hashlib.sha256(''.join(lines).encode()).hexdigest()+'\n')

PY
mv -- "$p/dist" "$p/sealed-local-reference"
mv -- "$p/runner-dist" "$p/dist"
printf 'HARK_FULL_BUILD result=pass source=dca3c11be4f29ef2c7da47241ea0d51ef2468a9a exact_files=413 scoped_sleigh_header_delta=pass manifest=%s\n' "$(cat "$p/candidate-manifest.sha")"
