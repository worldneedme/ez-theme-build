from pathlib import Path
import hashlib,re,sys,collections
baseline='aa2f781166878efcb2e5ed341554354ec9fd822cc9f331e69804ffa91ca2698d'
root=Path(sys.argv[1]); manifest=Path(sys.argv[2]).read_bytes()
def sha(b): return hashlib.sha256(b).hexdigest()
assert sha(manifest)==baseline
expected={}
for line in manifest.decode().splitlines():
    match=re.fullmatch(r'([a-f0-9]{64})  \./(.+)',line)
    assert match and not any(x in ('','.','..') for x in match[2].split('/')) and match[2] not in expected
    expected[match[2]]=match[1]
assert len(expected)==413
add={'BUILD_RUN_ID','SOURCE_COMMIT','SMOKE_RESULT.txt'} if sys.argv[3]=='stamped' else set()
paths=list(root.rglob('*'))
assert not root.is_symlink() and all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths)
files={p.relative_to(root).as_posix():p for p in paths if p.is_file()}
assert add.issubset(files) and not any(k in expected for k in add)
actual={k:sha(f.read_bytes()) for k,f in files.items() if k not in add}
p=re.compile(r'(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)')
def key(n):
    m=p.fullmatch(n)
    return ('compiled',m[1],m[2]) if m else ('stable',n)
assert collections.Counter(key(k) for k in actual)==collections.Counter(key(k) for k in expected)
patch='css/hark-ios-fade.css'
assert actual[patch]=='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c'
assert all(actual.get(n)==s for n,s in expected.items() if key(n)[0]=='stable' and n not in {patch,'index.html'})
manifest=sha(''.join(digest+'  ./'+name+'\n' for name,digest in sorted(actual.items())).encode())
assert manifest=='2d3850bd8b5908fe5a24c8378a190ff058893b46a51affa41b42b56a3f1d38eb'
print('HARK_COMBINED_RELEASE_BYTES result=pass exact_files=413 manifest='+manifest)
