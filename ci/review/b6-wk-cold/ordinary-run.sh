#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_ENVIRONMENT:-}" == github-hosted ]]
[[ "${HARK_DOC_ENGINE:-}" == webkit && "${HARK_GEOMETRY_ENGINE:-}" == webkit && "${HARK_GEOMETRY_LANE:-}" == candidate && "${HARK_GEOMETRY_MODE:-}" == normal ]]
[[ "${ORDINARY_THEME:-}" == light ]]
base=mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2
expected='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64'
timeout 360 docker pull --platform linux/amd64 "$base" >/dev/null 2>&1
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$base")" == "$expected" ]]
node="$(readlink -f -- "$(command -v node)")"; [[ "$("$node" --version)" == v22.24.0 ]]
control="$ORDINARY_CONTROL/ci";review="$control/review/b6-wk-cold"
for p in "$ORDINARY_WIRE" "$ORDINARY_FIXTURE" "$ORDINARY_WORK" "$control" "$review" "$node";do [[ -e "$p" && ! -L "$p" && "$p" != *','* ]];done
work="$(mktemp -d "$RUNNER_TEMP/ez-native-wm.XXXXXXXX")";tag="ez-ordinary-product:$GITHUB_RUN_ID-$HARK_DOC_ENGINE-$ORDINARY_THEME";derived=0
cleanup(){ if [[ -n "${stop_observer:-}" ]];then : >"$stop_observer";fi; if [[ -n "${name:-}" ]];then docker rm -f "$name" >/dev/null 2>&1 || true;fi; if [[ -n "${observer_pid:-}" ]];then wait "$observer_pid" >/dev/null 2>&1 || true;fi; if ((derived)); then docker image rm "$tag" >/dev/null 2>&1 || true;fi; [[ "$work" == "$RUNNER_TEMP"/ez-native-wm.* && ! -L "$work" ]] && rm -rf -- "$work"; }
trap cleanup EXIT
 mkdir "$work/context"; cp "$control/ez-native-wm-capability-r3.Dockerfile" "$work/context/Dockerfile"; cp "$control/ez-native-wm-capability-r3-plan.py" "$work/context/plan-guard.py"
 # Exact 30 new package plan with Pango pinning from official signed Ubuntu Noble, downloaded then offline-installed.
 derived=1
 rc=0
 DOCKER_BUILDKIT=1 timeout 420s docker build --progress=plain --pull=false --no-cache --platform linux/amd64 -t "$tag" "$work/context" >"$work/build.log" 2>&1 || rc=$?
 # Only exact, bounded scalar markers from executed build stages; never raw apt/build output.
 awk '/^#[0-9]+ [0-9]+(\.[0-9]+)? EZ_WM_LAYER_STEP (cache_directory|source_key|source_list|before_packages|exact_before|before_browser|signed_update|simulation|plan_guard|exact_args|simulation_exact|plan_guard_exact|download_only|download_guard|offline_cache_guard|offline_simulation|offline_plan_guard|offline_install|after_packages|package_guard|exact_after|after_browser|browser_guard|receipt_directory|receipt_browser|receipt_packages|receipt_checks|cleanup) (begin|pass|fail) rc=[0-9]+$/ {sub(/^#[0-9]+ [0-9]+(\.[0-9]+)? /,"");if(++n<=100) print} /^#[0-9]+ [0-9]+(\.[0-9]+)? EZ_WM_APT_(PLAN installs=[0-9]+ existing_upgrades=[0-9]+ removals=[0-9]+|CACHE debs=[0-9]+|EXISTING_CHANGED count=[0-9]+|NEW_EXACT count=[0-9]+|BASE_PIN old3_exact=1 font_only_uninstalled=1)$/ {sub(/^#[0-9]+ [0-9]+(\.[0-9]+)? /,"");if(++m<=12) print}' "$work/build.log"
 if ((rc)); then
   printf 'EZ_NATIVE_WM_LAYER fail build_exit=%s\n' "$rc"
   for kind in 'Unable to locate package' 'Version .* was not found' 'NO_PUBKEY' 'Hash Sum mismatch' 'Release file' 'unable to fetch' 'Unable to fetch' 'E: Packages need to be removed' 'E: Unable to correct problems' 'exec format error' 'failed to resolve source metadata' 'unknown flag: network' 'failed to solve with frontend' 'invalid reference format' 'temporary failure resolving' 'certificate verification failed' 'no space left on device'; do
     if grep -Eiq "$kind" "$work/build.log"; then printf 'EZ_NATIVE_WM_LAYER_DIAG %s\n' "$kind"; fi
   done
   exit 78
 fi

