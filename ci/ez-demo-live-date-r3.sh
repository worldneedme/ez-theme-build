#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; export NOTICE_ONLINE=1 NOTICE_BASE_URL=https://ez1105-hark-demo.vercel.app
export NOTICE_DEPLOY_WORKFLOW="$w/v2-proof/harness/fixture-codec.yml"
export EXPECTED_COMBINED_INDEX_SHA="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["index_sha256"])' "$t/date-live-private.json")"
private="$t/date-private.log"; trap 'rm -f "$private" "$t/hark-r4-oci-pull.log"' EXIT
# Preparation and all native logs are private. Only validated receipts are emitted.
python3 "$w/date-control/ci/ez-demo-live-date-r3.py" patch
python3 "$w/date-control/ci/ez-demo-live-date-r3.py" live_index
if ! bash "$w/v2-control/ci/hark-live-oci-prepare-r4.sh" >"$private" 2>&1; then echo 'DATE_PREP failed';exit 78;fi
if ! bash "$w/v2-control/ci/hark-fixed-live-oci-r4.sh" 90 "$w/v2-control/ci/hark-live-oci-resolver-r5.cjs" >"$private" 2>&1;then echo 'DATE_RESOLVER failed';exit 78;fi
if ! bash "$w/v2-control/ci/hark-fixed-live-oci-r4.sh" 1140 "$t/v2-online-harness/smoke-demo-oldlayout-calendar.cjs" >"$private" 2>&1;then python3 "$w/date-control/ci/ez-demo-live-date-r3.py" diagnosis;echo 'DATE_NATIVE failed';exit 1;fi
python3 "$w/date-control/ci/ez-demo-live-date-r3.py" live_index
python3 "$w/date-control/ci/ez-demo-live-date-r3.py" receipt
