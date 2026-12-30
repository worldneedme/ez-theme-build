from pathlib import Path
import sys
p=Path(sys.argv[1]);original=p.read_text();s=original
# No new time read, rAF, callback, timer, wait or gate. These are only
# numeric observations derived from existing active-loop values.
edits=[
('id=requestAnimationFrame(()=>{clearTimeout(timer);resolve();});','id=requestAnimationFrame(stamp=>{clearTimeout(timer);resolve(stamp);});'),
('const rafGaps=[],frameStates=[];','const rafGaps=[],frameStates=[];let receivedRafStamp=null;'),
('frameStates.push({ms:Math.round(performance.now()-readyStart),count,eligible,cardOK:cardOK(card),card,art:','frameStates.push({ms:Math.round(performance.now()-readyStart),loopStartMs:now-readyStart,rafStampMs:receivedRafStamp===null?null:receivedRafStamp-readyStart,count,eligible,cardOK:cardOK(card),card,art:'),
('const elapsed=performance.now()-readyStart;','const elapsed=performance.now()-readyStart;frameStates.at(-1).loopEndMs=elapsed;'),
("await nextFrame(readyDeadline).catch(()=>readyFail('frame-deadline'));","receivedRafStamp=await nextFrame(readyDeadline).catch(()=>readyFail('frame-deadline'));"),
('static:r.static,wrappers:r.wrappers});return true','static:r.static,wrappers:r.wrappers,...(phase===\'cold\'?{frameStates:r.ready.frameStates,rafGaps:r.ready.rafGaps}:{})});return true'),
]
for a,b in edits:
 assert s.count(a)==1 and b not in s
 s=s.replace(a,b,1)
rev=s
for a,b in reversed(edits):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert rev==original
for token in ('performance.now()','requestAnimationFrame(','setTimeout(','clearTimeout(','cancelAnimationFrame(','await nextFrame('):
 assert original.count(token)==s.count(token),(token,original.count(token),s.count(token))
p.write_text(s)
