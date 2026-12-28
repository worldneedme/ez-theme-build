#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_ENVIRONMENT:-}" == github-hosted ]]
case "${HARK_DOC_ENGINE:-}" in chromium|webkit) ;; *) exit 78;; esac
image=mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2
expected='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64'
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == "$expected" ]]
node="$(readlink -f -- "$(command -v node)")"
[[ -x "$node" && "$("$node" --version)" == v22.24.0 && "$node" != *','* ]]
d="$RUNNER_TEMP/ez-faq-playwright"; proof="$GITHUB_WORKSPACE/control/ci/ez-headful-visibility-capability.cjs"
[[ -d "$d" && -f "$proof" && ! -L "$proof" && "$d$proof" != *','* ]]
docker run --rm --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none \
 --env HARK_DOC_ENGINE="$HARK_DOC_ENGINE" --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env CI=true --env GITHUB_ACTIONS=true --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
 --mount "type=bind,src=$node,dst=/hark/node,readonly" \
 --mount "type=bind,src=$d,dst=/hark/playwright,readonly" \
 --mount "type=bind,src=$proof,dst=/hark/visibility.cjs,readonly" \
 --entrypoint /bin/bash "$image" -c '
 set -euo pipefail
 for k in Xvfb xvfb-run xauth openbox fluxbox xfwm4 metacity twm xdotool wmctrl xprop xwininfo; do
   if command -v "$k" >/dev/null; then printf "EZ_HEADFUL_TOOL %s available=1\n" "$k"; else printf "EZ_HEADFUL_TOOL %s available=0\n" "$k"; fi
 done
 command -v Xvfb >/dev/null && command -v xvfb-run >/dev/null && command -v xauth >/dev/null
 exec /usr/bin/timeout --signal=KILL 90s xvfb-run -a -s "-screen 0 1920x1080x24 -nolisten tcp" /bin/bash -c '"'"'
   set -euo pipefail
   wm=none; wm_pid=""
   for probe in openbox fluxbox xfwm4 metacity twm; do
     if command -v "$probe" >/dev/null; then
       wm="$probe"; "$probe" >/tmp/ez-headful-wm.log 2>&1 & wm_pid="$!"; sleep .4
       if kill -0 "$wm_pid" >/dev/null 2>&1; then break; fi
       wm=none;wm_pid=""
     fi
   done
   cleanup(){ if [[ -n "$wm_pid" ]]; then kill "$wm_pid" >/dev/null 2>&1 || true; fi; rm -f /tmp/ez-headful-wm.log; }
   trap cleanup EXIT
   printf "EZ_HEADFUL_DISPLAY started=1 wm=%s\n" "$wm"
   /hark/node /hark/visibility.cjs
 '"'"'
 '
