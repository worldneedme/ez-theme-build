#!/usr/bin/env bash
set -euo pipefail
umask 077
ctl="$GITHUB_WORKSPACE/ci"
p="$RUNNER_TEMP/ez-micro-v2-parity"
cd "$p"
export HARK_WIDTH_EXPECTED_INDEX="$(sha256sum dist/index.html | cut -d' ' -f1)" HARK_UI_ONLY=1
unset NODE_OPTIONS NOTICE_ONLINE NOTICE_BASE_URL IMAGE_OUTPUT HARK_WIDTH_ONLINE
left="$(bash "$ctl/hark-parity-budget.sh")"; if ((left>270)); then left=270; fi
timeout --signal=KILL "$left" node "$ctl/hark-width-matrix.cjs" >"$p/ui.raw" 2>&1 || {
  grep -E '^Error: HARK_UI_BLOCKED (init|dashboard|menu|shop|billing|contrast|register-opt-in|register-missing|auth-eye)$' "$p/ui.raw" | head -1 || true
  printf 'HARK_UI result=fail engine=%s\n' "$HARK_PARITY_ENGINE"; exit 1
}
python3 - "$p/ui.raw" <<'VERIFY_UI'
import os,re,sys,json,pathlib
text=pathlib.Path(sys.argv[1]).read_text()
lines=[s[15:] for s in text.splitlines() if s.startswith('HARK_UI_RESULT ')]
assert len(lines)==1 and len(lines[0])<5000
r=json.loads(lines[0]); rows=r.pop('rows')
assert r==dict(engine=os.environ['HARK_PARITY_ENGINE'], index=os.environ['HARK_WIDTH_EXPECTED_INDEX'],
              registration=8,otherAuth=4,screenshots=8)
assert len(rows)==4
assert {(x['w'],x['h'],x['theme']) for x in rows}=={(w,h,t) for w,h in ((1440,900),(390,1000)) for t in ('light','dark')}
for row in rows:
 assert set(row)=={'w','h','theme','hits','cycles','shopCycles','focus','ratios'}
 assert 3<=len(row['hits'])<=5 and all(43.85<=v<=85 for hit in row['hits'] for v in hit)
 assert len(row['cycles'])==2 and row['cycles'][0]>=63.85 and row['cycles'][1]>=43.85
 assert len(row['shopCycles'])==2 and row['shopCycles'][0]>=63.85 and row['shopCycles'][1]>=43.85
 assert row['focus'][0]>=2 and row['focus'][1]>0
 assert len(row['ratios'])==4 and all(4.5<=x<=21 for x in row['ratios'])
print('HARK_UI_EVIDENCE '+json.dumps(dict(r,rows=rows),separators=(',',':')))
VERIFY_UI
