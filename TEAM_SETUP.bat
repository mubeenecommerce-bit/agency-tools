@echo off
setlocal EnableExtensions
title Agency Tools v2.0 — 1-Click Setup + MANDATORY Google Drive/Sheets Sign-In

echo ============================================================================
echo   AGENCY TOOLS v2.0 (ALL 4 SYSTEMS) — 1-CLICK TEAM SETUP & AUTO-SAVE GATE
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
mkdir "%AGENCY_ROOT%\config" 2>nul
mkdir "%PLUGIN_DST%" 2>nul

echo [1/6] Installing Niche Factory OS (01_Niche_Factory_OS)...
if exist "%REPO_DIR%01_Niche_Factory_OS\plugins" xcopy /E /I /Y "%REPO_DIR%01_Niche_Factory_OS\plugins" "%PLUGIN_DST%" >nul
if exist "%REPO_DIR%01_Niche_Factory_OS\core" xcopy /E /I /Y "%REPO_DIR%01_Niche_Factory_OS\core" "%NF_ROOT%" >nul
if exist "%REPO_DIR%01_Niche_Factory_OS\scripts" xcopy /E /I /Y "%REPO_DIR%01_Niche_Factory_OS\scripts" "%NF_ROOT%\scripts" >nul

echo [2/6] Installing Video Editor OS (02_Video_Editor_OS)...
if exist "%REPO_DIR%02_Video_Editor_OS\plugins" xcopy /E /I /Y "%REPO_DIR%02_Video_Editor_OS\plugins" "%PLUGIN_DST%" >nul
if exist "%REPO_DIR%02_Video_Editor_OS\scripts" xcopy /E /I /Y "%REPO_DIR%02_Video_Editor_OS\scripts" "%VE_ROOT%\scripts" >nul

echo [3/6] Installing Slow English Breakdown OS (03_Slow_English_Breakdown_OS)...
if exist "%REPO_DIR%03_Slow_English_Breakdown_OS\plugins" xcopy /E /I /Y "%REPO_DIR%03_Slow_English_Breakdown_OS\plugins" "%PLUGIN_DST%" >nul
if exist "%REPO_DIR%03_Slow_English_Breakdown_OS\studio" xcopy /E /I /Y "%REPO_DIR%03_Slow_English_Breakdown_OS\studio" "%SE_ROOT%" >nul

echo [4/6] Installing YT Growth Strategist OS (04_YT_Growth_Strategist_OS)...
if exist "%REPO_DIR%04_YT_Growth_Strategist_OS\plugins" xcopy /E /I /Y "%REPO_DIR%04_YT_Growth_Strategist_OS\plugins" "%PLUGIN_DST%" >nul

echo [5/6] Installing Agency 3-Layer Sync Shield (00_SHARED_SYNC)...
if exist "%REPO_DIR%00_SHARED_SYNC\agency_sync.py" copy /Y "%REPO_DIR%00_SHARED_SYNC\agency_sync.py" "%AGENCY_ROOT%\scripts\agency_sync.py" >nul
if exist "%REPO_DIR%00_SHARED_SYNC\agency_version.json" copy /Y "%REPO_DIR%00_SHARED_SYNC\agency_version.json" "%AGENCY_ROOT%\agency_version.json" >nul
if exist "%REPO_DIR%00_SHARED_SYNC\plugins" xcopy /E /I /Y "%REPO_DIR%00_SHARED_SYNC\plugins" "%PLUGIN_DST%" >nul

echo [6/6] Running MANDATORY Google Drive + Google Sheets Sign-In & Auto-Bootstrap...
python "%AGENCY_ROOT%\scripts\agency_sync.py" --onboarding
set "OB_RC=%ERRORLEVEL%"

set "AUTO_CMD=python \"%AGENCY_ROOT%\scripts\agency_sync.py\" --verify-and-pull"
schtasks /Create /TN "AgencyToolsAutoSync" /TR "%AUTO_CMD%" /SC ONLOGON /F >nul 2>&1

echo.
if not "%OB_RC%"=="0" (
    echo [ACTION REQUIRED] Pehle Antigravity Plugins Manager mein Google Drive + Google Sheets SIGN IN karein,
    echo phir dobara chalayein: python "%AGENCY_ROOT%\scripts\agency_sync.py" --onboarding
) else (
    echo [OK] ALL 4 SYSTEMS + AUTO-SAVE + AUDIT LOG BACKEND READY!
    echo      Bookmark: https://github.com/mubeenecommerce-bit/agency-tools
)
echo ============================================================================
pause
