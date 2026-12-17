@echo off
cd /d "%~dp0"
where node >nul 2>&1
if errorlevel 1 (
 echo Installing Node.js LTS...
 winget install --id OpenJS.NodeJS.LTS -e --accept-package-agreements --accept-source-agreements
 echo Close this window and run again after installation.
 pause
 exit /b
)
call npm install
if errorlevel 1 (
 pause
 exit /b 1
)
call npm start
pause
