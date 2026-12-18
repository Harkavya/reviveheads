# The Blockheads 1.7.6 — full teardown

Target: `com.noodlecake.blockheads`, `the-blockheads-1-7-6.apk` (99,722,644 bytes)
Decompiled tree: `the-blockheads-1-7-6/` (apktool 3.0.3)

---

## 1. What this app actually is

This is **not an Android game**. It is an iOS game compiled for Android by
**Apportable Verde**, a cross-compiler that reimplements Apple's frameworks as
native `.so` libraries. The Objective-C source was compiled essentially unchanged;
what runs on the phone is an iOS app on a fake-iOS runtime.

Evidence, all recovered from the APK:

| Fact | Source |
|---|---|
| Built 2018-08-28, build 25898 | `assets/Info.plist` (`CFBuildDate`, `CFBuildNumber`) |
| Bundle executable `blockheads` | `assets/Info.plist` |
| iOS Interface Builder files shipped | 6 `.nib` files in `assets/` |
| Original project codename **"Evolution"** | `EvolutionAppDelegate`, `EvolutionViewController`, `EvolutionViewController.nib` |
| Apportable entry points | `VerdeApplication` / `VerdeActivity` in the manifest |
| ARM32 only | `apportable.abi_list=armv7a`, `lib/armeabi-v7a/` only |

`AndroidManifest.xml` key values: `minSdk 12`, `targetSdk 27`,
`android.app.lib_name=Application`, `android.app.libs` = an ordered 25-entry
library list, `android:hardwareAccelerated="false"`, `android:largeHeap="true"`,
`android:debuggable="false"` (**must stay false** — see §10).

---

## 2. APK layout

| Path | Size | Files | What it is |
|---|---|---|---|
| `assets/` | 74M | 789 | The entire iOS app bundle |
| `lib/armeabi-v7a/` | 53M | 25 | Apportable runtime + the game |
| `smali/` | 5.6M | 771 | Apportable Java glue, Apache HTTP |
| `smali_classes2/` | 69M | 7857 | Google Play services, support libs, Heyzap, Flurry |
| `smali_classes3/` | 36M | 3774 | Ad SDKs: Fyber, AppLovin, Unity, ironSource, Chartboost, Vungle, Moat, Facebook |
| `res/` | 1.3M | 244 | Android resources (132 xml, 112 png) |
| `unknown/` | 8.6M | 43 | Apportable system payload: `com.apportable.system/fonts`, `/icu` |
| `build/`, `original/` | 14M, 212K | | apktool scratch and original signature |

**The game is a minority of the APK.** Roughly 105 MB of the 160 MB decompiled
tree is advertising and Google Play SDK Java code. The actual game is
`libApplication.so` plus `assets/`.

---

## 3. Native libraries (25)

| Library | Bytes | Role |
|---|---|---|
| `libApplication.so` | 17,174,960 | **The game itself** — all Objective-C |
| `libicu.so` | 4,351,952 | Unicode |
| `libpango.so` | 3,942,256 | Text layout engine |
| `libCoreGraphics.so` | 3,403,324 | CG + **embedded Skia + FreeType** |
| `libCoreFoundation.so` | 3,299,448 | CF types, retain/release |
| `libSystem.so` | 2,712,656 | libc shim |
| `libGraphicsServices.so` | 2,254,056 | Display/surface |
| `libFoundation.so` | 2,180,364 | NS* classes |
| `libxml2.so` | 1,642,232 | XML |
| `libSecurity.so` | 1,628,112 | Keychain/crypto |
| `libcxx.so` | 1,576,732 | C++ runtime |
| `libBridgeKit.so` | 1,404,948 | ObjC ↔ Java bridge |
| `libv.so` | 839,996 | Apportable core ("verde") |
| `libCommonCrypto.so` | 534,164 | Crypto |
| `libCFNetwork.so` | 499,984 | Networking |
| `libOpenAL.so` | 342,348 | Audio mixing |
| `libgles_apportable.so` | 279,620 | GLES shim |
| `libAudioFile.so` | 172,004 | Audio decode |
| `libCoreText.so` | 137,896 | Text/font objects |
| `libAudioUnit.so` | 88,280 | Audio graph |
| `libAudioToolbox.so` | 29,220 | Audio utility |
| `libSystemConfiguration.so` | 20,440 | Reachability |
| `libNoodleFoundation.so` | 14,252 | Noodlecake glue |
| `libNoodleCompatibility.so` | 10,400 | Noodlecake glue |
| `libCoreAudio.so` | 6,868 | Audio types |

