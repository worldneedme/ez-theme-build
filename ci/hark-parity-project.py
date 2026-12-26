import json, math, sys
from pathlib import Path
NUM=('created','painted','removed','addedAny','removedAny','frames','socksSeen','visibleFrame','width','height','maxOpacity','down','up','click')
BOOL=('exists','hiddenNow','hasLayer','isConnectedNow','hidden','trusted','connectedAtPaint')
THEME={'light','dark'}
BASE={'voucher-label','notice-detail-responsive','notice-close-theme','global-holiday-and-entry-points'}
ROUNDS={'notice-keyboard','notice-reduced','notice-backdrop','ios-import','keyboard-navigation','winter-scene'}
expected={(0,k) for k in BASE}|{(i,k) for i in [1,2,3] for k in ROUNDS}
def load(s):
    try:
        o=json.loads(s)
        return o if isinstance(o,dict) else {}
    except (ValueError,TypeError,RecursionError): return {}
def n(x):
    return round(x,2) if type(x) in (int,float) and math.isfinite(x) and 0<=x<=10000000 else None
def emit(tag,d): print(tag+' '+json.dumps(d,separators=(',',':'),ensure_ascii=True))
stage,e,path=sys.argv[1:]
assert stage in {'latency','route','notices','eight_width','calendar'} and e in {'chromium','webkit'}
p=Path(path); assert p.is_file() and p.stat().st_size<=16*1024*1024
counts={};cases=set();wide_periods=set();lastcal=None
def count(k):counts[k]=counts.get(k,0)+1
for row in p.read_text(errors='replace').splitlines():
    if len(row)>65536 or '\x1b' in row:continue
    if row.startswith('HARK_OFFLINE_INVITE_RECEIPT '):
        d=load(row.partition(' ')[2]); style=d.get('style')
        if set(d)=={'exists'} and d['exists'] is False:emit('HARK_PARITY_INVITE',{'engine':e,'exists':False})
        if set(d)==set(NUM)|set(BOOL)|{'style'} and all(type(d[k]) is bool for k in BOOL) and style in ('none','auto','empty','missing','other'):
            emit('HARK_PARITY_INVITE',{'engine':e,**{k:d[k] for k in BOOL},**{k:n(d[k]) for k in NUM},'style':style})
    if row.startswith('[HARK 1920 FRAME SAMPLER MISS] '):
        d=load(row.partition('] ')[2]); detail=load(d.get('miss'))
        if d.get('engine')==e and d.get('theme') in ('dark','light') and d.get('ms') in (80,160,250,400) and d.get('attempt') in (1,2,3):
            emit('HARK_PARITY_FRAME',{'engine':e,'theme':d['theme'],'sample':d['ms'],'attempt':d['attempt'],'previous_ms':n(detail.get('previousElapsed')),'actual_ms':n(detail.get('actual'))})
    if row.startswith('HARK_OFFLINE_STOCK_PROXY '):
        d=load(row.partition(' ')[2])
        if set(d)=={'local','rejected','connectRejected'} and all(type(v) is int and 0<=v<=10000000 for v in d.values()):
            emit('HARK_PARITY_NETWORK',{'engine':e,**d})
            if d['local']>0 and d['rejected']==d['connectRejected']==0:count('network')
    if row.startswith('HARK_RECOVERY_PHASE '):
        d=load(row.partition(' ')[2])
        if d.get('engine')==e and d.get('status')=='pass' and type(d.get('round')) is int and isinstance(d.get('phase'),str):cases.add((d['round'],d['phase']))
    if row.startswith('[HARK 1920 WINTER FEEDBACK PASS] '):
        d=load(row.partition('] ')[2]); frames=d.get('frames')
        if d.get('engine')==e and d.get('theme') in ('dark','light') and type(frames) is list:
            v=[n(f.get('time')) for f in frames if type(f) is dict and f.get('ms')==400]
            if len(v)==1 and v[0] is not None and 350<=v[0]<=450:
                wide_periods.add(d['theme'])
                emit('HARK_PARITY_FRAME_PASS',{'engine':e,'theme':d['theme'],'sample':400,'actual_ms':v[0]})
    for prefix,k in (('[HARK WINTER COMPOSITION PASS] ','geometry'),('[HARK WINTER PRECEDING CARD PASS] ','preceding'),
                     ('[HARK WINTER FULL-STRIP INPUT PASS] ','input')):
        if row.startswith(prefix) and load(row[len(prefix):]).get('engine')==e:count(k)
    if row.startswith('{') and stage in ('notices','calendar'):
        d=load(row)
        if stage=='notices' and d.get('by')==e and d.get('phase')=='done' and d.get('close') is True and d.get('details') is True:count('notices')
        if stage=='calendar' and d.get('engine')==e and d.get('pass') is True:
            if d.get('landing') is True:count('landing')
            if d.get('route') in ('more','dashboard') and d.get('theme') in ('light','dark') and d.get('width') in (390,1440):
                count('calendar')
                lastcal={'engine':e,'theme':d['theme'],'width':d['width'],'route':d['route']}
    if stage=='calendar' and ('TimeoutError:' in row or 'Timeout 9000ms exceeded' in row):counts.setdefault('timeout',1)
if lastcal:emit('HARK_PARITY_CALENDAR_LAST',lastcal)
if stage=='calendar':
    import re
    # Match the basename only; never output source paths or messages.
    lines=[]
    for m in re.finditer(r'smoke-demo-oldlayout-calendar\.cjs:([0-9]{1,5}):([0-9]{1,4})',p.read_text(errors='replace')):
        lines.append((int(m[1]),int(m[2])))
        if len(lines)>=5:break
    for line,column in lines:emit('HARK_PARITY_CALENDAR_ASSERTION',{'engine':e,'line':line,'column':column})
summary={'engine':e,'stage':stage,**counts,'route_cases':len(cases),'wide_400':len(wide_periods)}
emit('HARK_PARITY_COUNTS',summary)
ok=counts.get('network')==1
if stage=='latency':ok=ok and cases=={(i,'notice-reduced') for i in [1,2,3]}
if stage=='route':ok=ok and cases==expected
if stage=='notices':ok=ok and counts.get('notices')==10
if stage=='eight_width':ok=ok and counts.get('geometry')==16 and counts.get('preceding')==4 and counts.get('input')==16 and wide_periods==THEME
if stage=='calendar':ok=ok and counts.get('calendar')==(17 if e=='chromium' else 15) and counts.get('landing')==1
sys.exit(0 if ok else 1)
