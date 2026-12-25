#!/usr/bin/env bash
set -euo pipefail
umask 077
die(){ printf 'HARK_SG_GRID_BROWSER stage=%s result=fail rc=1\n' "$1"; exit 1; }
[[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted ]] || die hosted_scope
case "$1" in chromium|webkit) ;; *) die engine;; esac
w="$(realpath "$GITHUB_WORKSPACE")";t="$(realpath "$RUNNER_TEMP")"
p="$t/sg-compat"
for v in new current previous old; do
 test -d "$p/views/$v" && test ! -L "$p/views/$v" || die "view_$v"
done
test -f "$p/views/compat-scope.json" && test -f "$p/views/CACHE_COMPAT.json" || die scope_files
test -f "$w/ci/sg-grid-compat-entry.cjs" && test ! -L "$w/ci/sg-grid-compat-entry.cjs" || die entry_script
test -d "$t/ez-faq-playwright" && test -f "$t/ez-faq-playwright/node_modules/playwright/package.json" || die playwright
test -f "$t/notice-deploy-workflow.yml" && test ! -L "$t/notice-deploy-workflow.yml" || die fixture_path
test "$(stat -c '%a' "$t/notice-deploy-workflow.yml")" = 600 || die fixture_mode
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$t/notice-deploy-workflow.yml" | sha256sum --strict --status -c || die fixture_sha
image=mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2
test "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" = 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' || die image_identity
node="$(readlink -f "$(command -v node)")";test "$("$node" --version)" = v22.24.0 || die node_version
printf 'HARK_SG_GRID_BROWSER stage=host_preflight result=pass rc=0\n'
scratch="$(mktemp -d "$t/sg-compat-oci.XXXXXXXX")"
name=sg-compat-$GITHUB_RUN_ID-${scratch##*.}
cleanup(){ docker rm -f "$name" >/dev/null 2>&1 || true; rm -rf -- "$scratch"; };trap cleanup EXIT
mkdir -m700 "$scratch/sg-compat" "$scratch/ez-faq-playwright";: >"$scratch/notice-deploy-workflow.yml"
rc=0
printf 'HARK_SG_GRID_BROWSER stage=container result=begin rc=0\n'
timeout --signal=TERM --kill-after=8 1260 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none --workdir "$p" \
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GITHUB_ACTIONS=true --env CI=true --env "RUNNER_TEMP=$t" --env "HARK_PARITY_ENGINE=$1" --env HARK_UI_ONLY=1 --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
 --mount "type=bind,src=$node,dst=/hark/node,readonly" --mount "type=bind,src=$scratch,dst=$t" --mount "type=bind,src=$p,dst=$p,readonly" --mount "type=bind,src=$t/ez-faq-playwright,dst=$t/ez-faq-playwright,readonly" --mount "type=bind,src=$t/notice-deploy-workflow.yml,dst=$t/notice-deploy-workflow.yml,readonly" --mount "type=bind,src=$w/ci,dst=$w/ci,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 1260 /hark/node "$w/ci/sg-grid-compat-entry.cjs" || rc=$?
if ((rc!=0)); then printf 'HARK_SG_GRID_BROWSER stage=container result=fail rc=%s\n' "$rc"; exit "$rc"; fi
printf 'HARK_SG_GRID_BROWSER stage=container result=pass rc=0\n'
