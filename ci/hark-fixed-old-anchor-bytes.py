from pathlib import Path
import hashlib,json,os,sys,urllib.request
assert len(sys.argv)==2 and os.environ['GITHUB_ACTIONS']=='true'
base='https://ez1105-hark-demo.vercel.app'
expected={'/':'915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2','/css/hark-ios-fade.css':'1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c'}
assert os.environ['GITHUB_RUN_ID'].isdigit()
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**kw):return None
opener=urllib.request.build_opener(NoRedirect())
for path,sha in expected.items():
 for suffix in ('','?_hark_anchor='+os.environ['GITHUB_RUN_ID']):
  url=base+path+suffix
  req=urllib.request.Request(url,headers={'Accept-Encoding':'identity','Cache-Control':'no-cache','User-Agent':'ez-fixed-old-arm-proof'})
  with opener.open(req,timeout=20) as r:
   assert r.status==200 and r.geturl()==url and r.headers.get('Content-Encoding','identity').lower()=='identity'
   b=r.read(2*1024*1024+1);assert 0<len(b)<=2*1024*1024 and hashlib.sha256(b).hexdigest()==sha
Path(sys.argv[1]).write_text(json.dumps({'index':expected['/'],'seam':expected['/css/hark-ios-fade.css']},separators=(',',':')))
print('HARK_OLD_ARM_ANCHOR exact_index=1 exact_seam=1 ordinary_and_param=1 alias_write=0')
