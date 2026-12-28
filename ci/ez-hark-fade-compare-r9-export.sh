#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP";e="$w/evidence-private";src="$t/ez-fade-evidence"
[[ "$GITHUB_RUN_ID" =~ ^[0-9]+$ && -d "$e/.git" && ! -L "$e" && -d "$src" && ! -L "$src" ]]
repo="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["source_repository"])' "$t/ez-fade-input.json")"
[[ "$(git -C "$e" remote get-url origin)" == "git@github.com:$repo.git" ]]
branch="evidence/ez-hark-fade-$GITHUB_RUN_ID"
rc=0;git -C "$e" ls-remote --exit-code origin "refs/heads/$branch" >/dev/null || rc=$?
[[ "$rc" == 2 ]]
python3 - "$src" <<'PY'
import json,pathlib,re,sys
p=pathlib.Path(sys.argv[1]);files=list(p.iterdir());assert len(files)==27 and all(f.is_file() and not f.is_symlink() for f in files)
assert len([f for f in files if re.fullmatch(r'(chromium|webkit)-(1440|390)-(light|dark)-(0|47|59)-(cardtop|mid)-left-right\.png',f.name)])==24
assert set(f.name for f in files if f.suffix!='.png')=={'summary.json','receipt.json','source-binding.json'}
z=json.loads((p/'summary.json').read_text());assert len(z['groups'])==12 and z['physical_phone'] is False and type(z['pass']) is bool
PY
git -C "$e" checkout --orphan "$branch";git -C "$e" read-tree --empty
find "$e" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf -- '{}' +
dest="$e/fade";mkdir -m 700 "$dest";cp -- "$src/"*.png "$src/"*.json "$dest/"
python3 - "$dest" <<'PY'
import hashlib,json,pathlib,sys
p=pathlib.Path(sys.argv[1]);r={f.name:hashlib.file_digest(f.open('rb'),'sha256').hexdigest() for f in sorted(p.iterdir()) if f.is_file() and not f.is_symlink()};assert len(r)==27
with (p/'manifest.json').open('x') as f:json.dump(r,f,sort_keys=True,separators=(',',':'))
PY
git -C "$e" add --sparse -- fade
[[ "$(git -C "$e" diff --cached --name-only | wc -l)" == 28 ]]
git -C "$e" -c user.name='EZ evidence' -c user.email='actions@users.noreply.github.com' commit -m 'Native top fade A B evidence'
sha="$(git -C "$e" rev-parse HEAD)";git -C "$e" push --force-with-lease="refs/heads/$branch:" origin "HEAD:refs/heads/$branch"
[[ "$(git -C "$e" ls-remote --exit-code origin "refs/heads/$branch" | cut -f1)" == "$sha" ]]
