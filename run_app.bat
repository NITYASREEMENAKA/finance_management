@echo off
echo Starting AI Personal Finance Advisor...
echo =======================================

IF NOT EXIST "venv" (
    echo [ERROR] Virtual environment 'venv' not found.
    echo Please ensure dependencies are installed via requirements.txt first.
    pause
    exit /b 1
)

echo [1/3] Starting backend Flask server...
start "Flask Backend" cmd /c "venv\Scripts\activate && python backend\app.py"

echo [2/3] Waiting for backend to initialize...
timeout /t 4 /nobreak >nul

echo [3/3] Opening Dashboard in your default browser...
start "" "frontend\index.html"

echo.
echo Application is running!
echo Backend is accessible at http://127.0.0.1:5000
echo Keep the Flask command window open to maintain connectivity.
pause
