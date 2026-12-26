from pathlib import Path
import os,re,json,sys
phase=sys.argv[1]
assert phase in ('before-prepare','after-prepare','before-container','after-container')
lane=os.environ['HARK_GEOMETRY_LANE'];mode=os.environ['HARK_GEOMETRY_MODE'];engine=os.environ['HARK_GEOMETRY_ENGINE']
assert lane in ('old','candidate') and mode in ('normal','cold-reduced') and engine in ('chromium','webkit')
def read(p):
 try:return Path(p).read_text().strip()
 except OSError:return ''
def pressure(kind):
 line=next((l for l in read('/proc/pressure/'+kind).splitlines() if l.startswith('some ')),'')
 return {k:float(v) for k,v in re.findall(r'(avg10|avg60|avg300|total)=([\d.]+)',line)}
mem={k:int(v) for k,v in re.findall(r'^(MemTotal|MemAvailable|SwapFree):\s+(\d+)\s+kB',read('/proc/meminfo'),re.M)}
cpu={k:int(v) for k,v in re.findall(r'^(usage_usec|nr_periods|nr_throttled|throttled_usec)\s+(\d+)$',read('/sys/fs/cgroup/cpu.stat'),re.M)}
print('HARK_GEOMETRY_HOST_SNAPSHOT '+json.dumps({'lane':lane,'mode':mode,'engine':engine,'phase':phase,'cpu_count':os.cpu_count(),'load':os.getloadavg(),'memory_kb':mem,'cgroup_cpu':cpu,'cpu_pressure':pressure('cpu'),'memory_pressure':pressure('memory'),'io_pressure':pressure('io'),'process_count':sum(p.name.isdigit() for p in Path('/proc').iterdir())},separators=(',',':')))