`libApplication.so` is ARM32, stripped of debug symbols, but **Objective-C runtime
metadata survives stripping**. Recovered from `__objc_classname`,
`__objc_methname`, `__objc_methtype`, `__cstring`:

- **1,037 classes** (351 game classes, rest framework) → `objc_classes.txt`
- **32,301 selectors** → `objc_selectors.txt`
- **11,199 C strings** → `strings_cstring.txt`

---

## 4. Assets

### Graphics — 505 PNG
- `GameResources/` 553 loose files — the main sprite/texture set
- `GameResources/HDTex/` 104 files — high-DPI variants (`Items.png`, `TileMap.png`, `Sun.png`, `Moon.png`, `TileDestruct.png`, `TileReflect.png`, `bannedPainting.png`, …)
- `GameResources/skins/` 24 files — a **superseded** flat-sprite avatar system (`male_face_0..3`, `female_hair_0..3`, `male_hair_0..7`, singlets, `legs.png`)
- `GameResources/UI/` 3 files — slider widgets only

### Shaders — 46 GLSL pairs (`.vsh`/`.fsh`)
`ActionSquare Basic BlackCube BlackTile Block BlockTransparent BlockheadBody
BlockheadClothing BlockheadFace BlockheadHair BonusParticle Button Cloud CloudHD
ColorPicker ColorWell ColoredNPC ColoredNoTexture DodoBreedBody DrawCube FreeBlock
InProgressPainting Item LightQuads MJButton Painting Particle PortalPreview Rain
ShadedWorldObject ShadedWorldObjectMultiTexture Sky SkyBetter Snow StandardObject
StandardObjectColored Star StaticDrawCubes Text Tulip Vignette WorldObject
WorldObjectGather WorldObjectNewLighting dodoEggSingle dodoEggStatic`

Note `SkyBetter` and `WorldObjectNewLighting` — later replacements shipped
alongside the originals.

### Audio — 152 WAV + 9 MP4
WAV is SFX (`axe`, `dig`, `bow`, `crunch`, `blockheadDie`, 14 `bird*`, 4 `dodoCluck*`,
`crickets1/2`, `chatMessage`, `craftTool`, `craftWood`, `craftWorkbench`, …).

The 9 MP4 files are **music**, not video: `divertissement`, `gym`, `largo`,
`morning`, `mountainKingLoop`, `nightFall`, `sneakySnitch`, `sugarPlum`, `tikopia`.

### Fonts — this matters, see §9
- `GameResources/Fonts/04B_03__.TTF` + `BlockheadsFont-Regular.otf` (outline)
- **Bitmap fonts**: `04b03_16`, `04b03black_16`, `04b03embossed_16`, `Blockheads_64`, `Blockheadsblack_64` — each a `.fnt` + `.png` atlas
- `unknown/com.apportable.system/fonts/` — 4 Apportable system fonts

The game's own UI text is drawn from the **bitmap atlases**, which is why most of
the game renders without touching the system font stack at all.

### iOS interface files — 6 `.nib`
`EvolutionViewController.nib`, `MainWindow.nib`, `MainWindow-iPad.nib`,
`LaunchScreen.nib`, `InstructionsView.nib`, `InstructionsViewiPhone.nib`

### HTML — the tutorial/instructions
`GameResources/instructions/` — `index.html`, `server.html`, `style.css`,
`icon200.png`, `mainMenuBackground.jpg/png`.
`index.html` has a `[WORLD_INFO]` placeholder substituted at runtime, and
`style.css` contains exactly one font rule:

```css
font: medium "Helvetica";
```

### Other
`assets/GKAchievements.plist`, `assets/GameResources/defaultPrices` (binary plist),
`assets/Info.plist`, `assets/en.lproj/InfoPlist.strings`,
`assets/audience_network.dex` (Facebook ad SDK).

---

## 5. Game data recovered

### Items — 390, with IDs (`item_ids.tsv`)
Cross-validated against `defaultPrices`: 3=STICK, 4=WOOD, 6/7/8=FLINT AXE/SPEAR/PICKAXE,
112=GREEN COFFEE BEAN, 290=TITANIUM LEGGINGS.
**IDs 1024–1094 are a separate namespace** for blocks/tiles, not items.

### Trade portal — 266 priced entries (`trade_portal_prices.tsv`)
From `assets/GameResources/defaultPrices`. This is the **offline fallback**; live
prices come from `priceserver.theblockheads.net` (§7).

### Achievements — 91 (`GKAchievements.plist`)
Game Center IDs including `grp.bow`, `grp.diamond_tree`, `grp.mj.jetpack`.
The locked-badge art stops at `grp.fifth_blockhead` — see §6.

---

## 6. Cut, unused and vestigial content

All verified as unreferenced by any string in `libApplication.so` (105 orphaned
assets total, `orphaned_assets.txt`). Asset-reference matching is done on basename
minus extension, because shaders and fonts are referenced without extensions.

| Finding | Evidence |
|---|---|
| **Voice chat was built, then removed** | `micOrSpeakerOn`, `micOrSpeakerIsTalking`, `voiceConnected` remain as fields in the player DB; 4 mic/speaker icons ship unreferenced |
| **Drop bear has no art of its own** | Renders from `grizrat*.png`; independently corroborated by The Textures Resource |
| **Santa hat** | `hat_santa.png` is wired into the clothing renderer but has no item, ID or recipe |
| **Achievement badges 2–9 unused** | `locked_2.png`–`locked_9.png` unreferenced; achievements stop at `grp.fifth_blockhead` |
| **Unused death sound** | `womanDie.wav` unreferenced while `womanOuch.wav` is used |
| **Abandoned path-finding feedback** | `badPath.wav`, `pathGood.wav`, `pathOK.wav` + `travelDot.png`, `rideTarget.png`, `blockheadMarker.png` all unreferenced |
| **Superseded avatar system** | the whole `skins/` flat-sprite set |
| **Superseded shaders** | originals kept beside `SkyBetter`, `WorldObjectNewLighting` |

### Checked and ruled out
- **Ice armor is NOT cut** — it drops from cave trolls and sells at a high-tier
  trade portal. (An earlier claim that it was cut was wrong.)
- **"Georgia" is not an iOS-only font reference** — it appears in the random
  blockhead *name* list. It is coincidentally also a font alias (§9).

---

## 7. Network endpoints

From `libApplication.so` strings:

```
http://priceserver.theblockheads.net/get_prices_v2.php
http://priceserver.theblockheads.net/get_missions.php
http://priceserver.theblockheads.net/get_price_graph_data.php?item_id=%d
http://priceserver.theblockheads.net/send_prices.php
http://portal.theblockheads.net/login?sId=%@[&username=%@]
http://theblockheads.net/join.php?id=%@&name=%@
http://theblockheads.net/join.php?ip=%@&port=%@&name=%@
https://cloud.theblockheads.net/api/challenge
https://forums.theblockheads.net
https://news.noodlecake.net/isgdpr
https://news.noodlecake.net/more_games/?bundle_id=%@&platform=google
```

The price server is contacted on world load (observed: `connect inet
74.207.245.203:80`). **Not the crash cause** — confirmed by reproducing the
identical fault in airplane mode.

---

## 8. Server administration — undocumented commands

