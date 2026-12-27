import os,json
from pathlib import Path
d=Path(os.environ['RUNNER_TEMP'])/('hark-local-foreign-ab-'+os.environ['GITHUB_RUN_ID']);assert d.is_dir() and not d.is_symlink()
rows={}
keys={'arm','complete','foreign','google_public','autofill_requests','network_time_requests','linked_autofill_only','linked_network_time_only','linked_ambiguous','linked_unannotated','local_modes','upstream','oidc','product_acceptance'}
for arm in ('A','B'):
 p=d/(arm+'.json')
 if not p.exists():continue
 assert p.is_file() and not p.is_symlink() and p.stat().st_size<=2048 and p.stat().st_mode&0o777==0o600
 q=json.loads(p.read_text());assert set(q)==keys and q['arm']==arm and type(q['complete']) is bool and all(type(q[k]) is int and q[k]>=0 for k in keys-{'arm','complete'}) and q['upstream']==q['oidc']==q['product_acceptance']==0
 rows[arm]=q
complete=len(rows)==2 and all(x['complete'] and x['local_modes']==4 for x in rows.values())
a,b=rows.get('A',{}),rows.get('B',{})
baseline=complete and a['google_public']>0 and a['autofill_requests']>0
outcome='unresolved_incomplete' if not complete else 'unresolved_baseline_nonreproduction' if not baseline else 'autofill_requests_suppressed' if b['autofill_requests']==0 else 'autofill_requests_still_observed'
# A complete dependency path links observations, not a proof that every refusal is the same request.
print('HARK_LOCAL_FOREIGN_AB_COMPARISON '+json.dumps({'complete':bool(complete),'baseline_reproduced':bool(baseline),'outcome':outcome,'A':a,'B':b,'residual_foreign':b.get('foreign'),'production':0,'oidc':0,'upstream':0,'product_acceptance':0,'raw_export':0},separators=(',',':')))
assert complete
