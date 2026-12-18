@echo off
title blockheads-logcat
REM Streams only the tags we care about to disk, live, so logd can never prune them.
adb logcat -v time -s a32 arm32 blockheads libc DEBUG AndroidRuntime > "%~dp0analysis\logcat_stream.txt" 2>&1
