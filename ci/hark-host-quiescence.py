from pathlib import Path
import json,math,sys,time
lane,mode=sys.argv[1:];assert lane in ('old','candidate') and mode in ('normal','cold-reduced')
LIMIT={'cpu':10.0,'io':5.0,'memory':0.1}; FIXED_WAIT=30.; INTERVAL=5.; TOTAL=90.
start=time.monotonic();deadline=start+TOTAL
def emit(tag,**v):
 print(tag+' '+json.dumps({'scope':'geometry','lane':lane,'mode':mode,'elapsed_s':round(time.monotonic()-start,3),**v},separators=(',',':'),allow_nan=False),flush=True)
def fail(reason):
 emit('HARK_HOST_READY',result='fail',reason=reason);raise SystemExit(1)
def sample():
 out={}
 for k in LIMIT:
  rows=[l for l in Path('/proc/pressure/'+k).read_text().splitlines() if l.startswith('some ')]
  if len(rows)!=1:raise ValueError('pressure')
  f=dict(a.split('=',1) for a in rows[0].split()[1:]);total=int(f['total']);avg10=float(f['avg10'])
  if total<0 or not math.isfinite(avg10) or not 0<=avg10<=100:raise ValueError('pressure')
  out[k]={'total_us':total,'avg10':avg10}
 cpu={}
 for row in Path('/sys/fs/cgroup/cpu.stat').read_text().splitlines():
  k,v=row.split()
  if k in ('nr_throttled','throttled_usec'):cpu[k]=int(v)
 if set(cpu)!={'nr_throttled','throttled_usec'} or any(x<0 for x in cpu.values()):raise ValueError('throttle')
 out['throttle']=cpu;return time.monotonic(),out
emit('HARK_HOST_READY',result='begin',fixed_wait_s=FIXED_WAIT,interval_s=INTERVAL,max_s=TOTAL,threshold=LIMIT,consecutive=3)
time.sleep(FIXED_WAIT)
if time.monotonic()>=deadline:fail('deadline')
try:prev_t,prev=sample()
except (OSError,ValueError,KeyError):fail('metric_unavailable')
streak=0;ordinal=0
while time.monotonic()+INTERVAL<=deadline:
 time.sleep(INTERVAL)
 try:now_t,now=sample()
 except (OSError,ValueError,KeyError):fail('metric_unavailable')
 dt=now_t-prev_t
 if now_t>deadline:fail('deadline')
 delta={k:now[k]['total_us']-prev[k]['total_us'] for k in LIMIT};throttle={k:now['throttle'][k]-prev['throttle'][k] for k in now['throttle']}
 if not math.isfinite(dt) or dt<=0 or min(delta.values())<0 or min(throttle.values())<0:fail('metric_nonmonotonic')
 pct={k:100*v/(dt*1_000_000) for k,v in delta.items()}
 valid=4.5<=dt<=6.5 and all(math.isfinite(pct[k]) and 0<=pct[k]<=LIMIT[k] and now[k]['avg10']<=LIMIT[k] for k in LIMIT) and not any(throttle.values())
 streak=streak+1 if valid else 0;ordinal+=1
 emit('HARK_HOST_READY_SAMPLE',ordinal=ordinal,interval_s=round(dt,3),delta_us=delta,stall_pct={k:round(v,4) for k,v in pct.items()},avg10={k:now[k]['avg10'] for k in LIMIT},throttle_delta=throttle,valid=valid,streak=streak)
 if streak==3:
  emit('HARK_HOST_READY',result='pass',samples=ordinal,streak=streak,prebrowser=1);raise SystemExit(0)
 prev_t,prev=now_t,now
fail('deadline_no_ready_streak')
