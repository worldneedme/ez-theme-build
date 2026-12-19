import json,math,sys
from pathlib import Path
THEMES=('light','dark')
PHASES=('none','peak','settle')
EVENTS=('pointerdown','pointerup','click','animationstart','animationend','animationcancel','transitionrun','transitionend','transitioncancel')
DETAIL=('none','peak','settle','other','opacity','transform','physical')
def num(v):
    assert type(v) in (float,int) and math.isfinite(v) and -5000<=v<=30000
    return round(v,1)
def nullable(v): return None if v is None else num(v)
def boolean(v):
    assert type(v) is bool
    return v
def enum(v,options):
    assert type(v) is str and v in options
    return v
def array(v,n):
    assert type(v) is list and len(v)<=n
    return v
def fixed(v,n):
    assert type(v) is list and len(v)==n
    return v
def emit(kind,x): print(kind+' '+json.dumps(x,ensure_ascii=True,separators=(',',':')))
def fwide(x,theme):
    assert set(x)=={'engine','theme','ms','attempt','matched','hidden','trace'}
    assert x['engine']=='webkit' and x['theme']==theme
    assert type(x['ms']) is int and x['ms'] in (80,160,250,400) and type(x['attempt']) is int and x['attempt'] in (1,2,3)
    v=[[*map(num,fixed(r,5)[:4]),boolean(r[4])] for r in array(x['trace'],64)]
    return dict(theme=theme,ms=x['ms'],attempt=x['attempt'],matched=boolean(x['matched']),hidden=boolean(x['hidden']),raf=v)
def fnotice(x):
    assert set(x)=={'theme','hidden','up','click','events','changes','raf'}
    events=[[enum(fixed(r,6)[0],EVENTS),num(r[1]),enum(r[2],PHASES),boolean(r[3]),enum(r[4],DETAIL),num(r[5])] for r in array(x['events'],36)]
    changes=[[num(fixed(r,4)[0]),enum(r[1],PHASES),enum(r[2],PHASES),boolean(r[3])] for r in array(x['changes'],20)]
    raf=[[num(fixed(r,7)[0]),num(r[1]),num(r[2]),boolean(r[3]),enum(r[4],PHASES),nullable(r[5]),num(r[6])] for r in array(x['raf'],64)]
    return dict(theme=enum(x['theme'],THEMES),hidden=boolean(x['hidden']),click_after_up=num(x['click']),events=events,attrs=changes,raf=raf)
def fblank(x):
    assert set(x)=={'up','click','hidden','raf','events','finished'}
    raf=[[num(fixed(r,5)[0]),num(r[1]),num(r[2]),enum(r[3],PHASES),nullable(r[4])] for r in array(x['raf'],64)]
    ev=[[enum(fixed(r,4)[0],EVENTS),num(r[1]),enum(r[2],PHASES),num(r[3])] for r in array(x['events'],24)]
    return dict(hidden=boolean(x['hidden']),complete=boolean(x['finished']),click_after_up=num(x['click']-x['up']),raf=raf,events=ev)
def main(stage,path):
    enum(stage,('wide-light','wide-dark','notices'))
    theme=stage[5:] if stage.startswith('wide-') else None
    d=Path(path); assert d.is_file() and d.stat().st_size<=8*1024*1024
    done=set();rows=invalid=network=0;feedback=False
    for line in d.read_text(errors='replace').splitlines():
        # Reject terminal controls; never print untrusted bytes.
        if len(line)>32768 or any(ord(v)<32 or ord(v)==127 for v in line):continue
        tag,_,chunk=line.partition(' ')
        log=False
        for pfx in ('[HARK 1920 WINTER FEEDBACK PASS] ','[HARK WINTER FULL-STRIP INPUT PASS] '):
            if line.startswith(pfx):tag=pfx[1:-2];chunk=line[len(pfx):];log=True;break
        if line.startswith('{'):tag='DONE';chunk=line
        if tag not in ('HARK_DIAG_LOCAL_RAF','HARK_DIAG_LOCAL_REBOUND','HARK_DIAG_LOCAL_BLANK','HARK_RECOVERY_ASSERTION',
                       'HARK_OFFLINE_STOCK_PROXY','HARK_WINTER_DIAG','DONE','HARK 1920 WINTER FEEDBACK PASS','HARK WINTER FULL-STRIP INPUT PASS'):continue
        try:
            x=json.loads(chunk);assert type(x) is dict
            if tag=='HARK_DIAG_LOCAL_RAF' and theme:
                emit('HARK_WEBKIT_DIAG_WIDE',fwide(x,theme));rows+=1
            if tag=='HARK_DIAG_LOCAL_REBOUND' and not theme:
                emit('HARK_WEBKIT_DIAG_NOTICE',fnotice(x));rows+=1
            if tag=='HARK_DIAG_LOCAL_BLANK' and not theme:
                emit('HARK_WEBKIT_DIAG_BLANK',fblank(x))
            if tag=='HARK_OFFLINE_STOCK_PROXY':
                assert set(x)=={'local','rejected','connectRejected'} and all(type(v) is int and 0<=v<=100000 for v in x.values())
                emit('HARK_WEBKIT_DIAG_NETWORK',x)
                if x['local']>0 and x['rejected']==0 and x['connectRejected']==0:network+=1
            if tag=='HARK_RECOVERY_ASSERTION':
                reason=enum(x.get('kind'),('timeout','assertion','other')); line_no=x.get('line');origin=x.get('theme')
                assert type(line_no) is int and 0<=line_no<=99999
                emit('HARK_WEBKIT_DIAG_ASSERTION',dict(stage=stage,line=line_no,reason=reason,theme=origin if origin in THEMES else None))
            if tag=='HARK_WINTER_DIAG':
                cause=enum(x.get('cause'),('none','renderer_crash','target_closed','deadline','frame_deadline','frame_sampling','assertion','unknown'))
                emit('HARK_WEBKIT_DIAG_WINTER',dict(stage=stage,cause=cause,target_ms=nullable(x.get('target_ms')),actual_ms=nullable(x.get('actual_ms'))))
            if tag=='DONE' and not theme and x.get('by')=='webkit' and x.get('phase')=='done' and x.get('width')==1440 and x.get('height')==900 and x.get('close') is True and x.get('details') is True:
                k=enum(x.get('theme'),THEMES);assert k not in done;done.add(k)
            if log and theme and x.get('engine')=='webkit' and x.get('theme')==theme:
                if tag=='HARK WINTER FULL-STRIP INPUT PASS' and x.get('width')==1920:done.add(theme)
                if tag=='HARK 1920 WINTER FEEDBACK PASS':
                    vals=[num(f.get('time')) for f in array(x.get('frames'),4) if type(f) is dict and f.get('ms')==400]
                    assert len(vals)==1 and 350<=vals[0]<=450
                    emit('HARK_WEBKIT_DIAG_400_RESULT',dict(theme=theme,ms=vals[0]))
                    feedback=True
        except (ValueError,TypeError,KeyError,AttributeError,AssertionError,RecursionError):invalid+=1
    needed={theme} if theme else set(THEMES)
    emit('HARK_WEBKIT_DIAG_COUNTS',dict(stage=stage,traces=rows,invalid=invalid,completed=len(done),network=network,wide_400=feedback))
    return network==1 and rows>=(1 if theme else 2) and done==needed and (not theme or feedback)
if __name__=='__main__':
    try: ok=main(*sys.argv[1:])
    except (ValueError,OSError,AssertionError,TypeError):ok=False
    sys.exit(0 if ok else 1)
