import json,pathlib,sys,re,struct,math
p=pathlib.Path(sys.argv[1]);assert p.is_dir() and not p.is_symlink()
pairs={(e,w,h,t) for e in ('chromium','webkit') for w,h in ((1440,900),(390,1000)) for t in ('light','dark')}
sizes={}
for e,w,h,t in pairs:
 for s in ('before','after','comparison'):
  sizes[f'{e}-{w}x{h}-{t}-{s}.png']=(2*w+24,h+80) if s=='comparison' else (w,h)
assert {x.name for x in p.iterdir()}==set(sizes)|{'receipt.json'}
for f in p.iterdir():
 assert f.is_file() and not f.is_symlink() and 0<f.stat().st_size<=8388608
 if f.suffix=='.png':
  b=f.open('rb').read(24);assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==sizes[f.name]
r=json.loads((p/'receipt.json').read_text());assert set(r)=={'source','rows','screenshots','synthetic','candidateScopePaths','candidate','comparisonBaseline','deployed','production'}
assert r['source']=='e576d9ebaa8473ed5166ff199e1a25415aa2b616' and r['screenshots']==24 and r['synthetic'] is True and r['candidateScopePaths']==6 and r['candidate']=='30b41888af7080c6dff8793ecd0c6e49819456c1' and r['comparisonBaseline']=='historical-e576d9eb' and r['deployed'] is True and r['production'] is False
assert len(r['rows'])==8 and {(x['engine'],x['w'],x['h'],x['theme']) for x in r['rows']}==pairs
for x in r['rows']:
 assert set(x)=={'engine','w','h','theme','before','after','stackPath','dashboardPath','themeRoundtrip','closePaths','linkImage','noOverflow','modalBox','headerContrast','darkVisualExact','authoredIntegrity','normalDarkInlineExact','runtimeThemeEvents','runtimeThemeComplete','visibleToggleClicks','visibleToggleReopens'}
 assert all(x[k]==1 for k in ('stackPath','dashboardPath','themeRoundtrip','linkImage','noOverflow','darkVisualExact','authoredIntegrity','normalDarkInlineExact','runtimeThemeComplete')) and x['closePaths']==2 and x['runtimeThemeEvents']==2 and x['visibleToggleClicks']==2 and x['visibleToggleReopens']==2
 assert len(x['headerContrast'])==3 and all(isinstance(n,(int,float)) and math.isfinite(n) and 1<=n<=21 for n in x['headerContrast'])
 assert len(x['modalBox'])==2 and all(isinstance(n,(int,float)) and math.isfinite(n) and n>0 for n in x['modalBox'])
 for s in ('before','after'):
  assert len(x[s])==5
  for a in x[s]:
   assert set(a)=={'fg','bg','contrast'} and len(a['fg'])==len(a['bg'])==3
   assert all(isinstance(n,(int,float)) and math.isfinite(n) and 0<=n<=255 for n in a['fg']+a['bg'])
   assert 1<=a['contrast']<=21
 if x['theme']=='light':
  assert all(a['fg']==[255,255,255] and a['contrast']<2 for a in x['before'][:2])
  assert all(a['fg']==[31,41,55] and a['contrast']>=4.5 for a in x['after'][:2])
  assert x['before'][2:]==x['after'][2:] and all(a['contrast']>=4.5 for a in x['after'][2:])
  assert [a['bg'] for a in x['before'][:2]]==[a['bg'] for a in x['after'][:2]]
 else: assert x['before']==x['after']
print('HARK_NOTICE_ARTIFACT allowlisted_png=24 receipt=1 rows=8 stack_and_manual=1 theme_roundtrip=1 live_demo=1 production=0')