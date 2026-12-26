from pathlib import Path
import json,sys
p=Path(sys.argv[1]);s=p.read_text()
anchor=" try{\n  browser=await launch();try{await harkSterileFrameReady(browser,which,'same-engine-sterile-before-cold-contexts');}"
assert s.count(anchor)==1
s=s[:s.index(anchor)]
edits=json.loads("[[\"   const result=await p.evaluate(async ({selector,profile})=>{\",\"   const result=await p.evaluate(async ({selector,profile,expectedBase})=>{\"],[\"location.origin==='https://ez1105-hark-demo.vercel.app'&&\",\"location.origin===expectedBase&&\"],[\"  },{selector,profile});\",\"  },{selector,profile,expectedBase:site.base});\"],[\"return {loaded:card.classList.contains('card-animate'),fadeDone,identity,opacity:Number(q.opacity),portal:origin?.parentElement===expectedPortal,aligned};\",\"return {loaded:card.classList.contains('card-animate'),fadeDone,identity,opacity:Number(q.opacity),portal:origin?.parentElement===expectedPortal,aligned,cardRect:[rect.left,rect.top,rect.width],anchorRect:box?[box.left,box.top,box.width]:null,expectedY:y,delta:box?[box.left-rect.left,box.top-y,box.width-rect.width]:null};\"],[\"frameStates.push({ms:Math.round(performance.now()-readyStart),count,eligible,cardOK:cardOK(card)});\",\"frameStates.push({ms:Math.round(performance.now()-readyStart),count,eligible,cardOK:cardOK(card),card,art:n?{complete:n.complete,natural:[n.naturalWidth,n.naturalHeight],connected:n.isConnected}:null});\"]]")
for a,b in edits:
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
s+=Path(sys.argv[2]).read_text()
p.write_text(s)
