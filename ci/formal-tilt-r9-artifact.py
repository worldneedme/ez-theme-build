from pathlib import Path,PurePosixPath
from hashlib import sha256
import subprocess,re,sys,shutil,os
from html.parser import HTMLParser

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
R2='dc2afb5f93ec94f0f57d5f957466118fb89b5b21'
POINTER='seasonal-pointer-20261210-sg-tilt-r9.js'
OLD='seasonal-pointer.js'
SCOPE={'index.html':'M','public/landing01.html':'M','public/'+POINTER:'A','src/components/common/WinterCardSnow.vue':'M','src/views/dashboard/Dashboard.vue':'M','src/views/dashboard/noticeTactileRelease.js':'M','src/views/layout/MainBoard.vue':'M'}
FOOTER='scope: 7 intended files relative to accepted Singapore R2; protected paths unchanged'
ROOT={'index.html','landing01.html',OLD,POINTER,'seasonal-pointer.css','favicon.ico','favicon-32x32.png','apple-touch-icon.png'}
class EntryScripts(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True); self.sources=[]
    def handle_starttag(self,t,attrs):
        if t=='script':
            ss=[v for k,v in attrs if k=='src']
            must(len(ss)<=1)
            if ss:self.sources.append(ss[0])
def html_guard(public, dist):
    for f in (Path('index.html'),Path(public)/'landing01.html',Path(dist)/'index.html',Path(dist)/'landing01.html'):
        must(f.is_file() and not f.is_symlink())
        p=EntryScripts();p.feed(f.read_text(encoding='utf-8'));p.close()
        found=[s for s in p.sources if s and 'seasonal-pointer' in s]
        must(found==['./'+POINTER])
def manifest_rows(sha,base):
    must(base==R2 and re.fullmatch(r'[0-9a-f]{40}',sha))
    must(git('rev-list','--parents','-n1',sha).decode().strip()==f'{sha} {base}')
    tokens=git('diff','--name-status','--no-renames','-z',base,sha).split(b'\0')
    must(len(tokens)==2*len(SCOPE)+1 and tokens[-1]==b'')
    names={tokens[i+1].decode():tokens[i].decode() for i in range(0,len(tokens)-1,2)}
    must(names==SCOPE)
    paths={n.encode() for n in SCOPE};b,h=git_tree(base),git_tree(sha)
    must({k:v for k,v in b.items() if k not in paths}=={k:v for k,v in h.items() if k not in paths})
    must(all(h.get(p,b'').startswith(b'100644 blob ') for p in paths))
    must(b.get(('public/'+OLD).encode())==h.get(('public/'+OLD).encode()) and h.get(('public/'+OLD).encode()) is not None)
    rows=[]
    for n in sorted(SCOPE):
        raw=git('show',f'{sha}:{n}')
        rows.append(f'{sha256(raw).hexdigest()} {n}')
    return ('\n'.join(rows+[FOOTER])+'\n').encode('ascii')
def scope(sha,base,fp):
    m=Path(fp)
    must(m.is_file() and not m.is_symlink() and m.read_bytes()==manifest_rows(sha,base))
    for line in m.read_text(encoding='ascii').splitlines()[:-1]:
        h,n=line.split(' ',1);p=Path(n)
        must(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(Path.cwd().resolve()) and digest(p)==h)
def allowed(n):
    p=PurePosixPath(n)
    must(not p.is_absolute() and re.fullmatch(r'[A-Za-z0-9_./-]+',n) and not any(i.startswith('.') for i in p.parts))
    if p.parts[0] in ('theme','Wxqq123') or n=='SMOKE_RESULT.txt': return False
    must(p.name!='sup.json' and p.suffix.lower() not in ('.php','.phtml','.phar','.cgi','.sh','.pem','.key'))
    if len(p.parts)==1:
        must(n in ROOT)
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
    must({'index.html','landing01.html',OLD,POINTER,'seasonal-pointer.css'}<=set(picked))
    html_guard('public',staged)
    for name in (OLD,POINTER,'seasonal-pointer.css'):
        must(digest(staged/name)==digest(Path('public')/name))
    (out/'filelist.txt').write_text(''.join(n+'\n' for n in picked),encoding='ascii')
    (out/'FILE_SHA256SUMS').write_text(''.join(f'{digest(staged/n)}  {n}\n' for n in picked),encoding='ascii')
    shutil.copyfile(root/'SMOKE_RESULT.txt',out/'SMOKE_RESULT.txt')
    shutil.copyfile(scope_path,out/'FEATURE_SCOPE.sha256')
    (out/'INFO.txt').write_text(f'source_commit={sha}\nbase_commit={base}\nrun={os.environ["GITHUB_RUN_ID"]}\ncontrol={os.environ["GITHUB_SHA"]}\nmanifest_sha256={manifest}\nfiles={len(picked)}\n',encoding='ascii')
    print('STATIC_ALLOWLIST_OK',len(picked))

if __name__=='__main__':
    if sys.argv[1]=='scope': scope(*sys.argv[2:])
    elif sys.argv[1]=='package': package(*sys.argv[2:])
    elif sys.argv[1]=='html': html_guard(*sys.argv[2:])
    else: raise SystemExit(2)
