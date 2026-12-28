#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; src="$w/.ez-period-source"; candidate="$w/.ez-period-candidate"
historic="$w/v2-historic"; proof="$w/v2-proof"
[[ "$(git -C "$src" rev-parse HEAD)" == "$DIRECT_PRIOR_SOURCE" && "$(git -C "$candidate" rev-parse HEAD)" == "$DIRECT_CANDIDATE_SOURCE" && "$(git -C "$historic" rev-parse HEAD)" == "$DIRECT_HISTORICAL_REF" && "$(git -C "$proof" rev-parse HEAD)" == "$DIRECT_PROOF_REF" ]]
for x in "$src" "$candidate" "$historic" "$proof"; do
 [[ -z "$(git -C "$x" status --porcelain)" ]]
 if git -C "$x" config --local --get core.sshCommand >/dev/null 2>&1 || git -C "$x" config --local --get-regexp '^http\..*\.extraheader$' >/dev/null 2>&1; then exit 78; fi
done
[[ "$(git -C "$candidate" cat-file -p HEAD | sed -n 's/^parent //p')" == "$DIRECT_CANDIDATE_PARENT" ]]
git -C "$src" ls-tree -r HEAD >"$t/ez-guide-before-private.log"
git -C "$candidate" ls-tree -r HEAD >"$t/ez-guide-candidate-private.log"
python3 - "$t/ez-guide-before-private.log" "$t/ez-guide-candidate-private.log" <<'PY'
from pathlib import Path
import sys
def parse(f):
 return dict((b,a) for a,b in (line.split('\t',1) for line in Path(f).read_text().splitlines()))
a,b=map(parse,sys.argv[1:])
assert a.keys()==b.keys()
assert [k for k in a if a[k]!=b[k]]==['src/assets/winter-paper/B-cabin.webp','src/components/common/WinterCardSnow.vue','src/components/common/winterPaperScene.js','src/views/dashboard/Dashboard.vue','src/views/dashboard/noticeTactileRelease.js','src/views/layout/MainBoard.vue','src/views/shop/Shop.vue']
PY
f="$historic/harness/notice-fixture.readonly"; codec="$proof/harness/fixture-codec.yml"
[[ -f "$f" && ! -L "$f" && -f "$codec" && ! -L "$codec" ]]
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$f" c779d66fb800c835063a2cf46446da5746fe0113cf55f20ffdbb1e1dedfc5e4d "$codec" | sha256sum --strict --status -c
[[ "$(node --version)" == v20.20.2 && "$(npm --version)" == 10.8.2 ]]
raw="$t/ez-guide-raw"; wire="$t/hark-oci-wire-shop-period-before"
[[ ! -e "$raw" && ! -e "$wire" ]]
cd "$src"
env -i HOME="$HOME" PATH="$PATH" CI=true TZ=UTC LANG=C.UTF-8 timeout 480 npm ci --ignore-scripts --no-audit --no-fund
env -i HOME="$HOME" PATH="$PATH" CI=true TZ=UTC LANG=C.UTF-8 timeout 420 npm run build -- --outDir "$raw"
python3 - "$raw" "$wire" <<'PY'
import hashlib,json,os,sys,shutil
from pathlib import Path
raw,wire=map(Path,sys.argv[1:])
assert raw.is_dir() and not raw.is_symlink()
e=list(raw.rglob('*'));assert not any(x.is_symlink() or not(x.is_dir() or x.is_file()) for x in e)
vals={x.relative_to(raw).as_posix():hashlib.file_digest(x.open('rb'),'sha256').hexdigest() for x in e if x.is_file()}
assert len(vals)==413 and any(k.startswith('static/js/Dashboard.') for k in vals)
canonical=hashlib.sha256(''.join(v+'  ./'+k+'\n' for k,v in sorted(vals.items())).encode()).hexdigest()
exclude={'Wxqq123/pass.php','theme/Wxqq123/password.php','theme/metron/img/tutorial.tar.gz','theme/metron/img/tutorial/img.zip'}
assert exclude <= vals.keys()
rows=[]
wire.mkdir(mode=0o700)
for k,v in sorted(vals.items()):
 bn=Path(k).name.lower()
 assert bn!='.env' and not bn.startswith('.env.')
 assert not bn.endswith('.php') or k in exclude
 if k in exclude:continue
 assert not k.lower().endswith(('.zip','.rar','.7z','.tar.gz'))
 p=wire/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(raw/k,p)
 rows.append([k,v,(raw/k).stat().st_size])
assert len(rows)==409
w=hashlib.sha256(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii')).hexdigest()
assert (canonical,vals['index.html'],w)==(os.environ['DIRECT_PRIOR_MANIFEST'],os.environ['DIRECT_PRIOR_INDEX'],os.environ['DIRECT_PRIOR_WIRE'])
PY
cd "$w"
rm -rf -- "$raw" "$src" "$candidate"
