from pathlib import Path
import json,sys
path=Path(sys.argv[1]);engine,arm=sys.argv[2:];assert engine in ('chromium','webkit')
rows=path.read_text().splitlines()
def records(tag):return [json.loads(x[len(tag)+1:]) for x in rows if x.startswith(tag+' ')]
g=records('HARK_STATIC_FRAME_ENV');cold=records('HARK_STATIC_COLD_FRAME_ENV');atomic=records('HARK_STATIC_ATOMIC_READY');load=records('HARK_STATIC_RUNNER_LOAD');foreground=records('HARK_STATIC_FOREGROUND')
marker='HARK_STATIC_ARM_RESULT engine='+engine+' arm='+arm+' result=pass'
assert [x for x in rows if x.startswith('HARK_STATIC_ARM_RESULT ')]==[marker]
static=[x for x in rows if x.startswith('HARK_SLEIGH_STATIC engine=') and x.endswith(' result=pass')]
if arm=='global':
 assert len(g)==1 and not cold and not atomic and not static and not load and not foreground
 assert g[0]['engine']==engine and g[0]['where']=='same-engine-sterile-before-cold-contexts'
elif arm=='ordinary':
 assert not g and len(cold)==1 and not atomic and not load and len(foreground)==1
 x=cold[0];assert (x['engine'],x['width'],x['height'],x['theme'],x['mode'],x['motion'])==(engine,390,844,'light','ordinary','no-preference')
 assert static==['HARK_SLEIGH_STATIC engine='+engine+' mode=ordinary no_christmas_art=1 result=pass']
else:
 wanted={'320-light':(320,700,'light'),'390-dark':(390,844,'dark'),'390-light':(390,844,'light'),'1440-light':(1440,900,'light'),'1440-dark':(1440,900,'dark')}
 w,h,t=wanted[arm]
 assert not g and len(cold)==2 and len(atomic)==4 and len(foreground)==2
 assert {(x['engine'],x['width'],x['height'],x['theme'],x['mode'],x['motion']) for x in cold}=={(engine,w,h,t,'cold-reduced','reduce'),(engine,w,h,t,'normal','no-preference')}
 assert [(x['engine'],x['width'],x['theme'],x['mode']) for x in atomic]==[(engine,w,t,m) for m in ('cold-reduced','normal','live-reduced','live-normal')]
 assert len([x for x in load if x['where']=='before-product-open'])==2 and len([x for x in load if x['where']=='profile-finally'])==1
 assert len(static)==1 and static[0].startswith('HARK_SLEIGH_STATIC engine='+engine+' width='+str(w)+' theme='+t+' ')
print('HARK_STATIC_SPLIT_ARM_RECEIPT engine='+engine+' arm='+arm+' global='+str(len(g))+' sustained='+str(len(cold))+' atomic='+str(len(atomic))+' static='+str(len(static))+' result=pass')
