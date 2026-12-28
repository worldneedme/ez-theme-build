#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP";e="$w/evidence-private";src="$t/hark-real-notice-screenshots"
export_stage=701
stagefile="$t/ez-tilt-export-stage"
[[ ! -e "$stagefile" && ! -L "$stagefile" ]]
trap 'rc=$?; trap - ERR; printf "EZ_TILT_EXPORT_RED stage=%s\\n" "$export_stage" >"$stagefile"; exit "$rc"' ERR
[[ "$GITHUB_RUN_ID" =~ ^[0-9]+$ && -d "$e/.git" && ! -L "$e" && -d "$src" && ! -L "$src" ]]
export_stage=702
[[ "$(git -C "$e" remote get-url origin)" == "git@github.com:$TILT_SOURCE_REPOSITORY.git" ]]
export_stage=703
[[ "$TILT_MODE" == postflight && "$EZ_TILT_SIDE" == candidate ]]
[[ "$ENGINE" == chromium || "$ENGINE" == webkit ]]
branch="evidence/ez-demo-tilt-merged-$GITHUB_RUN_ID-$ENGINE"
export_stage=704
rc=0;git -C "$e" ls-remote --exit-code origin "refs/heads/$branch" >/dev/null || rc=$?
[[ "$rc" == 2 ]]
export_stage=705
python3 "$w/v2-control/ci/ez-demo-live-tilt-merged-r3-receipt.py" "$src"
export_stage=706
git -C "$e" checkout --orphan "$branch"
export_stage=707
git -C "$e" read-tree --empty
export_stage=708
find "$e" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf -- '{}' +
export_stage=709
dest="$e/tilt";mkdir -m 700 "$dest"
export_stage=710
cp -- "$src/"*.png "$src/receipt.json" "$dest/"
export_stage=711
python3 - "$dest" <<'PY'
import json,os,hashlib,sys,pathlib
p=pathlib.Path(sys.argv[1]);n=31 if os.environ['ENGINE']=='chromium' else 19
assert len(list(p.iterdir()))==n
data={k.lower():os.environ[k] for k in ['TILT_MODE','TILT_CANDIDATE_SOURCE','TILT_CANDIDATE_DEPLOYMENT','TILT_CANDIDATE_INDEX_SHA1','TILT_CANDIDATE_INDEX_SHA256','TILT_CANDIDATE_WIRE','TILT_STAGE_DEPLOYMENT','TILT_UID_MAP_SHA256','EZ_TILT_SIDE','ENGINE']}
data['run_id']=os.environ['GITHUB_RUN_ID']
data['files']={f.name:hashlib.file_digest(f.open('rb'),'sha256').hexdigest() for f in sorted(p.iterdir()) if f.is_file() and not f.is_symlink()}
assert len(data['files'])==n
with (p/'manifest.json').open('x') as f:json.dump(data,f,sort_keys=True,separators=(',',':'))
PY
export_stage=712
git -C "$e" add --sparse -- tilt
export_stage=713
expected=20;[[ "$ENGINE" == chromium ]] && expected=32
[[ "$(git -C "$e" diff --cached --name-only | wc -l)" == "$expected" ]]
export_stage=714
git -C "$e" -c user.name='EZ evidence' -c user.email='actions@users.noreply.github.com' commit -m 'Native merged fixed DEMO Tilt evidence'
sha="$(git -C "$e" rev-parse HEAD)"
export_stage=715
git -C "$e" push --force-with-lease="refs/heads/$branch:" origin "HEAD:refs/heads/$branch"
export_stage=716
[[ "$(git -C "$e" ls-remote --exit-code origin "refs/heads/$branch" | cut -f1)" == "$sha" ]]
