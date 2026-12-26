from pathlib import Path
import hashlib,re,sys,collections,json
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
assert sys.argv[3] in ('plain','stamped')
assert len(sys.argv)==4 or (len(sys.argv)==5 and sys.argv[4]=='--wire')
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
assert actual["index.html"]=="b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb"
assert actual[patch]=='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c'
changed={'landing01.html':'36169506449312ac94932d0c923bfe4c24768c850dd9ab5c84def0038d9977f8','seasonal-pointer-20261210-demo-overlap-r7.js':'1a952acc5f2ab978e40bdd9f829bf92a4e6d8cdc27e6bbe621bf0afd2d8d58fe'}
assert all(actual.get(n)==sha for n,sha in changed.items())
assert all(actual.get(n)==s for n,s in expected.items() if key(n)[0]=='stable' and n not in ({patch,'index.html'}|set(changed)))
manifest=sha(''.join(digest+'  ./'+name+'\n' for name,digest in sorted(actual.items())).encode())
assert manifest=='1c422f0114524765e31baae47a585d662b00dbf7c12407bac908b88599fe46cd'
exclude={'theme/Wxqq123/password.php','Wxqq123/pass.php'}
archives=('.zip','.rar','.7z','.tar.gz')
rows=[]
for path in sorted(files.values()):
    rel=path.relative_to(root).as_posix()
    bn=path.name.lower()
    assert bn!='.env' and not bn.startswith('.env.')
    assert not bn.endswith('.php') or rel in exclude
    if rel in add or rel in exclude or rel.lower().endswith(archives):continue
    rows.append([rel,actual[rel],path.stat().st_size])
assert len(rows)==409
wire=sha(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))
assert wire=='eaf0cb4d1b7e5297e7bc80dcef561add204d67f20a9f1eb8ef166c2ee31fec70'
if len(sys.argv)==5: print(wire)
else: print('HARK_SCREEN_EDGE_RELEASE_BYTES result=pass exact_files=413 manifest='+manifest+' wire_files=409 wire='+wire)

