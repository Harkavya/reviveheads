import struct, subprocess, json, sys
from capstone import *
F='/mnt/user-data/uploads/Blockheads/the-blockheads-1-7-6/lib/armeabi-v7a/libApplication.so'
d=open(F,'rb').read()
e_phoff,=struct.unpack_from('<I',d,0x1c); ps,=struct.unpack_from('<H',d,0x2a); pn,=struct.unpack_from('<H',d,0x2c)
loads=[]
for i in range(pn):
    t,off,va,pa,fsz,msz,fl,al=struct.unpack_from('<IIIIIIII',d,e_phoff+i*ps)
    if t==1: loads.append((va,off,fsz))
def v2o(v):
    for va,off,fsz in loads:
        if va<=v<va+fsz: return off+(v-va)
def u32(v):
    o=v2o(v); return struct.unpack_from('<I',d,o)[0] if o is not None else None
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
selmap={}
for k,(a,o,s) in sec.items():
    if 'selrefs' in k:
        for i in range(s//4):
            p=struct.unpack_from('<I',d,o+i*4)[0]
            v=cstr(p)
            if v: selmap[a+i*4]=v
out=subprocess.run(['readelf','-sW','--dyn-syms',F],capture_output=True,text=True).stdout
sym={}
for l in out.splitlines():
    p=l.split()
    if len(p)>=8 and p[3]=='FUNC':
        try: sym[int(p[1],16)]=p[7]
        except: pass
imap=json.load(open('objcmap.json')); impname={}
for s,v in imap.items():
    for c,i,m in v: impname[i]=f"{'+' if m else '-'}[{c} {s}]"

START=int(sys.argv[1],16)
md=Cs(CS_ARCH_ARM,CS_MODE_ARM)
o=v2o(START)
rows=list(md.disasm(d[o:o+0x4000],START))
end=None
for i in rows:
    if i.mnemonic=='pop' and 'pc' in i.op_str: end=i.address
rows=[i for i in rows if end is None or i.address<=end]
print(f"  function 0x{START:x}, {len(rows)} instructions, ends 0x{end:x} (size {end-START+4} bytes)")
lastlit={}; calls=[]; loops=[]
for i in rows:
    if i.mnemonic=='ldr' and '[pc,' in i.op_str:
        try:
            rd=i.op_str.split(',')[0].strip(); off=int(i.op_str.split('#')[1].rstrip(']'),0)
            lastlit[rd]=u32(i.address+8+off)
        except Exception: pass
    if i.mnemonic in ('bl','blx'):
        try:
            t=int(i.op_str.replace('#',''),0)
            n=sym.get(t) or impname.get(t) or f"0x{t:x}"
            sel=None
            if 'msgSend' in n:
                c=[selmap.get(v) for v in lastlit.values() if selmap.get(v)]
                sel=c[-1] if c else None
            calls.append((i.address,n,sel))
        except Exception: pass
    if i.mnemonic.startswith('b') and i.mnemonic not in ('bl','blx','bx','bkpt'):
        try:
            t=int(i.op_str.replace('#',''),0)
            if t<i.address and t>=START: loops.append((i.address,t,i.mnemonic))
        except Exception: pass
print(f"\n  BACKWARD branches (loops): {len(loops)}")
for a,t,m in loops: print(f"    0x{a:x}  {m:<5} -> 0x{t:x}   (body {a-t} bytes)")
print(f"\n  calls: {len(calls)}")
seen={}
for a,n,s in calls:
    k=(n,s); seen[k]=seen.get(k,0)+1
for (n,s),c in sorted(seen.items(), key=lambda x:-x[1]):
    print(f"    {c:3d}x  {n}" + (f"   sel={s}" if s else ""))
