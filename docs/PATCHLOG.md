# The Blockheads 1.7.6 - patch log
Applied 2026-12-17 to the apktool tree at the-blockheads-1-7-6/
Original manifest preserved as AndroidManifest.xml.orig

## Files changed (9)
AndroidManifest.xml
smali_classes2/com/apportable/flurry/FlurryAnalyticsShim.smali
smali_classes2/com/apportable/plusgames/PlusGamesManager.smali
smali_classes2/com/heyzap/sdk/ads/HeyzapAds.smali
smali_classes3/com/apportable/heyzapads/HeyzapAdsBannerShim.smali
smali_classes3/com/apportable/heyzapads/HeyzapAdsDelegateShim.smali
smali_classes3/com/apportable/heyzapads/HeyzapAdsSafeShowShim.smali
smali_classes3/com/noodlecake/noodlenews/NoodleNewsClient.smali
smali_classes3/com/noodlecake/noodlewebview/NoodleWebView.smali

## Manifest: 44 changes
Removed 31 ad-network components:
  google.android.gms.ads.AdActivity (x2), flurry FlurryFullscreenTakeoverActivity,
  applovin AppLovinInterstitialActivity + AppLovinConfirmationActivity,
  chartboost CBImpressionActivity, unity3d AdUnit{,Transparent,TransparentSoftware,Software}Activity,
  vungle warren.ui.Vungle{,FlexView}Activity + publisher.{VideoFullScreen,MraidFullScreen,FlexView}AdActivity,
  facebook.ads AudienceNetworkActivity + internal.ipc.RemoteANActivity
    + internal.ipc.AdsProcessPriorityService + internal.ipc.AdsMessengerService,
  ironsource Controller/Interstitial/OpenUrl Activity,
  heyzap Heyzap{Interstitial,Video,Proxy}Activity + VASTActivity + MediationTestActivity
    + PackageAddedReceiver + mediation.handler.IntergrationsReciever,
  fyber.inneractive IAMraidKit + IANativeKit + IAVideoKit
    + Inneractive{RichMediaVideoPlayer,InternalBrowser,FullscreenAd}Activity
Removed 3 Play Games / sign-in components:
  gms.auth.api.signin.internal.SignInHubActivity
  gms.auth.api.signin.RevocationBoundService
  gms.common.api.GoogleApiActivity
Removed 3 meta-data entries:
  applovin.sdk.key
  com.google.android.gms.games.APP_ID (declared twice, both removed)
Attribute changes:
  - android:sharedUserId="com.noodlecake.blockheads"   (deprecated since API 29)
  ~ android.max_aspect  2.1 -> 2.5                     (2.1 letterboxes a 20:9 panel)
  + application android:resizeableActivity="false"

DELIBERATELY LEFT INTACT:
  com.google.android.gms.version        - removing it risks a GMS availability check throwing
  BILLING permission, apportable.iabv3, ApportableIAP lifecycle listener,
  BillingService, BillingReceiver, android.license_key, android_market_pubkey,
  apportable.license_key                - licensing/IAP untouched by design
  BlockheadsWebView activity declaration - inert once showBlockheadsWebView() no-ops
  INTERNET / ACCESS_NETWORK_STATE / ACCESS_WIFI_STATE - needed for multiplayer
  org.apache.http.legacy uses-library
  theblockheads.net intent filters (join deep links)

## Smali: 45 methods reduced to no-ops
Ads + analytics (native -> Java boundary via Apportable BridgeKit):
  HeyzapAds.start(String,Activity)                              -> void
  HeyzapAds.start(String,Activity,int)                          -> void
  HeyzapAds.start(String,Activity,int,OnStatusListener)         -> void
  HeyzapAds.start(String,Context,int,OnStatusListener)          -> void
  HeyzapAds.startTestActivity(Activity)                         -> void
  HeyzapAds.hasStarted()                                        -> false
  HeyzapAds.assertStarted()                                     -> false
  HeyzapAds.onBackPressed()                                     -> false
  HeyzapAds.pauseExpensiveWork() / resumeExpensiveWork()        -> void
  HeyzapAds.changeActivity(Activity) / shutdown()               -> void
  HeyzapAds.setGdprConsent(boolean,Context)                     -> void
  HeyzapAdsSafeShowShim.safeShow()                              -> void
  HeyzapAdsBannerShim.loadBanner() / setHidden(boolean)         -> void
  HeyzapAdsDelegateShim.startListeningForCallbacks()            -> void
  FlurryAnalyticsShim.nativeInitWithApiKey(Context,String)      -> void

Welcome-message webview (white screen / world-load freeze):
  NoodleWebView.showBlockheadsWebView(String,boolean,long)      -> void

Play Games sign-in, achievements, leaderboards:
  PlusGamesManager.connect(View) / reconnect()                  -> void
  PlusGamesManager.isLoggedIn()                                 -> false
  PlusGamesManager.awardAchievement(String)                     -> void
  PlusGamesManager.unlockAchievement(String)                    -> void
  PlusGamesManager.incrementAchievement(String,int)             -> void
  PlusGamesManager.showAchievements()                           -> void
  PlusGamesManager.showLeaderboard(String)                      -> void
  PlusGamesManager.pullAchievements()                           -> void
  PlusGamesManager.pullLeaderboardMetadata()                    -> void
  PlusGamesManager.pullScores(String,int,int)                   -> void
  PlusGamesManager.pullUserScore(String,int,int)                -> void
  PlusGamesManager.submitLeaderboardScore(String,long)          -> void

NoodleNews cross-promo / news service:
  NoodleNewsClient.startSession(Activity,String,boolean)        -> void
  NoodleNewsClient.showCreative() / showCreative(boolean)       -> void
  NoodleNewsClient.showMoreGames()                              -> void
  NoodleNewsClient.showPushCampaign() / hasPushCampaign()       -> false
  NoodleNewsClient.hasPendingCreative()  (4 overloads)          -> false
  NoodleNewsClient.availableCampaignCount()                     -> 0
  NoodleNewsClient.getNativeCreative()  (2 overloads)           -> null

## Why these entry points
The shims have no Java callers at all - the native ObjC code reaches them by name
through the Apportable BridgeKit. Cutting at the boundary stops every downstream
ad network (AppLovin, Vungle, Chartboost, ironSource, Unity, Fyber, Facebook
Audience Network are all mediation adapters loaded BY Heyzap) without deleting any
class, so the native name lookups still resolve instead of throwing.

HeyzapAdsDelegateShim's callback methods (onComplete, onShow, ...) were left intact.
They call nativePostNotification back into the game and are harmless now that no ad
can ever be shown. The rewarded-video -> time crystals path is dead because the ad
networks are dead, not because of this patch; nothing here fabricates currency.

## NOT DONE - requires native patching, not smali
The cloud world service cannot be removed from the smali tree. CloudInterface,
CloudCreateWorldDelegate, CloudTopupDelegate, CloudAuthenticateDelegate,
CloudSearchDelegate and CloudConnectToWorldDelegate are all Objective-C classes
compiled into lib/armeabi-v7a/libApplication.so, and they speak to the network
through CFNetwork directly. Verified: zero Java/smali files reference theblockheads.net
or priceserver.theblockheads.net. Removing it means patching the ARM32 binary.

Drive cloud save: play-services-drive ships as a bundled library but NOTHING in the
app's own Java calls it. There was nothing to patch. It is inert either way.

assets/audience_network.dex (1.6 MB) is loaded dynamically by Facebook Audience
Network, which is only reachable through Heyzap mediation. It is now unreachable.
It could not be deleted (the connected folder blocks deletes) - delete it manually
to save 1.6 MB, or leave it, it never loads.

## Build
No apktool.yml changes needed. minSdk 12 / targetSdk 27 unchanged - Android 15/16
gate installs at targetSdk 24, so 27 still installs. Install with:
  adb install --bypass-low-target-sdk-block <signed.apk>

## ----- EXPERIMENT 2, applied 2026-12-17 ~11:05 -----

### smali/com/apportable/LibraryManager.smali  (1 change)
In `loadLibrary(String name, LibraryInfo info)`, forced the `isStandard` branch:

    iget-boolean v2, p2, ...LibraryInfo;->isStandard:Z
  +  const/4 v2, 0x1
    if-eqz v2, :cond_1

Original logic:
    if (info.isStandard)        System.loadLibrary(name);
    else if (patchPath != null) System.load(patchPath.getAbsolutePath());
    else                        System.load(outPath.getAbsolutePath());

WHY: arm32on64 places 64-bit proxy stubs at lib/arm64-v8a/libX.so under each library's
name. Those are only reached through System.loadLibrary(name). The two System.load()
branches take an absolute path to Apportable's own extracted copies under
/data/data/<pkg>/lib, which are raw 32-bit ELFs - nothing intercepts them, so on a
64-bit-only phone they fail and the runtime never starts. Forcing the first branch sends
every load through the proxy.

Safe because p1 is the SHORT name: the caller does
    String v6 = libs[i];                                  // "v", "cxx", "System", ...
    String v7 = String.format("lib%s.so", v6).toLowerCase();
    loadLibrary(v6, info);
so System.loadLibrary(p1) gets exactly the form it expects.

TO REVERT: delete the `const/4 v2, 0x1` line.

Verified: .method/.end method balance 24/24.

## ----- EXPERIMENT 3, applied 2026-12-17 ~11:35 -----

### smali_classes2/com/apportable/iap/ApportableIAP.smali
`querySkus(long, String)` -> return false (was: split the SKU list, build an
ApportableIAP$3 listener, call IabHelper.querySkuDetailsAsync).

WHY: with the runtime working, the game boots, runs at ~20 fps with audio, and world
generation now completes ("best start pos:13428.0 724.0"). 1.8 s later it dies:

    read32 fault at 0x00000008
      pc libCoreGraphics.so+0xa5a48  = CGFontCopyName +0x2c
      lr libCoreFoundation.so+0x5a6dc
      thread UIKitMain

