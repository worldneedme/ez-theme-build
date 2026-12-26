from pathlib import Path
import subprocess as sp,sys,re
root=Path(sys.argv[1]).resolve()
def g(*args): return sp.check_output(['git','-C',str(root),*args],text=True).strip()
head='30b41888af7080c6dff8793ecd0c6e49819456c1';base='7b7318f5debc84ae59ad3f319092f1d4b35aea87'
assert g('rev-parse','HEAD')==head and g('rev-list','--parents','-1','HEAD')==head+' ee1bc542bbf825f4166ef8c40175b803b3b95829'
assert g('rev-list','--parents','-1','HEAD^')=='ee1bc542bbf825f4166ef8c40175b803b3b95829 '+base
assert g('status','--porcelain')==''
expect={'index.html':'6f0ab529df67c2018a6666a2445de3ac011df6d0','public/landing01.html':'d5a9befcad13eff43c6b67dfe19bc301e12e7048','public/seasonal-pointer-20261210-demo-overlap-r7.js':'81aa976bd446cfa91efe5fa87a3d2b5543ce89e4','src/components/common/WinterCardSnow.vue':'e104098be2a325a5d4f1f589fec930a2c95f12a3','src/views/layout/MainBoard.vue':'8d688b2989eff9ba411aecf31a9dbcbc4023971e','src/views/docs/DocDetail.vue':'83729e80c17e7334b22cca803fe7d958295c0a83'}
a,b=[{line.split('\t')[1]:line.split('\t')[0] for line in g('ls-tree','-r',sha).splitlines()} for sha in (base,head)]
assert a.keys()==b.keys() and {k for k in a if a[k]!=b[k]}==set(expect)
assert all(g('hash-object',name)==blob and b[name].endswith(blob) and not (root/name).is_symlink() for name,blob in expect.items())
assert g('diff','--check',base,head)==''
assert 'core.sshCommand' not in g('config','--local','--list')
print('HARK_DEMO_COMBINED_SOURCE result=pass source_diff_paths=6 holiday_cutoff=1230 topbar=1 doc_carousel=1 all_other_paths_exact=1')
