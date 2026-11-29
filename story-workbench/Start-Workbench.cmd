@echo off
cd /d "%~dp0"
title GTA VI Story Workbench - Local preview
powershell.exe -NoProfile -Command "try { $s=Invoke-RestMethod -Uri 'http://127.0.0.1:7285/api/state' -TimeoutSec 2; if($s.localMode -and $s.version -like '*desktop-preview*'){Start-Process 'http://127.0.0.1:7285'; exit 0} } catch {}; exit 1"
if not errorlevel 1 exit /b 0
echo GTA VI Story Workbench - experimental local edition
echo Keep this window open. Press Ctrl+C or close it to stop.
echo You can also use Stop local server in the browser.
echo No files are uploaded and no console connection is made.
"%~dp0runtime\python.exe" "%~dp0engine\workbench.py" --open
if errorlevel 1 pause
