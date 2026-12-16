"""Validate the R5 overlap-only delta and the cumulative signed R2 feature scope."""
from pathlib import Path
from hashlib import sha256
import sys, subprocess, re

R2='dc2afb5f93ec94f0f57d5f957466118fb89b5b21'
R4='33dccc6bd6c55b4dd996a0e025884969e78b9f1f'
DASH='src/views/dashboard/Dashboard.vue'
# Narrow draft assumption; if another product file is truly required, pin a new
# exact contract approved after testing, not a permissive runtime option.
DELTA={DASH:'M'}
SCOPE={
    'index.html':'M',
    'public/landing01.html':'M',
    'public/seasonal-pointer-20261210-r4.js':'A',
    'src/components/common/WinterCardSnow.vue':'M',
    DASH:'M',
}
FOOTER='scope: R5 overlap-only delta from R4; cumulative 5 intended theme files relative to R2; protected paths unchanged'

def need(condition):
    if not condition:
        raise ValueError('R5 exact source scope rejected')

def git(*args):
    return subprocess.check_output(['git',*args])

def changes(base,head):
    data=git('diff','--name-status','--no-renames','-z',base,head).split(b'\0')
    need(data[-1]==b'' and len(data)%2==1)
    return {data[i+1].decode('ascii'):data[i].decode('ascii') for i in range(0,len(data)-1,2)}

def tree(ref):
    return {p:m for row in git('ls-tree','-r','-z',ref).split(b'\0') if row
            for m,p in [row.split(b'\t',1)]}

def verify(candidate,r4,r2,manifest):
    need(r4==R4 and r2==R2 and re.fullmatch('[0-9a-f]{40}',candidate))
    need(git('rev-list','--parents','-n1',candidate).decode().strip()==f'{candidate} {r4}')
    need(git('rev-list','--parents','-n1',r4).decode().strip()==f'{r4} {r2}')
    need(changes(r4,candidate)==DELTA and changes(r2,candidate)==SCOPE)
    current=tree(candidate)
    for ref, allow in ((r4,DELTA),(r2,SCOPE)):
        keys={k.encode() for k in allow}
        need({n:b for n,b in tree(ref).items() if n not in keys}==
             {n:b for n,b in current.items() if n not in keys})
    rows=[]
    for n in sorted(SCOPE):
        p=Path(n); tracked=git('show',f'{candidate}:{n}')
        need(current.get(n.encode(),b'').startswith(b'100644 blob '))
        need(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(Path.cwd().resolve())
             and p.read_bytes()==tracked)
        rows.append(f'{sha256(tracked).hexdigest()} {n}')
    expected=('\n'.join(rows+[FOOTER])+'\n').encode('ascii')
    f=Path(manifest)
    need(f.is_file() and not f.is_symlink() and f.read_bytes()==expected)

if __name__=='__main__':
    try:
        verify(*sys.argv[1:])
    except (OSError,TypeError,ValueError,subprocess.CalledProcessError):
        sys.exit('R5 exact source scope rejected')
