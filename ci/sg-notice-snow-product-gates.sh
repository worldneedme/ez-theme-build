#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted ]]
w=$GITHUB_WORKSPACE; t=$RUNNER_TEMP
suite=${1:?suite required}
[[ $# == 1 ]]
case "$suite" in
 notice|snow|grid)
   [[ "$(node --version)" == v22.24.0 ]]
   printf 'HARK_SG_PRODUCT_STAGE suite=%s stage=prep result=begin\n' "$suite"
   bash "$w/ci/hark-sg-notice-snow-product-prep.sh" paired
   printf 'HARK_SG_PRODUCT_STAGE suite=%s stage=prep result=pass\n' "$suite"
   case "$suite" in notice) file=hark-demo-notice-oci-snow-b-r4.sh;; snow) file=hark-demo-snow-oci-r4.sh;; grid) file=hark-demo-shop-grid-oci-snow-b-r4.sh;; esac
   trap 'bash "$w/ci/$file" cleanup' EXIT
   printf 'HARK_SG_PRODUCT_STAGE suite=%s stage=setup result=begin\n' "$suite"
   bash "$w/ci/$file" setup
   printf 'HARK_SG_PRODUCT_STAGE suite=%s stage=setup result=pass\n' "$suite"
   printf 'HARK_SG_PRODUCT_STAGE suite=%s stage=test result=begin\n' "$suite"
   bash "$w/ci/$file" test
   printf 'HARK_SG_PRODUCT_STAGE suite=%s stage=test result=pass\n' "$suite"
   ;;
 chromium-classic|webkit-classic|chromium-width|webkit-width|chromium-ui|webkit-ui)
   [[ "$(node --version)" == v22.24.0 ]]
   export HARK_PARITY_ENGINE=${suite%-*} HARK_WIDTH_SUITE=${suite#*-}
   test -n "${GATE_START:-}" && test -n "${GATE_END:-}"
   printf 'HARK_SG_PRODUCT_STAGE suite=%s stage=prep result=begin\n' "$suite"
   bash "$w/ci/hark-sg-notice-snow-product-prep.sh" classic
   printf 'HARK_SG_PRODUCT_STAGE suite=%s stage=prep result=pass\n' "$suite"
   cleanup(){ rm -rf -- "$w/.ez-parity-private" "$t/ez-micro-v2-parity" "$t/notice-deploy-workflow.yml" "$t/shop-period-before" "$t/shop-period-after" "$t/ez-faq-playwright" "$t/hark-sleigh-retry-route" "$t/hark-sleigh-composed.cjs"; }
   trap cleanup EXIT
   d="$t/ez-faq-playwright"
   mkdir -m700 "$d"
   remain=$(bash "$w/ci/hark-parity-budget.sh")
   timeout --signal=KILL "$remain" npm install --prefix "$d" --ignore-scripts --no-save --no-audit --no-fund playwright@1.56.1 >"$t/ez-npm-private.log" 2>&1
   node - "$d" <<'JS'
const assert=require('node:assert/strict');const base=process.argv[2]+'/node_modules/';
assert.equal(require(base+'playwright/package.json').version,'1.56.1');
const b=require(base+'playwright-core/browsers.json').browsers;
assert.equal(b.find(x=>x.name==='chromium').revision,'1194');assert.equal(b.find(x=>x.name==='webkit').revision,'2215');
JS
   image=mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2
   remain=$(bash "$w/ci/hark-parity-budget.sh")
   ((remain<=360)) || remain=360
   timeout --signal=TERM --kill-after=8s "$remain" docker pull --platform linux/amd64 "$image" >"$t/ez-browser-oci-private.log" 2>&1
   [[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
   case "$HARK_WIDTH_SUITE" in classic) file=hark-demo-run-classic-snow-b-r4.sh;; width) file=hark-demo-run-width-snow-b-r4.sh;; ui) file=hark-demo-ui-run-snow-b-r4.sh;; esac
   printf 'HARK_SG_PRODUCT_STAGE suite=%s stage=test result=begin\n' "$suite"
   bash "$w/ci/$file"
   printf 'HARK_SG_PRODUCT_STAGE suite=%s stage=test result=pass\n' "$suite"
   ;;
 *) exit 78;;
esac
printf 'HARK_SG_PRODUCT_SUITE suite=%s result=pass production=0\n' "$suite"
