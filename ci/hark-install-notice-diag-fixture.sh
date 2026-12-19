#!/usr/bin/env bash
set -euo pipefail
umask 077
expected=1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3
src="$GITHUB_WORKSPACE/.ez-webkit-diag-private/harness/notice-fixture.readonly"
dest="$RUNNER_TEMP/notice-deploy-workflow.yml"
[[ -f "$src" && ! -L "$src" && ! -e "$dest" && ! -L "$dest" ]]
test "$(sha256sum "$src" | cut -d' ' -f1)" = "$expected"
install -m 0600 -T "$src" "$dest"
test "$(sha256sum "$dest" | cut -d' ' -f1)" = "$expected"
printf 'HARK_WEBKIT_DIAG_HISTORIC_FIXTURE digest_match=1\n'
