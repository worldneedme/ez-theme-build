#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $# == 0 && "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_JOB" == arm && "$HARK_PARITY_ENGINE" == webkit ]]
ctl="$GITHUB_WORKSPACE/v2-control/ci"
export HARK_GEOMETRY_ENGINE=webkit HARK_GEOMETRY_LANE=old
printf 'HARK_FIXED_INFRA_PHASE stage=baseline lane=old product_read=0 separate_containers=1\n'
for mode in normal cold-reduced; do
  HARK_GEOMETRY_MODE="$mode" bash "$ctl/hark-fixed-date-infra-blank.sh"
done
bash "$ctl/hark-fixed-old-io-drain-r3.sh"
timeout --signal=TERM --kill-after=2s 92 python3 "$ctl/hark-host-quiescence.py" old normal
printf 'HARK_FIXED_INFRA_READY stage=baseline lane=old fresh_formal_container=1 product_read=0\n'
