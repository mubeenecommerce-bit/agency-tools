@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
title Prompting Maker Verify Studio v3.0 - One-Click Installer
echo ====================================================================
echo   PROMPTING MAKER VERIFY STUDIO v3.0 - INSTALL ^& SYNC TO ANTIGRAVITY
echo ====================================================================

set "PY_CMD="
for /f "delims=" %%P in ('python -c "import sys; print(sys.executable)" 2^>nul') do if exist "%%~P" set "PY_CMD=%%~P"
if not defined PY_CMD for /f "delims=" %%P in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do if exist "%%~P" set "PY_CMD=%%~P"
if not defined PY_CMD (
    for %%P in (
        "%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
        "%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
        "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
        "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
        "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
    ) do (
        if exist "%%~P" (
            set "PY_CMD=%%~P"
            goto :found_py
        )
    )
    echo [ERROR] Python 3.10+ nahi mila! Pehle python.org se Python install karein ("Add Python to PATH" tick karke).
    pause
    exit /b 1
)

:found_py
echo [OK] Python: "%PY_CMD%"
"%PY_CMD%" --version

"%PY_CMD%" "%~dp0install_to_antigravity.py" --interactive
if %errorlevel% neq 0 (
    echo [ERROR] Installation failed! Upar error check karein.
    pause
    exit /b 1
)

echo.
echo ====================================================================
echo   SETUP COMPLETE!
echo   Ab Antigravity mein "+ New Chat" kholein aur likhein:
echo   Open Prompting Maker System GUI in chat
echo ====================================================================
pause
