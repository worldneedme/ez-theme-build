from hark_candidate_http import open_candidate
import concurrent.futures, hashlib, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
base='https://ez1105-hark-demo-oplh2rowy-tw02.vercel.app'
assert os.environ['DEMO_URL']==base
root=Path('dist').resolve()
expected_index='a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47'
assert hashlib.sha256((root/'index.html').read_bytes()).hexdigest()==expected_index
rows=[]
for folder,ext,kind in [('static/js','.js','js'),('static/css','.css','css')]:
 files=sorted((root/folder).glob('*'+ext))
 assert len(files)== (74 if kind=='js' else 37)
 for f in files:
  assert f.is_file() and not f.is_symlink() and re.fullmatch(r'[A-Za-z0-9_.-]+',f.name)
  rows.append(('/'+f.relative_to(root).as_posix(),'',kind,hashlib.sha256(f.read_bytes()).hexdigest()))
rows+=[('/','','index',expected_index),('/','christmas=1','index',expected_index),('/css/hark-ios-fade.css','','seam',hashlib.sha256((root/'css/hark-ios-fade.css').read_bytes()).hexdigest())]
assert len(rows)==114 and len(set((p,q) for p,q,_,_ in rows))==114
assert rows[-1][3]=='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c'
if sys.argv[1:]==['--local-only']:
 print('HARK_DEMO_CONVERGENCE_INPUTS result=pass index='+expected_index+' rows=114 no_http=1')
 sys.exit(0)
assert not sys.argv[1:]
deadline=time.monotonic()+150
def read(arg):
 path,query,kind,sha,view,round=arg
 remaining=deadline-time.monotonic()
 if remaining<=0:return kind,view,'deadline'
 q=query
 if view=='bust':q+=('&' if q else '')+'_hark_converge='+os.environ['GITHUB_RUN_ID']+'_'+str(round)
 url=base+path+('?' + q if q else '')
 try:
  req=urllib.request.Request(url,headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'ez-fixed-demo-convergence/1.0'} if view=='bust' else {'Accept-Encoding':'identity','User-Agent':'ez-fixed-demo-convergence/1.0'})
  with open_candidate(req,timeout=min(6,remaining)) as response:
   u=urllib.parse.urlsplit(response.geturl())
   if (u.scheme,u.netloc,u.path,u.query)!=('https','ez1105-hark-demo-oplh2rowy-tw02.vercel.app',path,q):return kind,view,'redirect'
   if response.status!=200:return kind,view,'status'
   if response.headers.get('Content-Encoding','identity').lower()!='identity':return kind,view,'encoding'
   mime=response.headers.get('Content-Type','').split(';',1)[0].strip().lower()
   ok={'index':{'text/html'},'js':{'application/javascript','text/javascript','application/x-javascript'},'css':{'text/css'},'seam':{'text/css'}}
   if mime not in ok[kind]:return kind,view,'mime'
   data=response.read(6*1024*1024+1)
   if len(data)>6*1024*1024:return kind,view,'size'
   return kind,view,'pass' if hashlib.sha256(data).hexdigest()==sha else 'sha'
 except urllib.error.HTTPError as e:
  return kind,view,'http-'+str(e.code) if 400<=e.code<600 else 'status'
 except (urllib.error.URLError,TimeoutError,OSError):return kind,view,'transport'
from collections import Counter
streak=0
for round in range(1,5):
 if time.monotonic()>=deadline:break
 jobs=[(*row,view,round) for row in rows for view in ('normal','bust')]
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(read,jobs))
 counts=Counter(results)
 for (kind,view,outcome),n in sorted(counts.items()):
  print(f'HARK_DEMO_CONVERGENCE round={round} kind={kind} view={view} result={outcome} count={n}',flush=True)
 good=len(results)==228 and all(x[2]=='pass' for x in results)
 streak=streak+1 if good else 0
 print(f'HARK_DEMO_CONVERGENCE_ROUND round={round} exact={sum(x[2]=="pass" for x in results)}/228 streak={streak}',flush=True)
 if streak==2:
  print('HARK_DEMO_CONVERGENCE_GATE result=pass consecutive=2 normal_bust=456 index_paths=2 js=74 css=37 seam=1',flush=True)
  break
 if deadline-time.monotonic()>2:time.sleep(2)
else:pass
assert streak==2,'Immutable candidate byte/mime convergence not established within 150s; no alias action'
