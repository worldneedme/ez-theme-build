import subprocess,sys
from pathlib import Path
src=Path(sys.argv[1])
def git(*a): return subprocess.check_output(['git','-C',src,*a])
base='323323c2a62addc12972ace3f5c255cb063d95de'
candidate='7b7318f5debc84ae59ad3f319092f1d4b35aea87'
assert git('rev-parse','HEAD').decode().strip()==candidate
assert git('rev-list','--parents','-1','HEAD').decode().strip()==candidate+' '+base
assert not git('status','--porcelain=v1','--untracked-files=all')
expected={
 'src/assets/styles/components/_winter-snow.scss':('7c2b5b9d9b22ef5a6fe4aa4467408685642dadea','acaf36376ba3d920d5c66ec328fe4e562da11c9a'),
 'src/components/common/WinterCardSnow.vue':('245b154bbab29f8d81494d1d1b86fc146e399650','bda72ea048b064ce2dcd4d2eb4dca06f23c0fc6f')}
rows=git('diff-tree','--raw','--no-abbrev','--no-renames','-r','-z',base,candidate).split(b'\x00')
assert rows[-1]==b'' and len(rows)==5
seen=set()
for a,p in zip(rows[:-1:2],rows[1:-1:2]):
 path=p.decode();m,n,b,c,s=a.decode().split()
 assert (m,n,s)==(':100644','100644','M') and path in expected and (b,c)==expected[path] and path not in seen
 assert git('hash-object',path).decode().strip()==c
 seen.add(path)
assert seen==set(expected)
for path in ('index.html','.env.production','src/config/index.js','src/utils/registrationPresentation.js','src/composables/useTheme.js','package.json','package-lock.json','vite.config.js','public/css/hark-ios-fade.css','src/views/dashboard/Dashboard.vue','src/views/shop/Shop.vue','.github','theme','server-only'):
 assert git('rev-parse',base+':'+path)==git('rev-parse',candidate+':'+path)
vue='src/components/common/WinterCardSnow.vue'; css='src/assets/styles/components/_winter-snow.scss'
oldvue=git('show',base+':'+vue).decode();newvue=git('show',candidate+':'+vue).decode()
for fn in ('requestAnimationFrame','cancelAnimationFrame','setInterval','setTimeout','addEventListener','new IntersectionObserver','handleVisibilityChange','handleMotionMqlChange'):
 assert oldvue.count(fn)==newvue.count(fn),fn
oldcss=git('show',base+':'+css).decode();newcss=git('show',candidate+':'+css).decode()
def keyframe(x):return x[x.index('@keyframes wxPaperSnowDrift'):x.index('@keyframes winter-ridge-shimmer')]
assert keyframe(oldcss)==keyframe(newcss)
assert 'wxPaperSleighWestToEast' not in newcss and 'rotate(300%208%208)' in newcss
print('HARK_SNOW_SOURCE source_diff_paths=2 prior_theme_notice_shop_exact=1 per_frame_js_added=0')
print('HARK_DEMO_SOURCE base='+base+' candidate='+candidate+' changed=2 theme_and_registration_exact=1')
