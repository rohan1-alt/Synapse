@echo off
cd /d "%~dp0"
set "project="
set /p "project=Paste your Git folder path without quotes: "
if not defined project exit /b
setlocal EnableDelayedExpansion
where py >nul 2>nul
if errorlevel 1 (python -m synapse --repo "!project!") else (py -3 -m synapse --repo "!project!")
pause
