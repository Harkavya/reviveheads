## Summary

An Apportable Verde app (The Blockheads 1.7.6, `com.noodlecake.blockheads`) reaches
`launch stage: SURFACE`, links 18 of its native libraries in the correct order, then
takes `SIGSEGV` at address 0 inside `libFoundation.so`'s initialisation, in
`libv.so::__sys_path` → `__wrap_strdup(NULL)` → `strlen(NULL)`.

The CPU translation looks healthy. What appears to be missing is the guest's
`<application android:name>` class: there is **no `application:` line in the log at all**,
which means `guestApplication()` took the silent `className.isNullOrEmpty()` branch and
substituted a bare `Application()`. Apportable apps do their entire native bootstrap —
environment and bundle paths — inside that Application subclass, so `__sys_path` is
asked for a path that was never configured.

Deterministic: three launches, byte-identical fault.

## Environment

| | |
| --- | --- |
| Armbat | v0.2.1 (`armbat-0.2.1-8.apk`, sha256 `958467958ff225eb72f5bd559704eb77c3925d4448fc63dd2f8dbc8b22747c89`) |
| Device | OnePlus 13 — `ro.product.model=CPH2649`, `ro.product.device=OP5D55L1` |
| SoC | `SM8750` (Snapdragon 8 Elite) |
| Android | 17 (`ro.build.version.sdk=37`) |
| ABI | `ro.product.cpu.abilist=arm64-v8a`, `abilist32=` *(empty)*, `abilist64=arm64-v8a` |
| Zygote | `zygote64` |
| 32-bit userland | none — no `/system/bin/linker`, no `/system/lib/libc.so` |
| Page size | 4096 |
| GLES | `ro.opengles.version=196610` (3.2) |
| Root | no |
| All-files access | granted |

## The guest app

| | |
| --- | --- |
| Package | `com.noodlecake.blockheads` |
| versionName / versionCode | 1.7.6 / 1564553369 |
| minSdk / targetSdk | 12 / 27 |
| ABI | `armeabi-v7a` only (25 `.so` files, 47 MB) |
| Toolchain | **Apportable Verde** — a defunct iOS→Android cross-compiler that reimplements Apple's frameworks as native libraries |
| Application class | `com.apportable.app.VerdeApplication` |
| Launch activity | `com.apportable.activity.VerdeActivity` |

This matters because Verde apps are structurally unlike a normal NDK game. The manifest
carries a meta-data key listing the libraries and their load order:

```
<meta-data android:name="android.app.libs" android:value="v cxx System icu CoreFoundation
  xml2 CommonCrypto Security SystemConfiguration CFNetwork Foundation GraphicsServices
  CoreGraphics BridgeKit OpenAL gles_apportable pango CoreText CoreAudio AudioFile
  AudioUnit AudioToolbox NoodleFoundation NoodleCompatibility Application"/>
<meta-data android:name="android.app.lib_name" android:value="Application"/>
```

`VerdeApplication` is what reads that key and prepares the environment the libraries
expect. It is not an optional wrapper.

A fair number of 2013–2015 iOS ports shipped this way, so a fix here likely unlocks a
family of apps rather than one title.

## What works

Worth stating, because the hard part is clearly fine:

```
kernel helpers: barrier, cmpxchg and tls at 0xffff0000
arena: base=0x7640000000 size=0x100000000 heap=0x02000000
bionic: linker=0x0a000000 entry=0x0a002750 boot=0x0b000000 hwcap=0x0000f8d7
bionic: libc initialized, dlopen=0x0a002c11 dlsym=0x0a002cc9 malloc=0x20032411
startup: boot at 90 ms
```

A full 32-bit bionic came up in a 64-bit-only process, syscalls were serviced, a thread
cloned and exited cleanly, and the library chain linked in the manifest's declared order:

```
startup: libv.so linked in 3 ms
startup: libcxx.so linked in 27 ms
startup: libSystem.so linked in 66 ms
startup: libicu.so linked in 7 ms
startup: libCoreFoundation.so linked in 13 ms
startup: libCommonCrypto.so linked in 2 ms
startup: libSecurity.so linked in 2 ms
startup: libSystemConfiguration.so linked in 0 ms
startup: libCFNetwork.so linked in 2 ms
startup: libxml2.so linked in 1 ms
startup: libBridgeKit.so linked in 9 ms
startup: libAudioFile.so linked in 1 ms
startup: libAudioUnit.so linked in 0 ms
startup: libAudioToolbox.so linked in 0 ms
startup: libCoreAudio.so linked in 0 ms
startup: libGraphicsServices.so linked in 2 ms
startup: libCoreGraphics.so linked in 9 ms
startup: libpango.so linked in 28 ms
```

Note there is **no `startup: libFoundation.so linked in …` line**, yet `libFoundation.so`
appears in the crash frames — it faults during its own initialisation, before the timing
line is emitted.

## The crash

