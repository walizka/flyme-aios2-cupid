import zipfile,struct,os,sys,lzma,bz2,hashlib,subprocess
from concurrent.futures import ProcessPoolExecutor
P,OUT=sys.argv[1],sys.argv[2]; WANT=set(sys.argv[3].split(','))
def vi(b,p):
    v=s=0
    while 1:
        c=b[p]; p+=1; v|=(c&127)<<s; s+=7
        if c<128: return v,p
def fl(b):
    p=0
    while p<len(b):
        k,p=vi(b,p); w=k&7
        if w==0: v,p=vi(b,p)
        elif w==2: l,p=vi(b,p); v=b[p:p+l]; p+=l
        elif w==5: v=b[p:p+4]; p+=4
        else: v=b[p:p+8]; p+=8
        yield k>>3,v
z=zipfile.ZipFile(P); i=z.getinfo('payload.bin'); f=open(P,'rb'); f.seek(i.header_offset); h=f.read(30); o=i.header_offset+30+sum(struct.unpack_from('<HH',h,26))
f.seek(o); h=f.read(24); ml=struct.unpack('>Q',h[12:20])[0]; sl=struct.unpack('>I',h[20:24])[0]; M=f.read(ml); D=o+24+ml+sl
bs=dict((a,v) for a,v in fl(M) if a==3).get(3,4096)
def one(x):
    n,ops=x; f=open(P,'rb'); g=open(f'{OUT}/{n}.img','r+b')
    for op in ops:
        q=list(fl(op)); d=dict((a,v) for a,v in q if a!=6); t=d.get(1,0); ex=[dict(fl(v)) for a,v in q if a==6]
        if t in(6,7): continue
        f.seek(D+d.get(2,0)); r=f.read(d[3])
        if 8 in d: assert hashlib.sha256(r).digest()==d[8],n
        if t==1: r=bz2.decompress(r)
        elif t==8: r=lzma.decompress(r)
        elif t==14: r=subprocess.run(['zstd','-dcq'],input=r,capture_output=True,check=True).stdout
        elif t!=0: raise SystemExit(f'{n}: nieznana operacja {t}')
        p=0
        for e in ex: k=e.get(2,0)*bs; g.seek(e.get(1,0)*bs); g.write(r[p:p+k]); p+=k
    return 1
if __name__=='__main__':
    want=WANT; J=[]; inf={}
    for a,v in fl(M):
        if a!=13: continue
        q=list(fl(v)); n=[y for x,y in q if x==1][0].decode()
        if n not in want: continue
        s=dict(fl([y for x,y in q if x==7][0])); inf[n]=s; open(f'{OUT}/{n}.img','wb').truncate(s[1]); ops=[y for x,y in q if x==8]
        J+=[(n,ops[k:k+40]) for k in range(0,len(ops),40)]
    with ProcessPoolExecutor(max(2,(os.cpu_count() or 4)-2)) as e: list(e.map(one,J))
    for n,s in inf.items():
        h=hashlib.sha256()
        with open(f'{OUT}/{n}.img','rb') as f:
            while b:=f.read(1<<22): h.update(b)
        print('OK' if h.digest()==s[2] else 'ZLA SUMA',n,s[1])
