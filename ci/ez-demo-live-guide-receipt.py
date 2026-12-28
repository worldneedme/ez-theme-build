import json,pathlib,sys,re,struct,math
p=pathlib.Path(sys.argv[1]);assert p.is_dir() and not p.is_symlink()
pairs={(e,w,h,t) for e in ('chromium','webkit') for w,h in ((1440,900),(390,1000)) for t in ('light','dark')}
sizes={}
for e,w,h,t in pairs:
 for s in ('before','after','comparison'):
  sizes[f'{e}-{w}x{h}-{t}-{s}.png']=(2*w+24,h+80) if s=='comparison' else (w,h)
r=json.loads((p/'receipt.json').read_text())
assert len(r['rows'])==8 and {(x['engine'],x['w'],x['h'],x['theme']) for x in r['rows']}==pairs
for x in r['rows']:
 e,w,h,t=x['engine'],x['w'],x['h'],x['theme']
 d=x['cropDimensions'];assert set(d)=={'before','after','comparison'}
 aw,ah=d['before'];bw,bh=d['after'];cw,ch=d['comparison']
 assert all(isinstance(v,int) for v in (aw,ah,bw,bh,cw,ch))
 assert 220<=aw<=w and 220<=bw<=w and 60<=ah<=h and 60<=bh<=h
 assert abs(aw-bw)<=1 and abs(ah-bh)<=1 and cw==aw+bw+24 and ch==max(ah,bh)+80
 sizes[f'{e}-{w}x{h}-{t}-guide-closeup.png']=(cw,ch)
assert {x.name for x in p.iterdir()}==set(sizes)|{'receipt.json'}
for f in p.iterdir():
 assert f.is_file() and not f.is_symlink() and 0<f.stat().st_size<=8388608
 if f.suffix=='.png':
  b=f.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==sizes[f.name]
