#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_REPOSITORY" == worldneedme/ez-theme-build && "$GITHUB_REPOSITORY_ID" == 1472863925 && "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == worldneedme && "$GITHUB_TRIGGERING_ACTOR" == worldneedme && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 && "$GITHUB_REF" == refs/heads/ci/hark-demo-candidate-foreign-target-diagnostic-20261227-r1 && "$GITHUB_WORKFLOW_REF" == "worldneedme/ez-theme-build/.github/workflows/hark-demo-candidate-foreign-target-diagnostic-20261227-r1.yml@$GITHUB_REF" ]]
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ && "$BEFORE" == "$APPROVED_CONTROL" && "$GITHUB_SHA" == "$APPROVED_TRIGGER" ]]
jq -e --arg b "$BEFORE" --arg a "$GITHUB_SHA" --arg r "$GITHUB_REF" '.before==$b and .after==$a and .ref==$r and .repository.private==false and .repository.id==1472863925 and .sender.login=="worldneedme" and .created==false and .deleted==false and .forced==false' "$GITHUB_EVENT_PATH" >/dev/null
[[ "$(git rev-list --parents -n1 HEAD)" == "$APPROVED_TRIGGER $APPROVED_CONTROL" && "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" == "$APPROVED_CONTROL 24c3e142c1a287e1e5878953fbe8992ee717152c" && "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\tci/hark-demo-candidate-foreign-target-diagnostic-20261227-r1.request' ]]
[[ -f ci/hark-demo-candidate-foreign-target-diagnostic-20261227-r1.request && ! -L ci/hark-demo-candidate-foreign-target-diagnostic-20261227-r1.request ]]
cmp -s ci/hark-demo-candidate-foreign-target-diagnostic-20261227-r1.request <(printf '%s\n' operation=one-shot-local-transport-diagnostic prior_run=52031294364 prior_job=160878635730)
printf 'HARK_LOCAL_FOREIGN_GUARD result=pass prior_exact=1 oidc=0 alias_write=0\n'
