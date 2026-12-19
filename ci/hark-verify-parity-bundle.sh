#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
die(){ printf 'HARK_PARITY_BUNDLE result=fail stage=%s\n' "$1"; exit 1; }
input="$GITHUB_WORKSPACE/.ez-parity-private"
dest="$RUNNER_TEMP/ez-micro-v2-parity"
commit=c3f7cdf13e6921867ebf55c4c3610bd3af82c997
msum=c4462893ea4105238fade2a77a1d8cc76a8578c39354241ee7f2d5714f049826
[[ "$(git -C "$input" rev-parse HEAD 2>/dev/null)" == "$commit" ]] || die head
[[ -z "$(git -C "$input" status --porcelain=v1 --untracked-files=all 2>/dev/null)" ]] || die dirty
[[ "$(git -C "$input" ls-tree -r --name-only HEAD | wc -l)" == 15 ]] || die scope
[[ ! -e "$dest" ]] || die destination
( cd "$input"
  test -f PARITY-BUNDLE.sha256 && test ! -L PARITY-BUNDLE.sha256
  printf '%s  %s\n' "$msum" PARITY-BUNDLE.sha256 | sha256sum --strict --status -c
  test "$(wc -l < PARITY-BUNDLE.sha256)" = 14
  sha256sum --strict --status -c PARITY-BUNDLE.sha256
  grep -qx 'provenance=LOCAL-REPRODUCTION-QA-ONLY' INFO.txt
  grep -qx 'source=badf95133ef8003c10396c4da36592aaf2a38b36' INFO.txt
) >/dev/null 2>&1 || die manifest
mkdir -m 700 -- "$dest"
python3 "$GITHUB_WORKSPACE/ci/hark-verify-parity-tree.py" "$input" "$dest/dist" || die extract
printf 'HARK_PARITY_BUNDLE result=pass files=413 local_provenance=1\n'
