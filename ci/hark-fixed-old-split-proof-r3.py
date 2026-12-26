from pathlib import Path
import json,os,sys,time,math,re,subprocess,tempfile,runpy
assert __debug__
ARMS=('global','320-light','390-dark','390-light','1440-light','1440-dark','ordinary')
ENGINES=('chromium','webkit')
SOURCE='7b7318f5debc84ae59ad3f319092f1d4b35aea87'; PRIOR='dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk'; INDEX='915d0f561786456e82d32f85834ff6af1a775d040dbc83b8c4373d5498ab33c2'; SEAM='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c'
HERE=Path(__file__).resolve().parent
negative=runpy.run_path(str(HERE/'hark-fixed-old-negative-receipt.py'))['negative']
DUMP=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def num(v):
 assert type(v) in (int,float) and math.isfinite(v);return v
def boolean(v):
 assert type(v) is bool;return v
def enum(v,vals):
 assert type(v) is str and v in vals;return v
def nums(v):
 assert type(v) is list and len(v)<=1000;return [num(x) for x in v]
def subset(x,keys,convert):
 assert isinstance(x,dict) and set(keys)<=x.keys();return {k:convert(k,x[k]) for k in keys}
def jobkey(e,a):return 'old_'+e+'_'+a.replace('-','_')
def fields(x,keys):
 def f(k,v):
  if k=='engine':return enum(v,ENGINES)
  if k=='where':return enum(v,('same-engine-sterile-before-cold-contexts','same-profile-sterile-before-fresh-context','before-product-open','after-cold-reduced','after-profile','profile-finally'))
  if k=='theme':return enum(v,('light','dark'))
  if k=='mode':return enum(v,('normal','cold-reduced','ordinary','live-reduced','live-normal'))
  if k=='motion':return enum(v,('reduce','no-preference'))
  if k in ('visible','focused'):return boolean(v)
  if k in ('gaps','rafGaps'):return nums(v)
  return num(v)
 return subset(x,keys,f)
JSON_TAGS=('STATIC_FRAME_ENV','STATIC_COLD_FRAME_ENV','STATIC_RUNNER_LOAD','STATIC_FOREGROUND','STATIC_ATOMIC_READY','STATIC_KNOWN_OLD_NEGATIVE')
TAGS=JSON_TAGS+('SLEIGH_STATIC','STATIC_ARM_RESULT')
def project_data(tag,x,e,a):
 if tag=='STATIC_KNOWN_OLD_NEGATIVE':return negative(x,e,a)
 if tag=='STATIC_FRAME_ENV':return fields(x,('engine','where','count','elapsed','gaps','visible','focused','firstSix'))
 if tag=='STATIC_COLD_FRAME_ENV':return fields(x,('engine','where','width','height','theme','mode','motion','count','elapsed','gaps','visible','focused','firstSix'))
 if tag=='STATIC_RUNNER_LOAD':return fields(x,('engine','where','width','theme')+(('mode',) if 'mode' in x else ()))
 if tag=='STATIC_FOREGROUND':return subset(x,('before','after'),lambda k,v:subset(v,('visible','focused'),lambda _,b:boolean(b)))
 if tag=='STATIC_ATOMIC_READY':
  out=fields(x,('engine','width','theme','mode','maxCount','readyMs','rafGaps','frames','readyFrames','initialCount','zeroFrames','nodeChanges'))
  out['lastCard']=subset(x['lastCard'],('loaded','fadeDone','identity','portal','aligned','opacity'),lambda k,v:num(v) if k=='opacity' else boolean(v))
  out['independentDOM']=subset(x['independentDOM'],('documentVisible','originCount','paperCount','activeCount','allArt'),lambda k,v:boolean(v) if k=='documentVisible' else num(v))
  return out
 if tag=='STATIC_ARM_RESULT': assert x==f'engine={e} arm={a} result=pass';return x
 if tag=='SLEIGH_STATIC':
  if a=='ordinary':assert x==f'engine={e} mode=ordinary no_christmas_art=1 result=pass';return x
  assert a!='global';w,t=a.split('-');v=r'[0-9]+(?:\.[0-9]+)?';pat=rf'engine={e} width={w} theme={t} settleMs={v} settleFrames={v} entranceAbsolute={v} entranceRelative={v} frames={v} sampleMs={v} drift={v} relative={v} normal=static reduced=static shadow=static result=pass'
  assert re.fullmatch(pat,x);return x
 raise AssertionError('unknown tag')
def project(path,e,a):
 rows=[]
 for l in Path(path).read_text().splitlines():
  for tag in TAGS:
   p='HARK_'+tag+' '
   if l.startswith(p):
    x=json.loads(l[len(p):]) if tag in JSON_TAGS else l[len(p):];rows.append({'kind':tag,'data':project_data(tag,x,e,a)});break
 assert 1<=len(rows)<=64;return rows
