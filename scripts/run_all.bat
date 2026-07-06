@echo off
REM ############################################################################
REM #                                                                          #
REM #  Agentic AI Loan Approval System - Windows Startup Script               #
REM #                                                                          #
REM #  This script initializes and starts all services on Windows             #
REM #                                                                          #
REM ############################################################################

setlocal enabledelayedexpansion
cd /d "%~dp0.."
set PROJECT_DIR=%cd%
set VENV_DIR=%PROJECT_DIR%\venv
set SCRIPTS_DIR=%PROJECT_DIR%\scripts
set LOGS_DIR=%PROJECT_DIR%\logs

echo.
echo ============================================================================
echo  Agentic AI Loan Approval System - Startup
echo ============================================================================
echo.

REM Step 1: Check Python
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.12+ first.
    pause
    exit /b 1
)
echo OK: Python found
echo.

REM Step 2: Create venv if needed
echo [2/5] Setting up virtual environment...
if not exist "%VENV_DIR%" (
    echo Creating virtual environment...
    python -m venv "%VENV_DIR%"
)
echo OK: Virtual environment ready
echo.

REM Step 3: Activate venv
echo [3/5] Activating virtual environment...
call "%VENV_DIR%\Scripts\activate.bat"
echo OK: Virtual environment activated
echo.

REM Step 4: Install dependencies
echo [4/5] Installing Python dependencies...
pip install -q -r "%PROJECT_DIR%\requirements.txt" 2>nul
if errorlevel 1 (
    echo WARNING: Some dependencies may not have installed correctly
    echo Installing core packages...
    pip install fastapi uvicorn streamlit pydantic sqlalchemy mysql-connector-python python-dotenv requests
)
echo OK: Dependencies installed
echo.

REM Step 5: Create logs directory
echo [5/5] Setting up directories...
if not exist "%LOGS_DIR%" mkdir "%LOGS_DIR%"
if not exist "%SCRIPTS_DIR%\logs" mkdir "%SCRIPTS_DIR%\logs"
echo OK: Directories ready
echo.

REM Check .env file
if not exist "%PROJECT_DIR%\.env" (
    echo WARNING: .env file not found
    echo Creating .env from template...
    copy "%PROJECT_DIR%\.env.example" "%PROJECT_DIR%\.env"
    echo Please edit .env with your configuration
)

echo.
echo ============================================================================
echo  Setup Complete
echo ============================================================================
echo.

REM Show menu
:menu
cls
echo ============================================================================
echo  Agentic AI Loan Approval System - Main Menu
echo ============================================================================
echo.
echo  1) Seed database with sample data
echo  2) Start backend (FastAPI) - Port 8000
echo  3) Start frontend (Streamlit) - Port 8501
echo  4) Start both services in separate windows
echo  5) Show system status
echo  6) Exit
echo.

set /p choice="Enter choice (1-6): "

if "%choice%"=="1" (
    cls
    echo.
    echo Seeding database...
    python "%SCRIPTS_DIR%\seed_database.py"
    echo.
    echo Database seeding complete!
    pause
    goto menu
)

if "%choice%"=="2" (
    cls
    echo.
    echo Starting FastAPI backend...
    echo API available at: http://localhost:8000
    echo API Docs: http://localhost:8000/docs
    echo.
    python "%PROJECT_DIR%\main.py"
    goto menu
)

if "%choice%"=="3" (
    cls
    echo.
    echo Starting Streamlit dashboard...
    echo Dashboard available at: http://localhost:8501
    echo.
    streamlit run "%PROJECT_DIR%\streamlit_app.py"
    goto menu
)

if "%choice%"=="4" (
    cls
    echo.
    echo Starting both services in separate windows...
    echo.
    start "Agentic AI - Backend" cmd /k "cd /d %PROJECT_DIR% && %VENV_DIR%\Scripts\activate.bat && python main.py"
    timeout /t 2 /nobreak
    start "Agentic AI - Frontend" cmd /k "cd /d %PROJECT_DIR% && %VENV_DIR%\Scripts\activate.bat && streamlit run streamlit_app.py"
    echo.
    echo Backend window opened (http://localhost:8000)
    echo Frontend window opened (http://localhost:8501)
    echo.
    pause
    goto menu
)

if "%choice%"=="5" (
    cls
    echo.
    echo ============================================================================
    echo  System Status
    echo ============================================================================
    echo.
    echo Python:
    python --version
    echo.
    echo Virtual Environment:
    echo  Location: %VENV_DIR%
    echo.
    echo Project:
    echo  Directory: %PROJECT_DIR%
    echo.
    echo Services:
    echo  Backend: http://localhost:8000
    echo  Frontend: http://localhost:8501
    echo  API Docs: http://localhost:8000/docs
    echo.
    pause
    goto menu
)

if "%choice%"=="6" (
    echo Goodbye!
    exit /b 0
)

echo Invalid choice
pause
goto menu
