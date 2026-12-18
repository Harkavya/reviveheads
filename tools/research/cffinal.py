# libCoreFoundation final (base: libCoreFoundation.all.so = 11 null guards + CF_IS_OBJC tripwire)
#  1. CFPreferences sync: no unbounded write-verify retry (0x1a67d8 bne->nop), failure logs once (0x1a67c8)
#  2. _CFReadBytesFromPath: open() bypasses libv's read-only overlay (which serves a stale/empty copy of
#     files written through the normal path); falls back to __wrap_open for APK-internal paths.
import struct, hashlib, json
d=bytearray(open('libCoreFoundation.all.so','rb').read())
p={v:int(k,16) for k,v in json.load(open('/tmp/cfplt3.json')).items()}
WOPEN=p['__wrap_open']; LOG=0x3f2f8
def W(a): return struct.unpack_from('<I',d,a)[0]
def P(a,w): struct.pack_into('<I',d,a,w)
def bl(at,t): return 0xEB000000|(((t-(at+8))>>2)&0xFFFFFF)
def tgt(at):
    o=W(at)&0xFFFFFF; o=o-(1<<24) if o&0x800000 else o; return at+8+o*4
assert tgt(0x1a67d8)==0x1a6708 and W(0x1a67d8)>>24==0x1A
assert tgt(0x1a67c8)==0x1a74a4
for s in (0xc9aa0,0xc9ad0): assert tgt(s)==WOPEN and W(s)>>24==0xEB
CAVE=0x1a00f0
R=CAVE        # failure logger (replaces sleep(50))
code=[0xE92D4010, 0xE3A00005, None, None, None, 0xE8BD8010]          # push{r4,lr}; mov r0,#5; adr r1; adr r2; bl log; pop
RAW=R+4*len(code)
raw=[0xE92D40F0,0xE24DD004,0xE1A04000,0xE1A05001,0xE1A06002,0xE3A07005,0xEF000000,0xE3500000,0xAA000003,
     0xE1A00004,0xE1A01005,0xE1A02006,None,0xE28DD004,0xE8BD80F0]
STR=RAW+4*len(raw)
tag=b'a32\0'; msg=b'CFPREF: preferences write not verified; not retrying\0'
TAG=STR; MSG=TAG+4
def adr(at,rd,t):
    imm=t-(at+8); assert 0<=imm<256 or (imm%4==0 and imm<1024)
    if imm<256: return 0xE28F0000|(rd<<12)|imm
    return 0xE28F0F00|(rd<<12)|(imm>>2)
code[2]=adr(R+8,1,TAG); code[3]=adr(R+12,2,MSG); code[4]=bl(R+16,LOG)
raw[12]=bl(RAW+48,WOPEN)
for k,w in enumerate(code): P(R+4*k,w)
for k,w in enumerate(raw): P(RAW+4*k,w)
d[TAG:TAG+4]=tag; d[MSG:MSG+len(msg)]=msg
P(0x1a67d8,0xE1A00000); P(0x1a67c8,bl(0x1a67c8,R))
P(0xc9aa0,bl(0xc9aa0,RAW)); P(0xc9ad0,bl(0xc9ad0,RAW))
open('libCoreFoundation.final.so','wb').write(d); open('/mnt/user-data/outputs/libCoreFoundation.so','wb').write(d)
print('CF final',hashlib.md5(d).hexdigest(),'cave to',hex(MSG+len(msg)))
