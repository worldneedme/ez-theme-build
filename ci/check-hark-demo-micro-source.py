"""Exact reviewed private micro source; preserves built seasonal entrypoint."""
import hashlib, pathlib, re, subprocess, sys
from html.parser import HTMLParser
P=pathlib.Path
DEMO_BASE='6218baaf2326050b1d136f911d308fc84d4073e6'
POINTER='seasonal-pointer-20261210-demo-overlap-r7.js'
POINTER_SHA='d0a4dc644a451cd16ea823f7781d57bacfe88042528c80c8b0be3dc97f5947f7'
def need(x):
    if not x: raise ValueError('scope mismatch')
def git(*a):return subprocess.check_output(['git',*a])
def validate(candidate,base,manifest):
    need(re.fullmatch('[a-f0-9]{40}',candidate) and base==DEMO_BASE)
    need(git('rev-list','--parents','-n1','HEAD').decode().strip()==f'{candidate} {base}')
    rows={}
    for line in P(manifest).read_text('ascii').splitlines():
        h,s,n=line.split(' ')
        need(n not in rows and re.fullmatch('[a-f0-9]{64}',h) and s in ('A','M') and re.fullmatch(r'(?:src|public|scripts)/[A-Za-z0-9_./-]+',n) and '..' not in n.split('/'))
        f=P(n); need(f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(P.cwd().resolve()))
        need(git('ls-tree',candidate,'--',n).startswith(b'100644 blob '))
        raw=git('show',f'{candidate}:{n}');need(f.read_bytes()==raw and hashlib.sha256(raw).hexdigest()==h)
        rows[n]=s
    d=git('diff','--name-status','--no-renames','-z',base,candidate).split(bytes([0]))
    need(rows and d[-1]==b'' and len(d)==2*len(rows)+1)
    need({d[i+1].decode():d[i].decode() for i in range(0,len(d)-1,2)}==rows)
class Entrypoint(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found=[]
    def handle_starttag(self,name,attrs):
        need(not (name=='base' and any(k=='href' for k,v in attrs)))
        if name!='script': return
        src=[v for k,v in attrs if k=='src']
        need(len(src)<=1)
        if src and src[0] and 'seasonal-pointer' in src[0].casefold():
            self.found.append(src[0])

def verify_built():
    for name in ('index.html','public/landing01.html','dist/index.html','dist/landing01.html'):
        f=P(name); need(f.is_file() and not f.is_symlink())
        html=Entrypoint(); html.feed(f.read_text(encoding='utf-8')); html.close()
        need(html.found==['./'+POINTER])
    for name in ('public/'+POINTER,'dist/'+POINTER):
        f=P(name); need(f.is_file() and not f.is_symlink() and hashlib.sha256(f.read_bytes()).hexdigest()==POINTER_SHA)

if __name__=='__main__':
    try:
        if sys.argv[1:]==['--built']: verify_built()
        else: validate(*sys.argv[1:])
    except (TypeError, ValueError, KeyError, OSError, subprocess.CalledProcessError):
        sys.exit('DEMO exact scoped source rejected')
