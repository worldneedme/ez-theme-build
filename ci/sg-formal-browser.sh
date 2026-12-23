#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted ]]
[[ $# == 1 || $# == 2 ]]
case "$1" in sg-prod-notice-verified.cjs|smoke-faq-masonry.cjs|smoke-hark-particle-theme.cjs|smoke-hark-sg-tilt-r9-more-calendar.cjs|smoke-hark-sg-tilt-r9-real-notices.cjs|smoke-hark-winter-composition-pose.cjs) ;; *) exit 78;; esac
engine_args=();if [[ $# == 2 ]]; then [[ "$1" == smoke-hark-sg-tilt-r9-real-notices.cjs && ( "$2" == chromium || "$2" == webkit ) ]];engine_args+=(--env "ENGINE=$2");fi
w=$(realpath "$GITHUB_WORKSPACE")
t=$(realpath "$RUNNER_TEMP")
p="$t/sg-legacy-browser"
image=mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2
test "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" = 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64'
node=$(readlink -f -- "$(command -v node)");test "$("$node" --version)" = v22.24.0
test -d "$p/dist" && test -f "$w/legacy/ci/$1" && test -d "$t/ez-faq-playwright" && test -f "$w/legacy/ci/fixture-transport.txt"
scratch=$(mktemp -d "$t/sg-legacy-oci.XXXXXXXX")
name=sg-legacy-$GITHUB_RUN_ID-${scratch##*.}
cleanup(){ docker rm -f "$name" >/dev/null 2>&1 || true; rm -rf -- "$scratch"; }
trap cleanup EXIT
mkdir -m700 "$scratch/ez-faq-playwright"
# Historical real-notices fixtures consume this exact file at RUNNER_TEMP.
# Copy only the pinned synthetic transport fixture, never a private key.
printf '%s  %s\n' c779d66fb800c835063a2cf46446da5746fe0113cf55f20ffdbb1e1dedfc5e4d "$w/legacy/ci/fixture-transport.txt" | sha256sum --strict --status -c
install -m0600 "$w/legacy/ci/fixture-transport.txt" "$scratch/notice-deploy-workflow.yml"
if [[ "$1" == smoke-faq-masonry.cjs ]]; then
  test -f "$p/src/utils/faqMasonry.js" && test ! -L "$p/src/utils/faqMasonry.js"
  printf '%s  %s\n' f8ac93b875e21b1c5e87588ec60b2e71a1a987f9040b0cee184f33e246c98d82 "$p/src/utils/faqMasonry.js" | sha256sum --strict --status -c
fi
timeout --signal=TERM --kill-after=8 900 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none --workdir "$p" \
 "${engine_args[@]}" --env EZ_FORMAL_OLD_NOTICE_LAYOUT=1 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GITHUB_ACTIONS=true --env CI=true --env "RUNNER_TEMP=$t" --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright --env "NOTICE_PLAYWRIGHT=$t/ez-faq-playwright/node_modules/playwright" --env "NOTICE_DEPLOY_WORKFLOW=$w/legacy/ci/fixture-transport.txt" \
 --mount "type=bind,src=$node,dst=/hark/node,readonly" --mount "type=bind,src=$p,dst=$p,readonly" --mount "type=bind,src=$scratch,dst=$t" --mount "type=bind,src=$t/ez-faq-playwright,dst=$t/ez-faq-playwright,readonly" --mount "type=bind,src=$w/legacy/ci,dst=$w/legacy/ci,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 900 /hark/node "$w/legacy/ci/$1"
