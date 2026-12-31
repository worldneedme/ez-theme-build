"""One reviewed private executable, from an opaque one-shot task envelope."""
import hashlib,json,os,re,shlex,shutil,subprocess,sys,tempfile,importlib.util
from pathlib import Path
P=Path(os.environ['RUNNER_TEMP']);W=Path(os.environ['GITHUB_WORKSPACE'])
ROOT=P/'opaque-task-runtime';HOST_KEY='github.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl\n'
def req(ok):
 if not ok:raise RuntimeError('guard')
def unique(pairs):
 d={}
 for k,v in pairs:req(k not in d);d[k]=v
 return d
def sha(b):return hashlib.sha256(b).hexdigest()
def hexn(v,n):return type(v)is str and re.fullmatch('[a-f0-9]{'+str(n)+'}',v)
def run(args,env=None):
 p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env,check=False);req(p.returncode==0);return p.stdout
def put(p,b):
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'wb') as f:f.write(b)
def git_env(root,key):
 identity=root/'identity';hosts=root/'known_hosts';put(identity,key.encode());put(hosts,HOST_KEY.encode())
 e={k:os.environ[k] for k in ('PATH','LANG','LC_ALL','TZ') if k in os.environ}
 e.update(HOME=str(root),GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL='/dev/null',GIT_TERMINAL_PROMPT='0',GIT_SSH_VARIANT='ssh',GIT_SSH_COMMAND='ssh -F /dev/null -o BatchMode=yes -o IdentitiesOnly=yes -o IdentityAgent=none -o StrictHostKeyChecking=yes -o HostKeyAlgorithms=ssh-ed25519 -o UserKnownHostsFile='+shlex.quote(str(hosts))+' -o GlobalKnownHostsFile=/dev/null -o ForwardAgent=no -o ClearAllForwardings=yes -o ConnectTimeout=20 -i '+shlex.quote(str(identity)))
 return e
spec=importlib.util.spec_from_file_location('admission',Path(__file__).with_name('opaque-task-admission.py'));admission=importlib.util.module_from_spec(spec);spec.loader.exec_module(admission)
FIELDS={'repository','revision','entry_sha256','proof_sha256','payload','approved_control','approved_trigger','public_repo_id','approved_private_identity'}
FILES={'entry.py':'entry_sha256','proof.py':'proof_sha256'}
def verify_control():
 root=W/'control';req(root.is_dir() and not root.is_symlink())
 env={k:os.environ[k] for k in ('PATH','HOME','LANG','LC_ALL') if k in os.environ};env.update(GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL='/dev/null',GIT_TERMINAL_PROMPT='0')
 def git(*args):return run(['git','-C',str(root),*args],env)
 req(git('rev-parse','HEAD').decode().strip()==os.environ['GITHUB_SHA'] and not git('status','--porcelain'))
 for name in ('ci/opaque-task-launcher-r4.py','ci/opaque-task-admission.py','.github/workflows/opaque-task-20261231-r4.yml'):
  f=root/name;req(f.is_file() and not f.is_symlink() and f.read_bytes()==git('show','HEAD:'+name))
def envelope():
 raw=os.environ['TASK_ENVELOPE'];req(len(raw.encode())<=49152)
 x=json.loads(raw,object_pairs_hook=unique);req(set(x)==FIELDS and hexn(x['revision'],40) and all(hexn(x[k],64) for k in FILES.values()) and type(x['payload'])is dict)
 return x
PHASE='public_control';PHASES={'public_control','envelope','run_admission','private_visibility','ssh_fetch','controller_blobs','private_admission','private_source_checkout'}
def prepare():
 global PHASE
 verify_control();PHASE='envelope';x=envelope();PHASE='run_admission';admission.pre_admit(x,'task');PHASE='ssh_fetch'
 ROOT.mkdir(mode=0o700);key=os.environ['TASK_READ_KEY'];req(bool(key.strip()))
 with tempfile.TemporaryDirectory(dir=ROOT) as folder:
  root=Path(folder);env=git_env(root,key);repo=root/'objects'
  run(['git','init','--bare',str(repo)],env)
  run(['git','-C',str(repo),'fetch','--no-tags','--no-recurse-submodules','--depth=1','--filter=blob:none','git@github.com:'+x['repository']+'.git',x['revision']],env)
  req(run(['git','-C',str(repo),'rev-parse','FETCH_HEAD'],env).decode().strip()==x['revision'])
  PHASE='controller_blobs'
  for name,field in FILES.items():
   b=run(['git','-C',str(repo),'show',x['revision']+':ci/private-task/'+name],env);req(0<len(b)<=200000 and sha(b)==x[field]);put(ROOT/name,b);(ROOT/name).chmod(0o400)
 PHASE='private_admission';invoke('prepare',x);put(ROOT/'prepare.ok',b'1\n')
def invoke(phase,x):
 global PHASE
 req(phase=='prepare')
 for name,field in FILES.items():
  q=ROOT/name;req(q.is_file() and not q.is_symlink() and q.stat().st_nlink==1 and sha(q.read_bytes())==x[field])
 allowed=('PATH','LANG','LC_ALL','TZ','HOME','RUNNER_TEMP','RUNNER_ENVIRONMENT','GITHUB_WORKSPACE','GITHUB_REPOSITORY','GITHUB_REPOSITORY_OWNER','GITHUB_EVENT_NAME','GITHUB_RUN_ATTEMPT','GITHUB_SHA','GITHUB_REF','GITHUB_WORKFLOW_REF','GITHUB_ACTOR','GITHUB_TRIGGERING_ACTOR','GITHUB_EVENT_PATH','GITHUB_RUN_ID')
 env={k:os.environ[k] for k in allowed if k in os.environ}
 env['TASK_INPUT']=json.dumps(x['payload'],separators=(',',':'));env['TASK_REPOSITORY']=x['repository'];env['GH_ADMISSION_TOKEN']=os.environ['GH_ADMISSION_TOKEN'];env['TASK_READ_KEY']=os.environ['TASK_READ_KEY']
 q=subprocess.run([sys.executable,'-I','-B',str(ROOT/'entry.py'),'prepare'],env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=False)
 req(len(q.stdout)<=131072)
 if q.returncode:
  lines=[v for v in q.stdout.splitlines() if v in (b'PRIVATE_PREP_FAIL private_admission',b'PRIVATE_PREP_FAIL private_source_checkout')]
  if len(lines)==1:PHASE=lines[0].decode().split(' ')[1]
  req(q.returncode==0)
def main():
 os.umask(0o077);req(len(sys.argv)==2);phase=sys.argv[1]
 if phase=='prepare':prepare()
 elif phase=='clean':
  if ROOT.exists():req(ROOT.is_dir() and not ROOT.is_symlink());shutil.rmtree(ROOT)
 else:raise RuntimeError('phase')
 print('TASK_PHASE '+phase+' pass',flush=True)
if __name__=='__main__':
 try:main()
 except BaseException:
  if PHASE=='run_admission':PHASE=admission.PHASE
  if PHASE not in PHASES:PHASE='public_control'
  print('TASK_PREP_FIRST_FAIL code='+PHASE,flush=True);raise SystemExit(78)
