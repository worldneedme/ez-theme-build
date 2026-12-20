"""One diagnostic-only hosted ABBA; never a release/acceptance workflow."""
import collections
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import signal
import subprocess
import sys
import tarfile
import time

Q=Path(os.environ['RUNNER_TEMP']).resolve()
WS=Path(os.environ['GITHUB_WORKSPACE']).resolve()
INPUT=WS/'.ez-webkit-diag-private'
R9=WS/'.ez-webkit-r9-abba-private'
H=INPUT/'harness'
S=Q/'ez-forecast-abba'
V2=Q/'ez-micro-v2-webkit-diag'/'dist'
DEAD=int(os.environ['GATE_END'])
R9_REF='21ee04dca0ed4b222d2f2102b96ced5a9f95c01d'
R9_SOURCE='6218baaf2326050b1d136f911d308fc84d4073e6'
R9_TAR='804aa04482a60623258bf18f6b6b7b64cdb3c6305a324e66c49d874aebda9652'
R9_INDEX='0b5d8604f261cadf495db1093f2304587d372384c0f936acb6051f7de5dc49f5'
WPE_BUILD='8faf9134c0557d2d09f3d680f9c8b780498cf59b'
SAFE_NAME=re.compile(r'^[a-z][a-z0-9-]{0,60}$')

def fail(code):
    print('HARK_ABBA_FAILURE '+code,flush=True)
    raise SystemExit(1)

def emit(tag, **fields):
    print(tag+' '+json.dumps(fields,separators=(',',':')),flush=True)

def sh(*cmd):
    return subprocess.check_output(cmd,stderr=subprocess.DEVNULL,text=True).strip()

