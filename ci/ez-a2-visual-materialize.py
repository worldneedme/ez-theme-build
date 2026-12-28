import sys
from pathlib import Path
doc,suffix,out=map(Path,sys.argv[1:])
s=doc.read_text();a="const selectedEngine=process.env.HARK_DOC_ENGINE;"
assert s.count(a)==1
s=s.split(a)[0]
assert not out.exists()
out.write_text(s+'\n'+suffix.read_text())
