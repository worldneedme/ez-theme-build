#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_RUN_ATTEMPT" == 1 ]]
case "$WK_BLANK_ORDER" in ABDC|BCAD|CDBA|DACB) ;; *) exit 78;; esac
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; ref="$w/reference"; own="$w/control/ci/review/wk-blank-factor"
[[ "$(git -C "$ref" rev-parse HEAD)" == c9f07209709926cf7df9c73652a810dbd74a1751 && -z "$(git -C "$ref" status --porcelain)" ]]
cd "$ref"
printf '%s  %s\n' '8fcb97518fdb2869c0c55b1bf044d39749935cad983ed6da024cabd292721b16' ci/hark-doc-carousel-oci-r4.sh '53da446fea0f16c3158d75b46cbe3285c122281b9456d3f09b26e4d3c9b1e55a' ci/hark-geometry-witness.cjs '933211f5f63e852759ea020a9fbcb0e8e492b1cda6268e36afedb16eed3b3ae7' ci/hark-host-quiescence.py 'f9f11181581a6f1ca0df19370d011c2f9f4985716f056b949272fc17b9d560b9' ci/full-templates/hark-webkit-infra-prewarm-r4.cjs.template '3a1197e8e2dee807d46609414402e4c90c6b137eb75dfbc062703d201d9cf989' ci/full-templates/hark-webkit-infra-prewarm-r4.sh.template |sha256sum --strict --status -c
d="$t/ez-faq-playwright"; work=$(mktemp -d "$t/ez-wk-blank-factor.XXXXXXXX")
name="ez-wk-blank-$GITHUB_RUN_ID-$WK_BLANK_ORDER"
cleanup(){ docker rm -f "$name" >/dev/null 2>&1 || true; rm -rf -- "$work" "$d"; rm -f -- "$t/period-pw-private.log" "$t/period-oci-private.log"; }
trap cleanup EXIT
export GITHUB_WORKSPACE="$ref" HARK_DOC_ENGINE=webkit HARK_GEOMETRY_ENGINE=webkit HARK_GEOMETRY_LANE=candidate HARK_GEOMETRY_MODE=normal
bash ci/hark-doc-carousel-oci-r4.sh setup
for f in hark-webkit-infra-prewarm-r4.sh hark-webkit-infra-prewarm-r4.cjs;do [[ ! -e "ci/$f" && ! -L "ci/$f" ]]; cp "ci/full-templates/$f.template" "ci/$f";done
python3 - "$work/runner.cjs" "$own/driver.cjs" <<'PY'
import sys,hashlib
from pathlib import Path
s=Path('ci/hark-geometry-witness.cjs').read_bytes();f=s[:s.index(b'(async()=>{')]
assert hashlib.sha256(f).hexdigest()=='125848b913aafd14cc57e4f44c84fb1c12b09c1f155d7c5002650cccd7859679'
Path(sys.argv[1]).write_bytes(f+Path(sys.argv[2]).read_bytes())
PY
node --check "$work/runner.cjs"
mkdir "$work/ez-faq-playwright"
bash ci/hark-webkit-infra-prewarm-r4.sh
timeout --signal=TERM --kill-after=2s 92 python3 ci/hark-host-quiescence.py candidate normal
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
nodebin="$(readlink -f "$(command -v node)")"
rc=0
timeout --signal=TERM --kill-after=5s 100 docker run --rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 2g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none --workdir /hark-run \
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env CI=true --env GITHUB_ACTIONS=true --env RUNNER_TEMP=/hark-run --env NOTICE_ONLINE=0 --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright --env "WK_BLANK_ORDER=$WK_BLANK_ORDER" \
 --mount "type=bind,src=$work,dst=/hark-run,readonly" --mount "type=bind,src=$d,dst=/hark-run/ez-faq-playwright,readonly" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 95 /hark/node /hark-run/runner.cjs > "$work/raw" 2>&1 || rc=$?
python3 "$own/projector.py" "$WK_BLANK_ORDER" "$work/raw" "$rc"
