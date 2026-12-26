#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_ACTIONS" == true ]]
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"
[[ "$w" == "$(realpath "$w")" && "$t" == "$(realpath "$t")" && "$w$t" != *,* ]]
[[ ( "$HARK_GEOMETRY_ENGINE" == webkit || "$HARK_GEOMETRY_ENGINE" == chromium ) && "$HARK_GEOMETRY_LANE" == candidate && ("$HARK_GEOMETRY_MODE" == normal || "$HARK_GEOMETRY_MODE" == cold-reduced) ]]
[[ "$HARK_GEOMETRY_CANDIDATE_INDEX" =~ ^[a-f0-9]{64}$ && "$HARK_GEOMETRY_CANDIDATE_MANIFEST" =~ ^[a-f0-9]{64}$ && "$HARK_GEOMETRY_CANDIDATE_WIRE" =~ ^[a-f0-9]{64}$ ]]
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
nodebin="$(readlink -f "$(command -v node)")"
[[ -x "$nodebin" && "$("$nodebin" --version)" == v22.24.0 ]]
old="$w/.geom-prior-dist/dist"; after="$t/shop-period-after"; pkg="$t/ez-faq-playwright"; fixture="$t/notice-deploy-workflow.yml"
for p in "$old" "$pkg" "$fixture" "$w/.geom-proof/FILE_SHA256SUMS";do [[ -e "$p" && ! -L "$p" && "$p" != *,* ]];done
[[ "$(git -C .geom-prior-dist rev-parse HEAD)" == 693ed4577efe8ca05bc4d57ca0f6d4cde2f88e83 ]]
[[ "$(git -C .geom-proof rev-parse HEAD)" == c3f7cdf13e6921867ebf55c4c3610bd3af82c997 ]]
[[ "$(cat "$old/SOURCE_COMMIT")" == 30b41888af7080c6dff8793ecd0c6e49819456c1 && "$(cat "$old/BUILD_RUN_ID")" == 51944505187 ]]
for p in .geom-prior-dist .geom-proof;do
 if git -C "$p" config --local --get core.sshCommand >/dev/null 2>&1 || git -C "$p" config --local --get-regexp '^http\..*\.extraheader$' >/dev/null 2>&1; then exit 78;fi
done
python3 ci/hark-geometry-prior-proof.py "$old" "$w/.geom-proof/FILE_SHA256SUMS" stamped
[[ -d "$after" && ! -L "$after" && "$after" != *,* ]]
python3 ci/hark-date-geometry-candidate-proof.py "$after" "$HARK_GEOMETRY_CANDIDATE_MANIFEST" "$HARK_GEOMETRY_CANDIDATE_INDEX" "$HARK_GEOMETRY_CANDIDATE_WIRE"
printf '%s  %s\n' '28039560bd336f03181d22d8a667edbdbe6ab4af329462efc47822d6cf75a614' ci/hark-geometry-prefix.cjs '53da446fea0f16c3158d75b46cbe3285c122281b9456d3f09b26e4d3c9b1e55a' ci/hark-geometry-witness.cjs '1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3' "$fixture" | sha256sum --strict --status -c
work=$(mktemp -d "$t/hark-geometry-regression.XXXXXXXX")
cleanup(){ [[ "$work" == "$t"/hark-geometry-regression.* && ! -L "$work" ]] && rm -rf -- "$work"; }
trap cleanup EXIT
cat ci/hark-geometry-prefix.cjs ci/hark-geometry-witness.cjs >"$work/runner.cjs"
python3 ci/hark-geometry-regression-adapt.py "$work/runner.cjs" ci/hark-geometry-regression-tail-webkit-split.cjs
node --check "$work/runner.cjs"
failed=0;arms=0
mode="$HARK_GEOMETRY_MODE"; lane="$HARK_GEOMETRY_LANE"
  dist="$after";index="$HARK_GEOMETRY_CANDIDATE_INDEX"
  io=$(mktemp -d "$work/io.XXXXXXXX"); mkdir -- "$io/dist" "$io/ez-faq-playwright"; : >"$io/runner.cjs"; : >"$io/notice-deploy-workflow.yml"
  name=hark-geometry-$GITHUB_RUN_ID-$HARK_GEOMETRY_ENGINE-$lane-$mode
  raw="$work/$lane-$mode.raw"; rc=0
  # All unavoidable byte proof, adapter checks and mount staging are complete.
  # From this point the host gate reads only /proc and cgroup counters; no product/browser warmup.
  if [[ "$HARK_GEOMETRY_ENGINE" == webkit ]]; then
    bash ci/hark-webkit-infra-prewarm-r4.sh
    timeout --signal=TERM --kill-after=2s 92 python3 ci/hark-host-quiescence.py "$lane" "$mode"
  fi
  python3 ci/hark-geometry-host-snapshot.py before-container
  timeout --signal=TERM --kill-after=5s 100 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none --workdir /hark-run \
   --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env CI=true --env GITHUB_ACTIONS=true --env RUNNER_TEMP=/hark-run --env NOTICE_ONLINE=0 --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
   --env "HARK_PARITY_ENGINE=$HARK_GEOMETRY_ENGINE" --env "HARK_GEOMETRY_LANE=$lane" --env "HARK_GEOMETRY_MODE=$mode" --env "HARK_GEOMETRY_INDEX=$index" \
   --mount "type=bind,src=$io,dst=/hark-run,readonly" --mount "type=bind,src=$dist,dst=/hark-run/dist,readonly" --mount "type=bind,src=$pkg,dst=/hark-run/ez-faq-playwright,readonly" \
   --mount "type=bind,src=$work/runner.cjs,dst=/hark-run/runner.cjs,readonly" --mount "type=bind,src=$fixture,dst=/hark-run/notice-deploy-workflow.yml,readonly" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" \
   --entrypoint /usr/bin/timeout "$image" --signal=KILL 95 /hark/node /hark-run/runner.cjs >"$raw" 2>&1 || rc=$?
  docker rm -f "$name" >/dev/null 2>&1 || true
  python3 ci/hark-geometry-host-snapshot.py after-container
  python3 ci/hark-geometry-regression-receipt-webkit-split.py "$raw" "$HARK_GEOMETRY_ENGINE" "$lane" "$mode" "$rc" || { rc=79; printf 'HARK_GEOMETRY_RECEIPT_FAILURE engine=%s lane=%s mode=%s rc=79\n' "$HARK_GEOMETRY_ENGINE" "$lane" "$mode"; }
  rm -rf -- "$io";rm -f -- "$raw";arms=$((arms+1));if ((rc));then failed=$((failed+1));fi

printf 'HARK_GEOMETRY_REGRESSION_SPLIT_SUMMARY engine=%s lane=%s mode=%s arms=%s failures=%s exact_index=%s candidate_source=de8a5faba80e11a6c713b44f7e5b1cfab2129603 old_negative_runtime=0 prior_static_reference=30b41888 native_transition=1 source_unmodified=1 release_eligible=0 deployment=0 production=0\n' "$HARK_GEOMETRY_ENGINE" "$lane" "$mode" "$arms" "$failed" "$HARK_GEOMETRY_CANDIDATE_INDEX"
[[ "$arms" == 1 && "$failed" == 0 ]]
