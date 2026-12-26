#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_ACTIONS" == true ]]
w="$GITHUB_WORKSPACE"; d="$RUNNER_TEMP/hark-cold-oci-diagnostic"
nodebin="$(readlink -f "$(command -v node)")"
[[ -x "$nodebin" && "$("$nodebin" --version)" == v22.24.0 ]]
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
for path in "$nodebin" "$d/cold.cjs" "$d/notice-deploy-workflow.yml" "$d/ez-faq-playwright";do [[ -e "$path" && ! -L "$path" && "$path" != *,* ]];done
snapshot(){
 python3 - "$1" "$2" "$3" "$4" <<'PY'
from pathlib import Path
import sys,os,json,re
lane,engine,trial,phase=sys.argv[1:]
def read(p):
 try:return Path(p).read_text().strip()
 except OSError:return ''
def pressure(kind):
 line=next((l for l in read('/proc/pressure/'+kind).splitlines() if l.startswith('some ')),'')
 return {k:float(v) for k,v in re.findall(r'(avg10|avg60|avg300|total)=([\d.]+)',line)}
mem={k:int(v) for k,v in re.findall(r'^(MemTotal|MemAvailable|SwapFree):\s+(\d+)\s+kB',read('/proc/meminfo'),re.M)}
print('HARK_DIAG_HOST_SNAPSHOT '+json.dumps({'lane':lane,'engine':engine,'trial':int(trial),'phase':phase,'cpu_count':os.cpu_count(),'load':os.getloadavg(),'memory_kb':mem,'cpu_pressure':pressure('cpu'),'memory_pressure':pressure('memory'),'io_pressure':pressure('io'),'process_count':sum(p.name.isdigit() for p in Path('/proc').iterdir())},separators=(',',':')))
PY
}
failed=0
arms=0
for engine in webkit; do
 for trial in 0 1 2 3 4 5 6; do
  case "$trial" in
   0|1|2) lane=old-https; net=bridge; index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2; dist="" ;;
   3|6) lane=loop-old; net=none; index=915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2; dist="$w/.diag-old/dist" ;;
   4|5) lane=loop-candidate; net=none; index=b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb; dist="$w/.diag-candidate/dist" ;;
  esac
  profile=1440-light; mode=cold-reduced
  case "$trial" in 1) mode=normal;;2) profile=390-light;;esac
  printf 'HARK_GEOMETRY_ARM_BEGIN lane=%s engine=%s trial=%s profile=%s mode=%s\n' "$lane" "$engine" "$trial" "$profile" "$mode"
  shadow=$(mktemp -d "$d/io.XXXXXXXX")
  name=hark-diag-$GITHUB_RUN_ID-$engine-$trial
  mkdir -- "$shadow/ez-faq-playwright" "$shadow/dist"
  : >"$shadow/cold.cjs"; : >"$shadow/notice-deploy-workflow.yml"
  args=(--rm --name "$name" --label "io.hark.diag-run=$GITHUB_RUN_ID" --platform linux/amd64 --pull never
   --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges
   --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network "$net" --workdir /diag
   --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env CI=true --env GITHUB_ACTIONS=true --env RUNNER_TEMP=/diag
   --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright --env "HARK_PARITY_ENGINE=$engine" --env "HARK_DIAG_LANE=$lane" --env "HARK_DIAG_EXPECTED_INDEX=$index" --env "HARK_GEOM_MODE=$mode" --env "HARK_GEOM_PROFILE=$profile"
   --mount "type=bind,src=$shadow,dst=/diag,readonly" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly"
   --mount "type=bind,src=$d/cold.cjs,dst=/diag/cold.cjs,readonly"
   --mount "type=bind,src=$d/notice-deploy-workflow.yml,dst=/diag/notice-deploy-workflow.yml,readonly"
   --mount "type=bind,src=$d/ez-faq-playwright,dst=/diag/ez-faq-playwright,readonly")
  if [[ "$lane" == old-https ]];then
   [[ -z "$dist" && "$net" == bridge ]]
   args+=(--env NOTICE_ONLINE=1 --env NOTICE_BASE_URL=https://ez1105-hark-demo.vercel.app)
  else
   [[ "$net" == none && -d "$dist" && ! -L "$dist" && "$dist" != *,* ]]
   args+=(--env NOTICE_ONLINE=0 --mount "type=bind,src=$dist,dst=/diag/dist,readonly")
  fi
  raw="$d/$engine-$trial.raw"
  snapshot "$lane" "$engine" "$trial" before
  rc=0
  timeout --signal=TERM --kill-after=2 75 docker run "${args[@]}" --entrypoint /usr/bin/timeout "$image" --signal=KILL 75 /hark/node /diag/cold.cjs >"$raw" 2>&1 || rc=$?
  docker rm -f "$name" >/dev/null 2>&1 || true
  snapshot "$lane" "$engine" "$trial" after
  python3 ci/hark-geometry-safe-receipt.py "$raw" "$lane" "$engine" "$trial" "$rc" || { rc=79; printf 'HARK_GEOMETRY_SANITIZER_FAILURE trial=%s rc=79\n' "$trial"; }
  rm -rf -- "$shadow"
  rm -f -- "$raw"
  arms=$((arms+1)); if ((rc!=0));then failed=$((failed+1));fi
 done
done
printf 'HARK_COLD_DIAG_SUMMARY arms=%s failures=%s old_public_arms=3 local_ABBA_arms=4 candidate_https=protected_not_tested same_domain_candidate=0 alias_write=0 deployment=0 production=0\n' "$arms" "$failed"
[[ "$arms" == 7 && "$failed" == 0 ]]
