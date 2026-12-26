#!/usr/bin/env bash
set -euo pipefail
umask 077
repo=worldneedme/ez-theme-build; ref=refs/heads/ci/hark-demo-candidate-transport-diagnostic-20261227-r4; marker=ci/hark-demo-candidate-transport-diagnostic-20261227-r4.request; workflow=.github/workflows/hark-demo-candidate-transport-diagnostic-20261227-r4.yml
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_REPOSITORY" == "$repo" && "$GITHUB_REPOSITORY_ID" == 1472863925 && "$GITHUB_REF" == "$ref" && "$GITHUB_WORKFLOW_REF" == "$repo/$workflow@$ref" && "$GITHUB_EVENT_NAME" == push && "$GITHUB_ACTOR" == worldneedme && "$GITHUB_TRIGGERING_ACTOR" == worldneedme && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_RUN_NUMBER" == 1 ]]
[[ "$APPROVED_CONTROL" =~ ^[0-9a-f]{40}$ && "$APPROVED_TRIGGER" =~ ^[0-9a-f]{40}$ && "$GITHUB_SHA" == "$APPROVED_TRIGGER" && "$BEFORE" == "$APPROVED_CONTROL" ]]
jq -e --arg b "$APPROVED_CONTROL" --arg a "$APPROVED_TRIGGER" --arg r "$repo" --arg f "$ref" '.before==$b and .after==$a and .repository.full_name==$r and .repository.id==1472863925 and .repository.private==false and .sender.login=="worldneedme" and .ref==$f and .forced==false and .created==false and .deleted==false' "$GITHUB_EVENT_PATH" >/dev/null
[[ "$(git rev-parse HEAD)" == "$APPROVED_TRIGGER" && "$(git rev-list --parents -n1 HEAD)" == "$APPROVED_TRIGGER $APPROVED_CONTROL" && "$(git rev-list --parents -n1 "$APPROVED_CONTROL")" == "$APPROVED_CONTROL b91d7ffef5ac770411611b3b3194044f9d3827cb" && "$(git diff --name-status --no-renames "$APPROVED_CONTROL" HEAD)" == $'A\tci/hark-demo-candidate-transport-diagnostic-20261227-r4.request' ]]
[[ -f "$marker" && ! -L "$marker" ]]
cmp -s "$marker" <(printf '%s\n' 'spec=hark-demo-candidate-transport-diagnostic-20261227-r4' mode=anonymous-webkit-exact-connect-compatibility-diagnostic candidate=dpl_4C4B6MqFG5nG5nJ6y9cbY4DdJR2j candidate_host=ez1105-hark-demo-oplh2rowy-tw02.vercel.app prior_run=52019768695 prior_trigger=738b656025ec2e08bbca154ba0fc5dff60024991 baseline_readback=52017205209 token=0 private_fixture=0 settings_write=0 alias_write=0 production=0)
printf 'HARK_TRANSPORT_DIAG_ONE_SHOT result=pass credential=0 rule_write=0 alias_write=0\n'
