import struct, shutil
from capstone import *
ORIG='/mnt/user-data/uploads/Blockheads/the-blockheads-1-7-6/lib/armeabi-v7a/libApplication.so'
DST='/home/claude/work/libApplication.frame.so'
shutil.copy(ORIG,DST)
d=bytearray(open(DST,'rb').read()); o=open(ORIG,'rb').read()
LOG=0x1c290c; LO=0xe31d00; HI=0xe32000
def W(x): return struct.pack('<I',x)
def arm_imm(v):
    for rot in range(16):
        r=((v<<(2*rot))|(v>>(32-2*rot)))&0xFFFFFFFF if rot else v
        if r<256: return (rot<<8)|r
def br(at,tgt,link=False):
    q=(tgt-(at+8))>>2; assert -(1<<23)<=q<(1<<23)
    return W((0xE<<28)|((0xB if link else 0xA)<<24)|(q&0xFFFFFF))
def adr(at,tgt,rd):
    off=tgt-(at+8); assert off>=0; imm=arm_imm(off); assert imm is not None
    return W(0xE28F0000|(rd<<12)|imm)
def put(a,b): d[a:a+len(b)]=b          # R-X segment: vaddr == file offset
md=Cs(CS_ARCH_ARM,CS_MODE_ARM)
assert all(b==0 for b in d[LO:HI])
COMMON=LO
put(COMMON, W(0xE3A00004)+adr(COMMON+4,COMMON+12,1)+br(COMMON+8,LOG)+b"a32\0")
cur=COMMON+16; hooks=[]
def entry(label,fn):
    global cur
    orig=bytes(d[fn:fn+4]); assert (struct.unpack('<I',orig)[0]>>16)==0xe92d, label
    m=(f"F:{label}>\0").encode(); ma=cur+24; nxt=(ma+len(m)+3)&~3
    put(cur, W(0xE92D500F)+adr(cur+4,ma,2)+br(cur+8,COMMON,True)+W(0xE8BD500F)+orig+br(cur+20,fn+4))
    put(ma,m); put(fn,br(fn,cur)); hooks.append(fn); cur=nxt
def exit_(label,ret):
    global cur
    orig=bytes(d[ret:ret+4]); i=list(md.disasm(orig,ret))[0]
    assert i.mnemonic=='pop' and 'pc' in i.op_str, f"{label}: 0x{ret:x} is {i.mnemonic} {i.op_str}"
    m=(f"F:{label}<\0").encode(); ma=cur+20; nxt=(ma+len(m)+3)&~3
    put(cur, W(0xE92D500F)+adr(cur+4,ma,2)+br(cur+8,COMMON,True)+W(0xE8BD500F)+orig)
    put(ma,m); put(ret,br(ret,cur)); hooks.append(ret); cur=nxt
# bracketed (entry + exit)
for lab,fn,ret in [("D",0x781a44,0x781e58),("GP",0x93ebd4,0x93ec40),("GU",0x9259c0,0x927fdc),
                   ("GR",0x9290b0,0x92bb58),("CS",0x56884c,0x56b1d0)]:
    entry(lab,fn); exit_(lab,ret)
# ordering markers (entry only)
for lab,fn in [("WU",0x56dd78),("DU",0x8cbf40),("WR",0x583c50),("WD",0x58c7f8)]:
    entry(lab,fn)
assert cur<=HI, hex(cur)
open(DST,'wb').write(d)
hs=set(); [hs.update(range(a,a+4)) for a in hooks]
stray=[i for i in range(len(o)) if d[i]!=o[i] and i not in hs and not (LO<=i<HI)]
print(f"  {len(hooks)} hooks, cave 0x{LO:x}..0x{cur:x} ({cur-LO} of {HI-LO} B), stray bytes vs pristine: {len(stray)}")
import re; print("  labels:", sorted(set(x.decode() for x in re.findall(rb'F:[A-Z]+[<>]', bytes(d[LO:HI])))))
for a in (0x781a44,0x781e58): print(f"  0x{a:x} now: {list(md.disasm(bytes(d[a:a+4]),a))[0].mnemonic} {list(md.disasm(bytes(d[a:a+4]),a))[0].op_str}")
