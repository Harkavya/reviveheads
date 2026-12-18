@echo off
REM Run after reproducing the problem.   CAPTURE.bat <label>
setlocal
set HERE=%~dp0
set OUT=%HERE%analysis
set TAG=%1
if "%TAG%"=="" set TAG=run

echo Stopping the live log stream...
taskkill /F /T /FI "WINDOWTITLE eq blockheads-logcat*" >nul 2>&1
timeout /t 1 /nobreak >nul

if exist "%OUT%\logcat_stream.txt" (
  move /Y "%OUT%\logcat_stream.txt" "%OUT%\logcat_%TAG%.txt" >nul
  echo   saved analysis\logcat_%TAG%.txt  ^(live stream, nothing pruned^)
) else (
  echo   WARNING: no live stream found - falling back to the ring buffer
  adb logcat -b all -d -v time > "%OUT%\logcat_%TAG%.txt"
)

echo Collecting the arm32on64 report...
arm32on64 report com.noodlecake.blockheads -o "%OUT%" >nul 2>&1

echo.
echo ---- SANITY ----
find /c "F:D>" "%OUT%\logcat_%TAG%.txt"
find /c "F:D<" "%OUT%\logcat_%TAG%.txt"
findstr /C:"saving to blockheads file" "%OUT%\logcat_%TAG%.txt" >nul && (echo   OK: world loaded and saved) || (echo   WARNING: no world save in this log)
findstr /C:" 0.0 fps" "%OUT%\logcat_%TAG%.txt" >nul && (echo   OK: the freeze is in this log) || (echo   WARNING: no freeze captured)
echo.
echo Done.
endlocal
