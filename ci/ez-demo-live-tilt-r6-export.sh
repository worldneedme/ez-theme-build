#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP";e="$w/evidence-private"
[[ "$GITHUB_RUN_ID" =~ ^[0-9]+$ && -d "$e/.git" && ! -L "$e" ]]
[[ "$(git -C "$e" remote get-url origin)" == "git@github.com:$TILT_SOURCE_REPOSITORY.git" && "$TILT_MODE" == preflight && "$EZ_TILT_SIDE" == candidate ]]
branch="evidence/ez-demo-tilt-$GITHUB_RUN_ID-pivot"
rc=0;git -C "$e" ls-remote --exit-code origin "refs/heads/$branch" >/dev/null || rc=$?
[[ "$rc" == 2 ]]
for engine in chromium webkit;do
 ENGINE="$engine" python3 "$w/v2-control/ci/ez-demo-live-tilt-r6-receipt.py" "$t/hark-real-notice-screenshots-$engine"
done
git -C "$e" checkout --orphan "$branch"
git -C "$e" read-tree --empty
find "$e" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf -- '{}' +
dest="$e/tilt";mkdir -m 700 "$dest"
python3 - "$dest" <<'PY'
import json,os,hashlib,sys,pathlib,shutil,stat,re
p=pathlib.Path(sys.argv[1]);t=pathlib.Path(os.environ['RUNNER_TEMP'])
def h(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
def checked(f,limit):
 assert f.is_file() and not f.is_symlink() and 0<f.stat().st_size<=limit and stat.S_IMODE(f.stat().st_mode)==0o600
 return json.loads(f.read_text())
for engine,num in [('chromium',30),('webkit',18)]:
 src=t/('hark-real-notice-screenshots-'+engine);dst=p/engine;dst.mkdir(mode=0o700)
 proof=t/('ez-tilt-proof-'+engine+'.json');x=checked(proof,4096)
 assert set(x)=={'schema','engine','strict_pass','index_sha256','wire_sha256','receipt_sha256','run_id'} and x['schema']==1 and x['engine']==engine and x['strict_pass'] is True
 assert x['index_sha256']==os.environ['TILT_CANDIDATE_INDEX_SHA256'] and x['wire_sha256']==os.environ['TILT_CANDIDATE_WIRE'] and x['receipt_sha256']==h(src/'receipt.json') and x['run_id']==os.environ['GITHUB_RUN_ID']
 names=list(src.iterdir());assert len(names)==num+1 and all(f.is_file() and not f.is_symlink() and (f.suffix=='.png' or f.name=='receipt.json') for f in names)
 for f in names:shutil.copyfile(f,dst/f.name)
 shutil.copyfile(proof,dst/'proof.json')
stage=t/'ez-tilt-stage-receipt.json'
stage_pass=False
assert os.environ['STAGE_OUTCOME'] in ('success','failure','cancelled','skipped')
if os.environ['STAGE_OUTCOME']=='success':
 x=checked(stage,8192)
 assert set(x)=={'schema','run_id','source','baseline_deployment','deployment','index_sha1','index_sha256','wire_sha256','files','preview','alias_unchanged','production'} and type(x['schema']) is int and x['schema']==1
 assert re.fullmatch(r'dpl_[A-Za-z0-9]+',x['deployment']) and x['deployment']!=x['baseline_deployment']
 # Stage helper supplies exact private receipt schema only after protected remote and alias checks.
 assert x['run_id']==os.environ['GITHUB_RUN_ID'] and x['source']==os.environ['TILT_CANDIDATE_SOURCE']
 assert x['baseline_deployment']==os.environ['TILT_BASELINE_DEPLOYMENT'] and x['index_sha1']==os.environ['TILT_CANDIDATE_INDEX_SHA1'] and x['index_sha256']==os.environ['TILT_CANDIDATE_INDEX_SHA256'] and x['wire_sha256']==os.environ['TILT_CANDIDATE_WIRE']
 assert x['files']==409 and x['preview'] is True and x['alias_unchanged'] is True and x['production'] is False
 shutil.copyfile(stage,p/'stage-receipt.json');stage_pass=True
data={k.lower():os.environ[k] for k in ['TILT_MODE','TILT_CANDIDATE_SOURCE','TILT_CANDIDATE_PARENT','TILT_CANDIDATE_GRANDPARENT','TILT_PREVIOUS_SOURCE','TILT_BASELINE_DEPLOYMENT','TILT_BASELINE_INDEX_SHA1','TILT_BASELINE_INDEX_SHA256','TILT_CANDIDATE_INDEX_SHA1','TILT_CANDIDATE_INDEX_SHA256','TILT_CANDIDATE_WIRE']}
data.update(run_id=os.environ['GITHUB_RUN_ID'],stage_pass=stage_pass)
data['files']={f.relative_to(p).as_posix():h(f) for f in sorted(p.rglob('*')) if f.is_file() and not f.is_symlink()}
assert len(data['files'])==(53 if stage_pass else 52)
with (p/'manifest.json').open('x') as f:json.dump(data,f,sort_keys=True,separators=(',',':'))
PY
git -C "$e" add --sparse -- tilt
expected=53;[[ -f "$dest/stage-receipt.json" ]] && expected=54
[[ "$(git -C "$e" diff --cached --name-only | wc -l)" == "$expected" ]]
git -C "$e" -c user.name='EZ evidence' -c user.email='actions@users.noreply.github.com' commit -m 'Native pivot and protected preview evidence'
sha="$(git -C "$e" rev-parse HEAD)"
git -C "$e" push --force-with-lease="refs/heads/$branch:" origin "HEAD:refs/heads/$branch"
[[ "$(git -C "$e" ls-remote --exit-code origin "refs/heads/$branch" | cut -f1)" == "$sha" ]]
