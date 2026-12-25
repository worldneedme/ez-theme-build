import sys,os,json,hashlib,base64,re
from pathlib import Path
suite,out=sys.argv[1:]
p=Path(out)
k={}
for line in p.read_text().splitlines():
 n,v=line.split('=',1);assert n not in k;k[n]=v
for n in ('manifest','index','baseline_manifest','baseline_index'):assert re.fullmatch('[a-f0-9]{64}',k[n])
assert k['baseline_manifest']=='23064e88283ba73dd576324d008de01c45a196a66e5f9cd15cb1ab287c286a5f'
assert k['baseline_index']=='000ff4c7c70220e87338210c6c6c58e37086a8f02fe7afe1300ee7d2248f0231'
s={'source':'2afa1e2e92ea78de552cabcb848e5b036c9f4680','manifest':k['manifest'],'index':k['index'],'suite':suite,'production':0,'run':int(os.environ['GITHUB_RUN_ID']),'attempt':int(os.environ['GITHUB_RUN_ATTEMPT']),'trigger':os.environ['GITHUB_SHA']}
assert s['attempt']==1
if suite in ('notice','snow','grid'):
 names={'notice':'hark-notice-ink-evidence','snow':'hark-snow-b-evidence','grid':'hark-shop-period-evidence'}
 f=Path(os.environ['RUNNER_TEMP'])/names[suite]/'receipt.json'
 assert not f.is_symlink() and f.stat().st_size<=262144
 r=json.loads(f.read_text())
 assert r['synthetic'] is True and r['production'] is False and r['deployed'] is False
 assert len(r['rows'])=={'notice':8,'snow':12,'grid':20}[suite]
 if suite!='snow':assert r['source']==s['source']
 if suite=='grid':assert r['layoutGrid']=='3+3' and r['screenshots']==24
 if suite=='notice':assert r['screenshots']==24
 if suite=='snow':assert len(r['dates'])==8 and len(r['gifEncodes'])==8
 s['receipt']=r
else:
 r=json.loads(k['proof'])
 assert r['source']==s['source'] and r['run']==s['run'] and r['attempt']==1 and r['sha']==s['trigger']
 assert r['engine']==suite.split('-')[0] and r['index']==s['index'] and r['build_manifest']==s['manifest']
 s['receipt']=r
blob=json.dumps(s,separators=(',',':'),ensure_ascii=True).encode()
assert len(blob)<262144
with p.open('a') as f:f.write('safe_proof='+base64.b64encode(blob).decode()+'\n')
print('HARK_SG_PRODUCT_PROOF suite='+suite+' manifest='+s['manifest']+' index='+s['index']+' receipt_sha256='+hashlib.sha256(blob).hexdigest())