i.e. CGFontCopyName on a NULL CGFont. The 61 ms before it, the Play Billing SKU response
lands: IabHelper "Got sku details" for doubletimeb / crystalsage / crystalseon /
crystalsepoch / crystalsera, then ApportableIAP "Query SKUs was successful." twice, then
the fault. Blockheads shows the time-crystal purchase option on entering a world, so the
store UI is built right there - and building it needs a font.

Both the success and the failure path of ApportableIAP$3.onQueryInventoryFinished call the
native querySkusResponse(), so suppressing the query itself is the only single-method cut
that stops native receiving SKU data at all.

This is a TEST, not a fix: if the crash goes away, the store UI's font handling is the
cause. Purchases could not work regardless - the app is resigned with a debug key, so
Play cannot validate it.

TO REVERT: restore the method body from the apktool output of the stock APK.

Verified: .method/.end method balance unchanged.

## Experiment 4 — CGFontCopyName null guard (binary patch)

**File:** `lib/armeabi-v7a/libCoreGraphics.so` (backup: `libCoreGraphics.so.orig`)

`CGFontCopyName(font, key)` at `0xa5a1c` dereferences `font+8` with no null check:

```
+0x28  0xa5a44  e51b0004  ldr r0, [fp, #-4]   ; reload arg0
+0x2c  0xa5a48  e5900008  ldr r0, [r0, #8]    ; SIGSEGV when arg0 == NULL
```

**Patch:** `0xa5a48` becomes `b 0x333814`; a 24-byte thunk is written into the
page-tail padding between the end of the R-X segment (`0x333814`) and the start
of the RW segment (`0x334000`). That padding is already inside the executable
mapping (segments map page-aligned, page size 4096), so no program-header edit
is needed and no existing byte is overwritten.

```
0x333814  cmp   r0, #0
0x333818  ldrne r0, [r0, #8]
0x33381c  bne   0xa5a4c        ; normal path, rejoins immediately after the load
0x333820  mov   r0, #0         ; null path: return NULL
0x333824  mov   sp, fp
0x333828  pop   {fp, pc}
```

28 bytes changed; file size unchanged.

**Caveat:** this suppresses the crash, it does not fix the cause. A NULL CGFont
means font creation already failed upstream. Expect either correct behaviour (if
the caller handles NULL) or missing/fallback text (if it does not).

**Revert:** `copy /Y libCoreGraphics.so.orig libCoreGraphics.so`

### Root cause behind the NULL CGFont

`libCoreGraphics.so` embeds Skia with a fontconfig backend
(`.../CoreGraphics/skia/src/fonts/SkFontMgr_fontconfig.cpp`) that hardcodes
Android 4.x-era system font filenames, looked up through `/system/fonts/%s`:

    DroidSans.ttf  DroidSans-Bold.ttf  DroidSansFallback.ttf  DroidSansMono.ttf
    DroidSansArabic.ttf  DroidSansHebrew.ttf  DroidSansThai.ttf
    DroidSerif-{Regular,Bold,Italic,BoldItalic}.ttf
    NotoSerif-{Regular,Bold,Italic,BoldItalic}.ttf
    NotoSansArabic/Armenian/Hebrew/Thai-Regular.ttf
    Roboto-Regular.ttf  Roboto-Bold.ttf

The Droid* family was dropped from AOSP around Android 7-8 and Roboto became a
variable font in Android 12. On Android 17 most or all of these are gone, so the
font manager returns no typeface, the CGFont is NULL, and the first
`CGFontCopyName` on it faults. This is a dormant Apportable bug that any
sufficiently new Android would hit — it is not an arm32on64 defect, which is why
`accuracy=exact` made no difference to it.

Run `FONTS.bat` to confirm which of these the device actually has.

### CORRECTION to the root cause above

The claim that the Droid family is absent on Android 17 was **wrong**. ColorOS
ships legacy compatibility fonts, and `FONTS.bat` on CPH2649 confirms
`DroidSans.ttf`, `DroidSans-Bold.ttf`, `DroidSansMono.ttf`,
`NotoSerif-Regular.ttf` and `Roboto-Regular.ttf` are all **present**. The primary
system font resolves correctly.

10 of the 21 hardcoded names are missing, the significant one being
**`Roboto-Bold.ttf` while `Roboto-Regular.ttf` is present** — i.e. the regular
system font resolves and the *bold* one returns NULL. Any bold UI label would
therefore produce a NULL CGFont and fault in `CGFontCopyName`.

## Experiment 5 — font path substitution

Ten hardcoded `/system/fonts/*` strings in `libCoreGraphics.so` rewritten in
place to names that exist on this device. Every replacement is shorter than or
equal to the original and is NUL-padded to the original length, so no other
string moves and the file size is unchanged (3,403,324 bytes).

| hardcoded (missing)          | replaced with            |
|------------------------------|--------------------------|
| Roboto-Bold.ttf              | DroidSans.ttf            |
| DroidSansFallback.ttf        | SysFont-Regular.ttf      |
| DroidSerif-Regular.ttf       | NotoSerif-Regular.ttf    |
| DroidSerif-Bold.ttf          | NotoSerif-Bold.ttf       |
| DroidSerif-Italic.ttf        | NotoSerif-Italic.ttf     |
| DroidSerif-BoldItalic.ttf    | NotoSerif-BoldItalic.ttf |
| DroidSansArabic.ttf          | DroidSans.ttf            |
| DroidSansHebrew.ttf          | DroidSans.ttf            |
| DroidSansThai.ttf            | DroidSans.ttf            |
| NotoSansArmenian-Regular.ttf | NotoSansArmenian-VF.ttf  |

Bold system text will render at regular weight (no bold sans face on this device
has a short enough filename to substitute in place). Serif, Arabic, Hebrew, Thai
and Armenian now map to real faces.

This stacks with Experiment 4: the font patch should stop the NULL ever being
produced, and the null guard catches any case it misses.

**Revert either or both:** `copy /Y libCoreGraphics.so.orig libCoreGraphics.so`

## Experiment 6 — CF_IS_OBJC null guard + caller logging (diagnostic)

Airplane mode ruled out `priceserver.theblockheads.net`: the crash is identical
offline, so the HTTP call that preceded it in two runs was incidental.

The font patches worked — the fault moved from `libCoreGraphics.so+0xa5a48`
(`CGFontCopyName`) to `libCoreFoundation.so+0x107bb0`.

**File:** `lib/armeabi-v7a/libCoreFoundation.so` (backup: `libCoreFoundation.so.orig`)

The new fault site is a static function between `CFGetTypeID` (ends 0x107b70) and
`CFCopyTypeIDDescription` (0x107c78), identified by its body as **`CF_IS_OBJC`**:

```
    add r0, r0, #4        ; &obj->_cfinfo
    ldr r0, [r0]          ; FAULT when obj == NULL
    lsr r0, r0, #8
    and r0, r0, #0x3ff    ; 10-bit CF type ID
    ...
    ip = [__CFRuntimeObjCClassTable + typeID*4]; cmp isa, ip
```

`movw lr, #8` at +0x020 explains the `lr 0x00000008` in the fault line — `lr` is
used as a scratch register here, so it is NOT a return address and says nothing
about the caller.

`CF_IS_OBJC` is called from the top of almost every CF entry point, so the fault
alone does not identify who passed the NULL. `debuggerd` is refused on this
device, so there is no tombstone and no backtrace.

**Patch:** `0x107bb0` becomes `b 0x25cfc0`; a 62-byte thunk in the page-tail
padding of the R-X segment (0x25cfc0..0x25d000, 64 bytes, confirmed zero):

```
0x25cfc0  cmp   r0, #4            ; obj == NULL  =>  obj+4 == 4
0x25cfc4  beq   0x25cfd0
0x25cfc8  ldr   r0, [r0]          ; original instruction
0x25cfcc  b     0x107bb4          ; normal path
0x25cfd0  ldr   r3, [sp, #0x34]   ; caller's return address (saved lr)
0x25cfd4  mov   r0, #4            ; ANDROID_LOG_INFO
0x25cfd8  add   r1, pc, #0x10     ; "a32"
0x25cfdc  add   r2, pc, #0x10     ; "CFNULL %p"
0x25cfe0  bl    0x3f2f8           ; __android_log_print (GOT slot 0x324a28 verified)
0x25cfe4  mov   r0, #1            ; return true -> CF defers to ObjC, nil-safe
0x25cfe8  add   sp, sp, #0x30
0x25cfec  pop   {r4, pc}
```

Returning true makes the CF caller dispatch through `objc_msgSend`, and messaging
nil in Objective-C returns nil harmlessly rather than faulting.

This is safe to attempt because the NULL path currently crashes unconditionally —
anything placed there cannot be worse.

**Look for:** `I/a32 ... CFNULL 0x________` in logcat. Subtract the library load
base to get the caller.

**Revert:** `copy /Y libCoreFoundation.so.orig libCoreFoundation.so`

## Experiment 7 — CFRetain / CFRelease / CFAutorelease null guards  ** ROOT CAUSE **

The tripwire from Experiment 6 fired once and named the caller:

    I/a32  CFNULL 0xb5342238
    read32 fault at 0x4 (pc libCoreFoundation.so+0x107d20
                         lr libCoreFoundation.so+0x1072b0)

Load base = 0xb5342d20 - 0x107d20 = 0xb523b000, so the logged caller is
`+0x107238` = **`CFRetain`+0x40**, and the new fault came from `CFRetain`+0xb8.
So the object being retained is NULL.

### The defect

`CFRetain` already contains a null check — with an empty body:

```
+0x018  str  r0, [fp, #-8]     ; save obj
+0x020  cmp  r2, r0            ; r2 = 0, so: obj == NULL ?
+0x028  bne  0x107230          ; not null -> continue
+0x02c  b    0x107228          ; dead
+0x030  b    0x10722c          ; dead
+0x034  b    0x107230          ; dead -> same place
```

Every path converges on `0x107230` whatever the comparison said. This is
`CFAssert1(cf != NULL, ...)` compiled out: the comparison survived, the handler
did not. The **identical** pattern appears in `CFRelease` (+0x028) and
`CFAutorelease` (+0x028), and a second time inside `CFRetain` itself at +0x080.

