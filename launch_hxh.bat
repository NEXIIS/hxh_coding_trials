@echo off
title HxH Coding Trials
cd /d "%~dp0"

echo Starting HxH Coding Trials...
echo.

REM Check if virtual environment exists, otherwise use system python
if exist "venv\Scripts\python.exe" (
    set PYTHON=venv\Scripts\python.exe
) else (
    set PYTHON=python
)

REM Initialize database if needed
%PYTHON% -c "from engine.db import init_db; init_db()" 2>nul

REM Launch GUI
%PYTHON% gui/main.py

pause