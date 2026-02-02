@echo off
REM Startup script for Spike Dashboard with FastAPI webhook receiver
REM This starts both the FastAPI backend and Streamlit frontend

echo ========================================
echo Starting Spike Dashboard
echo ========================================
echo.

REM Check if virtual environment is activated
IF NOT DEFINED VIRTUAL_ENV (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
)

echo.
echo [1/2] Starting FastAPI webhook receiver on port 8000...
start "FastAPI Backend" cmd /k "python api.py"

timeout /t 3 /nobreak > nul

echo.
echo [2/2] Starting Streamlit dashboard on port 8501...
start "Streamlit Dashboard" cmd /k "streamlit run app_with_api.py"

echo.
echo ========================================
echo Dashboard Started!
echo ========================================
echo.
echo FastAPI Docs:   http://localhost:8000/docs
echo Streamlit UI:   http://localhost:8501
echo.
echo Webhook URL:    http://localhost:8000/webhook/spike
echo.
echo Press Ctrl+C in each window to stop
echo ========================================
