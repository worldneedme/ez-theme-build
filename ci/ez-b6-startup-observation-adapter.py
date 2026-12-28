"""Diagnostic-only observer extraction after original measured outcome is recorded."""
from pathlib import Path
import sys
def transform(s):
 def one(a,b):
  nonlocal s
  assert s.count(a)==1;s=s.replace(a,b,1)
 one('const readyStart=performance.now(),readyDeadline=readyStart+2500;', '''const readyStart=performance.now(),readyDeadline=readyStart+2500;
   const startupObservation=()=>{try{const snap=window.__ezStartupObservationSnapshot;return {readyStart,observation:typeof snap==='function'?snap():null};}catch{return {readyStart,observation:null};}};''')
 one('resourceSummary:resourceSummary(),dom:independentDOM()}','resourceSummary:resourceSummary(),dom:independentDOM(),startupObservation:startupObservation()}')
 one('ready.independentDOM=independentDOM();','ready.independentDOM=independentDOM();\n   ready.startupObservation=startupObservation();')
 one('frameStates:v.frameStates,rafGaps:v.rafGaps,resourceSummary:v.resourceSummary','frameStates:v.frameStates,rafGaps:v.rafGaps,resourceSummary:v.resourceSummary,startupObservation:v.startupObservation')
 one('wrappers:r.wrappers});return true','wrappers:r.wrappers,frameStates:r.ready.frameStates,rafGaps:r.ready.rafGaps,startupObservation:r.ready.startupObservation});return true')
 return s
if __name__=='__main__':
 p=Path(sys.argv[1]);p.write_text(transform(p.read_text()),encoding='utf-8')
