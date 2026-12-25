"""Deterministic bounded PNG8 to animated GIF for synthetic Actions evidence only."""
import binascii,hashlib,struct,zlib
from pathlib import Path
PNG=b'\x89PNG\r\n\x1a\n'
LIMIT=8*1024*1024
DELAY=75
FRAME_COUNT=13

def png_rgb(path,size):
    return png_rgb_bytes(Path(path).read_bytes(),size)

def png_rgb_bytes(b,size):
    assert b.startswith(PNG) and 0<len(b)<=LIMIT
    pos=8; hdr=None; ids=[]; palette=None; trans=None; ended=False
    while pos<len(b):
        assert pos+12<=len(b)
        n,kind=struct.unpack_from('>I4s',b,pos)
        assert n<=LIMIT and pos+12+n<=len(b)
        data=b[pos+8:pos+8+n]
        assert binascii.crc32(kind+data)&0xffffffff==struct.unpack_from('>I',b,pos+8+n)[0]
        pos+=12+n
        if kind==b'IHDR':
            assert hdr is None and n==13 and not ids
            hdr=struct.unpack('>IIBBBBB',data)
        elif kind==b'PLTE':
            assert hdr and not ids and palette is None and n%3==0 and 3<=n<=768
            palette=data
        elif kind==b'tRNS':
            assert hdr and not ids and trans is None
            trans=data
        elif kind==b'IDAT':
            assert hdr is not None
            ids.append(data)
        elif kind==b'IEND':
            assert n==0 and pos==len(b);ended=True;break
        else:
            assert kind[0]&32, 'unsupported critical PNG chunk'
    assert ended and hdr and ids
    w,h,depth,ctype,comp,filt,interlace=hdr
    assert (w,h)==tuple(size) and 0<w<=4096 and 0<h<=4096 and w*h<=2000000
    assert depth==8 and ctype in (0,2,3,4,6) and (comp,filt,interlace)==(0,0,0)
    channels={0:1,2:3,3:1,4:2,6:4}[ctype];stride=w*channels; need=h*(stride+1)
    obj=zlib.decompressobj();raw=obj.decompress(b''.join(ids),need+1)
    assert len(raw)==need and obj.eof and not obj.unconsumed_tail and not obj.unused_data
    previous=bytearray(stride);rgb=bytearray()
    for y in range(h):
        row=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)]);method=raw[y*(stride+1)]
        assert method in (0,1,2,3,4)
        if method:
            for x in range(stride):
                a=row[x-channels] if x>=channels else 0;d=previous[x];c=previous[x-channels] if x>=channels else 0
                if method==1:v=a
                elif method==2:v=d
                elif method==3:v=(a+d)//2
                else:
                    p=a+d-c;pa,pb,pc=abs(p-a),abs(p-d),abs(p-c)
                    v=a if pa<=pb and pa<=pc else d if pb<=pc else c
                row[x]=(row[x]+v)&255
        if ctype==2:
            assert trans is None
            rgb.extend(row)
        elif ctype==6:
            assert all(v==255 for v in row[3::4]),'nonopaque screenshot'
            rgb.extend(bytearray(v for j,v in enumerate(row) if j%4!=3))
        elif ctype==0:
            assert trans is None
            for v in row:rgb.extend((v,v,v))
        elif ctype==4:
            assert all(v==255 for v in row[1::2]),'nonopaque screenshot'
            for v in row[::2]:rgb.extend((v,v,v))
        else:
            assert palette is not None and (trans is None or all(v==255 for v in trans))
            for v in row:
                assert 3*v+3<=len(palette)
                rgb.extend(palette[3*v:3*v+3])
        previous=row
    assert len(rgb)==w*h*3
    return bytes(rgb)

def key(r,g,b):return (r>>3)*1024+(g>>3)*32+(b>>3)
def palette_for(frames):
    hist={}
    for frame in frames:
        for r,g,b in zip(frame[0::3],frame[1::3],frame[2::3]):
            k=key(r,g,b)
            a=hist.get(k)
            if a is None:hist[k]=[1,r,g,b]
            else:a[0]+=1;a[1]+=r;a[2]+=g;a[3]+=b
    cent={k:tuple(v[i]/v[0] for i in (1,2,3)) for k,v in hist.items()}
    boxes=[sorted(hist)]
    def rank(box):
        ranges=[max(cent[k][i] for k in box)-min(cent[k][i] for k in box) for i in range(3)]
        axis=max(range(3),key=lambda i:ranges[i])
        return ranges[axis]*sum(hist[k][0] for k in box)**0.5,axis
    while len(boxes)<256:
        eligible=[(rank(box)[0],-j,j,rank(box)[1]) for j,box in enumerate(boxes) if len(box)>1]
        if not eligible:break
        _,_,j,axis=max(eligible);box=sorted(boxes.pop(j),key=lambda k:(cent[k][axis],k))
        total=sum(hist[k][0] for k in box);acc=0;split=1
        for n,k in enumerate(box[:-1],1):
            acc+=hist[k][0];split=n
            if acc>=total/2:break
        boxes.extend((box[:split],box[split:]))
    colors=[]
    for box in boxes:
        count=sum(hist[k][0] for k in box)
        colors.append(tuple(round(sum(hist[k][i] for k in box)/count) for i in (1,2,3)))
    # Each five-bit bin maps to the closest global adaptive color; no per-frame
    # palette flicker. Full PNG sources are retained byte for byte.
    lut=bytearray(32768)
    for k,mean in cent.items():
        lut[k]=min(range(len(colors)),key=lambda j:sum((mean[i]-colors[j][i])**2 for i in range(3)))
    table=bytes(v for rgb in colors for v in rgb)+bytes(3*(256-len(colors)))
    assert len(table)==768
    return table,lut,len(colors)

