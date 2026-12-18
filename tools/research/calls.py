import json,sys,subprocess,bisect
from capstone import *
F,PLT,S,E=sys.argv[1],sys.argv[2],int(sys.argv[3],16),int(sys.argv[4],16)
plt={int(k,16):v for k,v in json.load(open(PLT)).items()}
out=subprocess.run(['readelf','-sW','--dyn-syms',F],capture_output=True,text=True).stdout
sym={}
for l in out.splitlines():
    p=l.split()
    if len(p)>=8 and p[3]=='FUNC': sym[int(p[1],16)&~1]=p[7]
# file offset == vaddr for first LOAD in these libs? check
ph=subprocess.run(['readelf','-lW',F],capture_output=True,text=True).stdout
loads=[l.split() for l in ph.splitlines() if l.strip().startswith('LOAD')]
def v2o(v):
    for L in loads:
        o,va,fs=int(L[1],16),int(L[2],16),int(L[4],16)
        if va<=v<va+fs: return v-va+o
d=open(F,'rb').read()
md=Cs(CS_ARCH_ARM,CS_MODE_ARM); md.skipdata=True
for i in md.disasm(d[v2o(S):v2o(E)],S):
    t=None
    if i.mnemonic.startswith(('bl','b')) and i.op_str.startswith('#'):
        t=int(i.op_str[1:],0)
    tag=''
    if i.mnemonic.startswith('push') and 'lr' in i.op_str: tag='   <<< FUNC START'
    if t is not None:
        n=plt.get(t) or sym.get(t)
        if i.mnemonic.startswith('bl'): tag=f'   CALL {n or hex(t)}'
        elif S<=t<E and t<i.address: tag=f'   LOOP-> {hex(t)}'
        elif not (S<=t<E): tag=f'   JMP {n or hex(t)}'
    if 'svc' in i.mnemonic: tag='   SVC'
    if tag or 'pop' in i.mnemonic and 'pc' in i.op_str:
        print(hex(i.address),i.mnemonic,i.op_str,tag)
