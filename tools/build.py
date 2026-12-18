#!/usr/bin/env python3
"""Rebuild the revived The Blockheads 1.7.6 from YOUR OWN copy of the original APK.

  python tools/build.py the-blockheads-1-7-6.apk [--no-crystals]

Needs: Python 3.8+, Java 11+, git, `pip install bsdiff4`, apktool 3.x jar and uber-apk-signer 1.3.0 jar
(pass --apktool / --signer, or put apktool.jar and uber-apk-signer.jar in tools/).
Output: out/blockheads-revived-signed.apk  ->  then install it with arm32on64 (see README).
"""
import argparse, hashlib, json, pathlib, shutil, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
ORIGINAL_APK_MD5 = "a8bc832f0df412a4d2075facfb2687f0"
LIBS = ("libApplication.so", "libCoreGraphics.so", "libCoreFoundation.so")

def md5(b): return hashlib.md5(b).hexdigest()
def run(*cmd, cwd=None):
    print("  $", " ".join(map(str, cmd))); subprocess.run(list(map(str, cmd)), cwd=cwd, check=True)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("apk", help="original the-blockheads-1-7-6.apk (com.noodlecake.blockheads 1.7.6)")
    ap.add_argument("--no-crystals", action="store_true", help="leave the time-crystal balance alone")
    ap.add_argument("--apktool", default=ROOT / "tools" / "apktool.jar")
    ap.add_argument("--signer", default=ROOT / "tools" / "uber-apk-signer.jar")
    ap.add_argument("--out", default=ROOT / "out")
    a = ap.parse_args()
    try: import bsdiff4
    except ImportError: sys.exit("pip install bsdiff4 first")
    apk = pathlib.Path(a.apk); out = pathlib.Path(a.out)
    if md5(apk.read_bytes()) != ORIGINAL_APK_MD5:
        print("WARNING: this is not the APK the patches were made against (md5 %s); continuing" % ORIGINAL_APK_MD5)
    dec = out / "decoded"
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    print("[1/5] decoding"); run("java", "-jar", a.apktool, "d", "-f", "-o", dec, apk)
    print("[2/5] applying text patches (manifest, smali, tutorial CSS)")
    run("git", "apply", "-p1", "--whitespace=nowarn", ROOT / "patches" / "decoded-tree.diff", cwd=dec)
    print("[3/5] patching native libraries")
    sums = json.loads((ROOT / "patches" / "lib" / "checksums.json").read_text())
    for n in LIBS:
        p = dec / "lib" / "armeabi-v7a" / n; src = p.read_bytes()
        if md5(src) != sums[n]["original"]: sys.exit(f"{n}: unexpected original (md5 {md5(src)})")
        variant = ".nocrystals" if (a.no_crystals and n == "libApplication.so") else ""
        dst = bsdiff4.patch(src, (ROOT / "patches" / "lib" / f"{n}{variant}.bsdiff").read_bytes())
        want = sums[n]["patched_nocrystals" if variant else "patched"]
        if md5(dst) != want: sys.exit(f"{n}: patched result mismatch")
        p.write_bytes(dst); print(f"    {n:<22} {want[:8]} OK")
    print("[4/5] rebuilding"); unsigned = out / "blockheads-revived-unsigned.apk"
    run("java", "-jar", a.apktool, "b", "-o", unsigned, dec)
    print("[5/5] signing"); run("java", "-jar", a.signer, "--apks", unsigned, "--allowResign", "--out", out)
    signed = next(out.glob("*-aligned-debugSigned.apk"))
    final = out / "blockheads-revived-signed.apk"; signed.rename(final)
    print(f"\nDone: {final}\nNext: arm32on64 install \"{final}\" -o blockheads-packed.apk --set hud=off   (see README)")

if __name__ == "__main__": main()
