@echo off
echo Running Daily Job Search Agent...
cd /d "%~dp0"
python job_agent.py --run
pause
