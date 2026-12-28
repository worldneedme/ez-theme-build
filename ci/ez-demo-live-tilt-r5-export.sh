#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP";e="$w/evidence-private";src="$t/hark-real-notice-screenshots"
[[ "$GITHUB_RUN_ID" =~ ^[0-9]+$ && -d "$e/.git" && ! -L "$e" && -d "$src" && ! -L "$src" ]]
[[ "$(git -C "$e" remote get-url origin)" == "git@github.com:$TILT_SOURCE_REPOSITORY.git" ]]
[[ "$TILT_MODE" == preflight || "$TILT_MODE" == postflight ]]
[[ "$EZ_TILT_SIDE" == baseline || "$EZ_TILT_SIDE" == candidate ]]
[[ "$ENGINE" == chromium || "$ENGINE" == webkit ]]
branch="evidence/ez-demo-tilt-$GITHUB_RUN_ID-$EZ_TILT_SIDE-$ENGINE"
rc=0;git -C "$e" ls-remote --exit-code origin "refs/heads/$branch" >/dev/null || rc=$?
[[ "$rc" == 2 ]]
python3 "$w/v2-control/ci/ez-demo-live-tilt-r5-receipt.py" "$src"
git -C "$e" checkout --orphan "$branch"
git -C "$e" read-tree --empty
find "$e" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf -- '{}' +
dest="$e/tilt";mkdir -m 700 "$dest"
cp -- "$src/"*.png "$src/receipt.json" "$dest/"
python3 - "$dest" <<'PY'
import json,os,hashlib,sys,pathlib
p=pathlib.Path(sys.argv[1]);n=31 if os.environ['ENGINE']=='chromium' else 19
assert len(list(p.iterdir()))==n
data={k.lower():os.environ[k] for k in ['TILT_MODE','TILT_CANDIDATE_SOURCE','TILT_CANDIDATE_PARENT','TILT_CANDIDATE_GRANDPARENT','TILT_BASELINE_DEPLOYMENT','TILT_CANDIDATE_DEPLOYMENT','TILT_BASELINE_INDEX_SHA1','TILT_BASELINE_INDEX_SHA256','TILT_CANDIDATE_INDEX_SHA1','TILT_CANDIDATE_INDEX_SHA256','TILT_CANDIDATE_WIRE','EZ_TILT_SIDE','ENGINE']}
data['run_id']=os.environ['GITHUB_RUN_ID']
data['files']={f.name:hashlib.file_digest(f.open('rb'),'sha256').hexdigest() for f in sorted(p.iterdir()) if f.is_file() and not f.is_symlink()}
assert len(data['files'])==n
with (p/'manifest.json').open('x') as f:json.dump(data,f,sort_keys=True,separators=(',',':'))
PY
git -C "$e" add --sparse -- tilt
expected=20;[[ "$ENGINE" == chromium ]] && expected=32
[[ "$(git -C "$e" diff --cached --name-only | wc -l)" == "$expected" ]]
git -C "$e" -c user.name='EZ evidence' -c user.email='actions@users.noreply.github.com' commit -m 'Native Tilt evidence'
sha="$(git -C "$e" rev-parse HEAD)"
git -C "$e" push --force-with-lease="refs/heads/$branch:" origin "HEAD:refs/heads/$branch"
[[ "$(git -C "$e" ls-remote --exit-code origin "refs/heads/$branch" | cut -f1)" == "$sha" ]]
