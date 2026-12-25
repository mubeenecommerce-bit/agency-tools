@echo off
setlocal EnableExtensions
title Agency Tools — 1-Click Unified Team Setup

echo ============================================================================
echo   AGENCY TOOLS (Niche Factory OS + Video Editor OS) — 1-CLICK SETUP
echo ============================================================================
echo.

if exist "D:\" (
    set "AGENCY_ROOT=D:\Agency_Tools"
    set "NF_ROOT=D:\Niche_Factory_Studio"
    set "VE_ROOT=D:\Video_Editor_Studio"
    set "SE_ROOT=D:\scene brekadwon sysetm"
) else (
    set "AGENCY_ROOT=%USERPROFILE%\Agency_Tools"
    set "NF_ROOT=%USERPROFILE%\Niche_Factory_Studio"
    set "VE_ROOT=%USERPROFILE%\Video_Editor_Studio"
    set "SE_ROOT=%USERPROFILE%\scene brekadwon sysetm"
)
set "PLUGIN_DST=%USERPROFILE%\.gemini\config\plugins"
set "REPO_DIR=%~dp0"

mkdir "%AGENCY_ROOT%\scripts" 2>nul
mkdir "%PLUGIN_DST%" 2>nul

echo [1/4] Installing Niche Factory OS (01_Niche_Factory_OS)...
if exist "%REPO_DIR%01_Niche_Factory_OS\plugins" xcopy /E /I /Y "%REPO_DIR%01_Niche_Factory_OS\plugins" "%PLUGIN_DST%" >nul
if exist "%REPO_DIR%01_Niche_Factory_OS\core" xcopy /E /I /Y "%REPO_DIR%01_Niche_Factory_OS\core" "%NF_ROOT%" >nul
if exist "%REPO_DIR%01_Niche_Factory_OS\scripts" xcopy /E /I /Y "%REPO_DIR%01_Niche_Factory_OS\scripts" "%NF_ROOT%\scripts" >nul

echo [2/4] Installing Video Editor OS (02_Video_Editor_OS)...
if exist "%REPO_DIR%02_Video_Editor_OS\plugins" xcopy /E /I /Y "%REPO_DIR%02_Video_Editor_OS\plugins" "%PLUGIN_DST%" >nul
if exist "%REPO_DIR%02_Video_Editor_OS\scripts" xcopy /E /I /Y "%REPO_DIR%02_Video_Editor_OS\scripts" "%VE_ROOT%\scripts" >nul

echo [3/5] Installing Slow English Scene Breakdown OS (03_Slow_English_Breakdown_OS)...
if exist "%REPO_DIR%03_Slow_English_Breakdown_OS\plugins" xcopy /E /I /Y "%REPO_DIR%03_Slow_English_Breakdown_OS\plugins" "%PLUGIN_DST%" >nul
if exist "%REPO_DIR%03_Slow_English_Breakdown_OS\studio" xcopy /E /I /Y "%REPO_DIR%03_Slow_English_Breakdown_OS\studio" "%SE_ROOT%" >nul

echo [4/5] Installing Agency 3-Layer Sync Shield (00_SHARED_SYNC)...
if exist "%REPO_DIR%00_SHARED_SYNC\agency_sync.py" copy /Y "%REPO_DIR%00_SHARED_SYNC\agency_sync.py" "%AGENCY_ROOT%\scripts\agency_sync.py" >nul
if exist "%REPO_DIR%00_SHARED_SYNC\agency_version.json" copy /Y "%REPO_DIR%00_SHARED_SYNC\agency_version.json" "%AGENCY_ROOT%\agency_version.json" >nul
if exist "%REPO_DIR%00_SHARED_SYNC\plugins" xcopy /E /I /Y "%REPO_DIR%00_SHARED_SYNC\plugins" "%PLUGIN_DST%" >nul

echo [5/5] Registering Windows Logon Auto-Sync Check...
set "AUTO_CMD=python \"%AGENCY_ROOT%\scripts\agency_sync.py\" --verify-and-pull"
schtasks /Create /TN "AgencyToolsAutoSync" /TR "%AUTO_CMD%" /SC ONLOGON /F >nul 2>&1

echo.
echo   SETUP COMPLETE! Bookmark: https://github.com/mubeenecommerce-bit/agency-tools
echo   Push a fix: python "%AGENCY_ROOT%\scripts\agency_sync.py" --push video_editor "v2.2.1" "Fix" --author "YourName"
echo ============================================================================
pause
