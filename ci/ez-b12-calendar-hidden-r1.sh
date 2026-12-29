#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_ENVIRONMENT:-}" == github-hosted ]]
case "${HARK_DOC_ENGINE:-}" in chromium|webkit) ;; *) exit 78;; esac
case "${ORDINARY_THEME:-}" in light|dark) ;; *) exit 78;; esac
base=mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2
expected='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64'
timeout 360 docker pull --platform linux/amd64 "$base" >/dev/null 2>&1
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$base")" == "$expected" ]]
node="$(readlink -f -- "$(command -v node)")"; [[ "$("$node" --version)" == v22.24.0 ]]
control="$GITHUB_WORKSPACE/control/ci"
for p in "$ORDINARY_WIRE" "$ORDINARY_FIXTURE" "$ORDINARY_WORK" "$control" "$node";do [[ -e "$p" && ! -L "$p" && "$p" != *','* ]];done
work="$(mktemp -d "$RUNNER_TEMP/ez-native-wm.XXXXXXXX")";tag="ez-ordinary-product:$GITHUB_RUN_ID-$HARK_DOC_ENGINE-$ORDINARY_THEME";derived=0
cleanup(){ if ((derived)); then docker image rm "$tag" >/dev/null 2>&1 || true;fi; [[ "$work" == "$RUNNER_TEMP"/ez-native-wm.* && ! -L "$work" ]] && rm -rf -- "$work"; }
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
variant=ch; [[ "$HARK_DOC_ENGINE" != webkit ]] || variant=wk
common=(--rm --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 2g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none
 --env DATE_INDEX_SHA256="$DATE_INDEX_SHA256" --env HARK_DOC_ENGINE="$HARK_DOC_ENGINE" --env ORDINARY_THEME="$ORDINARY_THEME" --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=Asia/Singapore --env LANG=C.UTF-8 --env GDK_BACKEND=x11
 --mount "type=bind,src=$node,dst=/hark/node,readonly"
 --mount "type=bind,src=$ORDINARY_WIRE,dst=/hark-run/dist,readonly"
 --mount "type=bind,src=$ORDINARY_FIXTURE,dst=/hark-run/private-fixture,readonly"
 --mount "type=bind,src=$control/ez-b12-calendar-hidden-$variant-server.cjs,dst=/hark-run/control/server.cjs,readonly"
 --mount "type=bind,src=$control/ez-b12-calendar-hidden-worker.js,dst=/hark-run/control/worker.js,readonly"
 --mount "type=bind,src=$control/ez-b12-calendar-hidden-$variant-observer.js,dst=/hark-run/control/observer.js,readonly"
 --mount "type=bind,src=$control/ez-b12-calendar-hidden-$variant-driver.py,dst=/hark-run/control/driver.py,readonly")
failed=0
for datecase in dec_start year_turn jan_end; do
 set +e
 mkdir -m700 "$ORDINARY_WORK/$datecase"
 docker run "${common[@]}" --env DATE_CASE="$datecase" --mount "type=bind,src=$ORDINARY_WORK/$datecase,dst=/hark-run/work" --entrypoint /bin/bash "$tag" -c '
 set -euo pipefail
 for k in Xvfb xvfb-run xauth openbox xdotool wmctrl xprop xwininfo python3;do command -v "$k" >/dev/null;done
 case "$DATE_CASE" in dec_start|year_turn|jan_end) ;; *) exit 78;; esac
 read -r shm_block shm_blocks <<< "$(stat -f --format="%S %b" -- /dev/shm)"
 [[ "$shm_block" =~ ^[0-9]{1,12}$ && "$shm_blocks" =~ ^[0-9]{1,12}$ ]]
 shm_bytes=$((10#$shm_block*10#$shm_blocks))
 [[ "$shm_bytes" == 2147483648 ]]
 printf "EZ_ORDINARY_SHM_CAPACITY engine=%s case=%s bytes=%s\n" "$HARK_DOC_ENGINE" "$DATE_CASE" "$shm_bytes"
 exec /usr/bin/timeout --signal=KILL 190s xvfb-run -a -s "-screen 0 1920x1080x24 -nolisten tcp" /bin/bash -c '"'"'
 set -euo pipefail
 openbox >/tmp/ez-wm.log 2>&1 & wm=$!
 finish(){ kill "$wm" >/dev/null 2>&1 || true;wait "$wm" >/dev/null 2>&1 || true;rm -f /tmp/ez-wm.log; }
 trap finish EXIT
 for i in {1..30};do if xprop -root _NET_SUPPORTING_WM_CHECK 2>/dev/null | grep -Eq "window id # 0x[1-9a-fA-F][0-9a-fA-F]*";then break;fi;sleep .1;done
 kill -0 "$wm"
 /usr/bin/python3 -I -B /hark-run/control/driver.py
 '"'"'
 '
 case_rc=$?; set -e; if ((case_rc));then failed=1;fi
done
exit "$failed"
