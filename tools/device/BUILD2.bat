@echo off
REM Rebuild, sign, pack with arm32on64, install, start a live log stream, launch.
setlocal
set HERE=%~dp0
cd /d "%HERE%"
set LOG=%HERE%analysis\build2_result.txt
if not exist "%HERE%analysis" mkdir "%HERE%analysis"
echo Working... this takes a few minutes. Output -^> %LOG%

taskkill /F /T /FI "WINDOWTITLE eq blockheads-logcat*" >nul 2>&1

> "%LOG%" 2>&1 (
  echo ##### 1. REBUILD
  apktool b the-blockheads-1-7-6 -o blockheads-libfix-unsigned.apk

  echo.
  echo ##### 2. SIGN
  java -jar "%HERE%uber-apk-signer-1.3.0.jar" --apks "%HERE%blockheads-libfix-unsigned.apk" --allowResign

  echo.
  echo ##### 3. CLEAR THE OLD INSTALL
  adb shell am force-stop com.noodlecake.blockheads
  adb uninstall com.noodlecake.blockheads

  echo.
  echo ##### 4. PACK + INSTALL
  arm32on64 install "%HERE%blockheads-libfix-aligned-debugSigned.apk" -o blockheads-libfix-packed.apk --set hud=off

  echo.
  echo ##### 5. SETTINGS
  arm32on64 set com.noodlecake.blockheads trace=off stats=off

  echo.
  echo ##### 6. LOG STREAM
  adb logcat -G 16M
  adb logcat -c
  start "blockheads-logcat" /MIN "%HERE%STREAM.bat"

  echo.
  echo ##### 7. LAUNCH
  arm32on64 start com.noodlecake.blockheads
)

type "%LOG%"
echo.
echo ============================================================
echo  Launched. A minimised "blockheads-logcat" window is now
echo  recording to analysis\logcat_stream.txt - leave it open.
echo  Reproduce the problem, then run:  CAPTURE.bat ^<label^>
echo ============================================================
endlocal
