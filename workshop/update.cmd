@echo off
cd /d "%~dp0"
python -X utf8 maintain.py --install
if errorlevel 1 echo Update stopped. Check report.html and console.
pause