def indices(frame,lut):
    return bytes(lut[key(r,g,b)] for r,g,b in zip(frame[0::3],frame[1::3],frame[2::3]))

def literal_lzw(data):
    # GIF min code size 8, 9-bit codes. Clear before the dictionary can grow
    # to 512, so the fixed-width stream is deterministic and independently
    # decodeable without a general LZW dictionary or external encoder.
    out=bytearray();acc=0;bits=0
    def emit(c):
        nonlocal acc,bits
        assert 0<=c<512
        acc|=c<<bits;bits+=9
        while bits>=8:
            out.append(acc&255);acc>>=8;bits-=8
    for off in range(0,len(data),250):
        emit(256)
        for c in data[off:off+250]:emit(c)
    emit(257)
    if bits:out.append(acc&255)
    return bytes(out)
def subblocks(data):
    return b''.join(bytes((len(data[i:i+255]),))+data[i:i+255] for i in range(0,len(data),255))+b'\x00'

def decode_literal(payload,count):
    out=bytearray();acc=0;bits=0;chunk=0;cleared=False;done=False
    for j,b in enumerate(payload):
        assert not done, 'trailing bytes after EOF'
        acc|=b<<bits;bits+=8
        while bits>=9:
            c=acc&511;acc>>=9;bits-=9
            if c==256:
                cleared=True;chunk=0
            elif c==257:
                assert cleared and j==len(payload)-1 and acc==0
                done=True;break
            else:
                assert cleared and c<256 and chunk<250
                out.append(c);chunk+=1
                assert len(out)<=count
    assert done and len(out)==count
    return bytes(out)

def verify_gif(b,size,table,frames):
    w,h=size
    assert b[:6]==b'GIF89a' and len(b)<=LIMIT
    assert b[6:13]==struct.pack('<HHBBB',w,h,0xf7,0,0)
    assert b[13:781]==table
    pos=781;loop=b'\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00'
    assert b[pos:pos+len(loop)]==loop;pos+=len(loop)
    for expected in frames:
        gce=b'\x21\xf9\x04\x04'+struct.pack('<H',DELAY)+b'\x00\x00'
        assert b[pos:pos+len(gce)]==gce;pos+=len(gce)
        desc=b'\x2c'+struct.pack('<HHHHB',0,0,w,h,0)+b'\x08'
        assert b[pos:pos+len(desc)]==desc;pos+=len(desc)
        blocks=[]
        while True:
            assert pos<len(b)
            n=b[pos];pos+=1
            if n==0:break
            assert pos+n<=len(b);blocks.append(b[pos:pos+n]);pos+=n
        assert decode_literal(b''.join(blocks),w*h)==expected
    assert b[pos:]==b'\x3b'

def encode_gif(paths,dest,size):
    assert len(paths)==FRAME_COUNT
    frames=[png_rgb(p,size) for p in paths]
    table,lut,colors=palette_for(frames)
    maps=[indices(fr,lut) for fr in frames]
    assert len({hashlib.sha256(m).digest() for m in maps})>1,'animation frames not distinct'
    w,h=size
    b=bytearray(b'GIF89a'+struct.pack('<HHBBB',w,h,0xf7,0,0)+table+b'\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00')
    for frame in maps:
        b.extend(b'\x21\xf9\x04\x04'+struct.pack('<H',DELAY)+b'\x00\x00')
        b.extend(b'\x2c'+struct.pack('<HHHHB',0,0,w,h,0)+b'\x08')
        b.extend(subblocks(literal_lzw(frame)))
    b.append(0x3b)
    assert 0<len(b)<=LIMIT
    verify_gif(bytes(b),size,table,maps)
    dest=Path(dest);assert not dest.exists() and not dest.is_symlink();dest.write_bytes(b)
    assert dest.read_bytes()==b
    return {'frames':len(maps),'frameDelayMs':DELAY*10,'loop':0,'width':w,'height':h,'paletteColors':colors,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'roundtrip':1}

def selftest():
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',binascii.crc32(tag+data)&0xffffffff)
    w,h=23,17
    raw=bytes((i*17)%256 for i in range(w*h*3))
    rows=b''.join(b'\x00'+raw[y*w*3:(y+1)*w*3] for y in range(h))
    png=PNG+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b'')
    assert png_rgb_bytes(png,(w,h))==raw
    corrupted=bytearray(png);corrupted[-1]^=1
    try:png_rgb_bytes(bytes(corrupted),(w,h))
    except AssertionError:pass
    else:raise AssertionError('PNG CRC negative control')
    for n in (1,249,250,251,501,4096):
        data=bytes((i*17)%256 for i in range(n))
        assert decode_literal(literal_lzw(data),n)==data
    frames=[bytes((v+i*7)%256 for v in raw) for i in range(FRAME_COUNT)]
    table,lut,colors=palette_for(frames);maps=[indices(fr,lut) for fr in frames]
    b=bytearray(b'GIF89a'+struct.pack('<HHBBB',w,h,0xf7,0,0)+table+b'\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00')
    for m in maps:
        b.extend(b'\x21\xf9\x04\x04'+struct.pack('<H',DELAY)+b'\x00\x00')
        b.extend(b'\x2c'+struct.pack('<HHHHB',0,0,w,h,0)+b'\x08')
        b.extend(subblocks(literal_lzw(m)))
    b.append(0x3b)
    verify_gif(bytes(b),(w,h),table,maps)
    assert len({hashlib.sha256(m).digest() for m in maps})>1
    print('HARK_SNOW_GIF_PREFLIGHT png_crc=1 lzw_boundaries=6 frames=13 loop=0 delay_ms=750 roundtrip=1')
if __name__=='__main__':
    import sys
    assert sys.argv[1:]==['--selftest']
    selftest()