Apportable shipped its CoreFoundation with assertions disabled, so every
null-argument check in the retain/release family is dead code. On iOS these
asserts aborted with a diagnostic; here they fall through and dereference NULL.

### The fix

The three dead branch slots are reachable **only** when the argument is NULL, so
they are free space for the null-return path. No cave and no relocation needed —
12 bytes per function, in place:

```
0x107224  CFRetain        mov r0, #0 / mov sp, fp / pop {fp, pc}
0x108188  CFRelease       mov r0, #0 / mov sp, fp / pop {fp, pc}
0x1080f8  CFAutorelease   mov r0, #0 / mov sp, fp / pop {fp, pc}
```

Each epilogue matches that function's own (`push {fp, lr}` / `mov fp, sp` /
`sub sp, sp, #0x18`). `CFRetain` and `CFAutorelease` return the object, so
returning NULL for NULL is correct; `CFRelease` is void, so r0 is ignored.

This gives the retain/release family ObjC nil semantics: retaining or releasing
nil is a no-op instead of a crash.

The Experiment 6 tripwire is deliberately left in place as a detector — if any
other CF entry point is reached with NULL it will log `CFNULL <addr>` rather
than crash.

**Revert:** `copy /Y libCoreFoundation.so.orig libCoreFoundation.so`

## Experiment 8 — systematic fix for the whole dead-assert class

After Experiment 7 the game reached `best start pos`, `LOAD ATTEMPTS: 1` and
`saving to blockheads file` — world generation completes — then faulted in
**`CFHash`** (`CFNULL` logged `+0x109160` = `CFHash`+0x40; fault at `CFHash`+0xc4).

Same defect, different function, so the whole class was fixed in one pass
instead of one crash at a time.

### Finding the sites

Scanned all of `.text` (0x3f860, 0x1c1ee0 bytes) for the signature:

```
cmp  ...                 ; a comparison
bne  T                   ; T == A+16
b    A+8                 ; dead
b    A+12                ; dead
b    T                   ; dead
```

**The `bne` matters.** `CFRetain` also has a chain at +0x08c guarded by `beq`,
where the dead slots are reached when the pointer is NOT null — patching that
would return NULL for every valid object. Only `bne` chains (fall through ==
equal == null) were touched.

8 sites in 4 functions: `CFEqual` (x2), `CFGetRetainCount`, `CFHash`, and 4
static helpers around 0x108a58-0x108d48.

### Patching safely

These functions do **not** share `CFRetain`'s prologue — they use
`push {r4, sl, fp, lr}` / `add fp, sp, #8`, whose epilogue is
`sub sp, fp, #8` / `pop {r4, sl, fp, pc}`, not `mov sp, fp` / `pop {fp, pc}`.
Emitting the wrong one corrupts the stack.

So each site's epilogue was taken from its own function: scan forward to the
first `pop {..., pc}`, verify the instruction before it restores `sp`, then emit
`mov r0, #0` + those two instructions into the 3 dead slots. Any site whose
return could not be identified would have been skipped (none were).

Returns NULL/0/false for a NULL argument: `CFHash(NULL)`=0,
`CFGetRetainCount(NULL)`=0, `CFEqual(NULL, x)`=false.

### Running total in libCoreFoundation.so

- 11 null guards (CFRetain, CFRelease, CFAutorelease, CFEqual x2,
  CFGetRetainCount, CFHash, 4 statics)
- 1 CF_IS_OBJC tripwire at 0x107bb0 -> thunk at 0x25cfc0 (logs `CFNULL <addr>`)

File size unchanged throughout (3,299,448 bytes).

**Revert:** `copy /Y libCoreFoundation.so.orig libCoreFoundation.so`

## Experiment 9 — force the hardcoded font list (change of approach)

### Why the guards were whack-a-mole

Every crash so far has been one root null. The fault chain, in order:

1. `CGFontCopyName(NULL)`                    - guarded (Exp 4)
2. `CFRetain(NULL)`                          - guarded (Exp 7)
3. `CFHash(NULL)`                            - guarded (Exp 8)
4. `CGFontGetUnitsPerEm(NULL)`, called from
   `_CTFontCreateWithGraphicsFontAndActualDescriptor+0x198`  - current

Step 4 is conclusive: CoreText is building a CTFont from a **NULL CGFont**. The
CGFont was never created. Guarding each consumer only moves the fault along the
chain, so the font itself has to be made to load.

### The real font-DB mechanism

`libCoreGraphics.so` embeds Skia's fontconfig backend
(`SkFontMgr_fontconfig.cpp`, `SkFontConfigInterface_direct.cpp`) and carries
these diagnostics:

    CGFONTDB: SYSTEM_FONTS path is not found! Using fallback hardcoded system fonts
    CGFONTDB: FALLBACK_FONTS or VENDOR_FONTS path are not found!

It builds its font database from XML:

    /system/etc/system_fonts.xml      Android 4.x  - absent on Android 17
    /system/etc/fallback_fonts.xml    Android 4.x  - absent
    /vendor/etc/fallback_fonts.xml                 - absent
    /system/etc/fonts.xml             PRESENT on Android 17

The hardcoded filename list patched in Experiment 5 is only the *fallback*.

`/system/etc/fonts.xml` exists, but its schema has changed repeatedly since this
parser was written in ~2014 (unified in Android 5, variable-font `<axis>`
elements in Android 12). A 2014 parser on a 2026 schema yields an empty or
malformed font database - which is exactly a NULL typeface.

Those CGFONTDB lines never appeared in logcat because they are printf/SkDebugf
output and Android discards native stdout unless `log.redirect-stdio` is set.
BUILD2.bat now sets it before launching.

### The patch

All four XML paths made un-openable, so the font DB falls through to the
hardcoded list whose filenames Experiment 5 already corrected. Basename first
letter only, same length, nothing shifts:

    /system/etc/system_fonts.xml   -> /system/etc/Xystem_fonts.xml
    /system/etc/fallback_fonts.xml -> /system/etc/Xallback_fonts.xml
    /system/etc/fonts.xml          -> /system/etc/Xonts.xml
    /vendor/etc/fallback_fonts.xml -> /vendor/etc/Xallback_fonts.xml

If this works, the whole null chain disappears at its source and the guards from
Experiments 4, 7 and 8 become belt-and-braces rather than load-bearing.

**Revert:** `copy /Y libCoreGraphics.so.orig libCoreGraphics.so`

## Experiment 9 result — crash became a hang

`log.redirect-stdio` was **refused**: `Failed to set property 'log.redirect-stdio'
to 'true'.` ColorOS blocks setprop from shell uid 2000, the same restriction that
stopped adb granting runtime permissions. So the CGFONTDB diagnostics still never
reach logcat, and BUILD2.bat no longer attempts it.

Forcing the hardcoded font list did change the outcome, but not for the better:

    18:55:31  nativeTouchesBegin / Move / End
    18:55:39  stats: 30.0 fps
    18:55:42  trace: eglSwapBuffers #480
    18:55:49  stats: 0.0 fps, process 22% CPU
    18:55:49  gaia:crashbox: errorType=anr, appList=[com.noodlecake.blockheads]

No SIGSEGV anywhere in the log — Android declared an **ANR** and killed the
process. 480 frames of menu rendered first, then the main thread blocked (11% CPU,
not spinning). Zero `D/blockheads` NSLog lines, against 7 in the previous run, so
it never reached world loading.

Caveat: with 480 frames of menu rendered before the hang, the font DB is the
likely cause but not proven over the tap the user made at 18:55:31.

Conclusion: **both** of Apportable's font paths are dead ends on Android 17 — the
XML parser cannot read the modern schema, and the hardcoded fallback deadlocks.

## Experiment 10 — supply a font DB in the format the parser expects

Rather than guarding consumers of the NULL or forcing a broken fallback, give
Skia's 2014 fontconfig backend a font database it can actually parse, pointing at
fonts that exist on this device.

`fontdb/sf.xml` and `fontdb/fb.xml` are written in the **Android 4.1
`system_fonts.xml` schema** (`familyset` / `family` / `nameset` / `fileset`),
which is what this parser was built for. `<file>` entries resolve relative to
`/system/fonts/`, and all eight referenced files were verified present on CPH2649
via `FONTS.bat`:

    DroidSans.ttf  DroidSans-Bold.ttf  DroidSansMono.ttf  NotoSansCJK-Regular.ttc
    NotoSerif-{Regular,Bold,Italic,BoldItalic}.ttf

`sf.xml` maps the families the game asks for by name through `fontWithName:size:`
and `systemFontOfSize:` / `boldSystemFontOfSize:` — sans-serif (with arial,
helvetica aliases), serif (times, georgia) and monospace (courier) — and crucially
gives sans-serif a **real bold file**, which was the gap all along.

### Path patch

`/sdcard` is readable because the app targets SDK 27 and carries
`PRIVATE_FLAG_REQUEST_LEGACY_EXTERNAL_STORAGE`, with READ_EXTERNAL_STORAGE
granted. Both replacements are shorter, NUL-padded, nothing shifts:

    /system/etc/system_fonts.xml    -> /sdcard/sf.xml
    /system/etc/fallback_fonts.xml  -> /sdcard/fb.xml
    /system/etc/fonts.xml           -> /system/etc/Xonts.xml  (left invalid)
    /vendor/etc/fallback_fonts.xml  -> /vendor/etc/Xallback_fonts.xml  (left invalid)

`fonts.xml` stays invalid deliberately, so the modern-schema path is never taken
and the parser is handed only files it understands.

BUILD2.bat pushes both XMLs to /sdcard before launching.

If the font DB now populates, the CGFont is real, and every guard from
Experiments 4, 7 and 8 stops being load-bearing.

**Revert:** `copy /Y libCoreGraphics.so.orig libCoreGraphics.so`

## Experiment 10 result — no change, and why

The push succeeded (`/sdcard/sf.xml` 1187 bytes, `/sdcard/fb.xml` 280 bytes) but
the fault is byte-identical to the Experiment 8 end state:

    read32 fault at 0x8 (pc libCoreGraphics.so+0xa69b4 = CGFontGetUnitsPerEm
                         lr libCoreText.so+0xbcb8)

