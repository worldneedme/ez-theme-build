import json,re,sys
bad=False;controls=[];isolated=0;mounts=[];flags=[];policies=[];policy_rows=[]
rx=re.compile(rb'[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}')
prefix=b'HARK_CANDIDATE_CONTEXT_PROXY_CONTROL '
expected=set(sys.argv[1].split(','));assert expected and expected<={'chromium','webkit'}
for l in sys.stdin.buffer:
 if rx.search(l):
  bad=True;sys.stdout.buffer.write(b'HARK_CANDIDATE_OUTPUT_REJECTED jwt_like=1\n')
 elif l.startswith(prefix):
  try:
   q=json.loads(l[len(prefix):]);assert set(q)=={'engine','cases','ipv6Sentinel','historicalDirect','crossContextCookie','directCandidate','unknownDenied','tokenUsed','productRead'} and q['engine'] in expected and type(q['ipv6Sentinel']) is bool
   assert all(type(q[k]) is int and q[k]==v for k,v in {'historicalDirect':1,'crossContextCookie':0,'directCandidate':0,'unknownDenied':0,'tokenUsed':0,'productRead':0}.items())
   cases=q['cases'];assert len(cases)==7 and len({(c['family'],c['scheme']) for c in cases})==7 and {(c['family'],c['scheme']) for c in cases}=={(f,s) for f in ('v4','localhost','v6') for s in ('http','https')}|{('foreign','https')}
   assert all(set(c)=={'family','scheme','proxyDenied','direct'} and type(c['proxyDenied']) is int and c['proxyDenied']>=1 and type(c['direct']) is int and c['direct']==0 for c in cases)
   controls.append(q['engine']);sys.stdout.buffer.write(l)
  except (ValueError,TypeError,KeyError,AssertionError):bad=True;sys.stdout.buffer.write(b'HARK_CANDIDATE_PROXY_CONTROL_REJECTED\n')
 elif l.startswith(b'HARK_CANDIDATE_CHROMIUM_'):
  try:
   tag,raw=l.split(b' ',1);x=json.loads(raw)
   if tag==b'HARK_CANDIDATE_CHROMIUM_POLICY_MOUNT':
    assert len(mounts)<2 and x=={'kind':('chromium','cft')[len(mounts)],'mode':444,'bytes':38,'sha256':'efe9bfb50210db68e78c44625c4047f4f23fdf467e7e91a266dfda35e617f0e8','exact':1};mounts.append(x)
   elif tag==b'HARK_CANDIDATE_CHROMIUM_LAUNCH_FLAGS':
    kind=x['kind'];assert kind in ('direct','proxy_control','formal') and x=={'kind':kind,'disableFeaturesCount':1,'disabledFeaturesCount':15,'pwDefaultFeaturesCount':13,'diagnosticFeaturesCount':2,'defaultsExact':True,'preconnectToSearchDisabled':True,'aimEnabledDisabled':True,'networkFlags':True,'obsoleteEchArg':False,'tokenUsed':0};flags.append(kind)
   elif tag==b'HARK_CANDIDATE_CHROMIUM_POLICY':
    assert x['kind'] in ('direct','formal_after') and x=={'kind':x['kind'],'version':'141.0.7390.37','revision':1194,'fullChrome':1,'policyValue':False,'machine':1,'mandatory':1,'platform':1,'ok':1,'productRead':0,'tokenUsed':0};policies.append(x)
   elif tag==b'HARK_CANDIDATE_CHROMIUM_POLICY_ROW':
    assert set(x)=={'kind','tables','normalTables','legacyChromeTables','matchingRows','value','level','scope','source','domSource','domValue','domStatus','issues','visible','extension','pass'} and x['kind'] in ('direct','formal_after')
    assert all(type(x[k]) is int and 0<=x[k]<=10000 for k in ('tables','normalTables','legacyChromeTables','matchingRows'))
    enums={'value':('false','true','unset','other'),'level':('mandatory','recommended','missing','other'),'scope':('machine','user','missing','other'),'source':('platform','legacy_key','missing','other'),'domSource':('platform','missing','empty','other'),'domValue':('false','true','missing','empty','other'),'domStatus':('ok','missing','empty','other')}
    assert all(x[k] in vals for k,vals in enums.items()) and all(type(x[k]) is bool for k in ('issues','visible','extension','pass'))
    assert x['pass']==(x['matchingRows']==1 and x['value']=='false' and x['level']=='mandatory' and x['scope']=='machine' and x['source']==x['domSource']=='platform' and x['domValue']=='false' and x['domStatus']=='ok' and not x['issues'] and x['visible'] and not x['extension'])
    policy_rows.append(x)
   else:raise AssertionError()
   sys.stdout.buffer.write(l)
  except (ValueError,TypeError,KeyError,AssertionError):bad=True;sys.stdout.buffer.write(b'HARK_CANDIDATE_CHROMIUM_POLICY_PROOF_REJECTED\n')
 else:
  if l.rstrip(b'\n')==b'HARK_CANDIDATE_OCI_ISOLATION network_none=1 external_interfaces=0 issuer_env=0 sockets_only=1':isolated+=1
  sys.stdout.buffer.write(l)
 sys.stdout.buffer.flush()
assert isolated==1 and set(controls)==expected and len(controls)==len(expected)
if 'chromium' in expected:
 assert len(mounts)==2 and flags.count('direct')==flags.count('proxy_control')==1 and flags[:2]==['direct','proxy_control'] and flags.count('formal')>=1 and [x['kind'] for x in policies]==[x['kind'] for x in policy_rows]==['direct']+['formal_after']*flags.count('formal') and all(x['pass'] for x in policy_rows)
else:assert not (mounts or flags or policies or policy_rows)
raise SystemExit(78 if bad else 0)
