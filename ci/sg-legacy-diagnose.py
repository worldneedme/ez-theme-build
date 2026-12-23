#!/usr/bin/env python3
"""Project only fixed error categories and safe known fixture line numbers."""
import sys,re
from pathlib import Path
p=Path(sys.argv[1]);stage=sys.argv[2]
names={'sg-notices':'sg-prod-notice-verified.cjs','faq':'smoke-faq-masonry.cjs','particles':'smoke-hark-particle-theme.cjs','calendar':'smoke-hark-sg-tilt-r9-more-calendar.cjs','notices-chromium':'smoke-hark-sg-tilt-r9-real-notices.cjs','notices-webkit':'smoke-hark-sg-tilt-r9-real-notices.cjs','winter-composition':'smoke-hark-winter-composition-pose.cjs'}
assert stage in names
with p.open('rb') as f:
    start=f.read(1048576)
    f.seek(max(0,p.stat().st_size-1048576))
    data=(start+b'\n'+f.read(1048576)).decode('utf-8','replace')
categories=['ENOENT','MODULE_NOT_FOUND','EACCES','EROFS','ERR_ASSERTION','AssertionError','TimeoutError','SyntaxError','TypeError','TargetClosedError']
hits=[x for x in categories if x in data]
positions=sorted(set(re.findall(re.escape(names[stage])+r':([1-9][0-9]{0,4}):([1-9][0-9]{0,3})',data)))[:8]
print('HARK_SG_LEGACY_DIAG stage='+stage+' kinds='+(','.join(hits) or 'unclassified')+' lines='+(','.join(a+':'+b for a,b in positions) or 'none'))
