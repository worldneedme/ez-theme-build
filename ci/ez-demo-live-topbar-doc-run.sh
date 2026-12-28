#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"
ctl="$w/v2-control/ci"
[[ "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_ACTIONS" == true && "$GITHUB_RUN_ATTEMPT" == 1 && "$(node --version)" == v22.24.0 ]]
status=$(curl --proto '=https' --tlsv1.2 --silent --show-error --fail --max-time 25 -H 'Cache-Control: no-cache' --output "$t/direct-index.html" --write-out '%{http_code}' "https://ez1105-hark-demo.vercel.app/?harkgate=$GITHUB_RUN_ID-$GITHUB_JOB-$LANE")
[[ "$status" == 200 ]]
[[ "$(sha1sum "$t/direct-index.html" | cut -d' ' -f1)" == "$DIRECT_STAGE_INDEX_SHA1" && "$(sha256sum "$t/direct-index.html" | cut -d' ' -f1)" == "$DIRECT_STAGE_INDEX" ]]
export NOTICE_ONLINE=1 NOTICE_BASE_URL=https://ez1105-hark-demo.vercel.app HARK_UI_ONLY=1 EXPECTED_COMBINED_INDEX_SHA="$DIRECT_STAGE_INDEX"
if ! python3 "$w/control/ci/ez-demo-live-topbar-doc-prepare.py" >"$t/direct-setup.log" 2>&1; then echo 'EZ_DIRECT_NATIVE_PREP_REJECTED no_values=1'; exit 78; fi
if ! { bash -n "$ctl/hark-fixed-live-oci-r4.sh" && node --check "$ctl/hark-combined-topbar-live.cjs" && node --check "$ctl/hark-combined-doc-live.cjs"; } >>"$t/direct-setup.log" 2>&1; then echo 'EZ_DIRECT_STATIC_REJECTED no_values=1'; exit 78; fi
if ! bash "$ctl/hark-live-oci-prepare-r4.sh" >>"$t/direct-setup.log" 2>&1; then echo 'EZ_DIRECT_OCI_PREP_REJECTED no_values=1'; exit 78; fi
if ! bash "$ctl/hark-fixed-live-oci-r4.sh" 90 "$ctl/hark-live-oci-resolver-r5.cjs" >>"$t/direct-setup.log" 2>&1; then echo 'EZ_DIRECT_NATIVE_PREFLIGHT_REJECTED no_values=1'; exit 78; fi
grep -Fxq 'HARK_FIXED_OCI_RESOLVER_PREFLIGHT result=pass mounts=3 modules=6 esm=1 engines=2 deployment=0' "$t/direct-setup.log"
log="$t/direct-native.log"
if [[ "$LANE" == topbar ]]; then
 if ! bash "$ctl/hark-fixed-live-oci-r4.sh" 900 "$ctl/hark-combined-topbar-live.cjs" >"$log" 2>&1; then echo 'EZ_DIRECT_TOPBAR_NATIVE_FAIL no_values=1'; exit 1; fi
 [[ "$(grep -c '^HARK_TOPBAR_LIVE ' "$log")" == 40 ]]
 [[ "$(grep -Fxc 'HARK_TOPBAR_LIVE_GATE result=pass rows=40 screenshots=80 forced_ios=24 normal=16 synthetic_data=1 same_live_index=1 iphone=0 production=0' "$log")" == 1 ]]
 [[ -d "$t/hark-topbar-live-evidence" && ! -L "$t/hark-topbar-live-evidence" ]]
 echo 'EZ_DIRECT_TOPBAR_NATIVE_PASS rows=40 png=80 exact_index=1 iphone=0 production=0'
else
 case "$LANE" in doc-chromium) HARK_DOC_ENGINE=chromium;; doc-webkit) HARK_DOC_ENGINE=webkit;; *) exit 78;; esac
 export HARK_DOC_ENGINE HARK_DOC_LIVE_FIXTURE="$ctl/hark-doc-carousel-fixture-r1.json" HARK_DOC_LIVE_DIST="$w/dist"
 if ! bash "$ctl/hark-fixed-live-oci-r4.sh" 1200 "$ctl/hark-combined-doc-live.cjs" >"$log" 2>&1; then echo "EZ_DIRECT_DOC_NATIVE_FAIL engine=$HARK_DOC_ENGINE no_values=1"; exit 1; fi
 [[ "$(grep -c '^HARK_DOC_LIVE_CASE ' "$log")" == 4 ]]
 [[ "$(grep -Ec "^HARK_DOC_LIVE_GATE result=pass engine=$HARK_DOC_ENGINE rows=4 png=[0-9]+ actualWebP=18 exact_wire=1 same_live_index=1 iphone=0 production=0$" "$log")" == 1 ]]
 [[ -d "$t/hark-doc-carousel-live-$HARK_DOC_ENGINE" && ! -L "$t/hark-doc-carousel-live-$HARK_DOC_ENGINE" ]]
 echo "EZ_DIRECT_DOC_NATIVE_PASS engine=$HARK_DOC_ENGINE rows=4 WebP=18 exact_index=1 iphone=0 production=0"
fi
