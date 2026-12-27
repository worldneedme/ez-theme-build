"""Build once, compute exact canonical triple, publish encrypted receipt only."""
import collections,hashlib,json,os,re,runpy,stat,subprocess,sys
from pathlib import Path
S=runpy.run_path(str(Path(__file__).resolve().with_name("hark-bootstrap-scope.py")));req=S["req"]
def sha(b):return hashlib.sha256(b).hexdigest()
def git(p,*args):return subprocess.check_output(["git","-C",str(p),*args],stderr=subprocess.DEVNULL,text=True).strip()
def run(cmd,where,log,timeout,env):
 with log.open("xb") as f:
  f.chmod(0o600);r=subprocess.run(cmd,cwd=where,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout)
 req(r.returncode==0)
def filemap(root):
 req(root.is_dir() and not root.is_symlink())
 entries=list(root.rglob("*"));req(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in entries))
 return {p.relative_to(root).as_posix():p for p in entries if p.is_file()}
def main():
 w=Path(os.environ["GITHUB_WORKSPACE"]);t=Path(os.environ["RUNNER_TEMP"]);arm=os.environ["HARK_BOOTSTRAP_ARM"]
 req(arm in ("a","b") and os.environ["GITHUB_RUN_ATTEMPT"]=="1" and os.environ["GITHUB_RUN_NUMBER"]=="1")
 sd=os.environ["HARK_BOOTSTRAP_SCOPE_SHA256"];scopefile=t/"hark-bootstrap-scope.json";x=S["load"](scopefile,sd);scopefile.unlink()
 src=w/"bootstrap-source";proof=w/"bootstrap-proof";priv=t/"hark-bootstrap-private";export=t/"hark-bootstrap-export"
 for p in (src,proof):
  req(p.is_dir() and not p.is_symlink() and not git(p,"status","--porcelain"))
  for args in (("--get","core.sshCommand"),("--get-regexp",r"^http\..*\.extraheader$")):
   q=subprocess.run(["git","-C",str(p),"config","--local",*args],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)
 req(git(src,"rev-parse","HEAD")==x["candidate_source"] and git(src,"show","-s","--format=%P","HEAD")==x["candidate_parent"])
 req(git(src,"merge-base",x["previous_source"],"HEAD")==x["previous_source"])
 req(git(src,"diff","--name-status","--no-renames",x["previous_source"],"HEAD").splitlines()==["M\t"+p for p in sorted(S["BLOBS"].values())])
 req(git(src,"diff","--name-status","--no-renames",x["candidate_parent"],"HEAD").splitlines()==["M\t"+S["BLOBS"]["dashboard"]])
 for k,p in S["BLOBS"].items():req(git(src,"hash-object",p)==x["blobs"][k])
 req(git(proof,"rev-parse","HEAD")==x["proof_ref"])
 pf=proof/"FILE_SHA256SUMS";req(pf.is_file() and not pf.is_symlink() and 0<pf.stat().st_size<=200000)
 existing=pf.read_bytes();req(sha(existing)==x["proof_manifest_sha256"])
 expect={}
 for line in existing.decode().splitlines():
  m=re.fullmatch(r"([a-f0-9]{64})  \./(.+)",line);req(m and m[2] not in expect);expect[m[2]]=m[1]
 req(len(expect)==413)
 req(subprocess.check_output(["node","--version"],text=True).strip()=="v20.20.2" and subprocess.check_output(["npm","--version"],text=True).strip()=="10.8.2")
 req((src/"package-lock.json").is_file() and not (src/"package-lock.json").is_symlink())
 priv.mkdir(mode=0o700);export.mkdir(mode=0o700);out=priv/"dist"
 # No product child process receives any workflow, OIDC, runtime/upload or secret env.
 env={k:v for k,v in os.environ.items() if k in ("PATH","HOME","LANG","LC_ALL","TZ","CI","GITHUB_ACTIONS","RUNNER_ENVIRONMENT","RUNNER_TEMP","NODE_PATH")}
 (priv/"home").mkdir(mode=0o700)
 env["HOME"]=str(priv/"home");env["npm_config_cache"]=str(priv/"npm-cache")
 run(["npm","ci","--ignore-scripts","--no-audit","--no-fund"],src,priv/"npm.log",480,env)
 run(["npm","run","build","--","--outDir",str(out)],src,priv/"build.log",420,env)
 have=filemap(out);pat=re.compile(r"(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)")
 def logical(k):
  m=pat.fullmatch(k);return ("compiled",m[1],m[2]) if m else ("stable",k)
 req(len(have)==413 and collections.Counter(map(logical,have))==collections.Counter(map(logical,expect)))
 actual={k:sha(p.read_bytes()) for k,p in have.items()}
 copied=[k for k in expect if logical(k)[0]=="stable" and k not in {"css/hark-ios-fade.css","index.html","landing01.html","seasonal-pointer-20261210-demo-overlap-r7.js"}]
 req(all(actual[k]==expect[k] for k in copied))
 tutorials=[k for k in copied if k.startswith("theme/metron/img/tutorial/") and k.endswith(".webp")]
 req(len(tutorials)==107 and all(have[k].read_bytes()[:4]==b"RIFF" and have[k].read_bytes()[8:12]==b"WEBP" for k in tutorials))
 for k,rel in (("css/hark-ios-fade.css","public/css/hark-ios-fade.css"),("landing01.html",S["BLOBS"]["landing"]),("seasonal-pointer-20261210-demo-overlap-r7.js",S["BLOBS"]["pointer"])):
  req((src/rel).is_file() and not (src/rel).is_symlink() and have[k].read_bytes()==(src/rel).read_bytes())
 for k,rel in (("landing01.html",S["BLOBS"]["landing"]),("index.html",S["BLOBS"]["entry"])):
  token=re.search(rb"seasonal-pointer-20261210-demo-overlap-r7\.js(?:\?v=[0-9]+)?",(src/rel).read_bytes());req(token and token.group() in have[k].read_bytes())
 globalstyles=[p for k,p in have.items() if k.startswith("static/css/appInit.") and k.endswith(".css")]
 req(len(globalstyles)==1);css=globalstyles[0].read_bytes();req(b"wxPaperSleighWestToEast" not in css and b"winter-paper-scene" in css and b"winter-paper-art" in css)
 req(any(k.startswith("static/js/Dashboard.") for k in have))
 manifest=sha("".join(v+"  ./"+k+"\n" for k,v in sorted(actual.items())).encode())
 excludes={"theme/Wxqq123/password.php","Wxqq123/pass.php"};archives=(".zip",".rar",".7z",".tar.gz");rows=[]
 for k,v in sorted(actual.items()):
  bn=Path(k).name.lower();req(bn!=".env" and not bn.startswith(".env.") and (not bn.endswith(".php") or k in excludes))
  if k in excludes or k.lower().endswith(archives):continue
  rows.append([k,v,have[k].stat().st_size])
 req(len(rows)==409)
 triple={"manifest":manifest,"index":actual["index.html"],"wire":sha(json.dumps(rows,ensure_ascii=True,separators=(",",":")).encode("ascii"))}
 runid=int(os.environ["GITHUB_RUN_ID"]);T=os.environ["GITHUB_SHA"];req(runid>0 and re.fullmatch("[a-f0-9]{40}",T))
 commitment=S["SHA"]({"salt":x["salt"],"scope_sha":sd,"source":x["candidate_source"],"triple":triple})
 receipt={"schema":"bootstrap-receipt-v1","scope_sha":sd,"source":x["candidate_source"],"run":runid,"T":T,"attempt":1,"arm":arm,"builds":1,"files":413,"wire_files":409,"node":"20.20.2","npm":"10.8.2","recipient_sha256":x["recipient_sha256"],"triple":triple,"commitment":commitment,"production":0}
 raw=S["DUMP"](receipt).encode();req(len(raw)<=4096)
 rec=priv/"recipient";fd=os.open(rec,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"w") as f:f.write(x["recipient"]+"\n")
 dest=export/"receipt.age";r=subprocess.run(["/usr/bin/age","-R",str(rec),"-o",str(dest)],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,env={"PATH":"/usr/bin:/bin","HOME":str(priv)})
 req(r.returncode==0 and not r.stdout and dest.is_file() and not dest.is_symlink())
 dest.chmod(0o600);cipher=dest.read_bytes();req(128<len(cipher)<=8192 and cipher.startswith(b"age-encryption.org/v1\n") and set(p.name for p in export.iterdir())=={"receipt.age"})
 proofout={"arm":arm,"scope_sha":sd,"run":runid,"T":T,"attempt":1,"commitment":commitment,"cipher_sha":sha(cipher),"cipher_bytes":len(cipher),"files":413,"wire_files":409,"builds":1,"production":0}
 with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("proof="+S["DUMP"](proofout)+"\n")
 print("HARK_BOOTSTRAP_BUILD "+S["DUMP"](proofout),flush=True)
if __name__=="__main__":
 try:main()
 except Exception:print("HARK_BOOTSTRAP_BUILD result=fail no_values=1 production=0",flush=True);sys.exit(78)
