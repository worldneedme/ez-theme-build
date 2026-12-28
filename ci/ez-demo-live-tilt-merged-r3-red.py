import json,pathlib,re,sys,math
p=pathlib.Path(sys.argv[1]);assert p.stat().st_size<=32768
lines=p.read_text().splitlines();assert 0<len(lines)<=10
keys={'0_title','0_date','1_title','1_date','miss','points','border','clip','contrast','pressed','scale','m42','depth','active','glow','plannedX','plannedY','plannedBounds','plannedErrX','plannedErrY','rx','ry','trusted','touch','mouse','actualX','actualY','actualBounds','actualErrX','actualErrY','delta','down','up','frames','firstMiss','card','m41','awaySet','awayPx','originX','originY','boxW','boxH','centerDx','centerDy','eventCode','connected','displayed','captureCount','clickCount','pointerCount','sameEventCard','captureVisible','captureCentered','bubbleLifecycle'}
def safe(x,level=0):
    assert level<=3
    if x is None or type(x) is bool:return
    if type(x) in (int,float):assert math.isfinite(x) and abs(x)<=4096
    elif type(x) is list:
        assert len(x)<=4
        for v in x:safe(v,level+1)
    elif type(x) is dict:
        assert len(x)<=18 and set(x)<=keys
        for v in x.values():safe(v,level+1)
    else:raise AssertionError()
phases='idle|native-hold|hold-optics|native-follow|drag-reset|tap-rebound|trusted-tap-optics|rebound-visibility|detail-scroll-close|reduced'
for line in lines:
    m=re.fullmatch(r'(EZ_TILT_RED (?:(?:width=[0-9]{3,4} height=[0-9]{3,4} theme=(?:dark|light) phase=(?:'+phases+r'))|phase=(?:setup|setup-or-reduced)) id=[0-9]{3}) metrics=(\{[^\n]*\})',line)
    assert m and len(line)<=3072
    x=json.loads(m.group(2));assert type(x) is dict;safe(x)
    print(m.group(1)+' metrics='+json.dumps(x,sort_keys=True,separators=(',',':')))
