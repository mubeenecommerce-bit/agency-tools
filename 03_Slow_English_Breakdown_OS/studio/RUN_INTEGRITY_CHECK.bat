@echo off
chcp 65001 >nul
title Supreme Rule #0 Integrity Check
cd /d "D:\scene brekadwon sysetm"
python ".agents\skills\scene-breakdown\scripts\validate.py" --check-integrity
echo.
pause
