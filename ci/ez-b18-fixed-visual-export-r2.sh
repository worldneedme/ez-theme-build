#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP";dst="$w/evidence-private";ref="evidence/ez-b18-fixed-visual-r2-$GITHUB_RUN_ID-$LANE";log="$t/preview-export-private.log"
[[ "$LANE" =~ ^(desktop|mobile390)-(light|dark)$ && "$GITHUB_RUN_ID" =~ ^[0-9]+$ && "$(git -C "$dst" rev-parse HEAD)" == "$PREVIEW_CANDIDATE_SOURCE" ]]
run(){ "$@" >>"$log" 2>&1 || { echo 'EZ_B18_FIXED_VISUAL_EXPORT rejected';exit 78;};}
rc=0;git -C "$dst" ls-remote --exit-code --heads origin "refs/heads/$ref" >>"$log" 2>&1 || rc=$?;[[ "$rc" == 2 ]]
run git -C "$dst" switch --orphan "$ref"
[[ -z "$(git -C "$dst" ls-files)" && -z "$(git -C "$dst" status --porcelain)" ]]
python3 - "$t/ez-b18-fixed-visual-evidence" "$dst/evidence" <<'PY'
import os,sys,pathlib,shutil,json,hashlib,re
src,dst=map(pathlib.Path,sys.argv[1:]);dst.mkdir(mode=0o700);rows={}
r=json.loads((src/'receipt.json').read_text());assert type(r['complete']) is bool
assert r['images']==(['guest-login.png','dashboard.png'] if r['complete'] else ['guest-login.png'])
assert {p.name for p in src.iterdir()}==set(r['images'])|{'receipt.json'}
for p in sorted(src.iterdir()):
 assert p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=8388608 and re.fullmatch(r'(?:guest-login\.png|dashboard\.png|receipt\.json)',p.name)
 q=dst/p.name;shutil.copyfile(p,q);rows[p.name]={'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'bytes':q.stat().st_size}
(dst/'manifest.json').write_text(json.dumps({'candidate':os.environ['PREVIEW_CANDIDATE_SOURCE'],'deployment':os.environ['PREVIEW_DEPLOYMENT'],'index_sha256':os.environ['PREVIEW_INDEX_SHA256'],'files':rows},sort_keys=True)+'\n')
PY
run git -C "$dst" add --sparse -- evidence
run git -C "$dst" -c user.name="EZ preview evidence" -c user.email="actions@users.noreply.github.com" commit -m "Private fixed DEMO preview evidence"
commit=$(git -C "$dst" rev-parse HEAD);run git -C "$dst" push "--force-with-lease=refs/heads/$ref:" origin "HEAD:refs/heads/$ref"
[[ "$(git -C "$dst" ls-remote --exit-code --heads origin "refs/heads/$ref" 2>>"$log")" == "$commit"$'\t'"refs/heads/$ref" ]]
rm -f -- "$log";echo 'EZ_B18_FIXED_VISUAL_EXPORT create_only=1 no_public_artifact=1 strict_pass=0 production=0'
