#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_RUN_ATTEMPT" == 1 && ( "$HARK_LOCAL_FOREIGN_ARM" == A || "$HARK_LOCAL_FOREIGN_ARM" == B ) ]]
[[ ! -v VERCEL_TOKEN && ! -v ACTIONS_ID_TOKEN_REQUEST_TOKEN && ! -v ACTIONS_ID_TOKEN_REQUEST_URL && ! -v SOURCE_READ_KEY ]]
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP";ctl="$w/v2-control/ci"
shadow=$(mktemp -d "$t/hark-local-foreign.XXXXXXXX");name=hark-local-foreign-$GITHUB_RUN_ID-$HARK_LOCAL_FOREIGN_ARM
rp=
cleanup(){ docker rm -f "$name" >/dev/null 2>&1 || true; if [[ -n "$rp" ]];then kill -TERM "$rp" 2>/dev/null || true;wait "$rp" 2>/dev/null || true;fi;[[ "$shadow" == "$t"/hark-local-foreign.* && ! -L "$shadow" ]] && rm -rf -- "$shadow"; }
trap cleanup EXIT
mkdir -m 700 "$shadow/in" "$shadow/in/node_modules" "$shadow/out" "$shadow/out/ez-faq-playwright" "$shadow/out/ez-faq-playwright/node_modules" "$shadow/auth"
in="$shadow/in";out="$shadow/out"
for f in hark-candidate-net.cjs hark-candidate-connect-relay.py hark-candidate-browser-adapt.py hark-static-online-open-diagnostic-r3.cjs hark-snow-static-online-atomic-witness-r3.cjs hark-combined-cold-diagnostics-r2.py hark-static-profile-r6-adapter.py;do
 before=$(git -C "$w/v2-control" rev-parse "HEAD^:ci/$f");[[ "$before" == "$(git -C "$w/v2-control" hash-object "$ctl/$f")" ]]
done
python3 "$ctl/hark-local-foreign-adapt.py" "$ctl" "$in"
install -m 0400 "$ctl/hark-local-foreign-netlog.cjs" "$in/hark-local-foreign-netlog.cjs"
printf '%s  %s\n' 28039560bd336f03181d22d8a667edbdbe6ab4af329462efc47822d6cf75a614 "$ctl/hark-static-online-open-diagnostic-r3.cjs" 53da446fea0f16c3158d75b46cbe3285c122281b9456d3f09b26e4d3c9b1e55a "$ctl/hark-snow-static-online-atomic-witness-r3.cjs" | sha256sum --strict --status -c
cat "$ctl/hark-static-online-open-diagnostic-r3.cjs" "$ctl/hark-snow-static-online-atomic-witness-r3.cjs" >"$in/hark-sleigh-early.cjs"
python3 "$ctl/hark-combined-cold-diagnostics-r2.py" "$in/hark-sleigh-early.cjs"
python3 "$ctl/hark-static-profile-r6-adapter.py" "$in/hark-sleigh-early.cjs"
python3 "$ctl/hark-candidate-browser-adapt.py" "$in/hark-sleigh-early.cjs" >"$shadow/adapt.raw"
node --check "$in/hark-sleigh-early.cjs";node --check "$in/hark-candidate-net.cjs";node --check "$in/hark-local-foreign-netlog.cjs"
python3 "$ctl/hark-local-foreign-reuse-pins.py" stage "$shadow/wire"
install -m 0400 "$w/v2-proof/harness/fixture-codec.yml" "$in/fixture-codec.yml"
install -m 0400 "$w/v2-historic/harness/notice-fixture.readonly" "$in/notice-deploy-workflow.yml"
: >"$out/notice-deploy-workflow.yml"
printf '%s\n' '{"EncryptedClientHelloEnabled":false}' >"$shadow/hark-ech.json";chmod 0444 "$shadow/hark-ech.json"
[[ "$(sha256sum "$shadow/hark-ech.json" | cut -d' ' -f1)" == efe9bfb50210db68e78c44625c4047f4f23fdf467e7e91a266dfda35e617f0e8 ]]
host=$(python3 - "$ctl/hark-candidate-net.cjs" <<'PY'
from pathlib import Path
import sys,re
s=Path(sys.argv[1]).read_text();x=re.findall(r"const HOST='([a-z0-9.-]+)'",s);assert len(x)==1 and x[0].endswith('.vercel.app');print(x[0])
PY
)
expiry=$(( $(date +%s%3N) + 125000 ))
env -i PATH=/usr/bin:/bin HARK_OIDC_EXPIRES_UTC_MS="$expiry" python3 "$in/relay.py" "$shadow/auth/relay-chromium.sock" 120 chromium >"$shadow/relay.raw" 2>&1 & rp=$!
for i in {1..50};do [[ -S "$shadow/auth/relay-chromium.sock" ]] && break;kill -0 "$rp";sleep .1;done
[[ -S "$shadow/auth/relay-chromium.sock" && "$(stat -c %a "$shadow/auth/relay-chromium.sock")" == 600 ]]
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
nodebin=$(readlink -f "$(command -v node)");[[ "$("$nodebin" --version)" == v22.24.0 ]]
# Existing R9 nested bind setup: precreate child mountpoint inside read-only parent.
for p in "$in/node_modules" "$out/ez-faq-playwright/node_modules";do
 [[ -d "$p" && ! -L "$p" && "$(stat -c %a "$p")" == 700 && -z "$(find "$p" -mindepth 1 -maxdepth 1 -print -quit)" ]]
