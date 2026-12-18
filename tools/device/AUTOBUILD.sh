#!/bin/bash
# Fast rebuild for library-only changes: swap the patched .so files into the last
# arm32on64-packed APK, then zipalign + sign with uber-apk-signer's debug key.
# (Manifest/smali changes still need BUILD2.bat, which runs apktool + arm32on64.)
set -e
cd "$(dirname "$0")"
mkdir -p auto
rm -f auto/*.apk
python3 - <<'PY'
import zipfile, hashlib
src='blockheads-libfix-packed.apk'; dst='auto/auto-unsigned.apk'
tree='the-blockheads-1-7-6/lib/armeabi-v7a/'
LIBS=('libApplication.so','libCoreGraphics.so','libCoreFoundation.so')
# arm32on64 runs the guest copy packed as lib/arm64-v8a/libarm32g-<name>; keep the armeabi-v7a copy in step too
swap={}
for n in LIBS:
    swap[f'lib/armeabi-v7a/{n}']=tree+n
    swap[f'lib/arm64-v8a/libarm32g-{n}']=tree+n
zin=zipfile.ZipFile(src)
with zipfile.ZipFile(dst,'w') as zout:
    for i in zin.infolist():
        if i.filename.endswith(('.orig','.bak')):
            print(f"  dropped {i.filename}"); continue
        data=open(swap[i.filename],'rb').read() if i.filename in swap else zin.read(i)
        if i.filename=='lib/arm64-v8a/libarm32on64-settings.so':
            data=data.replace(b'hud=on',b'hud=off'); print('  settings: hud=off')
        zi=zipfile.ZipInfo(i.filename,date_time=i.date_time); zi.compress_type=i.compress_type; zi.external_attr=i.external_attr
        zout.writestr(zi,data)
        if i.filename in swap: print(f"  swapped {i.filename}  md5 {hashlib.md5(data).hexdigest()}")
PY
java -jar uber-apk-signer-1.3.0.jar --apks auto/auto-unsigned.apk --allowResign --out auto 2>&1 | grep -E "zipalign|sign success|signature verified|Successfully|ERROR|error" || true
python3 - <<'PY2'
import zipfile, hashlib
z=zipfile.ZipFile('auto/auto-aligned-debugSigned.apk'); ok=True
for n in ('libApplication.so','libCoreGraphics.so','libCoreFoundation.so'):
    want=hashlib.md5(open('the-blockheads-1-7-6/lib/armeabi-v7a/'+n,'rb').read()).hexdigest()
    got=hashlib.md5(z.read('lib/arm64-v8a/libarm32g-'+n)).hexdigest()
    ok&=want==got; print(f"  VERIFY running copy {n:<22} {got[:8]} {'OK' if want==got else 'MISMATCH (tree '+want[:8]+')'}")
if not ok: raise SystemExit(1)
PY2
rm -f auto/auto-unsigned.apk auto/auto-unsigned-aligned.apk
ls -l auto/*.apk
