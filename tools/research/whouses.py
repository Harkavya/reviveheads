import struct, subprocess, json, sys, bisect
from capstone import *
exec(open('callers.py').read().split("target=sys.argv[1]")[0].replace('print(','(lambda *a,**k:None)('))
POOL=int(sys.argv[1],16)
md=Cs(CS_ARCH_ARM,CS_MODE_ARM)
lo=POOL-0x1000
o=v2o(lo)
users=[]
for i in md.disasm(d[o:o+0x2000],lo):
    if i.mnemonic=='ldr' and '[pc, #' in i.op_str:
        off=int(i.op_str.split('#')[1].rstrip(']'),0)
        if i.address+8+off==POOL: users.append(i.address)
out=subprocess.run(['readelf','-sW','--dyn-syms',F],capture_output=True,text=True).stdout
fsyms=[]
for l in out.splitlines():
    p=l.split()
    if len(p)>=8 and p[3]=='FUNC':
        try: fsyms.append((int(p[1],16),int(p[2]),p[7]))
        except: pass
for u in users:
    a,n=owner(u)
    cov=[x for x in fsyms if x[0]<=u<x[0]+x[1]]
    print(f"  ldr at 0x{u:x}:  nearest IMP {n} (0x{a:x}, +0x{u-a:x})" + (f";  dynsym {cov[0][2]} @0x{cov[0][0]:x} size {cov[0][1]}" if cov else ";  no dynsym covers it"))
# function starts between the nearest IMP and the use: look for push {..lr} preceded by a return
for u in users:
    a,_=owner(u)
    rows=list(md.disasm(d[v2o(a):v2o(u)+4],a))
    starts=[r.address for k,r in enumerate(rows) if r.mnemonic=='push' and 'lr' in r.op_str and k>0 and ((rows[k-1].mnemonic=='pop' and 'pc' in rows[k-1].op_str) or (rows[k-1].mnemonic=='bx'))]
    print(f"  function starts between 0x{a:x} and the use: {[hex(s) for s in starts]}")
