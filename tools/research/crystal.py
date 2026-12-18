# libApplication: one-shot crystal grant via the game's own -[CrystalManager modify:modifyString:]
import struct, hashlib, sys
IN=sys.argv[1] if len(sys.argv)>1 else 'libApplication.final.so'; OUT='libApplication.crystal.so'
TARGET=999_999_999; THRESH=500_000_000
exec(open('callers.py').read().split("target=sys.argv[1]")[0].replace('print(','(lambda *a,**k:None)('))
buf=bytearray(open(IN,'rb').read())
def W(a): return struct.unpack_from('<I',buf,a)[0]        # file offset == vaddr in the R-X segment
def P(a,w): struct.pack_into('<I',buf,a,w)
def b(at,t,link=False): return (0xEB if link else 0xEA)<<24 | (((t-(at+8))>>2)&0xFFFFFF)
LFS=0x9f3d44                                             # -[CrystalManager loadFromSave]
first=W(LFS)
from capstone import *
md=Cs(CS_ARCH_ARM,CS_MODE_ARM); i0=next(md.disasm(bytes(buf[LFS:LFS+4]),LFS))
assert i0.mnemonic.startswith('push') and 'pc' not in i0.op_str.split('{')[0], i0.op_str
SEL_MOD=selref_of['modify:modifyString:']
lit={'MSG':0xffffbcac,'CNT':0xffffec6c,'CLS':0xffe2b2e0,'SWF':0xffe24e38,'FMT':0xfff37104,'MD5':0xffe24e3c,
     'MOD':(SEL_MOD-G)&0xffffffff,'TH':THRESH,'TGT':TARGET}
# sanity: the literals resolve to what modify:modifyString: itself uses
assert selmap[(G+lit['SWF'])&0xffffffff]=='stringWithFormat:' and selmap[(G+lit['MD5'])&0xffffffff]=='stringFromMD5'
assert selmap[(G+lit['MOD'])&0xffffffff]=='modify:modifyString:'
o=v2o((G+lit['FMT'])&0xffffffff); w=struct.unpack_from('<4I',d,o); assert d[v2o(w[2]):v2o(w[2])+w[3]]==b'7acfe93afc08c%d65ae2c54ecaf07f'
CAVE=0xe31d00; assert buf[CAVE:CAVE+0x100]==b'\0'*0x100
code=[]; labels={}
def E(w): code.append(w)
def L(n): labels[n]=CAVE+4*len(code)
L('T')
E(0xE92D41F0)                 # push {r4-r8,lr}
E(0xE1A04000)                 # mov r4,r0  (self)
E(('bl','TRAMP'))             # original loadFromSave (r0,r1 untouched)
E(('ldr',5,'G')); L('gpc'); E(0xE08F5005)   # ldr r5,=G-(pc); add r5,pc,r5   -> r5 = G
E(('ldr',8,'MSG')); E(0xE7988005)           # r8 = *(G+MSG) = objc_msgSend
E(('ldr',2,'CNT')); E(0xE7922005); E(0xE5922000)  # r2 = ivar offset
E(0xE7946002)                 # ldr r6,[r4,r2]  count
E(('ldr',0,'TH')); E(0xE1560000)            # cmp r6,r0
E(('bge','done'))
E(('ldr',7,'TGT')); E(0xE0467007)           # r7 = count - TARGET  (modify: SUBTRACTS its amount, so a negative amount adds)
E(0xE0463007); E(0xE2833049)                # r3 = count - delta + 0x49
E(('ldr',0,'CLS')); E(0xE0800005); E(0xE5900000)  # r0 = NSString class
E(('ldr',1,'SWF')); E(0xE0811005); E(0xE5911000)  # r1 = @selector(stringWithFormat:)
E(('ldr',2,'FMT')); E(0xE0822005)                 # r2 = fmt CFString
E(0xE12FFF38)                 # blx r8
E(('ldr',1,'MD5')); E(0xE0811005); E(0xE5911000)  # r1 = @selector(stringFromMD5)
E(0xE12FFF38)                 # blx r8           -> r0 = check string
E(0xE1A03000)                 # mov r3,r0
E(0xE1A02007)                 # mov r2,r7  delta
E(0xE1A00004)                 # mov r0,r4  self
E(('ldr',1,'MOD')); E(0xE0811005); E(0xE5911000)  # r1 = @selector(modify:modifyString:)
E(0xE12FFF38)                 # blx r8
L('done'); E(0xE8BD81F0)      # pop {r4-r8,pc}
L('TRAMP'); E(first); E(('b',LFS+4))
pool={}
for k in ('G','MSG','CNT','TH','TGT','CLS','SWF','FMT','MD5','MOD'): L('lit_'+k); E(('lit',k))
for n,w in enumerate(code):
    at=CAVE+4*n
    if isinstance(w,tuple):
        if w[0]=='bl': w=b(at,labels[w[1]],True)
        elif w[0]=='b': w=b(at,w[1])
        elif w[0]=='bge': w=(0xA<<28)|(0xA<<24)|(((labels[w[1]]-(at+8))>>2)&0xFFFFFF)
        elif w[0]=='ldr':
            off=labels['lit_'+w[2]]-(at+8); assert 0<=off<4096; w=0xE59F0000|(w[1]<<12)|off
        elif w[0]=='lit':
            w=(G-(labels['gpc']+8))&0xffffffff if w[1]=='G' else lit[w[1]]
    P(at,w)
end=CAVE+4*len(code); assert end<=0xe32000
P(LFS,b(LFS,labels['T']))
open(OUT,'wb').write(buf); print(OUT,hashlib.md5(buf).hexdigest(),'cave',hex(CAVE),'-',hex(end))
