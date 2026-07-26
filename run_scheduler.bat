@echo off
echo Starting Job Search Scheduler Daemon...
cd /d "%~dp0"
python scheduler.py
pause
