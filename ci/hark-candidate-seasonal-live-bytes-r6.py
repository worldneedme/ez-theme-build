from hark_candidate_http import open_candidate
from pathlib import Path
import hashlib,sys,os,re,urllib.request,urllib.parse
root=Path(sys.argv[1]).resolve()
base=os.environ['DEMO_URL'].rstrip('/')
assert base=='https://ez1105-hark-demo-oplh2rowy-tw02.vercel.app'
pointer='seasonal-pointer-20261210-demo-overlap-r7.js'
expected_pointer='1a952acc5f2ab978e40bdd9f829bf92a4e6d8cdc27e6bbe621bf0afd2d8d58fe'
expected_landing='36169506449312ac94932d0c923bfe4c24768c850dd9ab5c84def0038d9977f8'
expected_index='a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47'
def sha(b):return hashlib.sha256(b).hexdigest()
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None
opener=urllib.request.build_opener(NoRedirect())
def get(path,cache_bust=False):
 req=urllib.request.Request(base+path,headers={'Accept-Encoding':'identity','User-Agent':'ez-demo-ci-seasonal'})
 with open_candidate(req,timeout=25) as r:
  assert r.status==200 and r.geturl()==base+path
  b=r.read(4*1024*1024+1);assert 0<len(b)<=4*1024*1024
  return b,(r.headers.get('x-vercel-cache',''),r.headers.get('cache-control',''))
def exact(path,name,digest):
 expected=(root/name).read_bytes();assert sha(expected)==digest
 b,headers=get(path);assert sha(b)==digest and b==expected
 return b,headers
for path,name,digest in [('/', 'index.html',expected_index),('/landing01.html','landing01.html',expected_landing)]:
 b,h=exact(path,name,digest)
 assert re.search(rb'(?:src=)["\'][^"\']*'+pointer.encode().replace(b'.',b'\\.')+rb'\?v=20261230["\']',b)
 print('HARK_COMBINED_SEASONAL_ENTRY path='+path+' bytes='+str(len(b))+' query=20261230 exact=1')
ordinary,a=exact('/'+pointer,pointer,expected_pointer)
versioned,b=exact('/'+pointer+'?v=20261230',pointer,expected_pointer)
assert ordinary==versioned
print('HARK_COMBINED_SEASONAL_LIVE result=pass ordinary=200 versioned=200 exact=1 sha='+expected_pointer+' same_bytes=1')
