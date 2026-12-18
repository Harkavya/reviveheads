# resolve PLT stub addresses -> import names for an ARM32 .so
import subprocess,json,struct,sys,re
from capstone import *
F=sys.argv[1]
rel=subprocess.run(['readelf','-rW',F],capture_output=True,text=True).stdout
got={int(l.split()[0],16):l.split()[4] for l in rel.splitlines() if 'JUMP_SLOT' in l and len(l.split())>=5}
sh=subprocess.run(['readelf','-SW',F],capture_output=True,text=True).stdout
plt=None
for l in sh.splitlines():
    m=re.search(r'\]\s+\.plt\s+\S+\s+([0-9a-f]+)\s+([0-9a-f]+)\s+([0-9a-f]+)',l)
    if m: plt=(int(m.group(1),16),int(m.group(2),16),int(m.group(3),16))
d=open(F,'rb').read()
va,off,size=plt
md=Cs(CS_ARCH_ARM,CS_MODE_ARM)
out={}
ins=list(md.disasm(d[off:off+size],va))
for k in range(len(ins)-2):
    a,b,c=ins[k:k+3]
    if a.mnemonic=='add' and 'ip, pc' in a.op_str and b.mnemonic=='add' and c.mnemonic=='ldr':
        x=a.address+8
        for s in (a,b):
            m=re.search(r'#(0x[0-9a-f]+|\d+)',s.op_str); x+= int(m.group(1),0) if m else 0
        m=re.search(r'#(0x[0-9a-f]+|\d+)',c.op_str); x+=int(m.group(1),0) if m else 0
        if x in got: out[a.address]=got[x]
json.dump({hex(k):v for k,v in out.items()},open(sys.argv[2],'w'))
print(len(out),'plt stubs resolved')
