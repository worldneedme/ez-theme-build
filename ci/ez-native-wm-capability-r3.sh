#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_ENVIRONMENT:-}" == github-hosted ]]
case "${HARK_DOC_ENGINE:-}" in chromium|webkit) ;; *) exit 78;; esac
base=mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2
expected='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64'
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$base")" == "$expected" ]]
node="$(readlink -f -- "$(command -v node)")"; [[ "$("$node" --version)" == v22.24.0 ]]
d="$RUNNER_TEMP/ez-faq-playwright"; control="$GITHUB_WORKSPACE/control/ci"
[[ -d "$d" && "$d$control$node" != *','* ]]
work="$(mktemp -d "$RUNNER_TEMP/ez-native-wm.XXXXXXXX")"; tag="ez-native-wm-probe:$GITHUB_RUN_ID-$HARK_DOC_ENGINE"; derived=0
cleanup(){ if ((derived)); then docker image rm "$tag" >/dev/null 2>&1 || true; fi; [[ "$work" == "$RUNNER_TEMP"/ez-native-wm.* && ! -L "$work" ]] && rm -rf -- "$work"; }
trap cleanup EXIT
ipc="$work/ipc";mkdir -m 700 "$ipc"
host=1
for k in Xvfb xvfb-run xauth openbox xdotool wmctrl xprop xwininfo python3; do
 if command -v "$k" >/dev/null; then printf "EZ_WM_HOST_TOOL %s available=1\n" "$k"; else printf "EZ_WM_HOST_TOOL %s available=0\n" "$k";host=0; fi
done
common=(--rm --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none
 --env HARK_DOC_ENGINE="$HARK_DOC_ENGINE" --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GDK_BACKEND=x11 --env CI=true --env GITHUB_ACTIONS=true --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
 --mount "type=bind,src=$node,dst=/hark/node,readonly"
 --mount "type=bind,src=$d,dst=/hark/playwright,readonly"
 --mount "type=bind,src=$control/ez-native-wm-visibility.cjs,dst=/hark/visibility.cjs,readonly"
 --mount "type=bind,src=$control/ez-native-wm-helper.py,dst=/hark/helper.py,readonly"
 --mount "type=bind,src=$ipc,dst=/hark/ipc")
if ((host)); then
 printf 'EZ_NATIVE_WM_ROUTE existing_host_tools=1 package_install=0\n'
 # Dedicated host Xvfb/Openbox and isolated IPC; only the authenticated local UNIX
 # X socket is passed into the same no-network browser container.
 cat >"$work/host-probe.sh" <<'HOST'
#!/usr/bin/env bash
set -euo pipefail
openbox >"$EW_WORK/wm.log" 2>&1 & wm=$!
python3 -I -B "$EW_HELPER" "$EW_IPC" & helper=$!
finish(){ kill "$helper" "$wm" >/dev/null 2>&1 || true; wait "$helper" "$wm" >/dev/null 2>&1 || true; }
trap finish EXIT
for i in {1..30}; do
 if xprop -root _NET_SUPPORTING_WM_CHECK 2>/dev/null | grep -Eq 'window id # 0x[1-9a-fA-F][0-9a-fA-F]*'; then break; fi
 sleep .1
done
kill -0 "$wm"; kill -0 "$helper"; [[ -f "$XAUTHORITY" && -d /tmp/.X11-unix ]]
exec_args=(--rm --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none
 --env HARK_DOC_ENGINE="$HARK_DOC_ENGINE" --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GDK_BACKEND=x11 --env CI=true --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright --env DISPLAY="$DISPLAY" --env XAUTHORITY=/hark/xauthority
 --mount "type=bind,src=$EW_NODE,dst=/hark/node,readonly" --mount "type=bind,src=$EW_PW,dst=/hark/playwright,readonly"
 --mount "type=bind,src=$EW_JS,dst=/hark/visibility.cjs,readonly" --mount "type=bind,src=$EW_IPC,dst=/hark/ipc"
 --mount "type=bind,src=$XAUTHORITY,dst=/hark/xauthority,readonly" --mount "type=bind,src=/tmp/.X11-unix,dst=/tmp/.X11-unix,readonly")
docker run "${exec_args[@]}" --entrypoint /usr/bin/timeout "$EW_BASE" --signal=KILL 90s /hark/node /hark/visibility.cjs
HOST
 export EW_WORK="$work" EW_HELPER="$control/ez-native-wm-helper.py" EW_IPC="$ipc" EW_NODE="$node" EW_PW="$d" EW_JS="$control/ez-native-wm-visibility.cjs" EW_BASE="$base"
 timeout --signal=KILL 110s xvfb-run -a -s "-screen 0 1920x1080x24 -nolisten tcp" bash "$work/host-probe.sh"
else
 printf 'EZ_NATIVE_WM_ROUTE existing_host_tools=0 package_install=disposable_layer\n'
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
 docker image inspect --format 'EZ_NATIVE_WM_LAYER image={{.Id}} platform={{.Os}}/{{.Architecture}}' "$tag"
 docker run --rm --read-only --network none --entrypoint /bin/cat "$tag" /opt/ez-wm-evidence/checks /opt/ez-wm-evidence/browser-tree.sha256 /opt/ez-wm-evidence/top-packages.tsv /opt/ez-wm-evidence/new-packages.tsv
 docker run "${common[@]}" --entrypoint /bin/bash "$tag" -c '
 set -euo pipefail
 for k in Xvfb xvfb-run xauth openbox xdotool wmctrl xprop xwininfo python3; do command -v "$k" >/dev/null;done
 exec /usr/bin/timeout --signal=KILL 100s xvfb-run -a -s "-screen 0 1920x1080x24 -nolisten tcp" /bin/bash -c '"'"'
   set -euo pipefail
   openbox >/tmp/ez-wm.log 2>&1 & wm=$!
   python3 -I -B /hark/helper.py /hark/ipc & helper=$!
   finish(){ kill "$helper" "$wm" >/dev/null 2>&1 || true; wait "$helper" "$wm" >/dev/null 2>&1 || true; rm -f /tmp/ez-wm.log; }
   trap finish EXIT
   for i in {1..30}; do
    if xprop -root _NET_SUPPORTING_WM_CHECK 2>/dev/null | grep -Eq "window id # 0x[1-9a-fA-F][0-9a-fA-F]*";then break;fi; sleep .1
   done
   kill -0 "$wm"; kill -0 "$helper"
   /hark/node /hark/visibility.cjs
 '"'"'
 '
fi
