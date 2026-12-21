import hashlib,json,subprocess,sys
from pathlib import Path
source,pin=map(Path,sys.argv[1:])
def git(*args): return subprocess.check_output(['git','-C',source,*args])
d=json.loads(pin.read_bytes()); before=d['expected_parent']; after=d['candidate']
assert git('rev-list','--parents','-1','HEAD').decode().strip()==f'{after} {before}'
assert not git('status','--porcelain=v1','--untracked-files=all')
delta=git('diff-tree','--no-commit-id','--raw','--no-abbrev','--no-renames','-r',before,after).decode().splitlines()
assert len(delta)==len(d['paths'])==9
seen=set()
for row in delta:
 header,p=row.split('\t')
 mode0,mode1,blob0,blob1,status=header.split()
 assert (mode0,mode1,status)==(':100644','100644','M') and p not in seen
 seen.add(p); pins=d['paths'][p]
 assert (blob0,blob1)==(pins['before_git_blob'],pins['after_git_blob'])
 b=(source/p).read_bytes()
 assert hashlib.sha256(git('show',f'{before}:{p}')).hexdigest()==pins['before_sha256']
 assert b==git('show',f'{after}:{p}') and hashlib.sha256(b).hexdigest()==pins['after_sha256']
assert seen==set(d['paths'])