**Important:** this run reached the furthest state yet — 6 NSLog lines,
`best start pos:13429.0 518.0`, `LOAD ATTEMPTS: 1`, `saving to blockheads file`,
then the crash. The ANR the user remembered belongs to the 18:55 run, which is
still in the logcat ring buffer; that run logged **zero** NSLog lines and never
generated a world. So Experiment 10 did not regress - it crashes just before the
tutorial menu is drawn, which is where real text is first needed.

### Why /sdcard almost certainly does not work

Pushed files are `-rw-rw---- u0_a313 media_rw`. Shared storage on modern Android
is FUSE-backed with per-app enforcement: `READ_EXTERNAL_STORAGE` has been ignored
since API 33, and `.xml` is not a media type, so an app without
`MANAGE_EXTERNAL_STORAGE` cannot read another process's file there. The app's
legacy-storage flag does not survive SDK 37.

This is a hypothesis, not a confirmed fact - hence the test below rather than
another blind patch.

## Experiment 11 — make the app debuggable, then test file access directly

`AndroidManifest.xml`: `android:debuggable="false"` -> `"true"`.

That buys two things:

1. `adb shell run-as com.noodlecake.blockheads` runs commands **as the app's own
   uid**, which answers definitively whether the app can read `/sdcard/sf.xml`,
   and allows writing into `/data/data/<pkg>/`, which the app can always read.
2. Possibly real tombstones. `debuggerd` has refused every connection so far
   (`Unable to open connection to debuggerd: Connection refused`), which is why
   there has never been a backtrace. A debuggable app may get one, which would end
   the guesswork about callers entirely.

`FONTTEST.bat` runs the access test and, if run-as works, copies the font DB into
app-private storage.

Remaining problem if /sdcard is indeed unreadable: the app-private path
`/data/data/com.noodlecake.blockheads/sf.xml` is 43 characters and will not fit
over a 28-character string in place. That needs the string relocated into the
2028-byte padding cave at 0x333814 and its reference repatched - possible, but
only worth doing once the access question is settled.

## Experiment 11 result — REVERTED, debuggable breaks library loading

`android:debuggable="true"` stops the app booting at all:

    D/LibraryManager: Scanning ABI armeabi-v7a
    D/LibraryManager: Scanning ABI arm64-v8a
    java.lang.SecurityException: MODE_WORLD_READABLE no longer supported
        at android.app.ContextImpl.checkMode(ContextImpl.java:4034)
        at android.app.ContextImpl.getDir(ContextImpl.java:3656)
        at com.apportable.LibraryManager.getAPKLibraries(LibraryManager.java:429)
        at com.apportable.LibraryManager.loadLibraries(LibraryManager.java:126)

Apportable's `LibraryManager` has a debug-only branch that extracts libraries into
a world-readable directory via `getDir(name, MODE_WORLD_READABLE)`. Android has
thrown `SecurityException` for that mode since API 24, so the branch is fatal on
anything modern. It is only taken when `FLAG_DEBUGGABLE` is set.

Confirmed by comparison: `MODE_WORLD_READABLE` and `Scanning ABI` appear in the
debuggable run's logcat and in **no** other run (cfnull2, cfnull3, fontdb,
fontdb2 all have 0 occurrences and all reached `eglSwapBuffers`).

Reverted to `android:debuggable="false"`. Consequences:

- `run-as` is unavailable, so `/sdcard` readability cannot be tested that way and
  `FONTTEST.bat` has been deleted.
- No tombstones. `debuggerd` will keep refusing, so backtraces remain unavailable
  and caller identification still needs the logging-thunk technique.

**Known-good state to rebuild from:** manifest with `debuggable="false"`,
libCoreGraphics md5 482dcd5596b71108a45d51ea83df4f9c, libCoreFoundation md5
5f72c743b4ce0fe8cd348de19d88b399. That build reaches `saving to blockheads file`
and faults in `CGFontGetUnitsPerEm`.

## Experiment 12 — redirect Apportable's printf to logcat

`setprop log.redirect-stdio` is refused by ColorOS, so the CGFONTDB diagnostics
were unreachable. Instead the library's own printf is repointed at logcat.

`libCoreGraphics.so` imports both `__wrap_printf` and `__android_log_print`. PLT
stubs located and each verified by computing the GOT slot it loads and matching it
against the relocation:

    __wrap_printf        idx 326  stub 0x0a2df4  got 0x33e3dc
    __android_log_print  idx 106  stub 0x0a23a4  got 0x33e06c

The first instruction of the `__wrap_printf` stub becomes `b 0x333830`, a 28-byte
thunk placed after the CGFontCopyName guard in the same padding:

```
0x333830  mov r3, r0        ; the format string becomes the %s argument
0x333834  add r2, pc, #8    ; "%s"
0x333838  add r1, pc, #8    ; "a32"
0x33383c  mov r0, #4        ; ANDROID_LOG_INFO
0x333840  b   0x0a23a4      ; tail call __android_log_print, lr preserved
```

Passing the original format as a `%s` **argument** rather than as the format
itself is deliberate: a tail call cannot reshuffle varargs, and handing a
`%`-bearing string to `__android_log_print` as a format would make it read
garbage varargs. This way any message prints literally and no call can misbehave.

Being a `b` and not a `bl`, `lr` still holds the original caller's return address,
so `__android_log_print` returns straight to whoever called printf. Both functions
return int, so the return value stays sane.

**Look for:** `I/a32` lines, in particular
`CGFONTDB: SYSTEM_FONTS path is not found! Using fallback hardcoded system fonts`.

md5 497feb5c9f162aa6ba8b08daf9293d0d
**Revert:** `copy /Y libCoreGraphics.so.orig libCoreGraphics.so`

## Experiment 12 result — printf is not the channel, but the API surfaced

Zero `I/a32` lines: `__wrap_printf` is never called in `libCoreGraphics`, so the
CGFONTDB messages go out some other way (or their code path never runs).

The run **ANR'd on a tap** rather than crashing — `Input dispatching timed out`,
twice (pids 31763 and 1882). This matches the user's report: the tutorial menu
appears and tapping Skip hangs. Reached `LOAD ATTEMPTS: 1`.

### The font DB API, recovered from the symbol/string dump

```
_Z21_CGFontDBCreateSystemv
_Z43_CGFontDBCreateSystemFontNamesSubstitutionsP10__CGFontDB
CGFontDBAddFontsAtPath    CGFontDBAddFont       CGFontDBRemoveFont
CGFontDBGetFontWithName   CGFontDBCreatePlist   CGFontDBGetLocal
CGFontDBApplyFunction     CGFontDBGetTypeID     CGFontDBCreate

CGFONTDB: Started parsing system fonts xml file %s
CGFONTDB Unable to open %s
CGFONTDB %s : failed to parse
CGFONTDB: %s
```

`CGFontDBAddFontsAtPath` and `CGFontDBCreatePlist` are notable: the DB can be
populated from a directory and serialised as a plist, both without XML. These are
exported symbols, so a future approach could call them from an injected
constructor rather than fighting the XML parser.

## Experiment 13 — redirect fprintf as well

Same technique, second thunk at `0x333860`, `fprintf` stub `0x0a2b00` -> it.
`fprintf`'s format is argument 2, so the thunk does `mov r3, r1` where the printf
thunk did `mov r3, r0`. md5 8a981ffa9ed8a08e3a983e721449daee

## Experiment 14 — stop the tutorial asking for Helvetica

The tutorial is the only HTML surface in the game and
`assets/GameResources/instructions/style.css` contained exactly one font rule:

    font: medium "Helvetica";

Changed to `font: medium "Sans";` (backup: `style.css.orig`).

`libpango.so` carries its own `Sans` / `Serif` / `Monospace` aliases, so this may
resolve inside pango's default handling instead of going through CoreGraphics'
Helvetica -> family -> file chain, which is the chain that is broken.

This is an asset edit, not a binary patch: zero risk, instantly reversible, and
the game's own UI is unaffected because it draws from bitmap font atlases.

## Experiment 14 result — "Sans" did not help, and printf is definitively not the channel

Crash unchanged: `CGFontGetUnitsPerEm(NULL)` from
`_CTFontCreateWithGraphicsFontAndActualDescriptor+0x198`. Reached
`saving to blockheads file` again.

`fprintf` is redirected too and still **zero** `I/a32` lines. Since any route to
logcat would have shown the text, and neither printf nor fprintf is ever called
from this library, the CGFONTDB code path is not executing.

## Experiment 15 — entry probes on the font-DB API

Symbol sizes settle the architecture question:

    _CGFontDBCreateSystemFontNamesSubstitutions  0x0bd484  21,792 bytes
    _CGFontDBCreateSystem                        0x0c29a4     472
    CGFontDBGetFontWithName                      0x0bd274     412
    CGFontCreateWithFontName                     0x0a5dc0      96
    CGFontDBAddFontsAtPath                       0x0c352c     172

21 KB of alias table means **stage 1 (name -> family) is hardcoded in code, not
XML**: Helvetica, every HelveticaNeue variant, Courier New, Times New Roman,
Georgia, Verdana. Only stage 2 (family -> file) needs the database.

libCoreText imports `CGFontCreateWithFontName`, `CGFontDBAddFontsAtPath`,
`CGFontDBAddFont`, `CGFontDBGetLocal`, `CGFontDBCreatePlist` and
`CGFontDBApplyFunction` — so **CoreText drives the DB**, and the DB can be
populated from a directory with no XML at all.

### The probes

Three entry probes, each 32 bytes of code plus its own forward-placed strings
(ARM `add rX, pc` cannot reach backwards, so each thunk carries its own copy):

| function | probe | logs |
|---|---|---|
| `_CGFontDBCreateSystem` 0x0c29a4 | 0x333880 | `CGPROBE DBCREATE` |
| `CGFontDBGetFontWithName` 0x0bd274 | 0x3338c0 | `CGPROBE DBLOOKUP` |
| `CGFontCreateWithFontName` 0x0a5dc0 | 0x333900 | `CGPROBE BYNAME` |

Each saves `{r0-r3, lr}`, logs, restores, executes the displaced `push {fp, lr}`,
then branches to `fn+4`. The displaced instruction is position-independent, so
relocating it is safe.

