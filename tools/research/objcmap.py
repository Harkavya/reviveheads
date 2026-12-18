import struct, subprocess, sys
F='/mnt/user-data/uploads/Blockheads/the-blockheads-1-7-6/lib/armeabi-v7a/libApplication.so'
d=open(F,'rb').read()

# --- section table, parsed properly (names contain commas, so readelf columns are useless) ---
e_shoff,=struct.unpack_from('<I',d,0x20)
e_shentsize,=struct.unpack_from('<H',d,0x2e)
e_shnum,=struct.unpack_from('<H',d,0x30)
e_shstrndx,=struct.unpack_from('<H',d,0x32)
stroff,=struct.unpack_from('<I',d,e_shoff+e_shstrndx*e_shentsize+0x10)
def nm(x):
    e=d.index(b'\0',stroff+x); return d[stroff+x:e].decode()
secs={}
for i in range(e_shnum):
    o=e_shoff+i*e_shentsize
    name,typ,flags,addr,off,size=struct.unpack_from('<IIIIII',d,o)
    secs[nm(name)]=(addr,off,size)
objc=[k for k in secs if 'objc' in k.lower()]
print("  objc sections:")
for k in sorted(objc): print(f"    {k:<48} addr=0x{secs[k][0]:06x} size=0x{secs[k][2]:x}")

# vaddr -> file offset
loads=[]
e_phoff,=struct.unpack_from('<I',d,0x1c); ps,=struct.unpack_from('<H',d,0x2a); pn,=struct.unpack_from('<H',d,0x2c)
for i in range(pn):
    t,off,va,pa,fsz,msz,fl,al=struct.unpack_from('<IIIIIIII',d,e_phoff+i*ps)
    if t==1: loads.append((va,off,fsz))
def v2o(v):
    for va,off,fsz in loads:
        if va<=v<va+fsz: return off+(v-va)
    return None
def u32(v):
    o=v2o(v); return struct.unpack_from('<I',d,o)[0] if o is not None else None
def cstr(v):
    o=v2o(v)
    if o is None: return None
    e=d.index(b'\0',o); return d[o:e].decode('utf-8','replace')

clkey=[k for k in objc if 'classlist' in k.lower()]
if not clkey: sys.exit("no __objc_classlist")
addr,off,size=secs[clkey[0]]
print(f"\n  walking {size//4} classes from {clkey[0]}")

out={}
for i in range(size//4):
    cls=struct.unpack_from('<I',d,off+i*4)[0]
    if not cls: continue
    for meta in (False,True):
        c=cls
        if meta:
            c=u32(cls)            # isa -> metaclass
            if not c: continue
        ro=u32(c+16)              # class_t.data -> class_ro_t
        if not ro: continue
        cname=cstr(u32(ro+16))
        ml=u32(ro+20)             # baseMethodList
        if not ml or not cname: continue
        o=v2o(ml)
        if o is None: continue
        entsize,count=struct.unpack_from('<II',d,o)
        if count>20000: continue
        for j in range(count):
            m=o+8+j*12
            try: sel,types,imp=struct.unpack_from('<III',d,m)
            except struct.error: break
            s=cstr(sel)
            if s and imp: out.setdefault(s,[]).append((cname,imp,meta))
print(f"  resolved {len(out)} distinct selectors")
import json
json.dump({k:[[c,i,bool(mt)] for c,i,mt in v] for k,v in out.items()}, open('/home/claude/work/objcmap.json','w'))
print("  saved objcmap.json")
