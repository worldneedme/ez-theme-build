"""Blank-only safe output; actual rc unchanged by telemetry."""
from pathlib import Path
import json,sys,math

def req(v):
 if not v:raise ValueError('blank projection rejected')
def number(v):req(type(v) in (int,float) and math.isfinite(v) and 0<=v<=30000);return v
def main():
 p=Path(sys.argv[1]);rc=int(sys.argv[2]);req(p.is_file() and not p.is_symlink() and p.stat().st_size<=1024*1024)
 rows=[];sterile=[]
 for l in p.read_text(errors='replace').splitlines():
  if l.startswith('HARK_LONG_BLANK '):rows.append(json.loads(l.split(' ',1)[1]))
  if l.startswith(('HARK_STATIC_FRAME_ENV ','HARK_STATIC_COLD_FRAME_ENV ')):
   _,r=l.split(' ',1);x=json.loads(r);req(x['engine']=='webkit' and type(x['count']) is int and x['visible'] is True and x['focused'] is True and len(x['gaps'])<=512)
   gaps=[number(n) for n in x['gaps']];sterile.append({'count':x['count'],'elapsed_ms':number(x['elapsed']),'max_gap_ms':max(gaps) if gaps else None,'first_six_ms':number(x['firstSix']),'sustained':x['where']=='same-profile-sterile-before-fresh-context'})
 req(len(sterile)==2 and sterile[0]['count']==6 and sterile[1]['count']>=6 and sterile[1]['max_gap_ms']<=100)
 req(len(rows)==1);x=rows[0];keys={'frames','qualified','ready_ms','visible','focused','expired','gaps_count','max_gap_ms','p50_gap_ms','p90_gap_ms','pass','diagnostic_only','release_eligible'};req(set(x)==keys)
 for k in ('frames','qualified','gaps_count'):req(type(x[k]) is int and 0<=x[k]<=512)
 for k in ('ready_ms','max_gap_ms','p50_gap_ms','p90_gap_ms'):
  if x[k] is not None:number(x[k])
 for k in ('visible','focused','expired','pass'):req(type(x[k]) is bool)
 req(x['diagnostic_only'] is True and x['release_eligible'] is False and x['pass']==(rc==0) and x['qualified']<=x['frames'] and x['gaps_count']==max(0,x['frames']-1))
 if x['pass']:req(x['qualified']==6 and x['ready_ms']<=2500 and x['visible'] and x['focused'] and not x['expired'])
 print('HARK_LONG_BLANK_SAFE '+json.dumps({'native_rc':rc,'sterile':sterile,'blank':x},separators=(',',':'),allow_nan=False),flush=True)
if __name__=='__main__':
 try:main()
 except Exception:print('HARK_LONG_BLANK_SAFE_UNAVAILABLE diagnostic_only=1 release_eligible=0',flush=True);raise SystemExit(78)
