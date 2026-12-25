# Sterownik odcisku Xiaomi sam ustawia stan FodEngine (normalnie robi to system MIUI/HyperOS).
import struct,subprocess,sys,os
src,out,tmp=sys.argv[1:4]
d=bytearray(open(src,'rb').read()); L=subprocess.check_output(['llvm-objdump','-d','--no-show-raw-insn',src],text=True).split('\n')
import re
START=[];END=[]
for l in L:
    m=re.search(r'\s([0-9a-f]+):\s+str\s+(w\w+), \[(x\d+), #0x48\]',l)
    if not m: continue
    a=int(m[1],16)
    if not 0xb000<=a<0xc900: continue
    ins=struct.unpack('<I',d[a:a+4])[0]
    if a in (0xb074,0xb7d4): START.append((a,ins))
    elif m[2]=='wzr': END.append((a,ins))
print('start',[hex(a) for a,_ in START],'koniec',[hex(a) for a,_ in END]); assert len(START)==2 and END
V=0x18000
asm=['.text','.org 0','_base:']
for k,(l,v) in enumerate([(START,1),(END,0)]):
    for a,ins in l:
        asm+=[f'h_{a:x}:',f'.inst {ins:#x}','stp x29,x30,[sp,#-16]!',f'mov w16,#{v}','bl setfp','ldp x29,x30,[sp],#16',f'b _base+({a+4:#x}-{V:#x})']
asm+='''setfp:
sub sp,sp,#0x140
stp x0,x1,[sp]
stp x2,x3,[sp,#0x10]
stp x4,x5,[sp,#0x20]
stp x6,x7,[sp,#0x30]
stp x8,x9,[sp,#0x40]
stp x10,x11,[sp,#0x50]
stp x12,x13,[sp,#0x60]
stp x14,x15,[sp,#0x70]
stp x17,x18,[sp,#0x80]
stp x19,x20,[sp,#0x90]
stp x29,x30,[sp,#0xa0]
stp q0,q1,[sp,#0xb0]
stp q2,q3,[sp,#0xd0]
stp q4,q5,[sp,#0xf0]
stp q6,q7,[sp,#0x110]
mov w20,w16
.inst ADRP
ldr x19,[x19,#0x8f8]
cbz x19,9f
ldr x19,[x19,#0x10]
cbz x19,9f
cbz w20,1f
mov x0,x19
mov w1,#3
mov w2,#2
bl _base+(0x1048c-0x18000)
1: mov x0,x19
mov w1,#4
mov w2,w20
bl _base+(0x1048c-0x18000)
9: ldp q6,q7,[sp,#0x110]
ldp q4,q5,[sp,#0xf0]
ldp q2,q3,[sp,#0xd0]
ldp q0,q1,[sp,#0xb0]
ldp x29,x30,[sp,#0xa0]
ldp x19,x20,[sp,#0x90]
ldp x17,x18,[sp,#0x80]
ldp x14,x15,[sp,#0x70]
ldp x12,x13,[sp,#0x60]
ldp x10,x11,[sp,#0x50]
ldp x8,x9,[sp,#0x40]
ldp x6,x7,[sp,#0x30]
ldp x4,x5,[sp,#0x20]
ldp x2,x3,[sp,#0x10]
ldp x0,x1,[sp]
add sp,sp,#0x140
ret'''.replace('.inst ADRP','.inst '+hex(0x90000000|(((-1)&3)<<29)|((((-1)>>2)&0x7ffff)<<5)|19)).split('\n')   # adrp x19, strona-1 (0x17000)
open(tmp+'/cave.s','w').write('\n'.join(asm)+'\n')
subprocess.check_call(['clang','--target=aarch64-linux-gnu','-c',tmp+'/cave.s','-o',tmp+'/cave.o'])
assert not subprocess.check_output(['llvm-readelf','-r',tmp+'/cave.o']).strip().startswith(b'Relocation'); subprocess.check_call(['llvm-objcopy','-O','binary','-j','.text',tmp+'/cave.o',tmp+'/cave.bin'])
c=open(tmp+'/cave.bin','rb').read(); n=len(asm)
o=0
for a,ins in START+END:
    d[a:a+4]=struct.pack('<I',0x14000000|(((V+o-a)>>2)&0x3ffffff)); o+=24
assert d[0x106cc:0x106d0]==bytes.fromhex('04544239'); d[0x106cc:0x106d0]=bytes.fromhex('24008052')
assert len(d)<=V; d+=b'\0'*(V-len(d))+c
ph=64+11*56; assert struct.unpack('<I',d[ph:ph+4])[0]==4
d[ph:ph+56]=struct.pack('<IIQQQQQQ',1,5,V,V,V,len(c),len(c),0x1000)
open(out,'wb').write(d); print('dopisane',len(c),'B')
