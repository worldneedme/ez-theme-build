import pathlib,sys
p=pathlib.Path(sys.argv[1])
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1: raise RuntimeError('A1 witness anchor')
 s=s.replace(a,b,1)
once("const nextFrame=deadline=>new Promise((resolve,reject)=>{", """    // Approved A4 layout oracle (retained by snowbank A): use the already-sampled scene width, not product JS/styles.
    const a1Center=(a,b,z)=>{
      const W=b[2],mobile=innerWidth<=768;
      const fit=mobile?Math.min(1,W/255):1;
      const ink=(mobile?72:106)*fit*.70;
      const snowmanInk=(mobile?107*16/113:107*21.4/113)*fit*.89;
      const expected=Math.min((mobile ? .745 : .75)*W,.935*W-(ink+snowmanInk)/2-10);
      const actual=a[0]+a[2]/2-b[0];
      return {center:actual,expected,centerError:Math.abs(actual-expected),widthError:Math.abs(a[2]-220/218*ink),shadowWidthError:Math.abs(z[2]-.92*ink)};
    };
    const a1OK=m=>m.centerError<=.2&&m.widthError<=.2&&m.shadowWidthError<=.2;
    const nextFrame=deadline=>new Promise((resolve,reject)=>{""")
once("const ph=(a[0]+a[2]/2-b[0])/b[2];","ready.lastCenter=a1Center(a,b,z);")
once("&&ph>.49&&ph<.55&&","&&a1OK(ready.lastCenter)&&")
once("phase:(a[0]+a[2]/2-b[0])/b[2],animation:","phase:(a[0]+a[2]/2-b[0])/b[2],a1:a1Center(a,b,s),animation:")
once("center:r.phase>.49&&r.phase<.55,","center:a1OK(r.a1),")
once("maxCenter:Math.max(...all.map(r=>r.phase)),static:","maxCenter:Math.max(...all.map(r=>r.phase)),maxCenterError:Math.max(...all.map(r=>r.a1.centerError)),maxCenterWidthError:Math.max(...all.map(r=>r.a1.widthError)),maxCenterShadowWidthError:Math.max(...all.map(r=>r.a1.shadowWidthError)),static:")
once("&&q.minCenter>.49&&q.maxCenter<.55&&q.static","&&q.maxCenterError<=.2&&q.maxCenterWidthError<=.2&&q.maxCenterShadowWidthError<=.2&&q.static")
p.write_text(s)
