# libCoreFoundation: (1) bound the CFPreferences write-verify retry loop, (2) log why verification fails
import struct, subprocess, shutil, hashlib
SRC='libCoreFoundation.all.so'; DST='libCoreFoundation.pref.so'
d=bytearray(open(SRC,'rb').read())
out=subprocess.run(['readelf','-sW','--dyn-syms',SRC],capture_output=True,text=True).stdout
S={l.split()[7]:int(l.split()[1],16)&~1 for l in out.splitlines() if len(l.split())>=8 and l.split()[3]=='FUNC'}
CFEqual=S['CFEqual']; CFDataGetLength=S['CFDataGetLength']; LOG=0x3f2f8     # __android_log_print PLT
assert CFEqual==0x108e6c
CAVE=S['CFXMLCreateStringByUnescapingEntities']; assert CAVE==0x1a00f0
def W(a): return struct.unpack_from('<I',d,a)[0]
def P(a,w): struct.pack_into('<I',d,a,w)
def br(at,tgt,cond=0xE,link=True):
    off=(tgt-(at+8))>>2; assert -(1<<23)<=off<(1<<23) and (tgt-at)%4==0
    return (cond<<28)|((0xB if link else 0xA)<<24)|(off&0xFFFFFF)
def adr(at,rd,tgt):            # add rd, pc, #imm (forward, rotated-imm encodable)
    imm=tgt-(at+8); assert imm>=0
    for rot in range(16):
        v=((imm<<(2*rot))|(imm>>(32-2*rot)))&0xFFFFFFFF if rot else imm
        if v<256: return 0xE28F0000|(rd<<12)|(rot<<8)|v
    raise ValueError(imm)
def target(at):
    w=W(at); o=w&0xFFFFFF
    if o&0x800000: o-=1<<24
    return at+8+o*4

# ---- sites (verified against the disassembly) ----
LOOP_BNE=0x1a67d8; SLEEP_BL=0x1a67c8; EQ1=0x1a70d8; EQ2=0x1a73cc
assert W(LOOP_BNE)>>24==0x1A and target(LOOP_BNE)==0x1a6708, hex(W(LOOP_BNE))
assert W(SLEEP_BL)>>24==0xEB and target(SLEEP_BL)==0x1a74a4
for e in (EQ1,EQ2): assert W(e)>>24==0xEB and target(e)==CFEqual

code=[]; a=CAVE
def emit(w):
    global a; code.append((a,w)); a+=4
# --- thunk V: verify-compare with logging. r0=readBack r1=written -> returns CFEqual(r0,r1)
V=a
emit(0xE92D4070)            # push {r4,r5,r6,lr}
emit(0xE24DD008)            # sub sp,sp,#8
emit(0xE1A04000)            # mov r4,r0
emit(0xE1A05001)            # mov r5,r1
emit(None)                  # bl CFEqual
emit(0xE1A06000)            # mov r6,r0
emit(0xE1A00005)            # mov r0,r5
emit(None)                  # bl CFDataGetLength (written)
emit(0xE58D0000)            # str r0,[sp]
emit(0xE58D6004)            # str r6,[sp,#4]
emit(0xE3540000)            # cmp r4,#0
emit(0x03E00000)            # mvneq r0,#0   (no read-back data -> -1)
emit(0x11A00004)            # movne r0,r4
emit(None)                  # blne CFDataGetLength (read back); nothing after depends on flags
emit(0xE1A03000)            # mov r3,r0
emit(0xE3A00004)            # mov r0,#4  (INFO)
emit(None)                  # adr r1,tag
emit(None)                  # adr r2,fmtV
emit(None)                  # bl __android_log_print
emit(0xE1A00006)            # mov r0,r6
emit(0xE28DD008)            # add sp,sp,#8
emit(0xE8BD8070)            # pop {r4,r5,r6,pc}
# --- thunk R: replaces sleep(50)+retry: just log once
R=a
emit(0xE92D4010)            # push {r4,lr}
emit(0xE3A00005)            # mov r0,#5 (WARN)
emit(None)                  # adr r1,tag
emit(None)                  # adr r2,fmtR
emit(None)                  # bl __android_log_print
emit(0xE8BD8010)            # pop {r4,pc}
STR=a
tag=b'a32\0'; fmtV=b'CFPREF verify: readback=%d bytes, written=%d bytes, equal=%d\0'
fmtR=b'CFPREF: plist write not verified; retry loop suppressed (lock released)\0'
TAG=STR; FV=TAG+len(tag); FR=FV+len(fmtV); END=FR+len(fmtR)
# fill placeholders
fix={V+16:br(V+16,CFEqual), V+28:br(V+28,CFDataGetLength), V+52:br(V+52,CFDataGetLength,cond=0x1),
     V+64:adr(V+64,1,TAG), V+68:adr(V+68,2,FV), V+72:br(V+72,LOG),
     R+8:adr(R+8,1,TAG), R+12:adr(R+12,2,FR), R+16:br(R+16,LOG)}
assert END < CAVE+4540
for at,w in code: P(at, fix[at] if w is None else w)
d[TAG:END]=tag+fmtV+fmtR
# hooks
P(EQ1, br(EQ1,V)); P(EQ2, br(EQ2,V))
P(SLEEP_BL, br(SLEEP_BL,R))
P(LOOP_BNE, 0xE1A00000)     # nop: never loop back
open(DST,'wb').write(d)
print(f"cave 0x{CAVE:x}..0x{END:x} ({END-CAVE} bytes); V=0x{V:x} R=0x{R:x}")
print(DST, hashlib.md5(d).hexdigest())
