@echo off
REM Startup script for AI Inventory Management Service on Windows

echo.
echo ====================================================
echo  AI Inventory Management Service
echo ====================================================
echo.

REM Check if venv exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install/update dependencies
echo.
echo Installing dependencies...
pip install -q -r requirements.txt

echo.
echo ====================================================
echo Starting service on http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo ====================================================
echo.

REM Start the service
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

pause
