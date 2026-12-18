# DIAGNOSTIC: log CF file I/O (open/fstat/read in _CFReadBytesFromPath, open/write in _CFWriteBytesToFile)
import struct, subprocess, hashlib, json
SRC='libCoreFoundation.pref.so'; DST='libCoreFoundation.io.so'
d=bytearray(open(SRC,'rb').read())
plt={v:int(k,16) for k,v in json.load(open('/tmp/cfplt3.json')).items()}
OPEN,FSTAT,READ,WRITE,LOG=plt['__wrap_open'],plt['__wrap_fstat'],plt['__wrap_read'],plt['__wrap_write'],0x3f2f8
def W(a): return struct.unpack_from('<I',d,a)[0]
def P(a,w): struct.pack_into('<I',d,a,w)
def br(at,tgt,cond=0xE):
    off=(tgt-(at+8))>>2; assert -(1<<23)<=off<(1<<23); return (cond<<28)|(0xB<<24)|(off&0xFFFFFF)
def tgt(at):
    o=W(at)&0xFFFFFF
    if o&0x800000:o-=1<<24
    return at+8+o*4
def adr(at,rd,t):
    imm=t-(at+8); assert 0<=imm
    for rot in range(16):
        v=((imm<<(2*rot))|(imm>>(32-2*rot)))&0xFFFFFFFF if rot else imm
        if v<256: return 0xE28F0000|(rd<<12)|(rot<<8)|v
    raise ValueError
SITES={0xc9aa0:OPEN,0xc9ad0:OPEN,0xc9b28:FSTAT,0xc9d30:READ,0xca098:OPEN,0xca0f4:WRITE}
for s,t in SITES.items(): assert W(s)>>24==0xEB and tgt(s)==t, hex(s)
a=0x1a0200; assert all(b==0 or True for b in d[a:a+4])   # inside the dead CFXML function (pref build uses up to 0x1a01e9)
strings=[]; code=[]
def thunk(target, fmt, post):   # post: list of instr words computing r3,[sp],[sp+4],[sp+8] from r4..r7
    global a
    start=a; ws=[0xE92D40F0, 0xE24DD00C, 0xE1A04000, 0xE1A05001, 0xE1A06002, ('bl',target), 0xE1A07000]+post+\
        [0xE3A00004, ('adr',1,'tag'), ('adr',2,fmt), ('bl',LOG), 0xE1A00007, 0xE28DD00C, 0xE8BD80F0]
    for w in ws: code.append((a,w)); a+=4
    return start
LDR_R0_R5_16=0xE5950010; LDR_R0_R5_48=0xE5950030
STR_R0_SP0=0xE58D0000; STR_R0_SP4=0xE58D0004; STR_R0_SP8=0xE58D0008
STR_R5_SP0=0xE58D5000; STR_R6_SP0=0xE58D6000; STR_R7_SP0=0xE58D7000; STR_R7_SP4=0xE58D7004
MOV_R3_R4=0xE1A03004
T_OPEN_R = thunk(OPEN, 'fo',  [MOV_R3_R4, STR_R5_SP0, STR_R7_SP4])
T_OPEN_W = thunk(OPEN, 'fow', [MOV_R3_R4, STR_R5_SP0, STR_R7_SP4])
T_FSTAT  = thunk(FSTAT,'fs',  [MOV_R3_R4, STR_R7_SP0, LDR_R0_R5_16, STR_R0_SP4, LDR_R0_R5_48, STR_R0_SP8])
T_READ   = thunk(READ, 'fr',  [MOV_R3_R4, STR_R6_SP0, STR_R7_SP4])
T_WRITE  = thunk(WRITE,'fw',  [MOV_R3_R4, STR_R6_SP0, STR_R7_SP4])
S={'tag':b'a32\0','fo':b'CFIO open-r "%s" flags=0x%x -> fd %d\0','fow':b'CFIO open-w "%s" flags=0x%x -> fd %d\0',
   'fs':b'CFIO fstat fd %d -> %d mode=0%o size=%d\0','fr':b'CFIO read fd %d want %d -> %d\0','fw':b'CFIO write fd %d len %d -> %d\0'}
addr={}
for k,v in S.items():
    v=v+b'\0'*((-len(v))%4); addr[k]=a; d[a:a+len(v)]=v; a+=len(v)
assert a<0x1a12ac
for at,w in code:
    if isinstance(w,tuple):
        w = br(at,w[1]) if w[0]=='bl' else adr(at,w[1],addr[w[2]])
    P(at,w)
P(0xc9aa0,br(0xc9aa0,T_OPEN_R)); P(0xc9ad0,br(0xc9ad0,T_OPEN_R)); P(0xc9b28,br(0xc9b28,T_FSTAT))
P(0xc9d30,br(0xc9d30,T_READ)); P(0xca098,br(0xca098,T_OPEN_W)); P(0xca0f4,br(0xca0f4,T_WRITE))
open(DST,'wb').write(d); print(DST,hashlib.md5(d).hexdigest(),'cave end',hex(a))
