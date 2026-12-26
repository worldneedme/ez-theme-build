#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $# == 1 && "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_RUN_ATTEMPT" == 1 ]]
case "$1" in baseline) lane=old;; early|live) lane=candidate;;*) exit 78;;esac
ctl="$GITHUB_WORKSPACE/v2-control/ci"
export HARK_GEOMETRY_ENGINE=webkit HARK_GEOMETRY_LANE="$lane"
printf 'HARK_FIXED_INFRA_PHASE stage=%s lane=%s product_read=0 separate_containers=1\n' "$1" "$lane"
for mode in normal cold-reduced; do
  HARK_GEOMETRY_MODE="$mode" bash "$ctl/hark-fixed-date-infra-blank.sh"
done
timeout --signal=TERM --kill-after=2s 92 python3 "$ctl/hark-host-quiescence.py" "$lane" normal
printf 'HARK_FIXED_INFRA_READY stage=%s lane=%s fresh_formal_container=1 product_read=0\n' "$1" "$lane"
