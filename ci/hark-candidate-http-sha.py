from hark_candidate_http import open_candidate
import hashlib,sys,urllib.request
u=sys.argv[1]
assert u=="https://ez1105-hark-demo-oplh2rowy-tw02.vercel.app/css/hark-ios-fade.css" and len(sys.argv)==2
with open_candidate(urllib.request.Request(u,headers={"Accept-Encoding":"identity","Cache-Control":"no-cache"}),timeout=20) as r:
 assert r.status==200 and r.geturl()==u and r.headers.get("Content-Encoding","identity").lower()=="identity"
 b=r.read(2097153);assert 0<len(b)<=2097152
print(hashlib.sha256(b).hexdigest())
