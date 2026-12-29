@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (python -m synapse --demo) else (py -3 -m synapse --demo)
pause
