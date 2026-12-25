import zipfile,struct,zlib,sys
A,B=sys.argv[1:3]
W={'config_screenBrightnessDim':(12,17),'config_screenBrightnessSettingDefault':(67,500),'config_screenBrightnessSettingMaximum':(255,3515),'config_screenBrightnessSettingMinimum':(12,17)}
z=zipfile.ZipFile(A); i=z.getinfo('resources.arsc'); assert i.compress_type==0; d=bytearray(z.read(i)); done=set()
def pool(o):
    t,h,s,n,sc,fl,ss,st=struct.unpack_from('<HHIIIIII',d,o); r=[]
    for k in range(n):
        q=o+ss+struct.unpack_from('<I',d,o+h+4*k)[0]
        if fl&256:
            q+=2 if d[q]&128 else 1; l=d[q]; q+=1
            if l&128: l=((l&127)<<8)|d[q]; q+=1
            r.append(d[q:q+l].decode('utf8','replace'))
        else: l=struct.unpack_from('<H',d,q)[0]; r.append(d[q+2:q+2+2*l].decode('utf-16le','replace'))
    return r
o=12
while o<len(d):
    t,h,s=struct.unpack_from('<HHI',d,o)
    if t==0x200:
        ks=pool(o+struct.unpack_from('<I',d,o+276)[0]); q=o+h
        while q<o+s:
            ct,ch,cs=struct.unpack_from('<HHI',d,q)
            if ct==0x201:
                fl=d[q+9]; n,es=struct.unpack_from('<II',d,q+12)
                for k in range(n):
                    if fl&1: e=struct.unpack_from('<HH',d,q+ch+4*k)[1]*4
                    elif fl&2: e=struct.unpack_from('<H',d,q+ch+2*k)[0]; e=-1 if e==0xffff else e*4
                    else: e=struct.unpack_from('<i',d,q+ch+4*k)[0]
                    if e<0: continue
                    p=q+es+e; sz,f,key=struct.unpack_from('<HHI',d,p)
                    nm,off=(ks[sz],p+4) if f&8 else (ks[key],p+12)
                    if nm in W and not f&1: v=struct.unpack_from('<I',d,off)[0]; assert v==W[nm][0],(nm,v); struct.pack_into('<I',d,off,W[nm][1]); done.add(nm)
            q+=cs
    o+=s
assert done==set(W),done
f=bytearray(open(A,'rb').read()); h=i.header_offset; a,b=struct.unpack_from('<HH',f,h+26); st=h+30+a+b; f[st:st+len(d)]=d; crc=zlib.crc32(d)
if not i.flag_bits&8: struct.pack_into('<I',f,h+14,crc)
c=z.start_dir
while f[c:c+4]==b'PK\1\2':
    x,y,w=struct.unpack_from('<HHH',f,c+28)
    if f[c+46:c+46+x]==b'resources.arsc': struct.pack_into('<I',f,c+16,crc)
    c+=46+x+y+w
open(B,'wb').write(f); print('zmienione',sorted(done),'test zip:',zipfile.ZipFile(B).testzip(),len(f)==__import__('os').path.getsize(A))
