#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; dst="$w/evidence-private"
[[ "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_ACTIONS" == true && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_ID" =~ ^[0-9]+$ ]]
case "$LANE" in topbar|doc-chromium|doc-webkit) ;; *) exit 78;; esac
ref="evidence/ez-demo-live-$GITHUB_RUN_ID-$LANE"
log="$t/direct-evidence-private.log"
run(){
 if ! "$@" >>"$log" 2>&1; then echo 'EZ_DIRECT_PRIVATE_EVIDENCE_REJECTED no_values=1'; exit 78; fi
}
[[ "$(git -C "$dst" rev-parse HEAD)" == "$DIRECT_CANDIDATE" ]]
rc=0; git -C "$dst" ls-remote --exit-code --heads origin "refs/heads/$ref" >>"$log" 2>&1 || rc=$?
[[ "$rc" == 2 ]]
run git -C "$dst" switch --orphan "$ref"
[[ -z "$(git -C "$dst" ls-files)" ]]
[[ -z "$(git -C "$dst" status --porcelain)" ]]
run python3 "$w/control/ci/ez-demo-live-topbar-doc-evidence.py"
run git -C "$dst" add --sparse -- evidence
git -C "$dst" diff --cached --name-only -z | python3 -c 'import sys,re; x=sys.stdin.buffer.read().split(b"\0"); assert x[-1]==b"" and 3<=len(x)-1<=50 and len(set(x[:-1]))==len(x)-1 and all(re.fullmatch(rb"evidence/(?:[A-Za-z0-9_.-]{1,120}\.png|receipt\.json|manifest\.json)",p) for p in x[:-1])'
run git -C "$dst" -c user.name="EZ DEMO evidence" -c user.email="actions@users.noreply.github.com" commit -m "Private DEMO native browser evidence"
commit=$(git -C "$dst" rev-parse HEAD)
[[ "$commit" =~ ^[a-f0-9]{40}$ ]]
run git -C "$dst" push "--force-with-lease=refs/heads/$ref:" origin "HEAD:refs/heads/$ref"
remote=$(git -C "$dst" ls-remote --exit-code --heads origin "refs/heads/$ref" 2>>"$log")
[[ "$remote" == "$commit"$'\t'"refs/heads/$ref" ]]
rm -f -- "$log"
echo "EZ_DIRECT_PRIVATE_EVIDENCE_PASS lane=$LANE create_only=1 remote_exact=1 no_public_artifact=1 production=0"
