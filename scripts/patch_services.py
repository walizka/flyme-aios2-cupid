# Wlacza starszy (HIDL) czytnik Xiaomi w services.jar Flyme. Zmiany tej samej dlugosci, w miejscu.
import zipfile,struct,hashlib,zlib,sys
src,out=sys.argv[1:3]
zi=zipfile.ZipFile(src); d=bytearray(zi.read('classes.dex')); base=bytes(d)
def once(off,old,new):
    assert len(old)==len(new); assert bytes(d[off:off+len(old)])==old,(hex(off),bytes(d[off:off+len(old)]).hex()); d[off:off+len(old)]=new
def method(o): return o+16   # naglowek code_item
A=method(0x491b30)
def flag(unit,reg,val):       # invoke-virtual booleanValue (3) + move-result vR (1) -> const/4 vR + 3x nop
    o=A+unit*2; assert d[o]==0x6e and d[o+6:o+8]==bytes([0x0a,reg]),d[o:o+8].hex()
    d[o:o+8]=bytes([0x12,(val<<4)|reg])+b'\0'*6
flag(0x04,2,1); flag(0x0d,2,1); flag(0x1b,3,1)
# typ czytnika: iget-byte v5, v11, sensorType -> const/4 v5, #3 (optyczny pod ekranem)
once(method(0x4c1474)+0x32*2,bytes.fromhex('56b5b902'),bytes([0x12,0x35,0,0]))
# pozycja czytnika Xiaomi 12: X=540 Y=2163 promien=107 (iget -> const/16)
once(0x4c1448,bytes.fromhex('5242b302'),b'\x13\x02'+struct.pack('<h',540))
once(0x4c144c,bytes.fromhex('5243b402'),b'\x13\x03'+struct.pack('<h',2163))
once(0x4c1450,bytes.fromhex('5244b502'),b'\x13\x04'+struct.pack('<h',107))
d[12:32]=hashlib.sha1(d[32:]).digest(); d[8:12]=struct.pack('<I',zlib.adler32(bytes(d[12:]))&0xffffffff)
with zipfile.ZipFile(out,'w') as zo:
    for i in zi.infolist():
        data=bytes(d) if i.filename=='classes.dex' else zi.read(i.filename)
        n=zipfile.ZipInfo(i.filename,i.date_time); n.compress_type=i.compress_type; n.external_attr=i.external_attr
        if i.compress_type==0:
            pos=zo.fp.tell()+30+len(n.filename); pad=(-pos)%4
            if pad: n.extra=struct.pack('<HH',0xD935,pad)+b'\0'*pad if False else b'\0'*pad
        zo.writestr(n,data)
print('zmienionych bajtow kodu:',sum(a!=b for a,b in zip(base[32:],d[32:])))
