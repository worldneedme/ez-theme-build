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
assert actual["index.html"]=="df81d449137c8f278a86cf5146a3dad576707a3aa10839a085bf1215a05dfeda"
assert actual[patch]=='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c'
assert all(actual.get(n)==s for n,s in expected.items() if key(n)[0]=='stable' and n not in {patch,'index.html'})
manifest=sha(''.join(digest+'  ./'+name+'\n' for name,digest in sorted(actual.items())).encode())
assert manifest=='f074ddcc9a5d2c2117f4251c9a2f24429acdff5f26a8d77080e5f2e7920db0ca'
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
assert wire=='ed5576d6c983412ca52341160b3f709f4ab93e7160e96380aa9807f5e0e47fb3'
if len(sys.argv)==5: print(wire)
else: print('HARK_SCREEN_EDGE_RELEASE_BYTES result=pass exact_files=413 manifest='+manifest+' wire_files=409 wire='+wire)

