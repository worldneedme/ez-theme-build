# Generic materializer; no product source writes. Read immutable original offline helper template.
def materialize(original, suffix, output, historical_host, fixture_sha):
    import hashlib,re
    from pathlib import Path
    raw=Path(original).read_bytes()
    # B18 Visual original helper exact immutable byte pin. PRE must verify this hash from public control.
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='9ce83d4fc0dc4600ca055acf6573ed0e80a49de0'
    src=raw.decode('utf-8')
    anchor="const OUT=path.join(runner,'hark-seam-evidence');"
    assert src.count(anchor)==1
    src=src.split(anchor,1)[0]
    assert src.count('@@PREVIOUS_HOST@@')==1 and src.count('@@HISTORICAL_FIXTURE_SHA256@@')==1
    assert re.fullmatch('[a-z0-9.-]+',historical_host) and re.fullmatch('[0-9a-f]{64}',fixture_sha)
    src=src.replace('@@PREVIOUS_HOST@@',historical_host).replace('@@HISTORICAL_FIXTURE_SHA256@@',fixture_sha)
    assert not re.search(r'@@[A-Z0-9_]+@@',src)
    spot='    // Synthetic Max receipt and ornamental regression. This exists only in Actions:'
    assert src.count(spot)==1
    # Extend only the local TEST fixture /shop response with known synthetic Max and trailing Ultra,
    # so a real matched scroll over the Max card is feasible. No production data/API or payment.
    extra="""    if (process.env.HARK_UI_ONLY==='1' && endpoint==='/user/plan/fetch' && new URL(req.frame().url()).hash.split('?')[0]==='#/shop') {
      assert(Array.isArray(data)&&data.length===2);
      const common={...data[0],capacity_limit:30,onetime_price:null};
      data.push({...common,id:5,name:'𝑴𝒂𝒙（演示数据）',month_price:9400,quarter_price:28200,half_year_price:56400,year_price:107160,two_year_price:203040,three_year_price:287820,transfer_enable:380,device_limit:4,content:'<p>演示数据 / 380 GB · 4 台设备</p>'});
      data.push({...common,id:9,name:'Ultra（演示数据）',month_price:18100,quarter_price:54300,half_year_price:108600,year_price:206340,two_year_price:390960,three_year_price:554580,transfer_enable:880,device_limit:8,content:'<p>演示数据 / 880 GB · 8 台设备</p>'});
    }
"""
    src=src.replace(spot,extra+spot,1)
    output=Path(output);assert not output.exists()
    output.write_text(src+'\n'+Path(suffix).read_text(),encoding='utf-8')
