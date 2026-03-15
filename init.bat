@echo off
REM ============================================================
REM Privacy and Security - System Initialization Script
REM Starts all three servers: CA, ResourceA, and Frontend
REM ============================================================

echo.
echo ============================================================
echo Starting Certiicate Authority , Resource A, Frontend
echo ============================================================
echo.

REM Get the directory where this script is located
set BASE_DIR=%~dp0
cd /d "%BASE_DIR%"

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Please create it first: python -m venv .venv
    echo Then install dependencies: pip install -r requirements.txt
    pause
    exit /b 1
)

REM Check if node_modules exists in frontend
if not exist "frontend\node_modules" (
    echo ERROR: Frontend dependencies not found!
    echo Please install them first: cd frontend && npm install
    pause
    exit /b 1
)

REM Start Certificate Authority in a new window (use venv's python.exe)
echo Starting Certificate Authority (Port 5000)...
start "Certificate Authority - Port 5000" cmd /k "cd /d "%BASE_DIR%CertificateAuthority" && "%BASE_DIR%.venv\Scripts\python.exe" app.py"

REM Wait a bit for CA to initialize
timeout /t 3 /nobreak >nul

REM Start ResourceA in a new window (use venv's python.exe)
echo Starting ResourceA (Port 5001)...
start "ResourceA - Port 5001" cmd /k "cd /d "%BASE_DIR%ResourceA" && "%BASE_DIR%.venv\Scripts\python.exe" resourcea.py"

REM Wait a bit for ResourceA to initialize
timeout /t 2 /nobreak >nul

REM Start Frontend in a new window
echo Starting Frontend (Port 5173)...
start "Frontend - Port 5173" cmd /k "cd /d "%BASE_DIR%frontend" && npm run dev"

echo.
echo ============================================================
echo All servers started successfully!
echo ============================================================
echo.
echo Services running:
echo   - Certificate Authority: http://localhost:5000
echo   - ResourceA:             http://localhost:5001
echo   - Frontend:              http://localhost:5173
echo.
echo Three new command prompt windows have been opened.
echo To stop the servers, close each window or press Ctrl+C in each.
echo.
echo ============================================================
pause

