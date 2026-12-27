from pathlib import Path
import hashlib,json,re,sys
root=Path(sys.argv[1]);m,i,w=sys.argv[2:]
assert root.is_dir() and not root.is_symlink() and all(re.fullmatch('[a-f0-9]{64}',x) for x in (m,i,w))
entries=list(root.rglob('*'));assert not any(x.is_symlink() or not(x.is_dir() or x.is_file()) for x in entries)
files={x.relative_to(root).as_posix():x for x in entries if x.is_file()};assert len(files)==413 and not any(k in files for k in ('BUILD_RUN_ID','SOURCE_COMMIT','SMOKE_RESULT.txt'))
actual={k:hashlib.file_digest(p.open('rb'),'sha256').hexdigest() for k,p in files.items()}
assert hashlib.sha256(''.join(d+'  ./'+p+'\n' for p,d in sorted(actual.items())).encode()).hexdigest()==m
assert actual['index.html']==i
rows=[]
for name,digest in sorted(actual.items()):
 bn=Path(name).name.lower();ex={'theme/Wxqq123/password.php','Wxqq123/pass.php'}
 assert bn!='.env' and not bn.startswith('.env.') and (not bn.endswith('.php') or name in ex)
 if name in ex or name.lower().endswith(('.zip','.rar','.7z','.tar.gz')):continue
 rows.append([name,digest,files[name].stat().st_size])
assert len(rows)==409 and hashlib.sha256(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii')).hexdigest()==w
print('HARK_DATE_GEOMETRY_CANDIDATE_PROOF files=413 wire=409 exact=1 production=0')
