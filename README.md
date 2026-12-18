# The Blockheads 1.7.6 — Revived on 64-bit Android

The Blockheads (Majic Jungle / Noodlecake) was delisted years ago. Its Android build is a 2013-era
**iOS app cross-compiled with Apportable**, and it ships **32-bit ARM only**, so it won't run on modern
64-bit-only phones. This project brings it back on a 64-bit-only **OnePlus 13 (Android 17)**: fully
playable, **60 fps**, with settings and worlds that persist.

> **No game files are in this repository.** You need your own copy of the original
> `the-blockheads-1-7-6.apk`. The repo contains only patches, tools and documentation.

## Status

| | |
|---|---|
| Boot, menus, tutorial, world generation, warp-in, gameplay | ✅ |
| Frame rate | ✅ 60 fps (the game was capped at 30) |
| World saves and settings persist across restarts | ✅ |
| Ads, Play Games, cloud saves, dead analytics | 🚫 removed (the services are gone) |
| Multiplayer | ❌ official servers are offline |
| Time crystals | 💎 optional: balance set to 999,999,999 (crystals can't be earned without the servers) |

## How it runs

```
the game (iOS code)  ──Apportable runtime (32-bit ARM .so)──►  arm32on64 (A32→A64 translator)  ──►  64-bit Android
```

[arm32on64](https://github.com/kanggu12/arm32on64) repackages the APK with a 64-bit loader and translates the
32-bit code at runtime. That got the game *launching*. Everything else in this repo fixes what broke after that.

## Build it yourself

Requirements: Python 3.8+, Java 11+, git, `pip install bsdiff4`, [apktool](https://github.com/iBotPeaches/Apktool) 3.x,
[uber-apk-signer](https://github.com/patrickfav/uber-apk-signer) 1.3.0, adb, and arm32on64 on your PC.

```bash
# put apktool.jar and uber-apk-signer.jar in tools/ (or pass --apktool / --signer)
python tools/build.py path/to/the-blockheads-1-7-6.apk            # add --no-crystals to keep the normal balance
arm32on64 install out/blockheads-revived-signed.apk -o blockheads-packed.apk --set hud=off
arm32on64 start com.noodlecake.blockheads
```

`build.py` checks every input and output against known MD5 checksums (`patches/lib/checksums.json`), so you either
get exactly the tested build or a clear error. On first launch Android shows a one-time "built for an older version"
warning. Tap OK.

## What was fixed

Full engineering log (30 experiments, including the dead ends): [`docs/PATCHLOG.md`](docs/PATCHLOG.md).

| Problem | Root cause | Fix |
|---|---|---|
| Crash while loading libraries | `LibraryManager` load path breaks on modern Android | smali patch |
| Crashes in CoreFoundation | Apportable built CF with `CFAssert` compiled out, so null checks were dead code | 11 null guards in `libCoreFoundation.so` |
| Crash at the tutorial / any text | Font database never populated; CSS asks for iOS fonts ("Helvetica", "Roboto") | font-name substitution + one-time system font registration in `libCoreGraphics.so` |
| **Freeze ~2 s after the first save** | NSUserDefaults sync wrote the plist, read it back, mismatched, and **retried forever while holding the preferences lock**, so the main thread blocked | retry bounded |
| …and why it mismatched | Apportable's `libv` filesystem layer serves read-only opens from an overlay with a stale empty copy, so writes were never readable | CF reads bypass the overlay (raw `open`, overlay fallback for APK paths) |
| 30 fps | `EvolutionViewController` drew every 2nd vsync; the simulation is delta-time based | frame interval 2 → 1 (2-byte patch) |
| Ads / Play Games / cloud / IAP calls | dead services | no-op'd in smali, removed from manifest |
| Android "older version" warning on every launch | targetSdk 27 < device minimum 28 | targetSdk 28 + cleartext allowed (Apache HTTP legacy lib already declared) |

The crystal change doesn't forge the save. It calls the game's own `-[CrystalManager modify:modifyString:]` with
a correctly computed MD5 check string, so the game itself updates the count, its integrity hash and the save.

No IDA or Ghidra: the research is **Python + Capstone**. I parsed the surviving Objective-C metadata
(538 classes / 6,120 selectors) to map methods to addresses, wrote ARM thunks into page-tail code caves, and verified
every patch by disassembly. Runtime debugging used logcat probes, arm32on64's hang reporter and an automated
build → install → play → capture loop over adb.

## Repository layout

```
patches/decoded-tree.diff     manifest, apktool.yml, tutorial CSS and smali changes (against an apktool 3.0.3 decode)
patches/lib/*.bsdiff          binary patches for libApplication / libCoreGraphics / libCoreFoundation (+ checksums)
tools/build.py                one-command rebuild from the original APK
tools/research/               analysis and patch-generation scripts (ObjC metadata mapper, caller finder, patchers)
tools/device/                 the fast iteration pipeline (AUTOBUILD.sh, BUILD2.bat, logcat capture)
docs/                         PATCHLOG, full game breakdown (incl. cut content), translation-layer notes and bug reports
data/                         datamined item IDs and trade-portal prices
```

## Credits

- **The Blockheads**: Majic Jungle Software / Noodlecake Studios. Please support their games.
- **arm32on64**: the 32-on-64 translation layer this depends on (Dynarmic-based).
- **apktool**, **uber-apk-signer**, **Capstone**, **bsdiff4**.
- Revival, reverse engineering and patches: **Harkavya**, as a passion project during university breaks (with help from Claude).

## Legal

This repository contains **no copyrighted game code or assets**. It contains original patches, tooling and
documentation, licensed MIT (see `LICENSE`). The Blockheads is © Majic Jungle / Noodlecake. Use your own legally
obtained copy. Not affiliated with or endorsed by Majic Jungle, Noodlecake or Apportable.