docker run --rm --read-only --network none --entrypoint /bin/cat "$tag" /opt/ez-wm-evidence/checks /opt/ez-wm-evidence/browser-tree.sha256 /opt/ez-wm-evidence/top-packages.tsv
common=(--rm --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none
 --env GITHUB_ACTIONS --env HARK_DOC_ENGINE="$HARK_DOC_ENGINE" --env ORDINARY_THEME="$ORDINARY_THEME" --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GDK_BACKEND=x11
 --mount "type=bind,src=$node,dst=/hark/node,readonly"
 --mount "type=bind,src=$ORDINARY_WIRE,dst=/hark-run/dist,readonly"
 --mount "type=bind,src=$ORDINARY_FIXTURE,dst=/hark-run/private-fixture,readonly"
 --mount "type=bind,src=$ORDINARY_WORK,dst=/hark-run/work"
 --mount "type=bind,src=$ORDINARY_FIXTURE/server.cjs,dst=/hark-run/control/server.cjs,readonly"
 --mount "type=bind,src=$control/ez-demo-snowcap-ordinary-background-r8-worker.js,dst=/hark-run/control/worker.js,readonly"
 --mount "type=bind,src=$review/observer.js,dst=/hark-run/control/observer.js,readonly"
 --mount "type=bind,src=$review/sterile.js,dst=/hark-run/control/sterile.js,readonly"
 --mount "type=bind,src=$review/driver.py,dst=/hark-run/control/driver.py,readonly")
# Original blank-only infra, host quiescence and snapshot, after all ordinary layer work.
cd "$GITHUB_WORKSPACE"
bash ci/hark-webkit-infra-prewarm-r4.sh
timeout --signal=TERM --kill-after=2s 92 python3 ci/hark-host-quiescence.py candidate normal
python3 ci/hark-geometry-host-snapshot.py before-container
printf 'EZ_ORDINARY_COLD_HOST pass original_quiescence=1 original_snapshot=1 prior_blank_only=1 product_read=0\n'
name="ez-ordinary-cold-$GITHUB_RUN_ID"
cid="$work/container.cid"; stop_observer="$work/observer.stop"; observer_raw="$work/observer.raw"
python3 ci/hark-full-aggregate-observer.py "$cid" "$stop_observer" >"$observer_raw" 2>/dev/null &
observer_pid=$!
rc=0
docker run --name "$name" --cidfile "$cid" "${common[@]}" --entrypoint /bin/bash "$tag" -c '
 set -euo pipefail
 for k in Xvfb xvfb-run xauth openbox xdotool wmctrl xprop xwininfo python3;do command -v "$k" >/dev/null;done
 exec /usr/bin/timeout --signal=KILL 150s xvfb-run -a -s "-screen 0 1920x1080x24 -nolisten tcp" /bin/bash -c '"'"'
 set -euo pipefail
 openbox >/tmp/ez-wm.log 2>&1 & wm=$!
 finish(){ kill "$wm" >/dev/null 2>&1 || true;wait "$wm" >/dev/null 2>&1 || true;rm -f /tmp/ez-wm.log; }
 trap finish EXIT
 for i in {1..30};do if xprop -root _NET_SUPPORTING_WM_CHECK 2>/dev/null | grep -Eq "window id # 0x[1-9a-fA-F][0-9a-fA-F]*";then break;fi;sleep .1;done
 kill -0 "$wm"
 /usr/bin/python3 -I -B /hark-run/control/driver.py
 '"'"'
 ' || rc=$?
: >"$stop_observer"
docker rm -f "$name" >/dev/null 2>&1 || true
wait "$observer_pid" || true
if [[ -f "$observer_raw" && ! -L "$observer_raw" && "$(stat -c %s "$observer_raw")" -le 2097152 ]];then cat "$observer_raw";else printf 'HARK_FULL_AGGREGATE_UNAVAILABLE observational_only=1\n';fi
python3 ci/hark-geometry-host-snapshot.py after-container
printf 'EZ_ORDINARY_COLD_HOST_AFTER pass original_snapshot=1\n'
printf 'EZ_ORDINARY_COLD_NATIVE_RESULT rc=%s diagnostic_vote=0 strict_vote=0 production=0\n' "$rc"
exit "$rc"
