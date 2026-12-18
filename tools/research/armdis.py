import sys, struct
from capstone import *
path, start, length = sys.argv[1], int(sys.argv[2],16), int(sys.argv[3])
d = open(path,'rb').read()
# vaddr -> file offset via program headers
e_phoff  = struct.unpack_from('<I', d, 0x1c)[0]
e_phentsize = struct.unpack_from('<H', d, 0x2a)[0]
e_phnum  = struct.unpack_from('<H', d, 0x2c)[0]
def v2o(v):
    for i in range(e_phnum):
        o = e_phoff + i*e_phentsize
        p_type,p_offset,p_vaddr,p_paddr,p_filesz = struct.unpack_from('<IIIII', d, o)
        if p_type==1 and p_vaddr <= v < p_vaddr+p_filesz:
            return p_offset + (v - p_vaddr)
    return None
off = v2o(start)
print(f"vaddr 0x{start:x} -> file offset 0x{off:x}")
code = d[off:off+length]
thumb = start & 1
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if thumb else CS_MODE_ARM)
md.detail = False
base = start & ~1
for ins in md.disasm(code, base):
    mark = "  <<< FAULT" if ins.address == base+0x2c else ""
    print(f"  {ins.address:08x} ({ins.address-base:+#05x})  {ins.bytes.hex():<10} {ins.mnemonic:<8} {ins.op_str}{mark}")
