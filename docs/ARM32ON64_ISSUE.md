## Summary

An Apportable Verde app (The Blockheads 1.7.6, `com.noodlecake.blockheads`) packs cleanly
and installs, but the runtime appears never to start: it writes no session log even with
`trace=on`, emits nothing under its own tag, and the app's Java side then asks to be
finished ~5 ms after `onResume`, which triggers the app's own restart-and-kill loop.

Packing itself looks correct. The evidence points at the app loading its native libraries
in a way that bypasses the 64-bit proxies.

## Environment

| | |
| --- | --- |
| arm32on64 | 0.2.1 (installed via the Windows PowerShell installer) |
| Computer | Windows x64 |
| adb | 1.0.41 (platform-tools) |
| Phone | OnePlus 13, `ro.product.model=CPH2649`, device `OP5D55L1` |
| SoC | SM8750 (Snapdragon 8 Elite) |
| Android | 17 (SDK 37), ColorOS |
| ABI | `abilist=arm64-v8a`, `abilist32=` *(empty)*, `zygote64`, no `/system/bin/linker`, no `/system/lib/libc.so` |
| Page size | 4096 |
| GLES | `ro.opengles.version=196610` (3.2) |
| Settings | `hud=on` packed, `trace=on` and `accuracy=exact` set on the device |

`arm32on64 devices` correctly reports `32-BIT no`.

## The app

| | |
| --- | --- |
| Package | `com.noodlecake.blockheads` 1.7.6 (versionCode 1564553369) |
| minSdk / targetSdk | 12 / 27 |
| ABI | `armeabi-v7a` only, 25 `.so` files, 47 MB |
| `inspect` engine | `native` |
| Toolchain | Apportable Verde, a defunct iOS-to-Android cross-compiler that reimplements Apple's frameworks as native libraries |

Relevant manifest metadata:

```
<meta-data android:name="android.app.libs" android:value="v cxx System icu CoreFoundation
  xml2 CommonCrypto Security SystemConfiguration CFNetwork Foundation GraphicsServices
  CoreGraphics BridgeKit OpenAL gles_apportable pango CoreText CoreAudio AudioFile
  AudioUnit AudioToolbox NoodleFoundation NoodleCompatibility Application"/>
<meta-data android:name="android.app.lib_name" android:value="Application"/>
<meta-data android:name="apportable.abi_list" android:value="armv7a"/>
```

No `android.app.func_name`. No library links `libvulkan`, `libbinder_ndk` or
`libneuralnetworks`. The full external NEEDED set across all 25 libraries is `libc`,
`libm`, `libdl`, `libstdc++`, `liblog`, `libEGL`, `libGLESv1_CM`, `libGLESv2` and
`libjnigraphics` - all inside the runtime's documented coverage.

## Packing looks correct

`blockheads-stock-packed.apk` contains 77 `lib/arm64-v8a/` entries against the original 25
`lib/armeabi-v7a/` ones: a `libX.so` proxy and a `libarm32g-libX.so` for every library,
plus the runtime. Spot check:

```
lib/arm64-v8a/libv.so                 lib/arm64-v8a/libarm32g-libv.so
lib/arm64-v8a/libcxx.so               lib/arm64-v8a/libarm32g-libcxx.so
lib/arm64-v8a/libSystem.so            lib/arm64-v8a/libarm32g-libSystem.so
lib/arm64-v8a/libCoreFoundation.so    lib/arm64-v8a/libarm32g-libCoreFoundation.so
...
```

## What happens at run time

```
10:43:11.161  wm_on_create_called   VerdeActivity performCreate 51ms
10:43:13.193  wm_on_resume_called   VerdeActivity RESUME_ACTIVITY 2031ms
10:43:13.206  wm_on_top_resumed_gained_called
10:43:13.211  wm_finish_activity    com.noodlecake.blockheads/...VerdeActivity, app-request
10:43:13.212  wm_pause_activity     userLeaving=false, finish
10:43:13.233  viewroot_draw_event   VRI[VerdeActivity] reportDrawFinished seqId=1
10:43:13.873  wm_on_stop_called / wm_on_destroy_called
10:43:13.877  E/ActivityThread      Activity VerdeActivity has leaked ServiceConnection
                                    com.apportable.media.AndroidAudioManager$2
10:43:14.116  E/VerdeActivity       MainThread is already running! Possibly a library
                                    failed to load? Attempting to restart...
10:43:14.130  I/Process             Quit itself, Pid:9960
                                    StackTrace:com.apportable.activity.VerdeActivity$2.run:208
10:43:14.162  am_proc_died
```

The `reportDrawFinished` is a queued draw completing after the finish request, not the
game rendering.

