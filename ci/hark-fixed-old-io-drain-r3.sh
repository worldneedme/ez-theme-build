#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_JOB" == arm && "$HARK_PARITY_ENGINE" == webkit ]]
[[ "$(docker info --format '{{.DockerRootDir}}')" == /var/lib/docker ]]
snapshot(){
 python3 - "$1" <<'PY'
import json,sys
from pathlib import Path
phase=sys.argv[1];assert phase in ('before','after')
mem={k.rstrip(':'):int(v) for k,v,*_ in (l.split() for l in Path('/proc/meminfo').read_text().splitlines()) if k in ('Dirty:','Writeback:','WritebackTmp:')}
vm={k:int(v) for k,v in (l.split() for l in Path('/proc/vmstat').read_text().splitlines()) if k in ('nr_dirty','nr_writeback','nr_dirtied','nr_written','pgpgout')}
assert set(mem)=={'Dirty','Writeback','WritebackTmp'} and set(vm)=={'nr_dirty','nr_writeback','nr_dirtied','nr_written','pgpgout'}
io=dict(kv.split('=',1) for kv in next(l for l in Path('/proc/pressure/io').read_text().splitlines() if l.startswith('some ')).split()[1:])
print('HARK_OLD_IO_DRAIN_SAMPLE '+json.dumps({'phase':phase,'mem_kib':mem,'vm':vm,'io_avg10':float(io['avg10']),'io_total_us':int(io['total'])},separators=(',',':'),allow_nan=False),flush=True)
PY
}
snapshot before
# No sampling-based waits, repeated attempts, package/build/product reads or host setting changes.
# Flush only filesystems hosting this disposable runner's checkout, temp data, browser package and pinned Docker image.
timeout --signal=TERM --kill-after=3s 45 bash -s -- "$GITHUB_WORKSPACE" "$RUNNER_TEMP" /tmp/pw-hark-e2e /var/lib/docker <<'SH'
set -euo pipefail
declare -A seen=()
for p in "$@"; do
 if [[ "$p" == /var/lib/docker ]]; then
  dev=$(sudo -n stat -c '%d' -- "$p")
  if [[ -z "${seen[$dev]:-}" ]]; then sudo -n sync -f -- "$p"; seen[$dev]=1; fi
 else
  [[ -d "$p" && ! -L "$p" && "$p" == "$(realpath "$p")" ]]
  dev=$(stat -c '%d' -- "$p")
  if [[ -z "${seen[$dev]:-}" ]]; then sync -f -- "$p"; seen[$dev]=1; fi
 fi
done
printf 'HARK_OLD_IO_DRAIN action=syncfs device_count=%s result=pass retries=0\n' "${#seen[@]}"
SH
snapshot after
