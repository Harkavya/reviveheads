# libApplication final = pristine + 60 fps (EvolutionViewController updateFrameInterval: normal interval 2 -> 1)
import struct, hashlib, sys
buf=bytearray(open('libApplication.pristine.so','rb').read())
assert hashlib.md5(buf).hexdigest()=='76934f2f5b0b4e87dda85303b2deb013'
exec(open('callers.py').read().split("target=sys.argv[1]")[0].replace('print(','(lambda *a,**k:None)('))
def W(a): return struct.unpack_from('<I',buf,v2o(a))[0]
def P(a,w): struct.pack_into('<I',buf,v2o(a),w)
assert W(0x782a64)==0xE3500002 and W(0x782a6c)==0xE3002002, (hex(W(0x782a64)),hex(W(0x782a6c)))   # cmp r0,#2 / movw r2,#2
P(0x782a64,0xE3500001); P(0x782a6c,0xE3002001)
open('libApplication.final.so','wb').write(buf); open('/mnt/user-data/outputs/libApplication.so','wb').write(buf)
print('App final',hashlib.md5(buf).hexdigest())
