import struct, json, subprocess, sys, bisect
from capstone import *
exec(open('callers.py').read().split("target=sys.argv[1]")[0].replace('print(','(lambda *a,**k:None)('))
out=subprocess.run(['readelf','-sW','--dyn-syms',F],capture_output=True,text=True).stdout
sym={}
for l in out.splitlines():
    p=l.split()
    if len(p)>=8 and p[3]=='FUNC':
        try: sym[int(p[1],16)]=p[7]
        except: pass
impname={a:n for a,n in imps}
START=int(sys.argv[1],16)
END=impaddrs[bisect.bisect_right(impaddrs,START)]
md=Cs(CS_ARCH_ARM,CS_MODE_ARM)
o=v2o(START)
rows=list(md.disasm(d[o:o+(END-START)],START))
print(f"{impname.get(START)}  0x{START:x}..0x{END:x} ({END-START} bytes, {len(rows)} insns)\n")
n=0
for i in rows:
    if i.mnemonic=='ldr' and '[pc,' in i.op_str:
        try:
            off=int(i.op_str.split('#')[1].rstrip(']'),0)
            lo=v2o(i.address+8+off)
            if lo is None: continue
            L=struct.unpack_from('<I',d,lo)[0]
            s=selmap.get((G+L)&0xffffffff)
            if s:
                n+=1; print(f"  {n:3d}  0x{i.address:x} (+0x{i.address-START:04x})  msg  {s}")
        except Exception: pass
    elif i.mnemonic in ('bl','blx') and i.op_str.startswith('#'):
        t=int(i.op_str[1:],0)
        nmv=sym.get(t) or impname.get(t)
        if nmv and 'msgSend' not in nmv and 'wrap_free' not in nmv:
            n+=1; print(f"  {n:3d}  0x{i.address:x} (+0x{i.address-START:04x})  call {nmv[:110]}")
    elif i.mnemonic.startswith('b') and i.mnemonic not in ('bl','blx','bx','bic','bics') and i.op_str.startswith('#'):
        t=int(i.op_str[1:],0)
        if START<=t<i.address: print(f"       0x{i.address:x} (+0x{i.address-START:04x})  <== loop back to +0x{t-START:04x}")
