from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
# B14 candidate-only generated runner. Original immutable old runner is never adapted.
edits=[
("const mobile=innerWidth<=768&&q.position!=='static',expectedPortal=mobile?card:(card.closest('.main-board')||document.body);",
 "const mobile=innerWidth<=768&&q.position!=='static',desktopOwn=innerWidth>768&&routeExact()&&card.matches('.dashboard-container .welcome-card'),expectedPortal=mobile||desktopOwn?card:(card.closest('.main-board')||document.body);"),
("portal:origin?.parentElement===expectedPortal,aligned,cardRect:",
 "portal:origin?.parentElement===expectedPortal&&(!desktopOwn||(q.position!=='static'&&origin.offsetParent===card&&origin.classList.contains('is-paper-holiday')&&origin.classList.contains('is-active'))),aligned,cardRect:"),
("if(origin.parentElement!==card.closest('.main-board'))throw Error('geometry_not_desktop_portal');",
 "const desktopOwn=innerWidth>768&&/^#\\/dashboard(?:\\?|$)/.test(location.hash)&&location.search==='?christmas=1'&&card.matches('.dashboard-container .welcome-card');\n      if(desktopOwn?(getComputedStyle(card).position==='static'||origin.parentElement!==card||origin.offsetParent!==card||!origin.classList.contains('is-paper-holiday')||!origin.classList.contains('is-active')):origin.parentElement!==card.closest('.main-board'))throw Error('geometry_not_desktop_portal');"),
("if(!w||!card||!a||!img?.isConnected||document.querySelector('.winter-snow-origin.is-paper-holiday.is-active .winter-paper-scene > img.winter-scene-sleigh')!==img||origin.parentElement!==card.closest('.main-board')||l.errorCount())throw Error('lifecycle_actual_target');",
 "const desktopOwn=innerWidth>768&&/^#\\/dashboard(?:\\?|$)/.test(location.hash)&&location.search==='?christmas=1'&&card?.matches('.dashboard-container .welcome-card');\n          if(!w||!card||!a||!img?.isConnected||document.querySelector('.winter-snow-origin.is-paper-holiday.is-active .winter-paper-scene > img.winter-scene-sleigh')!==img||(desktopOwn?(getComputedStyle(card).position==='static'||origin.parentElement!==card||origin.offsetParent!==card||!origin.classList.contains('is-paper-holiday')||!origin.classList.contains('is-active')):origin.parentElement!==card.closest('.main-board'))||l.errorCount())throw Error('lifecycle_actual_target');")
]
original=s
for a,b in edits:
 assert s.count(a)==1 and b not in s
 s=s.replace(a,b,1)
rev=s
for a,b in reversed(edits):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert rev==original
assert original.count("f.dom.origins[0].parent==='board'")==s.count("f.dom.origins[0].parent==='board'")==1
p.write_text(s)
