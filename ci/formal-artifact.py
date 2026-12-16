from pathlib import Path,PurePosixPath
from hashlib import sha256
import subprocess,re,sys,shutil,os

def digest(x): return sha256(Path(x).read_bytes()).hexdigest()
def must(ok): 
    if not ok: raise SystemExit("formal artifact validation failed")
def git(*a): return subprocess.check_output(['git',*a])
def git_tree(t):
    items={}
    for row in git('ls-tree','-r','-z',t).split(b'\0'):
        if row:
            m,p=row.split(b'\t',1); items[p]=m
    return items
def scope(sha,base,fp):
    m=Path(fp)
    lines=m.read_text(encoding='ascii').splitlines()
    must(len(lines)==21 and lines[-1]=='scope: 20 intended files; protected paths unchanged')
    paths=set()
    for line in lines[:20]:
        found=re.fullmatch(r'([0-9a-f]{64}) ([A-Za-z0-9_./-]+)',line)
        must(found is not None); h,n=found.groups(); p=Path(n)
        must(not p.is_absolute() and '..' not in p.parts and p.is_file() and not p.is_symlink())
        must(digest(p)==h and n not in paths);paths.add(n)
    utf={n.encode() for n in paths}
    must(set(git('diff','--name-only','--no-renames','-z',base,sha).split(b'\0'))-{b''}==utf)
    b,h=git_tree(base),git_tree(sha)
    must({k:v for k,v in b.items() if k not in utf}=={k:v for k,v in h.items() if k not in utf})
    must(all(h.get(f,b'').startswith(b'100644 blob ') for f in utf))

def allowed(n):
    p=PurePosixPath(n)
    must(not p.is_absolute() and re.fullmatch(r'[A-Za-z0-9_./-]+',n) and not any(i.startswith('.') for i in p.parts))
    if p.parts[0] in ('theme','Wxqq123') or n=='SMOKE_RESULT.txt': return False
    must(p.name!='sup.json' and p.suffix.lower() not in ('.php','.phtml','.phar','.cgi','.sh','.pem','.key'))
    if len(p.parts)==1:
        must(n in {'index.html','landing01.html','seasonal-pointer.js','seasonal-pointer.css','favicon.ico','favicon-32x32.png','apple-touch-icon.png'})
        return True
    if n=='public/sw.jpg': return True
    must(p.parts[0] in {'static','images','css','anniversary'} and p.suffix.lower() in {'.css','.js','.json','.mjs','.png','.jpg','.jpeg','.gif','.webp','.ico','.svg','.mp4','.webm','.avif','.woff','.woff2','.ttf','.otf'})
    return True

def package(dst,sha,base,manifest,scope_path):
    root=Path('dist');out=Path(dst); staged=out/'dist'; staged.mkdir(exist_ok=False)
    picked=[]
    for f in sorted(root.rglob('*')):
        must(not f.is_symlink() and (f.is_dir() or f.is_file()))
        if f.is_file():
            n=f.relative_to(root).as_posix()
            if allowed(n):
                dest=staged/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest);picked.append(n)
    must((staged/'index.html').is_file() and (staged/'seasonal-pointer.js').is_file())
    (out/'filelist.txt').write_text(''.join(n+'\n' for n in picked),encoding='ascii')
    (out/'FILE_SHA256SUMS').write_text(''.join(f'{digest(staged/n)}  {n}\n' for n in picked),encoding='ascii')
    shutil.copyfile(root/'SMOKE_RESULT.txt',out/'SMOKE_RESULT.txt')
    shutil.copyfile(scope_path,out/'FEATURE_SCOPE.sha256')
    (out/'INFO.txt').write_text(f'source_commit={sha}\nbase_commit={base}\nrun={os.environ["GITHUB_RUN_ID"]}\ncontrol={os.environ["GITHUB_SHA"]}\nmanifest_sha256={manifest}\nfiles={len(picked)}\n',encoding='ascii')
    print('STATIC_ALLOWLIST_OK',len(picked))

if sys.argv[1]=='scope': scope(*sys.argv[2:])
elif sys.argv[1]=='package': package(*sys.argv[2:])
else: raise SystemExit(2)
