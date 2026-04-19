@echo off
setlocal
title Retail Shop Management System - Installer/Runner

echo ==========================================================
echo    RETAIL SHOP MANAGEMENT SYSTEM - AUTOMATED SETUP
echo ==========================================================
echo.

:check_python
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if not errorlevel 1 set PY=python
if not errorlevel 1 goto :python_found

py --version >nul 2>&1
if not errorlevel 1 set PY=py
if not errorlevel 1 goto :python_found

echo [ERROR] Python is not installed or not in PATH.
echo Please download and install Python from: https://www.python.org/
pause
exit /b

:python_found
echo [SUCCESS] Python found!

:setup_venv
if exist venv goto :activate_venv
echo [2/5] Creating Virtual Environment (venv)...
%PY% -m venv venv
if errorlevel 1 echo [ERROR] Could not create virtual environment.
if errorlevel 1 pause
if errorlevel 1 exit /b
echo [SUCCESS] Venv created.

:activate_venv
echo [3/5] Activating environment and installing requirements...
if not exist venv\Scripts\activate.bat echo [ERROR] Scripts\activate.bat missing.
if not exist venv\Scripts\activate.bat pause
if not exist venv\Scripts\activate.bat exit /b

call venv\Scripts\activate

echo [INFO] Updating pip...
python -m pip install --upgrade pip >nul 2>&1

if not exist requirements.txt goto :database_setup
echo [INFO] Installing dependencies from requirements.txt...
pip install -r requirements.txt

:database_setup
echo [4/5] Initializing Database...
if not exist seed_data.py echo [ERROR] seed_data.py not found.
if not exist seed_data.py pause
if not exist seed_data.py exit /b

python seed_data.py
if errorlevel 1 echo [ERROR] Database initialization failed.
if errorlevel 1 pause
if errorlevel 1 exit /b

:launch_app
echo [5/5] Launching Application...
echo.
echo ----------------------------------------------------------
echo APP IS STARTING...
echo ----------------------------------------------------------
echo.

python main.py

if errorlevel 1 echo.
if errorlevel 1 echo [ERROR] Application crashed or stopped unexpectedly.
if errorlevel 1 pause

echo.
echo Process finished.
pause
endlocal
