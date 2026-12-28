#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; dst="$w/evidence-private"; ref="evidence/ez-shop-stock-$GITHUB_RUN_ID"; log="$t/stock-export-private.log"
[[ "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_ACTIONS" == true && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_ID" =~ ^[0-9]+$ && "$(git -C "$dst" rev-parse HEAD)" == "$STOCK_AFTER" ]]
run(){ "$@" >>"$log" 2>&1 || { echo 'EZ_SHOP_STOCK_EXPORT rejected';exit 78;};}
rc=0;git -C "$dst" ls-remote --exit-code --heads origin "refs/heads/$ref" >>"$log" 2>&1 || rc=$?;[[ "$rc" == 2 ]]
run git -C "$dst" switch --orphan "$ref"
[[ -z "$(git -C "$dst" ls-files)" && -z "$(git -C "$dst" status --porcelain)" ]]
python3 - "$t/hark-shop-period-evidence" "$dst/evidence" <<'PY'
import json,pathlib,sys,shutil,hashlib
src,dst=map(pathlib.Path,sys.argv[1:]);names={f'{e}-{w}x{h}-{t}-{s}.png' for e in ('chromium','webkit') for w,h in ((1440,900),(390,1000)) for t in ('light','dark') for s in ('before','after','comparison')}
assert {x.name for x in src.iterdir()}==names|{'receipt.json'}
dst.mkdir(mode=0o700);manifest={}
for f in sorted(src.iterdir()):
 assert f.is_file() and not f.is_symlink() and 0<f.stat().st_size<=8388608
 p=dst/f.name;shutil.copyfile(f,p);manifest[f.name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
(dst/'manifest.json').write_text(json.dumps(manifest,sort_keys=True)+'\n')
PY
run git -C "$dst" add --sparse -- evidence
[[ "$(git -C "$dst" diff --cached --numstat | wc -l)" == 26 ]]
run git -C "$dst" -c user.name="EZ Shop evidence" -c user.email="actions@users.noreply.github.com" commit -m "Private synthetic stock badge comparison"
commit=$(git -C "$dst" rev-parse HEAD);run git -C "$dst" push "--force-with-lease=refs/heads/$ref:" origin "HEAD:refs/heads/$ref"
[[ "$(git -C "$dst" ls-remote --exit-code --heads origin "refs/heads/$ref" 2>>"$log")" == "$commit"$'\t'"refs/heads/$ref" ]]
rm -f -- "$log";echo 'EZ_SHOP_STOCK_EXPORT pass files=26 create_only=1 no_public_artifact=1'