The self-kill is the app's own code, not a crash: `VerdeActivity.onCreate` does
`if (MainThread.isStarted()) { log(...); post(VerdeActivity$2); return; }`, and
`VerdeActivity$2.run()` builds a PendingIntent, sets an AlarmManager restart and kills the
process. Because it schedules a relaunch, it loops indefinitely.

The first `finish` is `app-request`, and there is **no** `finish()`, `finishAffinity()`,
`finishAndRemoveTask()` or `killProcess()` call anywhere in the `com.apportable` Java
package, so it comes through JNI or from logic conditioned on the native side being up.

## Why I think the runtime never starts

1. `arm32on64 report` has produced an empty `logcat.txt` and no `logs/` directory on three
   separate runs, with `trace=on` confirmed in `summary.txt`
   (`settings it runs with: hud=on, trace=on`).
2. `adb shell ls -l /sdcard/Android/data/com.noodlecake.blockheads/files/arm32on64/`
   returns `total 0` - the folder exists and is readable, and is empty.
3. `runtime/src/app.cpp:110` calls `log_reports_start()` as the first statement of
   `start()`, before `settings_load`, with the comment that it goes first so the session
   file "holds every line from here on". An empty report folder therefore implies `start()`
   never ran, i.e. no proxy was ever loaded.
4. Not one line in logcat carries the runtime's tag (`arm32`/`arm32on64`) during a run.
5. No `dlopen`, `UnsatisfiedLinkError` or "library not found" message appears anywhere.

## Hypothesis: the app loads its libraries by absolute path

`com.apportable.LibraryManager.loadLibrary(String, LibraryInfo)` has three load paths:

```
System.loadLibrary(name)              // would resolve to lib/arm64-v8a/libX.so, the proxy
System.load(file.getAbsolutePath())   // "Loading patched library '%s'"
System.load(file.getAbsolutePath())   // "Loading '%s'..."
```

Surrounding strings in that class: `"/data/data/"`, `"/lib"`, `"lib/%s"`,
`"assets/.apportable/lib/%s"`, `"Copying '%s' -> '%s'..."`,
`"Extracting '%s' -> '%s'..."`, `"Scanning ABI %s"`, `"apportable.abi_list"`,
`"no libraries found in the APK"`, and a read of `ApplicationInfo.nativeLibraryDir`.

So Apportable can copy or extract its libraries into `/data/data/<package>/lib` and load
those copies by absolute path. This APK has no `assets/.apportable/`, so the sources would
be `lib/` and `nativeLibraryDir` - and the manifest tells it to scan the `armv7a` ABI. If
it resolves to the untouched `lib/armeabi-v7a/` images and `System.load()`s copies of them,
the arm64 proxies are never involved and the runtime is never started.

I could not confirm which branch is taken: **no line with tag `LibraryManager` appears in
logcat at all**, even though every path in that method logs (`"Loading library '%s'..."`,
`"Loaded in %d ms"`, `"Loading patched library '%s'"`, `"Loading '%s'..."`). Tags
`MainThread`, `LibraryLoader`, `BackgroundLibraryLoader` and `Apportable` are likewise
absent; the only Apportable-side line in the entire run is the single `E/VerdeActivity`
quoted above. Reading `/data/data/<package>/lib` would settle it but needs root.

If absolute-path `System.load` is indeed unproxied, it may be worth handling, since every
Apportable Verde app loads this way and there were a fair number of them in 2013-2015.

## Second, independent problem: a non-starting runtime is undiagnosable

Because `log_reports_start()` lives inside `start()`, an app where `start()` never runs
produces no session log, and `report`'s `logcat.txt` was empty every time. There is no
signal at all that the runtime was expected and did not load. A one-line message from the
proxy before `start()`, or a note in `report` when the folder is empty, would have made
this a five-minute diagnosis instead of a long one.

## Ruled out

- **Storage.** `dumpsys package` shows `READ_EXTERNAL_STORAGE` and
  `WRITE_EXTERNAL_STORAGE` both `granted=true` for user 0, with
  `PRIVATE_FLAG_REQUEST_LEGACY_EXTERNAL_STORAGE` set. (The `granted=false` pair in that
  output is user 999, the clone profile.) Note that on this phone adb cannot change
  permissions at all: `pm grant` fails with `SecurityException: Neither user 2000 nor
  current process has android.permission.GRANT_RUNTIME_PERMISSIONS` and `appops set` with
  `uid 2000 does not have android.permission.MANAGE_APP_OPS_MODES`, so
  troubleshooting.md's step 3 can only be done through Settings on ColorOS.
- **`accuracy=exact`.** No change.
- **A modified APK.** Tested with both the stock 1.7.6 APK and a build with ad-SDK and
  Play Games components stripped. Byte-identical behaviour; the traces above are the stock
  one.
- **Target SDK.** 27, so `raisetarget` changes nothing.

## Happy to help

I can test patches on this device, pull further logs, or try a build with tracing in the
proxy before `start()`. Full logcats for both builds available.
