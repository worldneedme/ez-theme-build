#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
die(){ printf 'HARK_PARITY_BUNDLE result=fail stage=%s\n' "$1"; exit 1; }
input="$GITHUB_WORKSPACE/.ez-webkit-diag-private"
dest="$RUNNER_TEMP/ez-micro-v2-webkit-diag"
commit=87c74b3dcb92dfbcd281ad6d81f67236f0ec4256
msum=b0799231ca70692be05f1fb5967b4a4eec9b064538661b8a06ddde4605114366
[[ "$(git -C "$input" rev-parse HEAD 2>/dev/null)" == "$commit" ]] || die head
[[ -z "$(git -C "$input" status --porcelain=v1 --untracked-files=all 2>/dev/null)" ]] || die dirty
[[ "$(git -C "$input" ls-tree -r --name-only HEAD | wc -l)" == 13 ]] || die scope
[[ ! -e "$dest" ]] || die destination
( cd "$input"
  test -f DIAG-BUNDLE.sha256 && test ! -L DIAG-BUNDLE.sha256
  printf '%s  %s\n' "$msum" DIAG-BUNDLE.sha256 | sha256sum --strict --status -c
  test "$(wc -l < DIAG-BUNDLE.sha256)" = 12
  sha256sum --strict --status -c DIAG-BUNDLE.sha256
  grep -qx 'provenance=LOCAL-REPRODUCTION-QA-ONLY' INFO.txt
  grep -qx 'source=badf95133ef8003c10396c4da36592aaf2a38b36' INFO.txt
) >/dev/null 2>&1 || die manifest
mkdir -m 700 -- "$dest"
python3 "$GITHUB_WORKSPACE/ci/hark-verify-parity-tree.py" "$input" "$dest/dist" || die extract
printf 'HARK_PARITY_BUNDLE result=pass files=413 local_provenance=1\n'
