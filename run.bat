@echo off
cd /d "%~dp0"
python itachi.py
if errorlevel 1 pause
