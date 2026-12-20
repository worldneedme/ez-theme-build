from pathlib import Path
import hashlib,re,sys
M='aa2f781166878efcb2e5ed341554354ec9fd822cc9f331e69804ffa91ca2698d'
root=Path(sys.argv[1])
manifest=Path(sys.argv[2]).read_bytes()
def sha(b): return hashlib.sha256(b).hexdigest()
assert sha(manifest)==M
expected={}
for line in manifest.decode().splitlines():
    m=re.fullmatch(r'([a-f0-9]{64})  \./(.+)',line)
    assert m and not any(x in ('','.','..') for x in m[2].split('/')) and m[2] not in expected
    expected[m[2]]=m[1]
assert len(expected)==413
add={'BUILD_RUN_ID','SOURCE_COMMIT','SMOKE_RESULT.txt'} if sys.argv[3]=='stamped' else set()
paths=list(root.rglob('*'))
assert not root.is_symlink() and all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths)
files={p.relative_to(root).as_posix():p for p in paths if p.is_file()}
assert not set(expected)&add and set(files)==set(expected)|add
assert all(sha(files[n].read_bytes())==h for n,h in expected.items())
print('HARK_V2_RELEASE_BYTES result=pass exact_files=413 manifest='+M)
