import struct, json, sys
from capstone import *
F='/mnt/user-data/uploads/Blockheads/the-blockheads-1-7-6/lib/armeabi-v7a/libApplication.so'
d=open(F,'rb').read()
e_phoff,=struct.unpack_from('<I',d,0x1c); ps,=struct.unpack_from('<H',d,0x2a); pn,=struct.unpack_from('<H',d,0x2c)
loads=[]
for i in range(pn):
    t,off,va,pa,fsz,msz,fl,al=struct.unpack_from('<IIIIIIII',d,e_phoff+i*ps)
    if t==1: loads.append((va,off,fsz,fl))
def v2o(v):
    for va,off,fsz,fl in loads:
        if va<=v<va+fsz: return off+(v-va)
def cstr(v):
    o=v2o(v)
    if o is None: return None
    e=d.index(b'\0',o); return d[o:e].decode('utf-8','replace')
e_shoff,=struct.unpack_from('<I',d,0x20); shent,=struct.unpack_from('<H',d,0x2e); shnum,=struct.unpack_from('<H',d,0x30); shstr,=struct.unpack_from('<H',d,0x32)
stroff,=struct.unpack_from('<I',d,e_shoff+shstr*shent+0x10)
def nm(x):
    e=d.index(b'\0',stroff+x); return d[stroff+x:e].decode()
sec={}
for i in range(shnum):
    o=e_shoff+i*shent
    name,typ,flags,addr,off,size=struct.unpack_from('<IIIIII',d,o)
    sec[nm(name)]=(addr,off,size)
selmap={}; selref_of={}
for k,(a,o,s) in sec.items():
    if 'selrefs' in k:
        for i in range(s//4):
            v=cstr(struct.unpack_from('<I',d,o+i*4)[0])
            if v: selmap[a+i*4]=v; selref_of.setdefault(v,a+i*4)
G=0x5c72c8+0xa9882c          # GOT base, from the known msgSend site in decommissionOldBlocks
print(f"GOT base G = 0x{G:x}")
# validate on the known site: literal 0xffe1e72c
known=(G+0xffe1e72c)&0xffffffff
print(f"validation: G+0xffe1e72c = 0x{known:x} -> selref holds \"{selmap.get(known)}\"")

imap=json.load(open('objcmap.json'))
imps=sorted((imp,f"{'+' if m else '-'}[{c} {s}]") for s,v in imap.items() for c,imp,m in v)
import bisect
impaddrs=[a for a,_ in imps]
def owner(addr):
    i=bisect.bisect_right(impaddrs,addr)-1
    return imps[i] if i>=0 else (0,'?')

target=sys.argv[1]
S=selref_of[target]; L=(S-G)&0xffffffff
print(f"\nselref for '{target}' = 0x{S:x}, literal to find = 0x{L:08x}")
va,off,fsz,fl=[x for x in loads if x[3]&1][0]
blob=d[off:off+fsz]; pat=struct.pack('<I',L)
hits=[]; i=blob.find(pat)
while i!=-1:
    if i%4==0: hits.append(va+i)
    i=blob.find(pat,i+1)
print(f"literal-pool hits: {len(hits)}")
for h in hits:
    a,n=owner(h)
    print(f"  pool @0x{h:x}  in  {n}  (IMP 0x{a:x}, +0x{h-a:x})")
