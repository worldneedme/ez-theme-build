import hashlib,json,re,subprocess,sys
from pathlib import Path
srcfile,pinfile=map(Path,sys.argv[1:])
def git(*args):
    return subprocess.check_output(['git','-C',srcfile,*args])
def digest(b):
    return hashlib.sha256(b).hexdigest()
pin=json.loads(pinfile.read_bytes())
before=pin['parent']; after=pin['candidate']
assert before=='edce17b3f47c90520374f8aff574c27da4b962ac'
assert re.fullmatch('[a-f0-9]{40}',after) and before!=after
middle=pin['intermediate']
assert middle=='ba16c4c0503a5a67134342623399bc721a3fedac'
static_base=pin['static_base']
assert static_base=='865868ee6b37f1ce7fbc1dc69c589c55feaa81de'
assert git('rev-list','--parents','-1','HEAD').decode().strip()==f'{after} {static_base}'
assert git('rev-list','--parents','-1',static_base).decode().strip()==f'{static_base} {middle}'
assert git('diff-tree','--no-commit-id','--name-status','--no-renames','-r',static_base,after).decode().strip()=='M\tsrc/assets/styles/components/_winter-snow.scss'
assert digest(git('show',f'{static_base}:src/assets/styles/components/_winter-snow.scss'))=='75d8dabc7e28a532642166e07055603a3096933e02d800065fbfdb40397ee71c'
assert git('rev-list','--parents','-1',middle).decode().strip()==f'{middle} {before}'
assert not git('status','--porcelain=v1','--untracked-files=all')
rows=git('diff-tree','--no-commit-id','--raw','--no-abbrev','--no-renames','-r','-z',before,after).split(b'\x00')
assert rows[-1]==b'' and len(rows[:-1])==2*len(pin['paths'])
seen=set()
for meta,pathbytes in zip(rows[:-1:2],rows[1:-1:2]):
    path=pathbytes.decode('utf-8')
    mode0,mode1,blob0,blob1,status=meta.decode().split()
    assert (mode0,mode1,status) in ((':100644','100644','M'),(':000000','100644','A'))
    assert path not in seen and path.startswith('src/') and not Path(path).is_absolute() and '..' not in Path(path).parts
    seen.add(path)
    expected=pin['paths'][path]
    assert (blob0,blob1)==(expected['before_git_blob'],expected['after_git_blob'])
    assert status==expected['status']
    prev=git('show',f'{before}:{path}') if status=='M' else b''
    curr=git('show',f'{after}:{path}')
    assert (srcfile/path).read_bytes()==curr
    assert (digest(prev),digest(curr))==(expected['before_sha256'],expected['after_sha256'])
assert seen==set(pin['paths'])
for fixed in ('public/css/hark-ios-fade.css','index.html','.env.production','src/config/index.js','theme','server-only','vite.config.js','package.json','package-lock.json','.github'):
    assert git('rev-parse',f'{before}:{fixed}')==git('rev-parse',f'{after}:{fixed}')
assert digest((srcfile/'public/css/hark-ios-fade.css').read_bytes())=='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c'
print(f'HARK_UI_SOURCE scope=verified paths={len(seen)}')
