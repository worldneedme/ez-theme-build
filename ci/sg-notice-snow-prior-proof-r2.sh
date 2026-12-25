#!/usr/bin/env bash
set -euo pipefail
umask 077
p=$(mktemp -d "$RUNNER_TEMP/sg-grid-r1-proof.XXXXXXXX")
trap 'rm -rf -- "$p"' EXIT
api='https://api.github.com/repos/worldneedme/ez-theme-build/actions'
# Child temporarily Public, no source key, no persisted credentials. Fetch only
# the two pinned historical trees, then compare those, never the current HEAD.
git -c protocol.version=2 fetch --no-tags --depth=1 --no-recurse-submodules https://github.com/worldneedme/ez-theme-build.git a8421b1d954c573f0877c7276bfdab045a7d5e0b e77720db999c85cb869d8a9f495ea0759de2e926 >/dev/null 2>&1 || { echo 'HARK_SG_HISTORICAL result=fail stage=exact_commit_fetch'; exit 1; }
for h in a8421b1d954c573f0877c7276bfdab045a7d5e0b e77720db999c85cb869d8a9f495ea0759de2e926; do
 git cat-file -e "$h^{commit}" || exit 1
done
echo 'HARK_SG_HISTORICAL result=pass exact_commit_objects=2'
get(){ curl -fsSL --proto '=https' --proto-redir '=https' --max-time 45 --max-filesize 25165824 -H "Authorization: Bearer $GH_READ_TOKEN" -H 'Accept: application/vnd.github+json' "$1" > "$2"; }
get "$api/runs/51525371797" "$p/run.json"
get "$api/runs/51525371797/jobs?per_page=100" "$p/jobs.json"
for job in 159238867037 159238867059 159238867105 159238867114 159238867149 159238867231 159245906113 159245993534; do
 get "$api/jobs/$job/logs" "$p/$job.log"
done
get "$api/runs/51536061803" "$p/r2-run.json"
get "$api/runs/51536061803/jobs?per_page=100" "$p/r2-jobs.json"
get "$api/jobs/159273601630/logs" "$p/159273601630.log"
python3 ci/sg-notice-snow-prior-proof-r2.py "$p" "$1"