done
[[ -f "$out/notice-deploy-workflow.yml" && ! -L "$out/notice-deploy-workflow.yml" && ! -s "$out/notice-deploy-workflow.yml" ]]
[[ -d /tmp/pw-hark-e2e/node_modules && -d "$shadow/wire" && -S "$shadow/auth/relay-chromium.sock" ]]
printf 'HARK_LOCAL_FOREIGN_DOCKER_PREFLIGHT nested_mountpoints=3 existing=1 readonly_parent_ready=1 netlog_tmpfs_owner=runner\n'
rc=0
timeout --signal=TERM --kill-after=2 90 docker run --rm --name "$name" --log-driver none --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --tmpfs /hark-netlog:rw,nosuid,nodev,noexec,mode=0700,uid=$(id -u),gid=$(id -g),size=16m --network none --workdir /hark-in \
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env GITHUB_ACTIONS=true --env CI=true --env RUNNER_ENVIRONMENT=github-hosted --env GITHUB_WORKSPACE=/hark-in --env RUNNER_TEMP=/hark-out --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
 --env "HARK_LOCAL_FOREIGN_ARM=$HARK_LOCAL_FOREIGN_ARM" --env "HARK_OIDC_EXPIRES_UTC_MS=$expiry" --env NOTICE_ONLINE=1 --env "NOTICE_BASE_URL=https://$host" --env NOTICE_DEPLOY_WORKFLOW=/hark-in/fixture-codec.yml --env HARK_STATIC_ARM=320-light --env HARK_PARITY_ENGINE=chromium \
 --mount "type=bind,src=$in,dst=/hark-in,readonly" --mount "type=bind,src=$out,dst=/hark-out" --mount "type=bind,src=$shadow/wire,dst=/hark-dist,readonly" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" \
 --mount "type=bind,src=/tmp/pw-hark-e2e/node_modules,dst=/hark-out/ez-faq-playwright/node_modules,readonly" --mount "type=bind,src=/tmp/pw-hark-e2e/node_modules,dst=/hark-in/node_modules,readonly" \
 --mount "type=bind,src=$in/notice-deploy-workflow.yml,dst=/hark-out/notice-deploy-workflow.yml,readonly" \
 --mount "type=bind,src=$shadow/auth/relay-chromium.sock,dst=/hark-auth/relay-chromium.sock,readonly" \
 --mount "type=bind,src=$shadow/hark-ech.json,dst=/etc/chromium/policies/managed/hark-ech.json,readonly" --mount "type=bind,src=$shadow/hark-ech.json,dst=/etc/opt/chrome_for_testing/policies/managed/hark-ech.json,readonly" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL 90 /hark/node /hark-in/hark-sleigh-early.cjs >"$shadow/browser.raw" 2>&1 || rc=$?
kill -TERM "$rp" 2>/dev/null || true;wait "$rp";rp=
python3 "$ctl/hark-local-foreign-project.py" "$shadow/browser.raw" "$shadow/relay.raw" "$rc"
