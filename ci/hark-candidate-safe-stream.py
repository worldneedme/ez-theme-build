import json,re,sys
bad=False;controls=[];isolated=0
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
 else:
  if l.rstrip(b'\n')==b'HARK_CANDIDATE_OCI_ISOLATION network_none=1 external_interfaces=0 issuer_env=0 sockets_only=1':isolated+=1
  sys.stdout.buffer.write(l)
 sys.stdout.buffer.flush()
assert isolated==1 and set(controls)==expected and len(controls)==len(expected)
raise SystemExit(78 if bad else 0)