```
I/Armbat: exit group: tid=30507 code=0 frames: libFoundation.so+0x130e8c
          libv.so+0x27bac (__sys_path+0x38) libFoundation.so+0x130e8c libv.so+0x23abc
E/libc  : Fatal signal 11 (SIGSEGV) in tid 30507 (ev.armbat:guest)
E/libc  : Unable to open connection to debuggerd: Connection refused
E/libc  : failed to resend signal during crash: Function not implemented
I/Armbat: fault: sigsegv at 0x00000000 taken by the guest,
          pc=libc.so+0x18150 (strlen+0x30) lr=libv.so+0x13640 (__wrap_strdup+0x18)
          r0=0x00000000 r1=0x0083b37c r2=0x80808080 r3=0x00000000 sp=0x0083b330
E/Armbat: read of 4 bytes from unmapped guest address 0x00000000
          (pc=0x20034150 lr=0x23219640 sp=0x0083c988 cpsr=0x40000030
           r0=0x00000000 r1=0x0083c9d4 r2=0x80808080 r3=0x00000000 r4=0x0083c9d4
           r5=0x23a04c40 r6=0x200cd550 r7=0x00000003 r8=0x0a051008 r12=0x00000000)
E/Armbat: fault thread: tid=30507 hle=- fp=0x0083c990 sp=0x0083c988
```

`r0 = 0` is `strlen`'s argument, and `r2 = 0x80808080` is its word-at-a-time constant, so
this is a plain `strdup(NULL)`. `libv.so` interposes `strdup` via `--wrap`, and the caller
is `__sys_path` — a path-resolution shim — reached from `libFoundation.so`.

## Leading hypothesis

`GuestLauncher.kt:4005`:

```kotlin
val className = prepared.archiveInfo?.className
val application = if (className.isNullOrEmpty()) {
    Application()                                   // <-- no log on this path
} else {
    runCatching {
        ...
        ArmbatLog.i(TAG, "application: $className")
    }.getOrElse {
        ArmbatLog.w(TAG, "application $className: $it")
    }
}
```

Neither `application: …` nor `application … : <exception>` appears anywhere in 461
Armbat-tagged log lines, so neither branch of the `runCatching` ran. That leaves the
`className.isNullOrEmpty()` fallback, which logs nothing — a bare `Application()` was
used and `VerdeApplication.onCreate()` never executed.

Armbat clearly parsed the manifest, since it logged all three activities:

```
activity in manifest: com.apportable.activity.VerdeActivity
activity in manifest: com.apportable.ui.TextViewHaxActivity
activity in manifest: com.noodlecake.noodlewebview.BlockheadsWebView
guest package: com.noodlecake.blockheads
guest activity: com.apportable.activity.VerdeActivity theme=0x7f060019
```

…but `ApplicationInfo.className` evidently came back null or empty from
`getPackageArchiveInfo`. I could not determine *why* from the outside — that's the part
I'd most like your read on. A `minSdk 12` manifest is unusual enough that the platform
parser may be the culprit.

If that is right, the chain is: no `VerdeApplication.onCreate()` → `android.app.libs`
never processed and the Apportable environment never set → `libFoundation.so` init asks
`__sys_path` for the bundle/home path → NULL → `strdup(NULL)`.

### Suggested changes

1. Log the `className.isNullOrEmpty()` branch. Right now a missing Application class is
   completely silent, which is what made this take a while to find.
2. If `ApplicationInfo.className` is unreliable for old manifests, fall back to reading
   `<application android:name>` out of the archive directly.

## Reproduction

1. Obtain The Blockheads 1.7.6 (`com.noodlecake.blockheads`, versionCode 1564553369,
   `armeabi-v7a`). The game was delisted from Google Play; the publisher hosted the
   official APK for some time and it is publicly archived.
2. Import it into Armbat 0.2.1 on any 64-bit-only arm64 device.
3. Launch. It reaches the surface stage and dies within ~500 ms.

## Note on the test APK

The trace above is from a **modified** build, so that you are not debugging against a
mystery. The modifications are all Java/manifest-layer and were made for an unrelated
reason (the app's ad and backend services are long dead):

- 31 ad-network components removed from the manifest (Heyzap, AppLovin, Vungle,
  Chartboost, ironSource, Unity Ads, Fyber/Inneractive, Facebook Audience Network,
  Flurry, `gms.ads.AdActivity`)
- 3 Play Games / sign-in components removed (`SignInHubActivity`,
  `RevocationBoundService`, `GoogleApiActivity`) and both `games.APP_ID` meta-data entries
- 45 smali methods reduced to no-ops: `HeyzapAds.start()` overloads, the Apportable ad
  shims, `FlurryAnalyticsShim`, `NoodleWebView.showBlockheadsWebView`, Play Games
  sign-in/achievements/leaderboards, and the NoodleNews client
- `android:sharedUserId` removed; `android.max_aspect` 2.1 → 2.5;
  `resizeableActivity="false"` added
- rebuilt with apktool 3.0.3, zipaligned, debug-signed (v1+v2+v3)

**Nothing was changed in any native library, and `android.app.libs`,
`android.app.lib_name` and `android:name` were all left untouched.** The unmodified stock
APK shows the same symptom on the same device; I only have a full trace for the patched
build.

Checksums, in case they help: unsigned build
`db11deec8f1895c6a8e71b710ec5b155b42944b43e813ce904c05fc11d056cc0`, signed
`79716d0b91b1ee9ccc99af11eb9b16fe6744da8ddef3bc17bbccf26ced22e224`.

## Minor, probably unrelated

```
W/linker : /system/bin/armbat_boot: unsupported flags DT_FLAGS_1=0x8000001
E/Guest  : WARNING: linker:
I/Armbat : permissions not declared by the container:
           [com.android.vending.BILLING, android.permission.WRITE_EXTERNAL_STORAGE,
            android.permission.ACCESS_MEDIA_LOCATION]
```

The `E/Guest: WARNING: linker:` line is truncated with no message body.

---

Happy to test a patch on this device, pull further logs, or try a build with extra
tracing around `guestApplication()`. Full logcat available on request.
