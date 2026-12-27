#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted && ${GITHUB_RUN_ATTEMPT:-} == 1 && ${GITHUB_JOB:-} == blank ]]
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP"
[[ "$w" == "$(realpath "$w")" && "$t" == "$(realpath "$t")" && "$w$t" != *,* ]]
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
nodebin="$(readlink -f "$(command -v node)")";pkg="$t/ez-faq-playwright"
[[ -x "$nodebin" && "$("$nodebin" --version)" == v22.24.0 && -d "$pkg" && ! -L "$pkg" ]]
# No private source checkout, no source credentials, no product mount. Exact public witness sterile helper only.
printf '%s  %s\n' '53da446fea0f16c3158d75b46cbe3285c122281b9456d3f09b26e4d3c9b1e55a' ci/hark-geometry-witness.cjs | sha256sum --strict --status -c
work=$(mktemp -d "$t/hark-long-blank.XXXXXXXX");name="hark-long-blank-$GITHUB_RUN_ID"
cleanup(){ docker rm -f "$name" >/dev/null 2>&1 || true; [[ "$work" == "$t"/hark-long-blank.* && ! -L "$work" ]] && rm -rf -- "$work"; };trap cleanup EXIT
python3 - "$work/runner.cjs" <<'PY'
from pathlib import Path
import sys
s=Path('ci/hark-geometry-witness.cjs').read_text();anchor='\n(async()=>{';assert s.count(anchor)==1 and s.startswith('async function harkSterileFrameReady(')
sterile=s[:s.index(anchor)];assert sterile.rstrip().endswith('}')
Path(sys.argv[1]).write_text(sterile+'\n'+Path('ci/hark-long-blank-tail.cjs').read_text())
PY
node --check "$work/runner.cjs"
mkdir -m700 -- "$work/io";mkdir -- "$work/io/ez-faq-playwright";: >"$work/io/runner.cjs"
# Same original isolated blank infrastructure warmup (not product) and host readiness, unchanged thresholds.
HARK_GEOMETRY_ENGINE=webkit HARK_GEOMETRY_LANE=candidate HARK_GEOMETRY_MODE=normal bash ci/hark-webkit-infra-prewarm-r4.sh
HARK_GEOMETRY_ENGINE=webkit HARK_GEOMETRY_LANE=candidate HARK_GEOMETRY_MODE=normal timeout --signal=TERM --kill-after=2s 92 python3 ci/hark-host-quiescence.py candidate normal
rc=0
timeout --signal=TERM --kill-after=5s 100 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none --workdir /hark-run \
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env CI=true --env GITHUB_ACTIONS=true --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
 --mount "type=bind,src=$work/io,dst=/hark-run,readonly" --mount "type=bind,src=$pkg,dst=/hark-run/ez-faq-playwright,readonly" --mount "type=bind,src=$work/runner.cjs,dst=/hark-run/runner.cjs,readonly" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 95 /hark/node /hark-run/runner.cjs >"$work/raw" 2>&1 || rc=$?
# Only strict numeric projection, never raw output, including unexpected errors.
python3 ci/hark-long-blank-project.py "$work/raw" "$rc"
exit "$rc"
