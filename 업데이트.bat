@echo off
chcp 65001 >nul
py -3 "%~dp0scripts\update_all.py"
pause
