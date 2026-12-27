#!/usr/bin/env bash
# Draft, invocation only after exact push guard and protected scope check.
set -euo pipefail
umask 077
[[ ${GITHUB_JOB:-} == pair_ab || ${GITHUB_JOB:-} == pair_ba ]]
[[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted && ${GITHUB_RUN_ATTEMPT:-} == 1 ]]
role=$1;action=$2;shift 2
[[ "$role" == baseline || "$role" == optimized ]]
root="${GITHUB_WORKSPACE:?}/pair-$role";tmp="${RUNNER_TEMP:?}/hark-pair-$role"
ctl="$GITHUB_WORKSPACE/v2-control"
[[ -d "$ctl/.git" && ! -L "$ctl" && ! -L "$root" && ! -L "$tmp" ]]
[[ "$(git -C "$ctl" rev-parse HEAD)" == "$GITHUB_SHA" ]]
case "$action" in
 stage)
  [[ -d "$root/v2-runtime/.git" && ! -L "$root/v2-runtime" && ! -e "$root/v2-control" && ! -L "$root/v2-control" && ! -e "$tmp" && ! -L "$tmp" ]]
  mkdir -- "$tmp"
  cp -a -- "$ctl" "$root/v2-control"
  env GITHUB_WORKSPACE="$root" RUNNER_TEMP="$tmp" HARK_DEDUP_ROLE="$role" python3 "$root/v2-control/ci/hark-full-runtime.py"
  ;;
 run)
  [[ -d "$tmp" && -d "$root/v2-control/.git" && -d "$root/v2-runtime/.git" ]]
  env GITHUB_WORKSPACE="$root" RUNNER_TEMP="$tmp" HARK_DEDUP_ROLE="$role" python3 "$root/v2-control/ci/hark-full-private-run.py" "$@"
  ;;
 cleanup)
  [[ "$root" == "$GITHUB_WORKSPACE"/pair-* && "$tmp" == "$RUNNER_TEMP"/hark-pair-* ]]
  if [[ -d "$tmp" && -d "$root/v2-control/.git" && -d "$root/v2-runtime/.git" ]]; then
   env GITHUB_WORKSPACE="$root" RUNNER_TEMP="$tmp" HARK_DEDUP_ROLE="$role" python3 "$root/v2-control/ci/hark-full-private-run.py" geometry_webkit_candidate_normal_15 none || :
  fi
  rm -rf -- "$root" "$tmp"
  [[ ! -e "$root" && ! -L "$root" && ! -e "$tmp" && ! -L "$tmp" ]]
  ;;
 *) exit 78;;
esac
