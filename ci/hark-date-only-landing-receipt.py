from pathlib import Path
import json,sys
p=Path(sys.argv[1]);e=sys.argv[2]
assert e in ('chromium','webkit') and p.is_file() and not p.is_symlink() and p.stat().st_size<8*1024*1024
prefix='HARK_DATE_NATURAL_LANDING '
rows=[json.loads(s[len(prefix):]) for s in p.read_text().splitlines() if s.startswith(prefix)]
expected=[('2026-12-09',False),('2026-12-10',True),('2026-12-26',True),('2026-12-27',True),('2026-12-30',True),('2026-12-31',False),('2027-01-01',False)]
assert rows==[dict(engine=e,day=d,active=a,modalOpened=True,versioned=True,sameBytes=True) for d,a in expected]
for row in rows: print(prefix+json.dumps(row,separators=(',',':')))
print('HARK_DATE_LANDING_RECEIPT engine='+e+' natural_cases=7 query_version_exact=1 modal_native=1')
