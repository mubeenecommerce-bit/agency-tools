@echo off
chcp 65001 >nul
title Slow English Scene Breakdown — GUI 1 (Collector)
cd /d "D:\scene brekadwon sysetm"
python ".agents\skills\scene-breakdown\scripts\gui.py" collect --stay-open
pause