**This answers the question directly:** whether the database is ever built, whether
lookups happen, and whether CoreText asks by name at all.

md5 9721b4e73fc5e8f83e394abe36793538
**Revert:** `copy /Y libCoreGraphics.so.orig libCoreGraphics.so`

## Experiment 15 result — capture was premature, probes extended

`logcat_probe.txt` holds only `best start pos` and `LOAD ATTEMPTS: 1` and no
crash: captured before the fault. Build verified correct and installed — tree and
packed APK both md5 9721b4e7..., and all 3 `CGPROBE` strings present in the APK.

Still notable: the game rendered menus and generated a world with **zero
`CGPROBE BYNAME`**, so CoreText likely does not reach fonts through
`CGFontCreateWithFontName` at all.

## Experiment 16 — probes on every font-creation path

Six more entry probes, same construction (32 bytes of code plus forward-placed
strings per site; all six start with `push`, so the displaced instruction
relocates safely):

| function | logs |
|---|---|
| `CGFontDBGetLocal` 0x0bd410 | `CGPROBE DBLOCAL` |
| `_CGFontCreateWithNativeFace` 0x0a5698 | `CGPROBE NATIVEFACE` |
| `_CGFontCacheCopyFontForKey` 0x0a5cf8 | `CGPROBE CACHEGET` |
| `CGFontCreateWithDataProvider` 0x0a601c | `CGPROBE WITHDP` |
| `CGFontCreateFontsWithURL` 0x0a5f9c | `CGPROBE WITHURL` |
| `CGFontCreateFontsWithPath` 0x0a5e20 | `CGPROBE WITHPATH` |

Nine probes total, covering every route by which a CGFont can come into
existence. Cave used to 0x333ac0 of 0x334000.

`CAPTURE.bat` now warns when a log contains no `saving to blockheads file`, no
`Fatal signal`, or no `CGPROBE` lines, so a premature capture announces itself.

md5 1ed9c75cd8c268815dad6a605b8e73f5

## Experiment 16 result — ROOT CAUSE CONFIRMED

The probe sequence immediately before every crash:

    CGPROBE BYNAME     ->  CGFontCreateWithFontName(name)
    CGPROBE DBLOOKUP   ->  CGFontDBGetFontWithName
    CGPROBE DBLOCAL    ->  CGFontDBGetLocal
    SIGSEGV

Hit counts across the whole run: DBLOCAL 7, DBLOOKUP 3, BYNAME 3, WITHPATH 2,
CACHEGET 2, WITHURL 1, NATIVEFACE 1, **DBCREATE 0**.

`_CGFontDBCreateSystem` is **never called**. The startup order
(`DBLOCAL DBLOCAL WITHPATH CACHEGET NATIVEFACE WITHURL WITHPATH CACHEGET ...`)
shows the only fonts ever registered are the game's own bundle fonts
(`BlockheadsFont-Regular.otf`, `04B_03__.TTF`) via two `CGFontCreateFontsWithPath`
calls and one `CGFontCreateFontsWithURL`.

**So the font database is not broken — it never contains any system font.** When
the tutorial asks for Helvetica, `CGFontDBGetFontWithName` searches a DB holding
two Blockheads fonts, finds nothing, and returns NULL. Everything since the first
crash this morning has been one consequence of that.

`CGFontDBGetLocal()` is a lazily-created singleton (`cmn r1, #1` guard, then a
guard-acquire call) that returns a DB. It never calls `_CGFontDBCreateSystem`.

## Experiment 17 — register system fonts into the DB ourselves

`CGFontDBAddFontsAtPath(db, path)` disassembles to exactly the needed primitive:

```
+0x01c  cmp r0, #0                      ; NULL db -> return
+0x02c  bl  CGFontCreateFontsWithPath   ; load the file
+0x05c  bl  CFArrayGetCount
+0x074  bl  CFArrayGetValueAtIndex
+0x088  bl  CGFontDBAddFont             ; register each face
+0x0a0  bl  CFRelease
```

`path` is a **CFStringRef**, not a C string — proved by the callee
`_CGFontCacheCopyFontForKey(const __CFString*)` receiving it unchanged.
`CFStringCreateWithCString` is imported (stub 0x0a2008, GOT verified).

A 256-byte thunk at `0x333ac0` now runs on entry to `CGFontCreateWithFontName`,
before the lookup, and registers five system fonts:

    /system/fonts/DroidSans.ttf          /system/fonts/DroidSans-Bold.ttf
    /system/fonts/Roboto-Regular.ttf     /system/fonts/NotoSerif-Regular.ttf
    /system/fonts/DroidSansMono.ttf

Per font: `CFStringCreateWithCString(NULL, path, kCFStringEncodingUTF8)`, then
`CGFontDBAddFontsAtPath(CGFontDBGetLocal(), cfstr)`, skipping on NULL.

Those five cover sans regular, sans bold, serif and mono — and their PostScript
names (`DroidSans`, `DroidSans-Bold`, `Roboto-Regular`) are exactly the names the
21 KB hardcoded substitution table maps Helvetica and friends onto.

### Notes on the implementation
- `push {r0-r3, r5, lr}` — six registers, keeping the stack 8-byte aligned for
  AAPCS before calling out. A five-register push would have misaligned it.
- No re-entry guard: the cave is in the R-X segment and therefore read-only at
  runtime, so there is nowhere to keep a flag. Re-registering is harmless because
  `CGFontCreateFontsWithPath` consults `_CGFontCacheCopyFontForKey` first, and
  `CGFontCreateWithFontName` is only reached a few times per run.
- No recursion risk: nothing in the registration path calls
  `CGFontCreateWithFontName`.
- **Bug caught before shipping:** the per-font skip branch was `beq +3` when the
  block body after it is 3 instructions, so it landed one instruction past the
  next block. For the final font that would have jumped over the
  `pop {r0-r3, r5, lr}` directly onto the displaced `push {fp, lr}`, corrupting
  the stack and `lr`. Corrected to `beq +2` and every skip target is now asserted
  against the following block's start, with the last one against the epilogue.

md5 3250ebcf7db5f7f1410512aa6eba0c3d
**Revert:** `copy /Y libCoreGraphics.so.orig libCoreGraphics.so`

## Experiment 17 result — registration works, the NAME does not match

The injection does exactly what it was built to do. Probe deltas:

| probe | before | after |
|---|---|---|
| WITHPATH | 2 | **17** |
| CACHEGET | 2 | **17** |
| NATIVEFACE | 1 | **6** |
| BYNAME+REGISTER | - | 3 |

Five extra files loaded and five extra FreeType faces created, on each of the
three entries. Ordering confirms the registration completes *before* the lookup:

    ... WITHPATH CACHEGET DBLOCAL (x5) -> DBLOOKUP -> SIGSEGV

So fonts are genuinely being added to the database, `DBLOOKUP` still returns NULL,
and the crash is byte-identical. **The requested name does not match any
registered font name.**

## Experiment 18 — log the requested font name

`CFStringGetCString` is imported (stub 0x0a1fd8, GOT 0x33df28, verified).
`CFStringGetCStringPtr` was rejected in favour of it: the Ptr variant returns NULL
whenever the CFString's internal encoding differs, which would have told us
nothing.

The thunk at 0x333ac0 now allocates a 64-byte stack buffer, converts the
`CFStringRef` argument with
`CFStringGetCString(name, sp, 64, kCFStringEncodingUTF8)`, logs
`CGNAME=[%s]`, releases the buffer, and then performs the font registration as
before.

**Second register-list bug caught before shipping:** the push mask was written as
`0xE92D4017`, which is `{r0, r1, r2, r4, lr}` — it silently **drops r3**, and the
thunk clobbers r3 while setting up the encoding argument. Corrected to
`0xE92D401F` / `0xE8BD401F` (`{r0-r3, r4, lr}`), and push and pop masks are now
asserted equal.

md5 ab50712b3679c30d45a21572b2930c2b
**Revert:** `copy /Y libCoreGraphics.so.orig libCoreGraphics.so`

## Experiment 18 result — the name is literally "Helvetica"

    CGNAME=[BlockheadsFont-Regular]   <- resolves, the game's own bundled font
    CGNAME=[Helvetica]                <- fails
    CGNAME=[Helvetica]                <- fails

Three `CGFontCreateWithFontName` calls per run: one for the game's own font, two
for Helvetica from the tutorial's stylesheet.

**The 21 KB substitution table is not consulted on this path.**
`_CGFontDBCreateSystemFontNamesSubstitutions` only runs while building the system
DB, and `_CGFontDBCreateSystem` is never called (DBCREATE = 0 across every run).
So the Helvetica -> DroidSans mapping that exists in the binary is simply never
installed, and `CGFontDBGetFontWithName(db, "Helvetica")` searches a database
whose entries are named `BlockheadsFont-Regular`, `DroidSans`, `Roboto` etc.

## Experiment 19 — substitute the requested name

The thunk at 0x333ac0 now, after logging and registering, compares the first four
bytes of the converted name against `'Helv'` (0x766C6548) and, on a match, builds
a CFString for **`BlockheadsFont-Regular`** and writes it over the saved `r0` at
`[sp, #64]`, which is the argument the function sees after the `pop`.

`BlockheadsFont-Regular` was chosen over `DroidSans` deliberately: the log proves
that exact string resolves in this DB, whereas which name `DroidSans.ttf`
registers under (PostScript `DroidSans` vs family `Droid Sans`) is a guess. The
tutorial will render in the game's own font, which also suits it.

A 4-byte prefix comparison is enough — no other name requested in any run begins
with `Helv`, and it avoids needing `strcmp`.

### Bugs caught before shipping
- **Stale condition flags.** `strne r0, [sp, #64]` originally followed the `bl` to
  `CFStringCreateWithCString` with no intervening compare, so it would have acted
  on whatever flags the callee left behind — storing a NULL CFString if NE
  happened to be set, which crashes immediately. Added `cmp r0, #0` directly
  before the store, and the check now asserts that adjacency.
