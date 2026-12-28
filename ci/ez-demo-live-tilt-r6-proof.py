import hashlib,json,os,sys,pathlib,re,stat,subprocess,shutil
P=pathlib.Path(os.environ['RUNNER_TEMP']);W=pathlib.Path(os.environ['GITHUB_WORKSPACE'])
engine=os.environ['ENGINE'];assert engine in ('chromium','webkit')
src=P/'hark-real-notice-screenshots';dst=P/('hark-real-notice-screenshots-'+engine)
assert src.is_dir() and not src.is_symlink() and not dst.exists() and not dst.is_symlink()
subprocess.run(['python3',str(W/'v2-control/ci/ez-demo-live-tilt-r6-receipt.py'),str(src)],check=True)
wire=P/'ez-tilt-wire';assert wire.is_dir() and not wire.is_symlink()
entries=list(wire.rglob('*'));assert all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in entries)
rows=[]
for p in sorted((p for p in entries if p.is_file()),key=lambda x:x.relative_to(wire).as_posix()):
 k=p.relative_to(wire).as_posix()
 assert not re.search(r'(?:^|/)(?:\.env(?:\.[^/]*)?|\.git)(?:/|$)|\.(?:php|zip|rar|7z|tar\.gz|map)$',k,re.I)
 rows.append([k,hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),p.stat().st_size])
assert len(rows)==409
digest=hashlib.sha256(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode()).hexdigest();idx=(wire/'index.html').read_bytes()
assert digest==os.environ['TILT_CANDIDATE_WIRE'] and hashlib.sha256(idx).hexdigest()==os.environ['TILT_CANDIDATE_INDEX_SHA256'] and hashlib.sha1(idx).hexdigest()==os.environ['TILT_CANDIDATE_INDEX_SHA1']
src.rename(dst)
proof={'schema':1,'engine':engine,'strict_pass':True,'index_sha256':hashlib.sha256(idx).hexdigest(),'wire_sha256':digest,'receipt_sha256':hashlib.file_digest((dst/'receipt.json').open('rb'),'sha256').hexdigest(),'run_id':os.environ['GITHUB_RUN_ID']}
p=P/('ez-tilt-proof-'+engine+'.json');fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_WRONLY,0o600)
with os.fdopen(fd,'w') as f:json.dump(proof,f,sort_keys=True,separators=(',',':'))
assert stat.S_IMODE(p.stat().st_mode)==0o600
print('EZ_TILT_NATIVE_PROOF result=pass engine='+engine+' wire_unchanged=1 receipt=1 no_values=1',flush=True)
