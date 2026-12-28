#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_ENVIRONMENT:-}" == github-hosted ]]
image=mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2
expected='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64'
timeout 360 docker pull --platform linux/amd64 "$image" >/dev/null 2>&1 || { printf 'EZ_WM_SOLVER_BASE pull_failed=1\n';exit 78; }
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == "$expected" ]]
printf 'EZ_WM_SOLVER_BASE exact=1\n'
script="$GITHUB_WORKSPACE/control/ci/ez-native-wm-font-state-r1.py"; [[ -f "$script" && ! -L "$script" && "$script" != *','* ]]
# Pinned immutable base, actual dpkg status only. No package acquisition or user credentials.
timeout --signal=KILL 600s docker run --rm --platform linux/amd64 --pull never --init --security-opt no-new-privileges --network none --read-only --cap-drop ALL --user 1000:1000 \
 --env TZ=UTC --env LANG=C.UTF-8 --env LC_ALL=C.UTF-8 \
 --mount "type=bind,src=$script,dst=/hark/discovery.py,readonly" \
 --entrypoint /usr/bin/python3 "$image" -I -B /hark/discovery.py