Present in the binary but absent from the in-game `/HELP` text
(`server_commands_raw.txt` vs `server_help_text.txt`):

```
/SET-CREDIT   /SET-OWNER   /REMOVE-OWNER   /SET-SALT   /STOP   /DEBUG-LOG
```

Hidden privilege roles: `supermod`, `mode1`, `mode2`.
Hidden lists: `cloudWideOwnedAdminlist.txt`, `cloudWideInvisibleAdminlist.txt`.

---

## 9. The font subsystem — the current blocker

`libCoreGraphics.so` embeds **Skia with a fontconfig backend**. Build paths left
in the binary:

```
.../CoreGraphics/skia/src/fonts/SkFontMgr_fontconfig.cpp
.../CoreGraphics/skia/src/ports/SkFontConfigInterface_direct.cpp
.../CoreGraphics/skia/include/ports/SkFontConfigInterface.h
```

### Resolution is two-stage

**Stage 1 — alias to an Android family name.** An alias table maps iOS/web names
to Android families:

```
Arial   Courier   Georgia   Helvetica   Helvetica Neue   Times New Roman   Verdana
monospace   sans   serif
```
plus a full `HelveticaNeue-*` set (Bold, Light, Thin, Medium, Condensed, each with
Italic variants) and a `Courier New*` set. Paired family names sit at 0x330f14+:

```
Roboto-Regular <-> DroidSans      Roboto-Bold <-> DroidSans-Bold
Roboto-Italic  <-> DroidSans-Italic    RobotoCondensed-Bold
```

**Stage 2 — family to file.** The font database is built from XML:

| Path | Status on Android 17 |
|---|---|
| `/system/etc/system_fonts.xml` | absent (Android 4.x file) |
| `/system/etc/fallback_fonts.xml` | absent (Android 4.x file) |
| `/vendor/etc/fallback_fonts.xml` | absent |
| `/system/etc/fonts.xml` | **present**, but schema rewritten since 2014 |

On failure it logs and drops to a hardcoded filename list:

```
CGFONTDB: SYSTEM_FONTS path is not found! Using fallback hardcoded system fonts
CGFONTDB: FALLBACK_FONTS or VENDOR_FONTS path are not found!
```

**These diagnostics never reach logcat.** They are printf/SkDebugf output, and
Android discards native stdout unless `log.redirect-stdio` is set — which ColorOS
refuses from shell uid 2000 (`Failed to set property`).

### Why it fails here

The tutorial/instructions are **HTML**, and `style.css` asks for `"Helvetica"`.
HTML text goes through pango → CoreText → CGFont. The game's own UI uses bitmap
font atlases, so everything *except* HTML text renders fine — which is exactly the
observed behaviour: menus and world generation work, and the crash lands the
instant the tutorial is drawn.

Stage 2 was repaired (§10) by correcting the hardcoded filenames. Stage 1 still
fails because family **names** are only registered by the XML database, and no
readable XML in a parseable schema exists. `"Helvetica"` therefore resolves to
nothing and `CGFontCreate*` returns NULL.

### Device font inventory (CPH2649, Android 17)
Present: `DroidSans.ttf`, `DroidSans-Bold.ttf`, `DroidSansMono.ttf`,
`NotoSerif-{Regular,Bold,Italic,BoldItalic}.ttf`, `Roboto-Regular.ttf`,
`RobotoFlex-Regular.ttf`, `NotoSansCJK-Regular.ttc`, `SysFont-*`, `OPSans-*`,
and ~190 Noto script fonts.
Absent: `DroidSansFallback.ttf`, `DroidSans-Italic.ttf`, `DroidSerif-*.ttf`,
**`Roboto-Bold.ttf`**, `NotoSansArmenian-Regular.ttf`.

Note `Roboto-Regular.ttf` exists but `Roboto-Bold.ttf` does not — regular text
resolved and bold did not, which is why the very first crash was in a bold label.

---

## 10. Current patch state

