#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP";dst="$w/evidence-private";ref="evidence/ez-snowcap-v3-visual-r7-$GITHUB_RUN_ID-$LANE";log="$t/preview-export-private.log"
[[ "$LANE" =~ ^desktop-(light|dark)$ && "$GITHUB_RUN_ID" =~ ^[0-9]+$ && "$(git -C "$dst" rev-parse HEAD)" == "$PREVIEW_CANDIDATE_SOURCE" ]]
run(){ "$@" >>"$log" 2>&1 || { echo 'EZ_SNOWCAP_V3_VISUAL_EXPORT rejected';exit 78;};}
rc=0;git -C "$dst" ls-remote --exit-code --heads origin "refs/heads/$ref" >>"$log" 2>&1 || rc=$?;[[ "$rc" == 2 ]]
run git -C "$dst" switch --orphan "$ref"
[[ -z "$(git -C "$dst" ls-files)" && -z "$(git -C "$dst" status --porcelain)" ]]
python3 - "$t/ez-snowcap-v3-visual-evidence" "$dst/evidence" <<'PY'
import os,sys,pathlib,shutil,json,hashlib,re
src,dst=map(pathlib.Path,sys.argv[1:]);dst.mkdir(mode=0o700);rows={}
receipt=json.loads((src/'receipt.json').read_text());motion=receipt['motion'];parts=motion['gifParts']
assert motion['gifStatus'] in ('ok','failed') and isinstance(parts,list)
gifs=[p['file'] for p in parts]
assert (1<=len(gifs)<=8 and len(set(gifs))==len(gifs)) if motion['gifStatus']=='ok' else not gifs
assert all(re.fullmatch(r'motion(?:-part[0-9]{2})?\.gif',g) for g in gifs)
assert {p.name for p in src.iterdir()}=={'bank-seam.png','full.png','reaccum.png','rest.png','second-full.png','shedding.png','thin.png','top-strip.png','receipt.json'}|set(gifs)
for p in sorted(src.iterdir()):
 assert p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=8388608 and re.fullmatch(r'(?:[a-z0-9-]+\.png|motion(?:-part[0-9]{2})?\.gif|receipt\.json)',p.name)
 q=dst/p.name;shutil.copyfile(p,q);rows[p.name]={'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'bytes':q.stat().st_size}
(dst/'manifest.json').write_text(json.dumps({'candidate':os.environ['PREVIEW_CANDIDATE_SOURCE'],'deployment':os.environ['PREVIEW_DEPLOYMENT'],'index_sha256':os.environ['PREVIEW_INDEX_SHA256'],'files':rows},sort_keys=True)+'\n')
PY
run git -C "$dst" add --sparse -- evidence
run git -C "$dst" -c user.name="EZ preview evidence" -c user.email="actions@users.noreply.github.com" commit -m "Private fixed DEMO preview evidence"
commit=$(git -C "$dst" rev-parse HEAD);run git -C "$dst" push "--force-with-lease=refs/heads/$ref:" origin "HEAD:refs/heads/$ref"
[[ "$(git -C "$dst" ls-remote --exit-code --heads origin "refs/heads/$ref" 2>>"$log")" == "$commit"$'\t'"refs/heads/$ref" ]]
rm -f -- "$log";echo 'EZ_SNOWCAP_V3_VISUAL_EXPORT create_only=1 no_public_artifact=1 strict_pass=0 production=0'
