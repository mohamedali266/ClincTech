@echo off
echo Starting Clinic Management System Development Server...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

REM Check if virtual environment exists and activate it
if exist venv\Scripts\activate.bat (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo No virtual environment found. Running with system Python...
)

REM Check if Django is installed
python -c "import django" >nul 2>&1
if errorlevel 1 (
    echo ERROR: Django is not installed. Please run setup.bat first.
    pause
    exit /b 1
)

REM Run Django development server in background and open browser
echo Starting Django development server...
echo.
echo Server will be available at: http://127.0.0.1:8000/
echo Admin panel: http://127.0.0.1:8000/admin/
echo.
echo Opening browser automatically...
echo Press Ctrl+C to stop the server.
echo.

REM Open browser after a short delay to allow server to start
start /B python manage.py runserver
timeout /t 3 /nobreak >nul
start http://127.0.0.1:8000/

REM Wait for server to run
pause

REM Deactivate virtual environment if it was activated
if exist venv\Scripts\deactivate.bat (
    call venv\Scripts\deactivate.bat
)