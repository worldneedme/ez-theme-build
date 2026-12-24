import hashlib,json,os,sys
from pathlib import Path
mode,root,manifest,count,allowed=sys.argv[1:]
root,manifest=Path(root),Path(manifest);count=int(count);allowed=set(allowed.split(','))
runner=Path(os.environ['RUNNER_TEMP']).resolve()
assert root.parent.resolve()==runner and manifest.parent.resolve()==runner and root.is_dir() and not root.is_symlink()
entries=list(root.iterdir())
assert len(entries)==count and all(x.is_file() and not x.is_symlink() and x.suffix[1:] in allowed and 0<x.stat().st_size<=8388608 for x in entries)
result=[[x.name,x.stat().st_size,hashlib.file_digest(x.open('rb'),'sha256').hexdigest()] for x in sorted(entries,key=lambda x:x.name)]
encoded=json.dumps(result,ensure_ascii=True,separators=(',',':')).encode()
if mode=='snapshot':
 assert not manifest.exists() and not manifest.is_symlink()
 manifest.write_bytes(encoded)
elif mode=='verify':
 assert manifest.is_file() and not manifest.is_symlink() and manifest.read_bytes()==encoded
else: raise ValueError(mode)
print('HARK_ARTIFACT_EVIDENCE mode='+mode+' count='+str(count)+' tree_sha256='+hashlib.sha256(encoded).hexdigest())
