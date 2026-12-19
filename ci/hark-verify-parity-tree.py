import hashlib, os, re, sys, tarfile
from pathlib import Path, PurePosixPath
ARCHIVE = '650f712e33f55661190814d2ca08b025d476f6995d87e22a9404097474e506fc'
MANIFEST = 'aa2f781166878efcb2e5ed341554354ec9fd822cc9f331e69804ffa91ca2698d'
INDEX = 'eff3bf773fb0c5e174036fe75c6161ab4947c757231bd51994f7d9d9b4a7c3b7'
def require(ok, code):
    if not ok: raise ValueError(code)
def digest(p):
    require(p.is_file() and not p.is_symlink(), 'file')
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()
def normalize(s):
    if s.startswith('./'): s=s[2:]
    p=PurePosixPath(s)
    require(s and s==p.as_posix() and not p.is_absolute() and all(x not in ('..','.git') for x in p.parts)
            and not any(ord(c)<32 or ord(c)==127 or c=='\\' for c in s), 'path')
    return s
def verify(base,out):
    archive, manifest=base/'v2-dist-offline.tar.gz',base/'FILE_SHA256SUMS'
    require(archive.stat().st_size==65543384 and digest(archive)==ARCHIVE, 'archive')
    require(manifest.stat().st_size<=130000 and digest(manifest)==MANIFEST, 'manifest')
    expected={}
    for line in manifest.read_text(encoding='utf-8').splitlines():
        m=re.fullmatch(r'([a-f0-9]{64})  (\./.+)',line)
        require(m is not None, 'entry')
        s=normalize(m[2])
        require(s not in expected, 'duplicate')
        expected[s]=m[1]
    require(len(expected)==413 and expected.get('index.html')==INDEX, 'index')
    require(not out.exists(), 'destination')
    out.mkdir(mode=0o700,parents=False)
    seen=set()
    total=0
    with tarfile.open(archive,mode='r|gz') as f:
        for x in f:
            s=normalize(x.name)
            total+=x.size
            require(x.isfile() and x.type==tarfile.REGTYPE and s in expected and s not in seen and total<=88000000,'member')
            output=out/s; output.parent.mkdir(exist_ok=True,parents=True,mode=0o700)
            h=hashlib.sha256()
            with f.extractfile(x) as src, output.open('xb') as dest:
                while data:=src.read(262144):
                    h.update(data)
                    dest.write(data)
            require(h.hexdigest()==expected[s], 'filehash')
            seen.add(s)
    require(seen==set(expected), 'coverage')
if __name__=='__main__':
    os.umask(0o077)
    try: verify(Path(sys.argv[1]),Path(sys.argv[2]))
    except (ValueError,OSError,tarfile.TarError,IndexError):
        print('HARK_PARITY_DIST result=fail'); sys.exit(1)
    print('HARK_PARITY_DIST result=pass files=413')
