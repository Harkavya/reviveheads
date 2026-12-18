# Getting Blockheads onto the OnePlus 13 - plan
Drafted 2026-12-17

## The situation changed
When I wrote the teardown this morning I said there was no on-device route.
That was wrong as of about two months ago. A cluster of ARM32 -> ARM64
translation projects appeared through 2026, several of them naming the
OnePlus 13 / Snapdragon 8 Elite explicitly as the device class they exist for.

They all work the same way in outline:
  - the app's Java/Kotlin runs on the phone's real ART, 64-bit
  - only the app's ARM32 native code is JIT-translated to ARM64 (Dynarmic)
  - a custom ELF32 loader + a 32-bit bionic sysroot stand in for the missing ABI
  - EGL / GLES calls are forwarded to the real Adreno driver
  - no root, no custom ROM, no second Android

That is a very good fit for Blockheads: the whole game is one 17 MB ARM32
blob doing 2D GLES 2.0 drawing, and almost nothing else.

## Candidates, in the order I would try them

### 1. Armbat  (dima-xd/armbat)  -- START HERE
  Status      0.1.5, listed as Stable on the Emulation General Wiki
  Model       launcher/container: import an APK, tap it, play
  Needs       Android 12+ arm64-v8a, EGL + GLES 2.0 driver, "All files access"
  Guest       bionic sysroot generated from the official Android 7.0 system image
  Root        not required
  Licence     Apache-2.0
  Why first   most mature of the group, and the architecture matches our workload

### 2. arm32on64  (kanggu12/arm32on64)
  Model       REPACKS the APK on your computer with a 64-bit runtime inside.
              The packed app keeps its name, icon and package, runs in its own
              process, needs no root and no helper app.
  Needs       Android 7.0+ arm64
  Supports    ARMv7+NEON and ARMv6; OpenGL ES 1, 2 and 3
  Guest       gives the libraries the 32-bit Android 6.0 they were built for
  Why second  fits your "I'll build it myself" workflow exactly - the output is
              a normal installable APK rather than a game inside a launcher.
              Worth doing even if Armbat works, as the nicer end result.

### 3. Throwback32  (Khang5687/throwback32)
  A GPL-3 fork of armbat. Names Pixel 7+ and OnePlus 13 directly.
  Use as a cross-check if upstream armbat misbehaves.

### 4. ZettaBridge  (ZailoxTT/zettabridge)
  The most interesting architecture, and its screenshots are literally a
  OnePlus 13 running a 2014 armeabi game. BUT upstream says "early development,
  not usable by end users yet", and GLES passthrough + app assets only land at
  v0.2. Watch it; do not plan around it.
  Its own published overhead figures on a Snapdragon 8 Elite:
    ~2x   slower for integer code
    ~3.5x slower for memory copies
    worse for floating-point-heavy loops
  For a 2013 2D game on a 2024 flagship that is almost certainly fine.

### 5. AEmulator - fallback only
  Boots a real Android 2.3-17 system image from a firmware file. 32-bit
  firmware (2.3-4.4) runs under a patched QEMU. Needs Android 8.0+ arm64 and
  1-3 GB per firmware. Blockheads' minSdk is 12, so a 4.4 image would host it.
  Full-system emulation with no GPU passthrough - slow, but it is a real
  last resort if every JIT container fails.

## FORK WARNING
Searching turns up 7+ near-identical ZettaBridge repos and several armbat
copies. Use upstream only:
  dima-xd/armbat          ZailoxTT/zettabridge       kanggu12/arm32on64
A tool that repacks your APK is exactly the wrong place to trust a random fork.

## Why our patch work matters here
Armbat's own limitations page says it plainly: there are no Google services,
and "a game that needs a Play account, a license check or an online login will
not get far; offline archives are the ones that work."

The build we patched this morning is precisely that archive. We already:
  - removed every Google Play Games / sign-in component
  - no-opped Play Games sign-in, achievements and leaderboards
  - killed the entire ad mediation stack and its network calls
  - killed the NoodleNews service
  - disabled the welcome-message webview
So the patched APK should be a markedly better Armbat candidate than the stock
one. Test both; the difference is itself a useful result.

## Phases

### Phase 0 - ground truth (do this first, 10 minutes)
Run analysis/probe_device.sh with the phone attached.
We need to SEE that abilist32 is empty rather than infer it. If it is not
empty, everything below is unnecessary and the patched APK just installs.
Also capture: Android version, page size (16 KiB pages break some old native
libs), and the exact error from trying to install the stock APK.

### Phase 1 - build the patched APK
  apktool b the-blockheads-1-7-6 -o blockheads-1.7.6-patched.apk
  zipalign -p 4 ... ; apksigner sign --ks <debug keystore> ...
Keep the stock 1.7.6 APK beside it as the control.

### Phase 2 - Armbat
Install Armbat, grant All files access, import BOTH APKs, launch each.
Capture logcat for both runs. Three things to watch, in order:
  1. does libApplication.so load at all (ELF32 loader + Dynarmic)
  2. does it get an EGL context and draw a frame
  3. does the Apportable fake-iOS stack survive - 25 interdependent .so files
     is an unusually heavy load for a translator, and this is where I would
     expect trouble if there is any
If it boots: test world creation, save/load, and sustained framerate.

### Phase 3 - arm32on64 repack
Independent of Phase 2's result. Produces a standalone installable APK, which
is the outcome you actually want. Compare framerate against Armbat.

### Phase 4 - record what happened
Whatever the outcome, the combination "Apportable Verde app under a Dynarmic
container" is almost certainly untested by anyone. Worth writing up.

## On rebuilding for arm64 - not happening, and now unnecessary
To be explicit about why, since it was the other half of the question:
  - The game is 17 MB of stripped, compiled ARM32 Objective-C. There is no
    source, and Majic Jungle is rebuilding from scratch rather than porting.
  - It links 24 further ARM32 libraries that reimplement Foundation,
    CoreFoundation, CoreGraphics, CoreText, GraphicsServices, OpenAL and
    BridgeKit. You would have to port the whole fake-iOS runtime, not just
    the game.
  - The toolchain that produced all of it (Apportable Verde) died with the
    company in 2015.
  - Static ARM32 -> ARM64 binary recompilation of a stripped Objective-C
    binary, where every call is dynamic dispatch through objc_msgSend, is a
    research problem, not a weekend one.
Dynamic translation at runtime is the same idea done the tractable way, which
is exactly what Phases 2 and 3 are.