Full rationale and revert instructions in `PATCHLOG.md`. Backups:
`libCoreGraphics.so.orig`, `libCoreFoundation.so.orig`, `AndroidManifest.xml.orig`.

### `AndroidManifest.xml`
31 dead ad components, 3 Play Games components and 3 meta-data entries removed;
`sharedUserId` dropped; `max_aspect` 2.1 → 2.5; `resizeableActivity="false"`.
**`android:debuggable` must remain `"false"`.** Setting it true makes
`LibraryManager.getAPKLibraries` take a debug branch that calls
`getDir(..., MODE_WORLD_READABLE)`, which Android has rejected since API 24 —
the app then never loads its libraries at all.

### smali
45 methods no-opped across Heyzap, AppLovin, Flurry, PlusGamesManager,
NoodleNewsClient, NoodleWebView. Billing and licensing deliberately untouched.

**The decisive patch:** `LibraryManager.loadLibrary(String, LibraryInfo)` —
one inserted `const/4 v2, 0x1` forcing `isStandard`, so libraries load via
`System.loadLibrary(name)` instead of `System.load(absolutePath)`. Without it,
arm32on64's arm64 proxy stubs are bypassed entirely and the runtime never starts.
*This finding applies to every Apportable Verde app.*

### `libCoreGraphics.so` (md5 `482dcd5596b71108a45d51ea83df4f9c`)
- 10 hardcoded `/system/fonts/*` filenames rewritten to files that exist
- 4 XML font-DB paths made un-openable to force the hardcoded list
- `CGFontCopyName` null guard: `0xa5a48` → thunk at `0x333814`

### `libCoreFoundation.so` (md5 `5f72c743b4ce0fe8cd348de19d88b399`)
- 11 null guards: `CFRetain`, `CFRelease`, `CFAutorelease`, `CFEqual` ×2,
  `CFGetRetainCount`, `CFHash`, 4 statics
- `CF_IS_OBJC` tripwire at `0x107bb0` → thunk at `0x25cfc0`, logs `CFNULL <addr>`

**Root defect found:** Apportable built CoreFoundation with `CFAssert` compiled
out. Every null check in the retain/release family survives as a comparison whose
body is three no-op branches to the same destination — so each one tests for null
and then dereferences it anyway. Affects every Apportable Verde app on every
Android version.

---

## 11. Where it stands

Works: boots, menus, audio, touch, accelerometer, 14–30 fps, **world generation
completes**, save file written.

Fails: crashes the moment the tutorial's HTML text needs a real font.
`CGFontGetUnitsPerEm(NULL)` from `_CTFontCreateWithGraphicsFontAndActualDescriptor+0x198`.

Known-good build reaches `saving to blockheads file`.

### Constraints learned the hard way
- No tombstones. `debuggerd` refuses every connection, and making the app
  debuggable breaks library loading, so there is **no way to get a backtrace**.
  Caller identification requires hand-written logging thunks.
- `setprop` is refused, so Apportable's own diagnostics can't be surfaced the easy way.
- `adb` cannot grant runtime permissions (ColorOS strips `GRANT_RUNTIME_PERMISSIONS`
  and `MANAGE_APP_OPS_MODES` from shell).
- `/sdcard` is almost certainly unreadable by the app for non-media files, and
  this could not be tested because `run-as` needs debuggable.

### Candidate next approaches
1. **Route CGFONTDB diagnostics to logcat.** Patch the printf/SkDebugf calls in
   `libCoreGraphics` to `__android_log_print`, as already done for the CF
   tripwire. Stops all guessing about which stage fails.
2. **Register families without XML.** Patch stage 1 so aliases resolve directly to
   filenames already proven loadable, bypassing the family-name DB.
3. **Skip the tutorial.** It is the only HTML surface in the game. If the
   instructions view can be suppressed, the font path may never be exercised —
   the game reached the save file before needing it.
4. **Relocate a path string into the 2028-byte cave at `0x333814`** to point the
   font DB at an app-private file, which requires finding and repatching the
   string's reference.
