# Zamontowany EROFS -> tar z zachowaniem uid/gid/trybow/xattr. Zmiany z pliku JSON:
# {"replace":{rel:plik}, "remove":[rel], "add":[[rel,plik,etykieta,tryb]], "dirs":[[rel,etykieta]]}
import os,tarfile,io,stat,sys,json
R,out,cfg=sys.argv[1:4]; C=json.load(open(cfg)); rep=dict(C.get('replace',{})); rem=set(C.get('remove',[])); used=set(); links={}; seen=set()
t=tarfile.open(out,'w',format=tarfile.PAX_FORMAT)
def add(p,rel):
    if rel in rem: used.add(rel); return
    s=os.lstat(p); m=s.st_mode; i=tarfile.TarInfo('./'+rel if rel else '.'); i.mode=stat.S_IMODE(m); i.uid=s.st_uid; i.gid=s.st_gid; i.mtime=int(s.st_mtime); seen.add(rel)
    for a in os.listxattr(p,follow_symlinks=False): i.pax_headers['SCHILY.xattr.'+a]=os.getxattr(p,a,follow_symlinks=False).decode('utf-8','surrogateescape')
    if stat.S_ISDIR(m): i.type=tarfile.DIRTYPE; t.addfile(i)
    elif stat.S_ISLNK(m): i.type=tarfile.SYMTYPE; i.linkname=os.readlink(p); t.addfile(i)
    elif stat.S_ISREG(m):
        if rel in rep: used.add(rel); q=rep[rel]
        else:
            q=p
            if s.st_nlink>1:
                if s.st_ino in links: i.type=tarfile.LNKTYPE; i.linkname=links[s.st_ino]; t.addfile(i); return
                links[s.st_ino]='./'+rel
        i.size=os.path.getsize(q)
        with open(q,'rb') as f: t.addfile(i,f)
    else: raise SystemExit('nietypowy plik '+rel)
add(R,'')
for d,ds,fs in os.walk(R):
    ds.sort()
    for x in sorted(ds+fs): add(d+'/'+x,os.path.relpath(d+'/'+x,R))
def new(rel,lab,mode):
    i=tarfile.TarInfo('./'+rel); i.uid=i.gid=0; i.mtime=1230768000; i.mode=mode; i.pax_headers={'SCHILY.xattr.security.selinux':'u:object_r:%s:s0'%lab}; return i
for rel,lab in C.get('dirs',[]):
    if rel not in seen: i=new(rel,lab,0o755); i.type=tarfile.DIRTYPE; t.addfile(i); seen.add(rel)
for rel,src,lab,mode in C.get('add',[]):
    assert rel not in seen,rel; i=new(rel,lab,int(mode,8)); i.size=os.path.getsize(src)
    with open(src,'rb') as f: t.addfile(i,f)
t.close(); miss=(set(rep)|rem)-used; assert not miss,miss; print(out,'gotowe, zmian:',len(used)+len(C.get('add',[])))
