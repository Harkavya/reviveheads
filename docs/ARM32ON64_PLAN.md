# arm32on64 gameplan
2026-12-17 | target: The Blockheads 1.7.6 on OnePlus 13 (SM8750, Android 17, 64-bit only)

## Why this should work where Armbat didn't

Armbat hosts the guest inside its own process and activity. For Blockheads that meant
VerdeApplication never ran, so libFoundation.so asked libv.so::__sys_path for a path that
was never configured and strdup(NULL) killed it.

arm32on64 repacks the APK and installs it AS ITSELF, under com.noodlecake.blockheads.
Android instantiates com.apportable.app.VerdeApplication the normal way, the Apportable
Java bootstrap runs on the phone's real ART, reads android.app.libs, and loads the 25
libraries in order through 64-bit proxy stubs that start the translation runtime.
The Armbat failure mode cannot occur by construction.

## Pre-flight checks - ALREADY DONE, both pass

1. android.app.func_name    absent    (its presence makes packing refuse outright)
2. libvulkan / libbinder_ndk / libneuralnetworks - not linked by ANY of the 25 libs
   (an app linking one of these does not start under the runtime)

Full external dependency set across all 25 libs, every one of them covered by the
runtime's system-library table:
   libc, libm, libdl, libstdc++, liblog   -> Android 6.0 libs inside the 32-bit side
   libEGL, libGLESv1_CM, libGLESv2        -> forwarded to the phone's real driver
   libjnigraphics                         -> covered
   everything else is Apportable's own

3. Signature risk - LOW. A packed app is signed with your key, and an app that checks its
   own signature refuses to run. Checked: no LicenseChecker / checkAccess / allow /
   dontAllow anywhere in the IAP or IAB code, so there is no Play LVL startup gate.
   com.apportable.iap.Security reads the license key only to verify purchase receipts,
   and LibraryManager's getPackageInfo call reads versionName, not signatures.

## Steps

### 1. Install the tool (PowerShell)
    iex (irm https://github.com/kanggu12/arm32on64/releases/download/v0.2.1/arm32on64-0.2.1-windows-installer.ps1)

Goes to %LOCALAPPDATA%\Programs\arm32on64 and adds itself to PATH.
OPEN A NEW TERMINAL afterwards or PATH won't be picked up.

### 2. Confirm the phone
    arm32on64 devices

Expect a row ending in:  17 (SDK 37)   no   arm64-v8a   arm64-v8a
The "no" under 32-BIT is the whole reason we are here.

### 3. Inspect before touching anything
    cd %USERPROFILE%\Downloads\Blockheads
    arm32on64 inspect blockheads-1.7.6-patched-aligned-debugSigned.apk

Expect: package com.noodlecake.blockheads, version 1.7.6, native code armeabi-v7a,
engine "native", needs packing = yes.

### 4. Dry run - see what packing changes, write nothing
    arm32on64 pack blockheads-1.7.6-patched-aligned-debugSigned.apk --dry-run

### 5. Pack and install, keeping a copy, with the HUD on
    arm32on64 install blockheads-1.7.6-patched-aligned-debugSigned.apk ^
      -o blockheads-packed.apk --set hud=on

First pack creates your signing key at %AppData%\arm32on64\signing-key.pem.
KEEP IT. Updates to the app need the same key or they install as a separate app.

### 6. Start it
    arm32on64 start com.noodlecake.blockheads

This command fails if the app crashes within its first 2-3 seconds, so it doubles as a
pass/fail check.

### 7. If it crashes
    arm32on64 list                 -> shows "not read: it stops when it starts"
    arm32on64 report               -> zip with the runtime log + logcat
Repack with tracing if the log is thin:
    arm32on64 install blockheads-1.7.6-patched-aligned-debugSigned.apk --set trace=on

Log lines to look for, per the troubleshooting guide:
    "guest killed by signal"  -> the app's own code crashed; the lines before say where
    a named missing library  -> something in the not-covered-yet list

### 8. Control, only if the patched build fails
    arm32on64 install the-blockheads-1-7-6.apk -o blockheads-stock-packed.apk

This isolates whether apktool's rebuild broke something versus the game itself not
translating. Note the stock build still tries Play Games sign-in, which will fail under a
resigned package - so expect noise from it either way.

## Which APK to pack, and why the patched one

Pack the PATCHED build first. The dead ad mediation stack, the Play Games sign-in and the
NoodleNews client are all gone from it, and the runtime's own docs warn that sign-in
services do not recognise a repacked app's signature. Less startup surface, fewer dead
network calls, fewer ways to fail before the first frame.

## What I expect to break, in order of likelihood

1. GRAPHICS. libgles_apportable.so is itself a GL translation shim. Packed, it sits on top
   of arm32on64's GLES bridge, which forwards to the real Adreno driver. Shim on bridge on
   driver. If anything renders wrong, it is this.
2. AUDIO. libOpenSLES does not appear in any library's NEEDED list, so Apportable's
   libOpenAL.so must dlopen it at runtime. OpenSL ES is covered by the runtime, so this
   should work, but silent audio would point here first.
3. TEXT. libpango + libCoreText + libicu is an unusual stack to put through a translator.
   Watch for missing or misplaced glyphs.
4. FIRST-START TIME. 25 libraries to link and translate cold. Their test matrix is mostly
   single-library engine games. Give it a minute before calling it hung.
5. SAVE PATHS. The game writes to saves/<worldID>/ under app-private storage. Should be
   fine since the app installs as itself, but worth checking a world survives a restart.

## Performance expectation

ZettaBridge publishes ~2x on integer code and ~3.5x on memory copies for a Snapdragon
8 Elite. Blockheads is a 2D tile game from 2013 targeting an iPhone 4S. Even at 3x
overhead there is enormous headroom. --set hud=on will show the real number.

## Known-good precedent
arm32on64 0.2.0/0.2.1 was tested on a Galaxy S26 Ultra running Android 17 with no 32-bit
support - same Android version as your phone - plus 24 open-source 32-bit apps and a Unity
game. No Apportable Verde app appears in their test matrix, so this is new ground.