def reconstruct(rows,e,a):
 assert type(rows) is list and 1<=len(rows)<=64
 ls=[]
 for x in rows:
  assert set(x)=={'kind','data'};tag=enum(x['kind'],TAGS);v=x['data'];assert project_data(tag,v,e,a)==v
  ls.append('HARK_'+tag+' '+(DUMP(v) if tag in JSON_TAGS else v))
 return '\n'.join(ls)+'\n'
def checkrows(rows,e,a):
 s=reconstruct(rows,e,a)
 neg=[x['data'] for x in rows if x['kind']=='STATIC_KNOWN_OLD_NEGATIVE']
 if not neg:
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'raw';p.write_text(s);subprocess.run([sys.executable,str(HERE/'hark-static-profile-r6-receipt.py'),str(p),e,a],check=True,stdout=subprocess.DEVNULL)
  return s
 assert len(neg)==1 and e=='webkit' and a in ('1440-light','1440-dark');w,theme=a.split('-');w=int(w);h=900
 assert negative(neg[0],e,a)==neg[0]
 def rs(kind):return [x['data'] for x in rows if x['kind']==kind]
 g,cold,atomic,load,foreground=(rs(k) for k in ('STATIC_FRAME_ENV','STATIC_COLD_FRAME_ENV','STATIC_ATOMIC_READY','STATIC_RUNNER_LOAD','STATIC_FOREGROUND'))
 assert not g and len(cold)==2 and len(atomic)==3 and len(foreground)==2
 assert {(x['engine'],x['width'],x['height'],x['theme'],x['mode'],x['motion']) for x in cold}=={(e,w,h,theme,'cold-reduced','reduce'),(e,w,h,theme,'normal','no-preference')}
 assert [(x['engine'],x['width'],x['theme'],x['mode']) for x in atomic]==[(e,w,theme,m) for m in ('normal','live-reduced','live-normal')]
 assert [x['kind'] for x in rows if x['kind'] in ('STATIC_ATOMIC_READY','STATIC_KNOWN_OLD_NEGATIVE')]==['STATIC_KNOWN_OLD_NEGATIVE','STATIC_ATOMIC_READY','STATIC_ATOMIC_READY','STATIC_ATOMIC_READY']
 assert len([x for x in load if x['where']=='before-product-open'])==2 and len([x for x in load if x['where']=='profile-finally'])==1
 static=rs('SLEIGH_STATIC');assert len(static)==1 and static[0].startswith('engine='+e+' width='+str(w)+' theme='+theme+' ')
 assert rs('STATIC_ARM_RESULT')==['engine='+e+' arm='+a+' result=pass']
 return s
def main():
 raw,supp,meta=sys.argv[1:];m=json.loads(Path(meta).read_text());assert set(m)=={'engine','arm','source','priorId','index_before','index_after','seam_before','seam_after','start_utc_ms','start_monotonic_ns','formal_end_monotonic_ns','formal_end_utc_ms'}
 e=enum(m['engine'],ENGINES);a=enum(m['arm'],ARMS);job=jobkey(e,a);assert os.environ['GITHUB_JOB']=='arm' and os.environ['HARK_OLD_JOB']==job
 assert os.environ['GITHUB_ACTIONS']=='true' and os.environ['RUNNER_ENVIRONMENT']=='github-hosted' and os.environ['GITHUB_RUN_ATTEMPT']=='1'
 assert (m['source'],m['priorId'],m['index_before'],m['index_after'],m['seam_before'],m['seam_after'])==(SOURCE,PRIOR,INDEX,INDEX,SEAM,SEAM)
 r=project(raw,e,a);checkrows(r,e,a)
 sr=[]
 if a!='global':assert supp!='-';sr=project(supp,e,'global');checkrows(sr,e,'global')
 else:assert supp=='-'
 start=num(m.pop('start_monotonic_ns'));f=num(m.pop('formal_end_monotonic_ns'));assert start<f<=time.monotonic_ns();elapsed=(f-start+999999)//1000000;end=time.time_ns()//1000000;assert 0<elapsed<=75000 and m['start_utc_ms']<=m['formal_end_utc_ms']<=end and end-m['formal_end_utc_ms']<=60000
 p={**m,'v':1,'run':int(os.environ['GITHUB_RUN_ID']),'T':os.environ['GITHUB_SHA'],'attempt':1,'job':job,'order':ARMS.index(a),'end_utc_ms':end,'elapsed_ms':elapsed,'rc':0,'rows':r,'supplement':sr}
 assert re.fullmatch('[0-9a-f]{40}',p['T']);s=DUMP(p);assert len(s.encode())<=(9000 if e=='webkit' and a in ('1440-light','1440-dark') else 8192)
 with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('proof='+s+'\n')
 print('HARK_OLD_SPLIT_RECEIPT '+s)
if __name__=='__main__':main()
