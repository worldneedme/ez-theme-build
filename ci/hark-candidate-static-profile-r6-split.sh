#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $# == 1 && "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_RUN_ATTEMPT" == 1 ]]
case "$HARK_PARITY_ENGINE" in webkit|chromium) ;;*) exit 78;; esac
script="$(realpath -- "$1")"
case "$script" in "$RUNNER_TEMP"/hark-sleigh-baseline.cjs|"$RUNNER_TEMP"/hark-sleigh-early.cjs|"$RUNNER_TEMP"/hark-sleigh-live.cjs) ;;*) exit 78;;esac
ctl="$GITHUB_WORKSPACE/v2-control/ci"
tmp=$(mktemp -d "$RUNNER_TEMP/hark-static-split.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
start=$(date +%s%3N); deadline=$((start+75000))
arms=(global 320-light 390-dark 390-light 1440-light 1440-dark ordinary)
n=0
for arm in "${arms[@]}";do
 now=$(date +%s%3N); remaining=$(((deadline-now)/1000))
 if ((remaining<1));then printf 'HARK_STATIC_SPLIT_WATCHDOG engine=%s next=%s elapsed_ms=%s cap_ms=75000 result=fail\n' "$HARK_PARITY_ENGINE" "$arm" "$((now-start))";exit 1;fi
 out="$tmp/$n.raw"; before=$(date +%s%3N)
 printf 'HARK_STATIC_SPLIT_ARM_BEGIN engine=%s order=%s arm=%s remaining_ms=%s\n' "$HARK_PARITY_ENGINE" "$n" "$arm" "$((deadline-before))"
 rc=0
 if [[ "$arm" == global ]];then
  if [[ "$HARK_PARITY_ENGINE" == chromium ]];then
   NOTICE_BASE_URL=https://ez1105-hark-demo.vercel.app HARK_STATIC_ARM="$arm" bash "$ctl/hark-candidate-global-ch-sterile.sh" "$remaining" "$script" >"$out" 2>&1 || rc=$?
   if ((rc==0));then test "$(grep -Fxc 'HARK_CANDIDATE_GLOBAL_CH_FLAGS full141=1 exact15=1 no_product_read=1 network_none=1 token_used=0' "$out")" = 1 || rc=78;fi
  else NOTICE_BASE_URL=https://ez1105-hark-demo.vercel.app HARK_STATIC_ARM="$arm" bash "$ctl/hark-fixed-live-oci-r4.sh" "$remaining" "$script" >"$out" 2>&1 || rc=$?;fi
 else
  HARK_STATIC_ARM="$arm" bash "$ctl/hark-candidate-live-oci-r6.sh" "$remaining" "$script" >"$out" 2>&1 || rc=$?
 fi
 cat "$out"
 after=$(date +%s%3N)
 printf 'HARK_STATIC_SPLIT_ARM_END engine=%s order=%s arm=%s elapsed_ms=%s cumulative_ms=%s rc=%s\n' "$HARK_PARITY_ENGINE" "$n" "$arm" "$((after-before))" "$((after-start))" "$rc"
 ((rc==0 && after<=deadline)) || exit 1
 python3 "$ctl/hark-static-profile-r6-receipt.py" "$out" "$HARK_PARITY_ENGINE" "$arm"
 n=$((n+1))
done
end=$(date +%s%3N)
[[ "$n" == 7 && "$end" -le "$deadline" ]]
printf 'HARK_STATIC_SPLIT_RECEIPT engine=%s arms=7 global=1 profiles=5 ordinary=1 elapsed_ms=%s watchdog_ms=75000 result=pass\n' "$HARK_PARITY_ENGINE" "$((end-start))"
