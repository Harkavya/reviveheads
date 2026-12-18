# libCoreGraphics final: drop 8 CGPROBE hooks, make system-font registration run once, drop CGNAME log
import struct, hashlib
base=open('libCoreGraphics.patched.so','rb').read()          # the .orig backup (pre-session font-path patches)
d=bytearray(open('libCoreGraphics.subst2.so','rb').read())
def W(a): return struct.unpack_from('<I',d,a)[0]
for s in (0xc29a4,0xbd274,0xbd410,0xa5698,0xa5cf8,0xa601c,0xa5f9c,0xa5e20):
    assert W(s)>>24==0xEA; d[s:s+4]=base[s:s+4]               # restore original first instruction
FLAG=0x341ff8; assert 0x334000+0xde0c <= FLAG < 0x342000
at=0x333ae4
# old: mov r3,sp; mov r0,#4; add r1,pc..; add r2,pc..; bl log   (CGNAME=[%s])
assert [W(at+4*k) for k in (0,1)]==[0xE1A0300D,0xE3A00004]
r1base=at+8+0xE000; off=FLAG-r1base; assert 0<=off<4096
def bne(a,t): return (0x1<<28)|(0xA<<24)|(((t-(a+8))>>2)&0xFFFFFF)
words=[0xE28F1A0E,                 # add r1, pc, #0xe000
       0xE5910000|off,             # ldr r0, [r1, #off]
       0xE3500000,                 # cmp r0, #0
       bne(at+12,0x333bd4),        # bne -> skip registration, go to name substitution
       0xE5811000|off]             # str r1, [r1, #off]   (flag := nonzero)
for k,w in enumerate(words): struct.pack_into('<I',d,at+4*k,w)
open('libCoreGraphics.final.so','wb').write(d); open('/mnt/user-data/outputs/libCoreGraphics.so','wb').write(d)
print('CG final',hashlib.md5(d).hexdigest())