- The early `add sp, sp, #64` had to move after the comparison, since the name
  buffer must stay live for it. The saved `r0` therefore sits at `[sp, #64]`
  throughout, and the branch target is asserted to land exactly on the buffer
  release.

md5 783819a86e96dbb0cd1c262bd8e0c0e6
**Revert:** `copy /Y libCoreGraphics.so.orig libCoreGraphics.so`

## Experiment 19 result — THE GAME IS PLAYABLE. Font crash fixed.

Tutorial rendered, user dismissed it, moved around in-world for ~1 second.
**No SIGSEGV anywhere in the log.** The null CGFont chain is gone.

    CGNAME=[BlockheadsFont-Regular]  x1
    CGNAME=[Helvetica]               x1   (was 2; substitution applied)
    CGNAME=[Roboto-Regular]          x4   NEW request
    GAME: Warning: UIFont with name 'Roboto-Regular' not found   x4

Two things learned:

1. Registering `/system/fonts/Roboto-Regular.ttf` did **not** make it findable as
   `"Roboto-Regular"`, so `CGFontDBAddFont` keys on something other than the
   PostScript name (probably the family name, `Roboto`). The registration block is
   therefore doing nothing useful — substitution is what works.
2. With the font merely missing rather than NULL, the game degrades *gracefully*
   and prints its own warning. So the remaining failure is not a crash.

### The remaining failure is a hang, not a crash

    20:15:43.42  25.8 fps, frame p50 33.8 ms
    20:15:44.44  nativeTouchesBegin / Move / End      (gameplay)
    20:15:45.29  eglSwapBuffers #360
    20:15:48.43  18.2 fps, frame p50 33.7 p99 93.2    (still healthy)
    20:15:51.56  am_anr: Input dispatching timed out
    20:15:53.28  killed by the user from the ANR dialog

Healthy frames right up to 20:15:48.43, then a hard stall. No fault, no fatal
signal. UIKitMain was at 29% CPU, so blocked rather than spinning.

Only one `saving to blockheads file` appears, so the periodic autosave (`save
delay:10`, first save 20:15:38.70, next due ~20:15:48.7) is a timing *correlation*
only and is not confirmed.

## Experiment 20 — substitute Roboto-Regular as well

A nil `UIFont` reaching text layout is a classic non-terminating line-break loop:
wrapping against a font with no metrics never advances. That matches the stall
beginning exactly when in-game UI text would first be drawn, and the four warnings
are the only anomaly in the log.

The substitution block now matches `'Robo'` (0x6F626F52) as well as `'Helv'`
(0x766C6548), both mapping to `BlockheadsFont-Regular`.

**Fourth bug caught before shipping:** `movt r1, #0x6F62` was encoded as
`0xE3406F62`, which actually assembles to `movt r6, #0x0F62` — wrong destination
register *and* wrong immediate, because MOVT splits imm16 as imm4:imm12 and I
packed it as a single 16-bit field. Correct encoding is `0xE3461F62`. The check
now asserts both constants and that each is compared against r0.

md5 0044ab53d042b6fc41fa977a010600e8
**Revert:** `copy /Y libCoreGraphics.so.orig libCoreGraphics.so`

## Experiment 20 result — the hang is an INFINITE LOOP, not slow I/O

The no-touch run settles it. 80+ seconds frozen, **no ANR** (nothing was waiting on
input) and **no recovery**, with an unchanging syscall profile every five seconds:

    #327 fstatat64 518   #322 openat 30   #6 close 30   #19 lseek 22   #328 unlinkat 11
    #327 fstatat64 548   #322 openat 32   #6 close 32   #19 lseek 23   #328 unlinkat 12
    #327 fstatat64 524   #322 openat 31   #6 close 30   #19 lseek 22   #328 unlinkat 11

Constant rates with zero frames is a loop, not progress — slow I/O would vary and
eventually finish. The app opens, seeks, closes and **deletes** files at a fixed
rate forever, at ~11% CPU on UIKitMain.

Also corrected: `GLKMathUnproject` did **not** fail. Zero `returning NO` lines in
any log; the viewport print precedes the checks. A red herring.

### Where the saves live

`LibraryManager` sets `HOME` and `CFFIXED_USER_HOME` to `getFilesDir()`, so saves
go to `/data/data/com.noodlecake.blockheads/files/...`, app-private internal
storage — always writable, no permission involved. That rules out the
scoped-storage theory for the `unlinkat` failures.

Save tree, from the game's format strings:

    %@/saves/%@/world        %@/saves/%@/worldv2       %@/saves/%@/world_db/
    %@/saves/%@/map/%@/      %@/saves/%@/server_db/    saving world image to path:%@

No LevelDB in the binary, so `*_db/` is a custom store.

## Experiment 21 — Objective-C method map, and probes on the save path

