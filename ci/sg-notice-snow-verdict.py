import os,sys,base64,json,re,hashlib
from pathlib import Path
e=os.environ
suites=('notice','snow','grid','chromium-classic','webkit-classic','chromium-width','webkit-width','chromium-ui','webkit-ui')
assert re.fullmatch('[0-9a-f]{64}',e['ACCEPTED_MANIFEST']) and re.fullmatch('[0-9a-f]{64}',e['ACCEPTED_INDEX'])
result=[]
for s in suites:
 n=s.replace('-','_').upper()
 assert e['M_'+n]==e['ACCEPTED_MANIFEST'] and e['I_'+n]==e['ACCEPTED_INDEX']
 b=base64.b64decode(e['P_'+n],validate=True);assert len(b)<262144
 r=json.loads(b)
 assert r['source']==e['SG_SOURCE'] and r['manifest']==e['ACCEPTED_MANIFEST'] and r['index']==e['ACCEPTED_INDEX']
 assert r['suite']==s and r['production']==0 and r['run']==int(e['GITHUB_RUN_ID']) and r['attempt']==1 and r['trigger']==e['GITHUB_SHA']
 result.append(r)
 print('HARK_SG_PRODUCT_MATRIX suite='+s+' exact_bytes=1 receipt_sha256='+hashlib.sha256(b).hexdigest())
p=Path(e['RUNNER_TEMP'])
(p/'sg-grid-receipt.json').write_text(json.dumps(result[2]['receipt'],separators=(',',':'))+'\n')
(p/'sg-product-gates.json').write_text(json.dumps({'suites':result,'production':0,'same_bytes':1},separators=(',',':'))+'\n')
print('HARK_SG_PRODUCT_VERDICT suites=9 manifest='+e['ACCEPTED_MANIFEST']+' index='+e['ACCEPTED_INDEX']+' same_bytes=1 production=0')
