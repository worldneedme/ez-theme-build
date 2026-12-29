"""Review-only exact original WebKit cold callback extraction; no product bytes touched."""
import ast,hashlib,json,re,sys
from pathlib import Path
HASHES={
 'prefix':'28039560bd336f03181d22d8a667edbdbe6ab4af329462efc47822d6cf75a614',
 'witness':'53da446fea0f16c3158d75b46cbe3285c122281b9456d3f09b26e4d3c9b1e55a',
 'placement':'781024668089283b299e86801a03900d3be1c266c903bb16da51218bab48d2d5',
 'regression':'214395a17a68b85a96823ffb62d284b6464e3d3268697a882622d775bf2c7766',
}
def must(x):
 if not x:raise RuntimeError('exact original witness guard')
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def extract(values):
 must(set(values)==set(HASHES) and all(sha(values[k])==HASHES[k] for k in values))
 s=values['prefix']+values['witness']
 tree=ast.parse(values['placement'])
 edits=[]
 for n in tree.body:
  if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='once':
   must(len(n.value.args)==2 and not n.value.keywords)
   edits.append(tuple(ast.literal_eval(v) for v in n.value.args))
 must(len(edits)==7)
 for a,b in edits:must(s.count(a)==1);s=s.replace(a,b,1)
 rt=ast.parse(values['regression'])
 anchor=[n.value for n in rt.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='anchor' for t in n.targets)]
 editrows=[n.value for n in rt.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='edits' for t in n.targets)]
 must(len(anchor)==len(editrows)==1)
 a=ast.literal_eval(anchor[0]);must(s.count(a)==1);s=s[:s.index(a)]
 call=editrows[0];must(isinstance(call,ast.Call) and len(call.args)==1 and ast.unparse(call.func)=='json.loads')
 rows=json.loads(ast.literal_eval(call.args[0]));must(len(rows)==5)
 for a,b in rows:must(s.count(a)==1);s=s.replace(a,b,1)
 def between(a,b):
  must(s.count(a)==s.count(b)==1)
  i=s.index(a)+len(a);j=s.index(b,i);must(j>i)
  return s[i:j]
 probe='async ({selector,profile,expectedBase})=>{'+between('const result=await p.evaluate(async ({selector,profile,expectedBase})=>{','  },{selector,profile,expectedBase:site.base});')+'  }'
 sterile='async (sustained)=>{'+between('const result=await p.evaluate(async (sustained)=>{','  },Boolean(profile));')+'  }'
 verify=between('const verify=',';\n const runnerLoad=')
 selector=between("const selector='","';\n const probe=")
 must(probe.count('readyDeadline=readyStart+2500')==1 and 'readyStart=performance.now()' in probe and 'requestAnimationFrame' in probe and 'location.origin===expectedBase' in probe)
 must('q.settleMs<=2500' in verify and 'q.settleRelative<.2' in verify and 'q.maxCenterError<=.2' in verify)
 # Source strings are the exact callback and assertion bodies; no added measured work.
 return {'probe':probe,'sterile':sterile,'verify':verify,'selector':selector,'probe_sha256':sha(probe),'sterile_sha256':sha(sterile),'verify_sha256':sha(verify)}
if __name__=='__main__':
 must(len(sys.argv)==6)
 sources={k:Path(p).read_text() for k,p in zip(HASHES,sys.argv[1:5])}
 out=extract(sources);path=Path(sys.argv[5]);must(not path.exists())
 with path.open('x') as f:f.write(json.dumps(out,separators=(',',':')))
 path.chmod(0o600)
