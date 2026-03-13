@echo off
echo Setting up Clinic Management System...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

REM Install requirements
echo Installing Python packages...
pip install -r requirements.txt

REM Check if installation was successful
if errorlevel 1 (
    echo ERROR: Failed to install requirements.
    pause
    exit /b 1
)

REM Run migrations
echo Running database migrations...
python manage.py migrate

REM Check if migrations were successful
if errorlevel 1 (
    echo ERROR: Failed to run migrations.
    pause
    exit /b 1
)

REM Check if superuser exists, create if not
echo Checking for superuser...
python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); print('Superuser exists' if User.objects.filter(is_superuser=True).exists() else 'No superuser found')"

REM Create superuser if it doesn't exist
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(is_superuser=True).exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('Superuser created: admin / admin123')
else:
    print('Superuser already exists')
"

REM Update admin role to 'admin' and reset password if it exists
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
admin_user = User.objects.filter(username='admin').first()
if admin_user:
    admin_user.role = 'admin'
    admin_user.set_password('admin123')
    admin_user.save()
    print('Admin role updated to admin and password reset')
else:
    print('Admin user not found')
"

echo.
echo Setup completed successfully!
echo.
echo Superuser credentials (if created):
echo Username: admin
echo Password: admin123
echo.
echo You can now run 'run_server.bat' to start the development server.
echo.
pause