#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE";t="$RUNNER_TEMP";src="$w/.tilt-source"
[[ "$TILT_MODE" == preflight && "$EZ_TILT_SIDE" == candidate && "$(git -C "$src" rev-parse HEAD)" == "$TILT_CANDIDATE_SOURCE" && "$(git -C "$src" rev-parse HEAD^)" == "$TILT_CANDIDATE_PARENT" && "$(git -C "$src" rev-parse HEAD^^)" == "$TILT_CANDIDATE_GRANDPARENT" ]]
[[ -z "$(git -C "$src" status --porcelain)" && "$(git -C "$src" diff --name-only HEAD^ HEAD)" == 'src/views/layout/MainBoard.vue' ]]
[[ "$(git -C "$src" diff --name-only HEAD^^ HEAD^)" == $'src/views/dashboard/noticeTactileRelease.js\nsrc/views/layout/MainBoard.vue' && "$(git -C "$src" diff --name-only HEAD^^ HEAD)" == $'src/views/dashboard/noticeTactileRelease.js\nsrc/views/layout/MainBoard.vue' ]]
if git -C "$src" config --local --get core.sshCommand >/dev/null 2>&1 || git -C "$src" config --local --get-regexp '^http\..*\.extraheader$' >/dev/null 2>&1;then exit 78;fi
[[ "$(node --version)" == v20.20.2 && "$(npm --version)" == 10.8.2 ]]
python3 - "$src" "$t/ez-tilt-raw" "$t/ez-tilt-wire" <<'PY'
import os,sys,hashlib,json,subprocess,pathlib,re,shutil
src,private,wire=map(pathlib.Path,sys.argv[1:])
private.mkdir(mode=0o700);(private/'home').mkdir(mode=0o700);wire.mkdir(mode=0o700)
env={k:v for k,v in os.environ.items() if k in ('PATH','HOME','LANG','LC_ALL','TZ','CI','GITHUB_ACTIONS','RUNNER_ENVIRONMENT','RUNNER_TEMP','NODE_PATH')}
env['HOME']=str(private/'home');env['npm_config_cache']=str(private/'cache');out=private/'dist'
for cmd in [['npm','ci','--ignore-scripts','--no-audit','--no-fund'],['npm','run','build','--','--outDir',str(out)]]:
 subprocess.run(cmd,cwd=src,env=env,check=True,timeout=480)
assert out.is_dir() and not out.is_symlink()
entries=list(out.rglob('*'));assert not any(p.is_symlink() or not(p.is_dir() or p.is_file()) for p in entries)
z={p.relative_to(out).as_posix():p for p in entries if p.is_file()}
blocked=lambda k: bool(re.search(r'(?:^|/)(?:\.env(?:\.[^/]*)?|\.git)(?:/|$)|\.(?:php|zip|rar|7z|tar\.gz|map)$',k,re.I))
excluded={'Wxqq123/pass.php','theme/Wxqq123/password.php','theme/metron/img/tutorial.tar.gz','theme/metron/img/tutorial/img.zip'}
assert len(z)==413 and {k for k in z if blocked(k)}==excluded and 'index.html' in z
tutorials=[k for k in z if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k)];assert len(tutorials)==107
rows=[]
for k,p in sorted(z.items()):
 if blocked(k):continue
 d=p.read_bytes();dest=wire/k;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
 rows.append([k,hashlib.sha256(d).hexdigest(),len(d)])
assert len(rows)==409
assert hashlib.sha256(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode()).hexdigest()==os.environ['TILT_CANDIDATE_WIRE']
index=(wire/'index.html').read_bytes()
assert hashlib.sha1(index).hexdigest()==os.environ['TILT_CANDIDATE_INDEX_SHA1'] and hashlib.sha256(index).hexdigest()==os.environ['TILT_CANDIDATE_INDEX_SHA256']
shutil.rmtree(private);shutil.rmtree(src)
PY
