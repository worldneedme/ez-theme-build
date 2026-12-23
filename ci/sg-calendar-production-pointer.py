#!/usr/bin/env python3
import hashlib,sys
from pathlib import Path
p=Path(sys.argv[1])
data=p.read_bytes()
assert hashlib.sha256(data).hexdigest()=='5acca8013b13704feeaf890daef7e0f14d26449e1434ddab6061f762ae8ce8df'
old=b'seasonal-pointer-20261210-demo-overlap-r7.js'
new=b'seasonal-pointer-20261210-sg-tilt-r9.js'
assert data.count(old)==2 and data.count(new)==0
data=data.replace(old,new)
assert hashlib.sha256(data).hexdigest()=='62a110954106e00db295ddecb331720b75216b18c5e0262bc6d8fdf755bb56af'
p.write_bytes(data)
