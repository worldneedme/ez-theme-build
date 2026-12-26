from pathlib import Path
import hashlib,json,sys,re,shutil
runner,w=map(Path,sys.argv[1:])
def sha(b):return hashlib.sha256(b).hexdigest()
for name,expected in [('shop-period-before','09dfd7c9a4bcfb95fb2773d6f25efc824cdd86d5ec3d001b5d4b9216b2802d2a'),('snow-period-before','ed5576d6c983412ca52341160b3f709f4ab93e7160e96380aa9807f5e0e47fb3')]:
 src=runner/name;dest=runner/('hark-oci-wire-'+name)
 assert src.is_dir() and not src.is_symlink() and not dest.exists()
 rows=[];dest.mkdir(mode=0o700)
 files=sorted(p for p in src.rglob('*') if p.is_file())
 assert len(files)==413 and all(not p.is_symlink() for p in src.rglob('*'))
 for p in files:
  rel=p.relative_to(src).as_posix()
  assert not p.name.startswith('.env')
  if rel in ('theme/Wxqq123/password.php','Wxqq123/pass.php') or rel.lower().endswith(('.zip','.rar','.7z','.tar.gz')):continue
  assert not rel.lower().endswith('.php')
  data=p.read_bytes();rows.append([rel,sha(data),len(data)])
  q=dest/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data)
 assert len(rows)==409 and sha(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==expected
 print('HARK_OCI_WIRE_HISTORY scope='+name+' files=409 sha='+expected+' excluded_private=1')
