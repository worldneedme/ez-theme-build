#!/usr/bin/env bash
set -euo pipefail
umask 077
t="$RUNNER_TEMP"; w="$GITHUB_WORKSPACE"
e="$HARK_MORE_ENGINE"; [[ "$e" == chromium || "$e" == webkit ]]
[[ "$GITHUB_RUN_ID" =~ ^[0-9]+$ ]]
src="$t/hark-date-live-$e"; dest="$w/evidence-private"; branch="evidence/ez-date-final-$GITHUB_RUN_ID-$e"
log="$t/date-evidence-export.log"; trap 'rm -f "$log"' EXIT
(
  cd "$dest"
  [[ "$(git rev-parse HEAD)" == "$PREVIEW_CANDIDATE_SOURCE" ]]
  set +e
  git ls-remote --exit-code --heads origin "refs/heads/$branch" >"$log" 2>&1
  rc=$?
  set -e
  [[ "$rc" == 2 ]]
  git switch --orphan "$branch"
  python3 - "$src" <<'PY'
import hashlib,json,re,shutil,sys
from pathlib import Path
s=Path(sys.argv[1]);m=json.loads((s/'manifest.json').read_text());files=m['files']
assert len(files) in (25,27) and set(x.name for x in s.iterdir())==set(files)|{'manifest.json'}
for k,h in files.items():
    assert re.fullmatch(r'[0-9]{2}-[A-Za-z0-9-]+\.png',k)
    p=s/k;assert p.is_file() and not p.is_symlink() and hashlib.sha256(p.read_bytes()).hexdigest()==h
    shutil.copyfile(p,k)
shutil.copyfile(s/'manifest.json','manifest.json')
PY
  git config user.name 'CI evidence'
  git config user.email 'ci-evidence@users.noreply.github.com'
  git add --sparse -- manifest.json *.png
  [[ "$(git diff --cached --name-only | wc -l)" == "$(find "$src" -maxdepth 1 -type f | wc -l)" ]]
  git commit -m 'Native fixed live calendar evidence'
  git push --force-with-lease="refs/heads/$branch:" origin "HEAD:refs/heads/$branch"
  expected="$(git rev-parse HEAD)"
  actual="$(git ls-remote --heads origin "refs/heads/$branch" | cut -f1)"
  [[ "$actual" == "$expected" ]]
) >>"$log" 2>&1 || { echo 'DATE_PRIVATE_EVIDENCE failed';exit 78; }
echo "DATE_PRIVATE_EVIDENCE branch=$branch verified=1"