r=json.loads((p/'receipt.json').read_text());assert set(r)=={'source','rows','screenshots','synthetic','sourceDiffPaths','deployed','production'}
assert r['source']==__import__('os').environ['DIRECT_PRIOR_SOURCE'] and r['screenshots']==32 and r['synthetic'] is True and r['sourceDiffPaths']==1 and r['deployed'] is True and r['production'] is False
assert len(r['rows'])==8 and {(x['engine'],x['w'],x['h'],x['theme']) for x in r['rows']}==pairs
for x in r['rows']:
 assert set(x)=={'engine','w','h','theme','before','after','stackPath','dashboardPath','themeRoundtrip','closePaths','linkImage','noOverflow','modalBox','headerContrast','darkVisualExact','authoredIntegrity','normalDarkInlineExact','runtimeThemeEvents','runtimeThemeComplete','guideBefore','guideAfter','authoredBefore','authoredAfter','missingBefore','missingAfter','extraBefore','extraAfter','cropDimensions'}
 assert all(x[k]==1 for k in ('stackPath','dashboardPath','themeRoundtrip','linkImage','noOverflow','darkVisualExact','authoredIntegrity','normalDarkInlineExact','runtimeThemeComplete')) and x['closePaths']==2 and x['runtimeThemeEvents']==2
 assert len(x['headerContrast'])==3 and all(isinstance(n,(int,float)) and math.isfinite(n) and 1<=n<=21 for n in x['headerContrast'])
 assert len(x['modalBox'])==2 and all(isinstance(n,(int,float)) and math.isfinite(n) and n>0 for n in x['modalBox'])
 for s in ('before','after'):
  assert len(x[s])==5
  for a in x[s]:
   assert set(a)=={'fg','bg','contrast'} and len(a['fg'])==len(a['bg'])==3
   assert all(isinstance(n,(int,float)) and math.isfinite(n) and 0<=n<=255 for n in a['fg']+a['bg'])
   assert 1<=a['contrast']<=21
 assert x['before']==x['after']
 if x['theme']=='light':
  assert all(a['fg']==[31,41,55] and a['contrast']>=4.5 for a in x['after'][:2])
  assert all(a['contrast']>=4.5 for a in x['after'][2:])
 assert x['authoredBefore']==x['authoredAfter']
 assert x['missingBefore']==x['missingAfter'] and x['missingAfter']['paint'][3]==0
 assert x['missingAfter']['title']['contrast']>=4.5 and x['missingAfter']['text']['contrast']>=4.5
 before,after=x['extraBefore'],x['extraAfter']
 assert set(before)==set(after)=={'actualBar','neighborBar','authoredBar','missingBar','muted','link','outside','outer','outerImageAbsent','rootPanel','panelToken','rootStrong','panelStrong'}
 assert all(before[k]==after[k] for k in ('neighborBar','authoredBar','missingBar'))
 assert before['actualBar']['visible'] is False and before['actualBar']['paddingLeft']==0
 assert after['actualBar']['contrast']>=3
 assert before['authoredBar']['visible'] is False and before['missingBar']['visible'] is False
 assert before['outside']==after['outside'] and before['outer']==after['outer'] and after['outer'][3]==0
 assert before['outerImageAbsent'] is after['outerImageAbsent'] is True
 assert before['rootPanel']==after['rootPanel']=='rgba(255,255,255,.08)' and before['rootStrong']==after['rootStrong']=='#ffffff'
 dark=x['theme']=='dark'
 for bar,color in ((after['actualBar'],[255,107,97,1] if dark else [232,56,47,1]),(after['neighborBar'],[255,122,112,1])):
  assert set(bar)=={'visible','contentEmpty','relative','absolute','paddingLeft','font','left','top','width','height','radius','paint','opacity','titleGap','fits','contrast'}
  assert all(bar[k] is True for k in ('visible','contentEmpty','relative','absolute','fits'))
  assert bar['paddingLeft']==11 and bar['width']==3 and bar['left']==0 and bar['radius']==2 and bar['opacity']==1
  assert abs(bar['top']-bar['font']*.32)<=.03 and abs(bar['height']-bar['font']*.9)<=.03 and bar['titleGap']>=bar['width']+6
  assert bar['paint']==color
 assert before['panelStrong']=='#ffffff' and after['panelStrong']==('#f3f4f6' if dark else '#111827')
 if dark:
  m=re.fullmatch(r'rgba\((\d+),(\d+),(\d+),((?:0?\.\d+)|\d+)\)',after['panelToken'])
  assert m and [float(v) for v in m.groups()]==[255,255,255,.035]
 else: assert after['panelToken']=='#f7f8fa'
 for name in ('width','radius','padding','margin','titleGap','listMargin'):
  assert x['guideBefore'][name]==x['guideAfter'][name]
 p=x['guideBefore']
 assert len(p['paint'])==4 and all(abs(a-b)<.005 for a,b in zip(p['paint'],[255,255,255,.08]))
 assert len(p['border'])==4 and all(abs(a-b)<.005 for a,b in zip(p['border'],[255,255,255,.12 if dark else .18]))
 for p in (x['guideAfter'],x['authoredAfter']):
  assert set(p)=={'paint','border','width','radius','padding','margin','titleGap','listMargin','title','text'}
  expected=[255,255,255,.035] if dark else [247,248,250,1]
  assert len(p['paint'])==4 and all(abs(a-b)<.005 for a,b in zip(p['paint'],expected))
  assert p['border']==([45,50,60,1] if dark else [236,238,242,1])
  assert p['width']==1 and p['radius']==12 and p['padding']==[14,14,14,15] and p['margin']==[24,24]
  assert all(k['visible'] is True and 4.5<=k['contrast']<=21 for k in (p['title'],p['text']))
 assert all(k['visible'] is True and 4.5<=k['contrast']<=21 for k in (after['muted'],after['link']))
 assert x['guideAfter']['title']['fg']==([243,244,246] if dark else [17,24,39])
 assert x['guideAfter']['text']['fg']==([180,188,200] if dark else [75,85,99])
 assert after['muted']['fg']==([154,163,176] if dark else [100,107,120])
 assert after['link']['fg']==([255,122,112] if dark else [200,40,31])

print('HARK_NOTICE_ARTIFACT allowlisted_png=32 receipt=1 rows=8 stack_and_manual=1 theme_roundtrip=1 production=0')
