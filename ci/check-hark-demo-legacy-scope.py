"""Private, fail-closed DEMO source scope. No file uploads or repo writes."""
import hashlib, pathlib, re, subprocess, sys
from html.parser import HTMLParser
P=pathlib.Path
DEMO_BASE='9fa4b3e7ec3e6f966de6c5baeed5b8e66d426c4e'
POINTER='seasonal-pointer-20261210-demo-overlap.js'
POINTER_SHA='873ff30b3184765456e12ba009658ff4e618c4a4da1014558f014ed648a6cadc'
PATHS={
    'index.html':'M',
    'public/landing01.html':'M',
    'public/'+POINTER:'A',
    'src/components/common/WinterCardSnow.vue':'M',
    'src/views/dashboard/Dashboard.vue':'M',
    'src/views/dashboard/noticeTactileRelease.js':'M',
}
FOOTER='scope: six intended legacy popup, calendar and retained tactile-release protection paths from the exact working Hark DEMO; all other source unchanged'
def need(x):
    if not x: raise ValueError('DEMO exact scoped source rejected')
def git(*a): return subprocess.check_output(['git',*a])
def tree(c):
    return {p:b for row in git('ls-tree','-r','-z',c).split(b'\0') if row
            for b,p in (row.split(b'\t',1),)}
def validate(candidate,base,manifest):
    need(re.fullmatch(r'[0-9a-f]{40}',candidate) and base==DEMO_BASE and candidate!=base)
    need(git('rev-list','--parents','-n1','HEAD').decode().strip()==f'{candidate} {base}')
    need(candidate!='95d8a0b5ef6845e70f0be57e20170def932135b4')
    changes=git('diff','--name-status','--no-renames','-z',base,candidate).split(b'\0')
    need(changes[-1]==b'' and len(changes)==2*len(PATHS)+1)
    need({changes[i+1].decode():changes[i].decode() for i in range(0,len(changes)-1,2)}==PATHS)
    a,b=tree(base),tree(candidate)
    allowed={n.encode() for n in PATHS}
    need({k:v for k,v in a.items() if k not in allowed}=={k:v for k,v in b.items() if k not in allowed})
    rows=[]
    for n in sorted(PATHS):
        file=P(n)
        need(file.is_file() and not file.is_symlink() and file.resolve().is_relative_to(P.cwd().resolve())
             and b[n.encode()].startswith(b'100644 blob '))
        raw=git('show',f'{candidate}:{n}')
        if n.endswith('/noticeTactileRelease.js'):
            need(hashlib.sha256(raw).hexdigest()=='ea1ef71345dd9c1261c58a9b60c4a522e91fafa3f13d20f9d960f5fcfb8eb080')
        need(file.read_bytes()==raw)
        rows.append(hashlib.sha256(raw).hexdigest()+'  '+n)
    expected=('\n'.join(rows+[FOOTER])+'\n').encode('ascii')
    m=P(manifest)
    need(m.is_file() and not m.is_symlink() and m.read_bytes()==expected)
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
