#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$HARK_GEOMETRY_ENGINE" == webkit && ( "$HARK_GEOMETRY_LANE" == candidate || "$HARK_GEOMETRY_LANE" == old ) ]]
case "$HARK_GEOMETRY_MODE" in normal|cold-reduced) ;;*) exit 78;;esac
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"
[[ "$w" == "$(realpath "$w")" && "$t" == "$(realpath "$t")" && "$w$t" != *,* ]]
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
pkg="/tmp/pw-hark-e2e/node_modules";script="$w/v2-control/ci/hark-webkit-infra-prewarm-r4.cjs";nodebin="$(readlink -f "$(command -v node)")"
[[ -d "$pkg" && ! -L "$pkg" && -f "$script" && ! -L "$script" && -x "$nodebin" && "$("$nodebin" --version)" == v22.24.0 && "$pkg$script$nodebin" != *,* ]]
io=$(mktemp -d "$t/hark-infra-prewarm.XXXXXXXX"); mkdir -p -- "$io/ez-faq-playwright/node_modules"; : >"$io/warmup.cjs"
name=hark-infra-$GITHUB_RUN_ID-$HARK_GEOMETRY_MODE
finish(){ docker rm -f "$name" >/dev/null 2>&1 || true; [[ "$io" == "$t"/hark-infra-prewarm.* && ! -L "$io" ]] && rm -rf -- "$io"; }
trap finish EXIT
# One bounded blank-only invocation. No product tree, no fixture, no creds, no network.
timeout --signal=TERM --kill-after=2s 30 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none --workdir /hark-run \
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright --env "HARK_PREWARM_MODE=$HARK_GEOMETRY_MODE" \
 --mount "type=bind,src=$io,dst=/hark-run,readonly" --mount "type=bind,src=$pkg,dst=/hark-run/ez-faq-playwright/node_modules,readonly" \
 --mount "type=bind,src=$script,dst=/hark-run/warmup.cjs,readonly" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 25 /hark/node /hark-run/warmup.cjs
printf 'HARK_INFRA_PREWARM_DONE mode=%s fresh_formal_container_next=1 product_read=0\n' "$HARK_GEOMETRY_MODE"