The game is Objective-C and its class metadata survived stripping, so method
implementations can be resolved by name. Wrote `objcmap.py`: parses the section
table by hand (section names contain commas, so readelf's columns are unusable),
walks `__objc_classlist` -> `class_t.data` -> `class_ro_t.baseMethodList` ->
`method_t{name, types, imp}` for both the class and its metaclass.

**538 classes, 6,120 selectors resolved to addresses** (`objcmap.json`).

That makes any ObjC method in the game probeable or patchable by name. Relevant
finds:

    -[World saveAll]                                          0x555a84
    -[World decommissionOldBlocks]                            0x5c6ef8
    -[World decommisionBlock:blockToSavePhyscialBlock:]       0x5b3b70
    -[GameView deleteSaveFile:]                               0x932e80
    +[WorldHelper checkIfMacroTileCanBeDecommissioned:world:minAge:...]  0xa31da4
    -[CrystalManager commitSaveIfNeeded]                      0x9f4568

Tile *decommissioning* — writing aged macro tiles out and freeing them — produces
exactly the observed open/write/unlink pattern.

Three entry probes added to `libApplication.so` (768-byte zero tail of its R-X
segment at 0xe31d00, backup `libApplication.so.orig`):

| method | logs |
|---|---|
| `-[World saveAll]` | `WPROBE SAVEALL` |
| `-[World decommissionOldBlocks]` | `WPROBE DECOMM` |
| `-[GameView deleteSaveFile:]` | `WPROBE DELSAVE` |

The **outer periodic** methods are probed deliberately, not the per-block one: one
line followed by silence means the loop is inside that call, while repeating lines
mean it is being re-entered. `push {r0-r3, ip, lr}` keeps the stack 8-byte aligned,
and all three displaced instructions are `push {r4-r8, sl, fp, lr}`, which is
position-independent.

md5 b47884c412d0f5298602c44e46e9231d
**Revert:** `copy /Y libApplication.so.orig libApplication.so`

## Experiment 21 result — the loop is INSIDE -[World decommissionOldBlocks]

    21:46:27.061  WPROBE SAVEALL
    21:46:30.294  WPROBE SAVEALL
    21:46:34.495  WPROBE SAVEALL      all three returned
    ...
    21:46:37.161  WPROBE DECOMM       193rd entry - never returns
    21:46:39.00   14.6 fps
    21:46:44.00   0.0 fps

`decommissionOldBlocks` was entered 193 times at a steady ~33 ms cadence (once per
frame, which is normal) and the 194th entry never occurs **because the 193rd never
returns**. Frames continued after every `saveAll`, so the save path is exonerated;
`deleteSaveFile:` never fired at all.

So the infinite loop is inside `-[World decommissionOldBlocks]`, which writes aged
macro tiles to disk and frees them — matching the observed
`open -> lseek -> close -> unlinkat` syscall signature.

Note `saveAll` runs every ~3-4 s, not at the 10 s `save delay`, so the earlier
"second autosave" correlation was coincidence. Three theories dead so far: price
server, GLKMathUnproject, autosave timing.

## Experiment 22 — log the block pointer

The open question is whether the loop re-processes **one** block forever or drains
a list that refills. The argument answers it.

Probe on `-[World decommisionBlock:blockToSavePhyscialBlock:]` (0x5b3b70, thunk at
0xe31dc0). ObjC passes `self` in r0, `_cmd` in r1, so the block is **r2**; the
thunk does `mov r3, r2` to pass it as the `%p` argument to
`__android_log_print(4, "a32", "WPROBE BLK %p", block)`.

- the same pointer repeating  -> stuck on one block that never decommissions
- different pointers forever  -> the list is refilled as fast as it is drained
- ~11 lines/s  -> matches the `unlinkat` rate, so one iteration per real tile write

md5 fed2255b7a43d76ae7c85f5b2df404de
**Revert:** `copy /Y libApplication.so.orig libApplication.so`

## Experiment 22 result — decommisionBlock: is NOT the loop

365 calls, **356 distinct block pointers** — a list draining normally, not one block
re-processed. And the timing is decisive:

    last BLK      21:53:43.610   (7 s before the freeze)
    last SAVEALL  21:53:50.007
    last DECOMM   21:53:50.907   <- entered, never returns
    after 21:53:51: zero probes of any kind

So `decommissionOldBlocks` hangs without ever reaching `decommisionBlock:`.

### What the function actually is

2,464 bytes, **three loops**, operating on a `std::unordered_set<PhysicalBlock*>`:

    0x5c7174 .. 0x5c73ec   (632-byte body)
    0x5c746c .. 0x5c7658   (492-byte body)
    0x5c77e4 .. 0x5c7860   (124-byte body)

Calls: `__insert_unique` x2, `__erase_unique`, `erase`, unordered_set dtor x2,
`__wrap_free` x3, `objc_msgSend` x1, and
`macroTileAtMacroPostion(int, int, MacroTile*, World*)` x1.

`minAge` is 30 (`vmov.f32 s2, #30.0` / `movw r0, #0x1e` in the prologue).

**The function performs no file I/O of its own** — so the `open/lseek/close/unlinkat`
storm during the freeze comes from a callee. There are no memory-limit selectors in
the binary, so the "tile budget derived from free memory" idea is unsupported.

Note: erasing from an `unordered_set` while iterating it invalidates iterators, which
is a classic source of exactly this kind of non-terminating loop.

## Experiment 23 — probes on the tile save/load path

Three more entry probes (cave now 0xe31d00-0xe31ea0 of 0xe32000):

| function | logs |
|---|---|
| `-[World savePhysicalBlockForMacroTile:sendReliably:dontSend:onlySaveIfClientsNeedIt:]` 0x5b3644 | `WPROBE SAVEPB` |
| `-[WorldTileLoader savePhysicalBlock:macroTile:sendToClients:server:sendReliably:]` 0x859a84 | `WPROBE TLSAVE` |
| `macroTileAtMacroPostion(int,int,MacroTile*,World*)` 0xa16ccc | `WPROBE MTAT` |

Any of these firing continuously during the freeze identifies the file-I/O source;
all of them silent would mean the loop is pure C++ inside the unordered_set walk and
the I/O belongs to another thread entirely.

md5 4999c91dc798e76cb3bae22e3af4a67e
**Revert:** `copy /Y libApplication.so.orig libApplication.so`

## Experiment 23 result — the I/O is on UIKitMain, and an entry probe cannot prove "never returns"

    WPROBE MTAT    9442      (macroTileAtMacroPostion)
    WPROBE DECOMM   393
    WPROBE TLSAVE    17   last 03:13:44.280
    WPROBE SAVEPB    17   last 03:13:44.280
    WPROBE BLK       12
    WPROBE SAVEALL    6

Right up to the freeze the pattern is perfectly regular: every ~33 ms, **1 DECOMM
followed by exactly 4 MTAT**. The last frame (03:13:56.154) looks completely normal,
then silence. `SAVEPB`/`TLSAVE` stopped 12 s earlier, so tile saving is not involved.

During the freeze the stats are byte-identical window after window, and critically
**UIKitMain itself is doing ~716 syscalls/s**:

    UIKitMain 10% (716 sys, 0 host, 0 jni /s)
    #327 fstatat64 548  clock_gettime 435  futex 261  #322 openat 32  #6 close 32
    #19 lseek 23  #328 unlinkat 12  #197 fstat64 12

So the file I/O is on the main thread, not a background one — the "two separate
problems" possibility is ruled out.

### Correction to Experiment 21's conclusion

I wrote that the 193rd `decommissionOldBlocks` "never returns". **An entry probe
cannot establish that.** Silence afterwards is equally consistent with the function
returning normally and the hang being later in the same frame. That was an
overstatement and is what Experiment 24 measures properly.

### Static facts

`-[World decommissionOldBlocks]` has exactly **one** return site, 0x5c7894
(`pop {r4-r8, sl, fp, pc}`), which makes an exit probe simple and complete.

Its single `objc_msgSend` (0x5c72e0) is passed a **double** (`vcvt.f64.f32`,
`vstr d1`) through a GOT-indirect selector load, consistent with `minAge: 30.0` —
i.e. almost certainly
`+[WorldHelper checkIfMacroTileCanBeDecommissioned:world:minAge:blockToSavePhyscialBlock:]`,
which was not probed.

## Experiment 24 — exit probe + the message it sends

| probe | site | logs |
|---|---|---|
| exit of `-[World decommissionOldBlocks]` | 0x5c7894 (the pop) | `WPROBE DECOMM-EXIT` |
| entry of `+[WorldHelper checkIfMacroTileCanBeDecommissioned:...]` | 0xa31da4 | `WPROBE CHECKTILE` |

The exit thunk logs, restores, then executes the displaced
`pop {r4-r8, sl, fp, pc}`, which returns — no branch-back required.

Reading:
- a final `DECOMM` with **no** matching `DECOMM-EXIT` -> the loop really is inside it
- `DECOMM` then `DECOMM-EXIT` then silence -> the hang is *after* it in the frame,
  and Experiment 21's conclusion was wrong
- `CHECKTILE` repeating during the freeze -> that message is the loop

**Sixth bug caught by verification:** the first placement put the exit thunk at
0xe31ea0, which is where the MTAT probe's own string lives. The cave-is-zero
assertion refused it; moved to 0xe31ec0/0xe31f20 (free space starts at 0xe31eb4).

md5 34aab3e27d52c9e27fa44bd4d64f62ac
**Revert:** `copy /Y libApplication.so.orig libApplication.so`

## Experiment 24 result — capture lost to logd pruning

`logcat_exit.txt` held **zero** probe lines, not even `DECOMM` (393 last run). The
build was correct (tree and packed APK both md5 34aab3e2..., `DECOMM-EXIT` present).
The app's earliest surviving line was 03:21:24, already frozen, while system lines
went back to 02:27.

That is Android `logd` pruning the chattiest UID first when the ring buffer fills.
The probes had made the game the spammiest app on the phone (`MTAT` alone ~120
lines/s), so logd deleted our lines preferentially and kept ColorOS's. The
instrumentation ate its own evidence.

## Experiment 25 — fewer probes, live capture

Six spent probes unhooked (SAVEALL, DELSAVE, BLK, SAVEPB, TLSAVE, MTAT). Each
restored instruction was checked against the pristine binary, and a whole-file diff
against `libApplication.so.orig` shows **0 differing bytes** outside the three
remaining hook sites and the cave. Still active: DECOMM entry, DECOMM-EXIT, CHECKTILE.

Capture now streams instead of dumping the ring afterwards:
- `STREAM.bat` runs `adb logcat -v time -s a32 arm32 blockheads libc DEBUG
  AndroidRuntime` straight to `analysis\logcat_stream.txt` — only our tags, live,
  so nothing can be pruned before it is written.
- `BUILD2.bat` enlarges the log buffer (`logcat -G 16M`), clears it, starts the
  stream minimised as "blockheads-logcat", then launches. Stale steps from the
  first hour (25 s wait, `logcat_libfix.txt` dump) removed.
- `CAPTURE.bat` stops the stream, renames it to `logcat_<label>.txt`, and prints
  probe counts plus checks for the world save and the 0.0 fps freeze.

md5 5ba3666a74fa93bbbcd9886ae5c387d3

## Experiment 25 result — decommissionOldBlocks is INNOCENT

Live stream worked (nothing pruned):

    555  WPROBE DECOMM
    555  WPROBE DECOMM-EXIT     <- every entry matched by an exit, including the last
    2792 WPROBE CHECKTILE       <- ~5 per call, all returning

    03:28:18.377  DECOMM, CHECKTILE x6, DECOMM-EXIT   <- the final call returned
    then the next frame never reaches DECOMM

The freeze begins right after `decommissionOldBlocks` returns normally. The
Experiment 21 conclusion ("the 193rd call never returns") was **wrong**: it rested on
an entry-only probe, which cannot establish non-return. Three rounds were spent on
the wrong function as a result.

### Finding the caller without a call graph

Selectors in this binary are loaded GOT-relative:
`ldr r0,[pc,#a]; ldr r1,[pc,#b]; add r1,pc,r1; ldr r1,[r0,r1]` = `*(G + literal)`.
G (`_GLOBAL_OFFSET_TABLE_`) = **0x105faf4**. Validated on the known site: literal
0xffe1e72c -> selref 0xe7e220 -> `checkIfMacroTileCanBeDecommissioned:world:minAge:...`
(which also confirms that `objc_msgSend` in decommissionOldBlocks).

So the callers of any selector S are found by searching the code segment for the
word `(selref(S) - G) mod 2^32` and mapping each hit to its enclosing method
(`callers.py`). For `decommissionOldBlocks`: exactly one hit, in
**`-[World preUpdate:]`** (0x5c78c4, 2000 bytes).

### What preUpdate: does, in order (`msgs.py`)

     1 startBulkDatabaseUpdate         12 convertWorld
     2 serverMigrationComplete         13 finishBulkDatabaseUpdate
     3 startBulkTransaction            14 saveAll
     4 decommissionOldBlocks           15 startBulkTransaction
     5 lightBlockMigrationComplete     16 appDatabaseEnvironment
     6 convertLightBlocks              17 finishBulkTransaction
     7 saveAndSendOnlyBlocksThatNeedToBeSent   18 removeWorldFiles
     8 sendLightblocksToClients        19 finishBulkTransaction
     9 startBulkLightBlockTransaction  20 appDatabaseEnvironment
    10 finishBulkLightBlockTransaction 21 update:
    11 removeLightBlockFiles           22 instance

This is a **save-format migration path**, owned by a `DatabaseConvertor` class
(`convertLightBlocks`, `removeLightBlockFiles`, `convertWorld`, `removeWorldFiles`,
`lightBlockMigrationComplete`, `serverMigrationComplete`) and a `DatabaseEnvironment`
class doing bulk transactions. "Convert, then remove the old files" matches the
`open -> lseek -> close -> unlinkat` storm; the `lseek` rate fits a directory walk
that rewinds after each delete.

## Experiment 26 — sequential probes through preUpdate:

Rebuilt from the **pristine** libApplication (md5 76934f2f), so no earlier probe
survives. To fit, every thunk calls one shared routine (`mov r0,#4; add r1,pc,#0;
b __android_log_print` + "a32") instead of carrying its own copy: 24 bytes of code
plus its message.

13 entry probes (PU IN, PU06 convLB, PU07 saveSend, PU08 sendLB, PU09 startLBT,
PU10 finLBT, PU11 rmLBfile, PU12 convWld, PU13 finDBupd, PU14 saveAll,
PU15 envStart, PU17 envFin, PU18 rmWorld) and an exit probe on preUpdate's single
return (0x5c801c, `PU OUT`). Cave 0xe31d00..0xe31f1c. Whole-file diff against
pristine: 0 stray bytes outside the 14 hook sites and the cave.

Because these steps run in a fixed order, each step's entry is the exit marker for
the step before it, so entry probes are sufficient *here* in a way they were not in
Experiment 21. Reading the final frame:
- `PU IN` with no `PU OUT` -> the hang is inside preUpdate:; the last `PUxx` before
  silence names the step
- `PU IN` ... `PU OUT` then silence -> preUpdate: is clean too, and the hang is later
  in the frame

md5 4a50072f07138433979485a39e8a5e28
**Revert:** `copy /Y libApplication.so.orig libApplication.so`

## Experiment 26 result — preUpdate: is innocent too; the freeze needs no input

First run driven entirely by Claude through the Android MCP (screen + taps only;
building still happens on the PC). Tapped "Don't Allow", the game auto-loaded
"My First World" into the portal scene, and **froze at 03:42:14 with no input at
all** — so touch is not part of the trigger.

    189 PU IN
    189 PU OUT        <- matched, including the final frame
    191 PU15 envStart (DatabaseEnvironment startBulkTransaction, once per frame)
      6 PU17 envFin, 3 PU14 saveAll, 3 PU13 finDBupd

    03:42:12.227  PU IN -> PU15 envStart -> PU OUT     <- preUpdate: returned

None of the DatabaseConvertor migration steps ran at all (no convertLightBlocks,
removeLightBlockFiles, convertWorld, removeWorldFiles). **The migration theory is
dead.** Log kept as `logcat_pu.txt`.

### Locating the frame loop

The GOT-literal caller search found only one `preUpdate:` reference, and it sits in
`-[World clientDisconnected:wasKick:]` — a disconnect-time call, not the per-frame
one. The per-frame caller must load the selector PC-relative, which a value search
cannot see. Found the loop by name instead:

    -[EvolutionViewController drawFrame]                   0x781a44
      -[GameView preUpdate:]                               0x93ebd4
        -[World preUpdate:]                                0x5c78c4  (cleared)
      -[GameView update:accurateDT:]                       0x9259c0
        -[World update:accurateDT:pinchScale:dragInProgress:]  0x56dd78
        -[DynamicWorld update:accurateDT:isSimulation:]    0x8cbf40
        -[World continueSimulate]                          0x56884c   <- offline-time simulation
      -[GameView render:]                                  0x9290b0
        -[World preRenderUpdate:fastSlowDT:cameraZ:projectionMatrix:]  0x583c50
        -[World render:cameraZ:projectionMatrix:pinchScale:]           0x58c7f8

Return-site counting needs capstone `skipdata`, because these float-heavy methods
carry literal pools mid-function and plain linear disassembly stops at them (the
first count reported 0 returns for 7 of 10). Large ranges also swallow C helpers
that sit between ObjC methods, so their extra "returns" are not trustworthy.

## Experiment 27 — bracket the frame

Rebuilt from pristine. Entry **and** exit on everything with a single verified
return: `F:D` drawFrame, `F:GP` GameView preUpdate:, `F:GU` GameView update:,
`F:GR` GameView render:, `F:CS` continueSimulate. Entry-only ordering markers:
`F:WU>`, `F:DU>`, `F:WR>`, `F:WD>`. 14 hooks, 444 of 768 cave bytes, 0 stray
bytes vs pristine. Every exit site is asserted to be a `pop {..., pc}`.

Reading the final frame: the deepest bracket with `>` and no `<` is where it hangs.

md5 6a2f420813b3fe2098b799b0ccfcf333
**Revert:** `copy /Y libApplication.so.orig libApplication.so`

## Experiment 28 — THE FREEZE: CFPreferences unbounded write-verify retry (FIXED)
*2026-12-18, first fully automated cycle (AUTOBUILD + Replicant MCP)*

**Located with:** `F:` frame-bracket probes (last frame: `GR>` with no `GR<`) + arm32on64's own hang reporter (thread stacks).
- Main thread (UIKitMain) blocked in `OSSpinLockLock` <- `CFPreferencesSetAppValue` <- NSUserDefaults
  `setValue:forKey:` called from `-[GameView render:]` @ libApplication `0x9295b0`:
  `[[NSUserDefaults standardUserDefaults] setValue:@0 forKey:[@"loadAttemptsSinceSuccess" stringByAppendingString:worldName]]`
  (resets the load-attempt counter once the world has loaded and saved).
- Lock holder: background dispatch-timer thread running NSUserDefaults sync -> `CFPreferencesAppSynchronize`
  -> CF static sync routine `0x1a6658` -> `_writeXMLFile`-equivalent `0x1a6e34`.
  Apple's CFXMLPreferencesDomain logic: write plist, read it back, `CFEqual`; mismatch => `*tryAgain`,
  caller sleeps 50 ms (`0x1a74a4`, nanosleep) and loops (`bne 0x1a6708` @ `0x1a67d8`) **with no limit, holding the prefs lock**.
  That was the stat/open/lseek/close/unlink syscall storm.

**Patch (libCoreFoundation.so, md5 c623fcac, script cfpref.py; base = 82e78bcf):**
- `0x1a67d8` bne -> nop (sync tries once, releases the lock).
- `0x1a67c8` bl sleep(50) -> log thunk "CFPREF: plist write not verified; retry loop suppressed".
- `0x1a70d8`, `0x1a73cc` bl CFEqual -> verify thunk logging read-back/written lengths.
- Code cave: dead exported `CFXMLCreateStringByUnescapingEntities` @ `0x1a00f0` (no callers in CF, imported by none of the 25 libs).

**Result:** passes the old freeze point, 30 fps steady, tutorial -> portal -> Warp In -> in-world with Blockhead, autosaves OK.

**Root cause (still open):** `CFPREF verify: readback=0 bytes, written=5986 bytes` — every read-back of the prefs
plist returns 0 bytes. So NSUserDefaults never persists across restarts (settings, load counters).
Suspects: fstat64/fstatat64 st_size conversion in arm32on64, or the read path in Apportable's
`CFURLCreateDataAndPropertiesFromResource`. Next: probe that function's open/fstat/read results.

## Experiment 29 — Polish pass: settings persistence, 60 fps, probe removal, runtime tuning
*2026-12-18. Scripts: analysis/scripts/{cffinal,cgfinal,appfinal}.py*

**Settings never persisted — root cause: libv read overlay.** Probe build (cfio.py) logged CF's file I/O:
`write fd 248 len 5986 -> 5986`, then the read-back open of the same path got `fstat size=0 mode=0700`.
- Not fsync (skipping it changed nothing). libv `__wrap_open` routes read-only opens through its overlay
  lookup (`0x1f034`), which serves a separate empty file; writes go to the real file.
- Proof: raw `open` syscall for the read-back -> `size=5986`, `CFPREF verify ... equal=1`.
- Fix (CF): `_CFReadBytesFromPath`'s two `__wrap_open` calls (`0xc9aa0`, `0xc9ad0`) -> thunk doing raw
  `svc open` first, falling back to `__wrap_open` (keeps APK-internal paths like base.apk/Info.plist working).
- Verified: after restart the game skips the multiplayer prompt (answer persisted); world list intact.

**Final libraries (all built from clean bases):**
| lib | md5 | contents |
|---|---|---|
| libApplication | 8302de21 | pristine + 60 fps: `updateFrameInterval` normal interval 2->1 (`0x782a64`, `0x782a6c`). Idle 2-fps rate cut kept. All F: probes gone. |
| libCoreGraphics | 6d776b00 | 8 CGPROBE hooks reverted; font registration now runs once (flag in .bss page tail `0x341ff8`); CGNAME log removed; name substitution + earlier fixes kept |
| libCoreFoundation | 79570046 | base 82e78bcf + bounded prefs retry (warns once on failure) + read-overlay bypass. No per-call logging. |

**Measured (in-world, stats on):** 30 fps -> **60 fps** (p50 16.7 ms, p95 ~21 ms).
- accuracy=exact: UIKitMain ~60% CPU, p99 ~32 ms.
- **default accuracy: UIKitMain ~43% CPU, p99 ~27 ms, stable** -> exact no longer needed (the old crashes were fonts).

**Runtime/build settings:** hud=off (AUTOBUILD rewrites `lib/arm64-v8a/libarm32on64-settings.so`), trace/stats off,
default accuracy. BUILD2.bat updated to match (`--set hud=off`, `set trace=off stats=off`).
AUTOBUILD now drops `*.orig` entries: APK 127.3 MB -> 118.7 MB.

**Not done (deliberately):** targetSdk 27->28 would remove Android's "built for an older version" dialog
(min_supported_target_sdk=28), but Apportable networking (VerdeOutputStream/VerdeResponseHandler) uses
org.apache.http -> needs `<uses-library org.apache.http.legacy>` + usesCleartextTraffic; manifest change via BUILD2, untested.

## Experiment 30 — Time crystals to 999,999,999 + targetSdk 28 prep
*2026-12-18. Script: analysis/scripts/crystal.py (input: libApplication.final.so)*

**Crystals.** `CrystalManager` keeps `crystalCount` (int32) in keychain + gzipped file, each guarded by MD5 checksums;
`-[CrystalManager modify:amount modifyString:chk]` only applies a change when
`chk == MD5([NSString stringWithFormat:@"7acfe93afc08c%d65ae2c54ecaf07f", count - amount + 73])`, then sets
`count -= amount` (it is the SPEND path), refreshes the hash ivar, calls `save` and notifies the UI.
- Patch: `-[CrystalManager loadFromSave]` (0x9f3d44) -> thunk in R-X page tail (0xe31d00..0xe31dcc): run the original,
  then if count < 500,000,000 call the game's own `modify:` with amount = count - 999,999,999 (negative => adds) and
  a correctly computed check string. Persisted by the game's normal commitSaveIfNeeded on the next world save.
- First attempt used +amount and produced -999,999,919 (spend semantics); sign fixed, int32-simulated from 40, 0,
  negative and near-INT_MIN starts -> always exactly 999,999,999. Headroom ~1.1e9 before int overflow.
- Verified on device: main menu shows 999999999; survives in-world autosave + restart. libApplication md5 86a8bf74.

**targetSdk 27 -> 28** (needs BUILD2.bat; device min_supported_target_sdk=28 drives the per-launch warning):
- apktool.yml targetSdkVersion '28'; manifest `android:usesCleartextTraffic="true"` (28 defaults cleartext off).
- org.apache.http.legacy uses-library was already declared (Apportable VerdeOutputStream needs it).
- Checked: no hidden-API accesses logged, no reflection / startForeground in com/apportable smali.
- Not going higher: 29 scoped storage, 30 package visibility, 31 exported/PendingIntent-mutability crashes.
- Backups: analysis/backups/AndroidManifest.sdk27.xml, apktool.sdk27.yml; the tree's *.orig files moved there too
  (so BUILD2 stops packing 23 MB of backups).