def digest(p):
    if not p.is_file() or p.is_symlink(): fail('invalid_file')
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def auth_removed(d):
    for pattern in ('core.sshCommand',r'^http\..*\.extraheader$'):
        mode='--get' if pattern=='core.sshCommand' else '--get-regexp'
        r=subprocess.run(['git','-C',str(d),'config','--local',mode,pattern],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        if r.returncode!=1: fail('checkout_auth')

def extract_r9():
    if sh('git','-C',str(R9),'rev-parse','HEAD')!=R9_REF: fail('r9_ref')
    auth_removed(R9);auth_removed(INPUT)
    if 'source_commit='+R9_SOURCE not in (R9/'INFO.txt').read_text().splitlines(): fail('r9_source')
    a=R9/'ez-theme-dist.tar.gz'
    if a.stat().st_size!=65587983 or digest(a)!=R9_TAR: fail('r9_archive')
    out=S/'R9';out.mkdir()
    files=set();total=0
    with tarfile.open(a,mode='r:gz') as src:
        for m in src:
            n=m.name.removeprefix('./')
            if m.isdir() and n in ('','.'):continue
            p=PurePosixPath(n)
            if not n or p.is_absolute() or any(z in ('.git','..') for z in p.parts) or p.as_posix()!=n or any(ord(c)<32 or c in ('\\',chr(127)) for c in n):
                fail('r9_archive_path')
            dst=out.joinpath(*p.parts)
            if m.isdir():dst.mkdir(parents=True,exist_ok=True);continue
            if not m.isfile() or m.type!=tarfile.REGTYPE or n in files:fail('r9_archive_type')
            total+=m.size
            if total>90000000 or len(files)>=600:fail('r9_archive_bound')
            files.add(n);dst.parent.mkdir(parents=True,exist_ok=True)
            with src.extractfile(m) as stream,dst.open('xb') as f:
                while b:=stream.read(262144):f.write(b)
    if digest(out/'index.html')!=R9_INDEX:fail('r9_index')
    emit('HARK_ABBA_R9',archive=R9_TAR,index=R9_INDEX,files=len(files))
    return out

def replace(s, x, y):
    if s.count(x)!=1:fail('diagnostic_anchor')
    return s.replace(x,y)

def prepare():
    scripts=S/'harness';scripts.mkdir()
    for name in ('notice-diag.cjs','wide-diag.cjs'):
        s=(H/name).read_text()
        if name.startswith('notice'):
            s=replace(s,'return {hidden:x.hidden, up:u, click:', 'return {origin:performance.timeOrigin,hidden:x.hidden, up:u, click:')
        else:
            s=replace(s,'trace:capture.trace.map','stamp:await page.evaluate(()=>performance.timeOrigin+window.__winterPointerProof.stamp),trace:capture.trace.map')
            # The original checkpoints and thresholds stay intact.
        (scripts/name).write_text(s)
    for name in ('hark-recovery-failure.cjs','hark-winter-diagnostics.cjs','paper-winter-inspect-drain.cjs'):
        (scripts/name).write_bytes((H/name).read_bytes())
    # This separate recovery probe is marked in logs and cannot turn the full run green.
    name='wide-diag.cjs'
    (scripts/'wide-only-400.cjs').write_text(replace((scripts/name).read_text(),'of [80,160,250,400]', 'of [400]'))
    return scripts

def children(pid):
    try:return [int(x) for x in Path(f'/proc/{pid}/task/{pid}/children').read_text().split()]
    except (OSError,ValueError):return []

def sample(root, rec):
    group=set();vec=[root]
    while vec:
        p=vec.pop()
        if p in group:continue
        group.add(p);vec+=children(p)
    for pid in group:
        try:
            root=Path('/proc',str(pid))
            proc=(root/'comm').read_text().strip()
            if not (proc.startswith('WPE') or proc=='MiniBrowser'):continue
            for t in (root/'task').iterdir():
                thread=(t/'comm').read_text().strip()
                if t.name!=str(pid) and 'pipe' not in thread and 'Compositor' not in thread:continue
                cpu,wait,n=map(int,(t/'schedstat').read_text().split())
                rec[(pid,t.name,proc,thread)].append((time.monotonic_ns(),cpu,wait,n))
        except (OSError,ValueError):continue

def project(file, rec, anchor, label):
    wall,mon=anchor
    def sched(epoch,lo,hi):
        stamp=round(epoch*1e6)-wall+mon; l=stamp+round(lo*1e6); h=stamp+round(hi*1e6)
        out=[]
        for (_,_,proc,thread),rows in rec.items():
            r=[x for x in rows if l-80000000<=x[0]<=h+80000000]
            if len(r)<2:continue
            d=[round((r[-1][i]-r[0][i])/1e6,2) for i in (1,2)]
            if d==[0,0]:continue
            grp='llvmpipe' if thread.startswith('llvmpipe') else 'compositor' if 'Compositor' in thread else 'web' if proc.startswith('WPEWeb') else 'browser'
            out.append([grp,*d,round((r[-1][0]-r[0][0])/1e6,2)])
        return sorted(out,key=lambda x:x[1],reverse=True)[:6]
    def n(x):
        if type(x) not in (int,float) or not -60000<=x<=60000:raise ValueError()
        return round(x,2)
    kmt=0
    for line in file.read_text(errors='replace').splitlines():
        key,_,body=line.partition(' ')
        try:
            if key in ('HARK_DIAG_LOCAL_REBOUND','HARK_DIAG_LOCAL_RAF'):
                x=json.loads(body)
                theme=x['theme']
                if theme not in ('light','dark'):continue
                if key=='HARK_DIAG_LOCAL_REBOUND':
                    t=[a for a in x['raf'] if a[0]>=0][:8]
                    r=[[n(v) for v in a[:3]] for a in t]
                    extra={'measure':[n(a[6]) for a in t], 'attr':[n(a[0]) for a in x['changes'][:3]]}
                    stamp=x['origin']+x['up']
                else:
                    r=[[n(v) for v in a[:4]] for a in x['trace'][:16]]
                    extra={'ms':n(x['ms']),'attempt':n(x['attempt']),'match':x['matched'] is True}
                    stamp=x['stamp']
                if not type(stamp) in (int,float) or abs(stamp*1e6-wall)>180000000000:continue
                times=[a[0] for a in r]
                gaps=sorted(zip([0]+times,times),key=lambda x:x[1]-x[0],reverse=True)[:2]
                emit('HARK_ABBA_FRAME',arm=label,theme=theme,frames=r,windows=[[lo,hi,sched(stamp,lo,hi)] for lo,hi in gaps],**extra)
                kmt+=1
            elif key=='HARK_RECOVERY_ASSERTION':
                x=json.loads(body)
                k=x.get('kind','unknown');ph=x.get('phase','unknown')
                emit('HARK_ABBA_ASSERTION',arm=label,kind=k if isinstance(k,str) and SAFE_NAME.fullmatch(k) else 'unknown',phase=ph if isinstance(ph,str) and SAFE_NAME.fullmatch(ph) else 'unknown',line=n(x['line']) if x.get('line') else 0)
        except (ValueError,KeyError,TypeError,IndexError,OverflowError):continue
    return kmt

def run(d,scripts,label,kind):
    max_s=min(140,DEAD-time.time()-6)
    if max_s<15:emit('HARK_ABBA_EMPTY',arm=label,result='deadline');return None
    parent=S/label;parent.mkdir(exist_ok=True)
    if not (parent/'dist').exists():(parent/'dist').symlink_to(d,target_is_directory=True)
    f=parent/(kind+'.raw')
    name={'notice':'notice-diag.cjs','wide':'wide-diag.cjs','probe400':'wide-only-400.cjs'}[kind]
    env=os.environ.copy()
    for k in ('NOTICE_ONLINE','NOTICE_BASELINE','NOTICE_BASE_URL','IMAGE_OUTPUT','HARK_MORE_BASELINE','HARK_PARTICLE_DIST','HARK_PARTICLE_OVERRIDE','HARK_ROUTE_LATENCY_ONLY','WINTER_MATRIX_CAPTURES','WINTER_MATRIX_VERSION','WINTER_TAP_CAPTURE','POPUP_SHOTS','LP_NUM_THREADS'):
        env.pop(k,None)
    env.update(NOTICE_DEPLOY_WORKFLOW=str(Q/'notice-deploy-workflow.yml'),NOTICE_PLAYWRIGHT=str(Q/'ez-faq-playwright/node_modules/playwright'),NODE_OPTIONS='--require='+str(H/'stock-loopback-proxy.cjs'),ENGINE='webkit',HARK_BLANK_RAF_FIXTURE=str(H/'native-raf-blank.fixture.html'),HARK_WIDE_DIAG_THEME='dark',HARK_WINTER_DIAGNOSTIC_FILE=str(parent/(kind+'.safe')))
    rec=collections.defaultdict(list); anchor=(time.time_ns(),time.monotonic_ns())
    with f.open('xb') as log:
        proc=subprocess.Popen(['node',str(scripts/name)],cwd=parent,env=env,stdout=log,stderr=log,start_new_session=True)
        until=time.monotonic()+max_s
        try:
            while proc.poll() is None:
                if time.monotonic()>until:
                    os.killpg(proc.pid,signal.SIGKILL)
                    break
                sample(proc.pid,rec)
                time.sleep(.070)
            rc=proc.wait()
        finally:
            # Do not leave browser processes alive after the diagnostic child exits.
            try:os.killpg(proc.pid,signal.SIGTERM)
            except ProcessLookupError:pass
    rows=project(f,rec,anchor,label+':'+kind)
    emit('HARK_ABBA_PHASE',arm=label,phase=kind,rc=rc,scoped_threads=len(rec),frame_records=rows,release_approved=False)
    return rc

def main():
    os.umask(0o077);S.mkdir()
    cores=len(os.sched_getaffinity(0))
    if cores<4:fail('runner_cores')
    browser=Path(os.environ['PLAYWRIGHT_BROWSERS_PATH'])/'webkit-2215/minibrowser-wpe/lib/libWPEWebKit-2.0.so.1.7.0'
    if WPE_BUILD not in sh('readelf','-n',str(browser)):fail('webkit_buildid')
    emit('HARK_ABBA_HOST',affinity=cores,port='WPE',build=WPE_BUILD,scope='diagnostic_no_deploy')
    r9=extract_r9();scripts=prepare()
    result=[]
    for i,d in enumerate((r9,V2,V2,r9),1):
        label=str(i)+('-r9' if d==r9 else '-v2')
        for kind in ('notice','wide'):result.append(run(d,scripts,label,kind))
    # Only supplementary, outside the paired full chronology and explicitly labelled.
    if any(x not in (None,0) for x in result) and DEAD-time.time()>100:
        run(V2,scripts,'supplemental-v2','probe400')
    emit('HARK_ABBA_RESULT',paired_runs=len(result),nonzero=sum(x!=0 for x in result),release_approved=False,scope='diagnostic_no_deploy')
    if any(x!=0 for x in result):raise SystemExit(1)
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,OSError,subprocess.CalledProcessError,tarfile.TarError):fail('runtime_or_provenance')
