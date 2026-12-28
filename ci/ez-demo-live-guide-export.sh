#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP";e="$w/evidence-private";src="$t/hark-notice-ink-evidence"
[[ "$GITHUB_RUN_ID" =~ ^[0-9]+$ && -d "$e/.git" && ! -L "$e" && -d "$src" && ! -L "$src" ]]
[[ "$(git -C "$e" remote get-url origin)" == "git@github.com:$DIRECT_SOURCE_REPOSITORY.git" ]]
branch="evidence/ez-demo-live-$GITHUB_RUN_ID-guide"
rc=0;git -C "$e" ls-remote --exit-code origin "refs/heads/$branch" >/dev/null || rc=$?
[[ "$rc" == 2 ]]
python3 "$w/v2-control/ci/ez-demo-live-guide-receipt.py" "$src"
git -C "$e" checkout --orphan "$branch"
git -C "$e" read-tree --empty
# Remove the sparse checkout's worktree files, never .git.
find "$e" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf -- '{}' +
dest="$e/guide";mkdir -m 700 "$dest"
cp -- "$src/"*.png "$src/receipt.json" "$dest/"
python3 - "$dest" <<'PY'
import json,os,hashlib,sys,pathlib
p=pathlib.Path(sys.argv[1])
assert len(list(p.iterdir()))==33
data={k.lower():os.environ[k] for k in ['DIRECT_CANDIDATE_SOURCE','DIRECT_PRIOR_SOURCE','DIRECT_DEPLOYMENT','DIRECT_INDEX_SHA1','DIRECT_INDEX_SHA256']}
data['run_id']=os.environ['GITHUB_RUN_ID']
data['files']={f.name:hashlib.file_digest(f.open('rb'),'sha256').hexdigest() for f in sorted(p.iterdir()) if f.is_file() and not f.is_symlink()}
assert len(data['files'])==33
with (p/'manifest.json').open('x') as f:json.dump(data,f,sort_keys=True,separators=(',',':'))
PY
git -C "$e" add --sparse -- guide
[[ "$(git -C "$e" diff --cached --name-only | wc -l)" == 34 ]]
git -C "$e" -c user.name='EZ evidence' -c user.email='actions@users.noreply.github.com' commit -m 'Native fixed DEMO guide evidence'
sha="$(git -C "$e" rev-parse HEAD)"
git -C "$e" push --force-with-lease="refs/heads/$branch:" origin "HEAD:refs/heads/$branch"
[[ "$(git -C "$e" ls-remote --exit-code origin "refs/heads/$branch" | cut -f1)" == "$sha" ]]
