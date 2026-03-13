# Django Clinic Management - Render Deployment Guide

This guide provides step-by-step instructions for deploying the Clinic Management Django application to Render.

---

## 1. Project Structure

```
ClincTech/
├── accounts/                 # User authentication app
├── appointments/            # Appointments management
├── patients/                # Patient records
├── records/                 # Medical records
├── payments/                # Payment/invoicing
├── reports/                 # Reports generation
├── clinic_settings/         # Clinic configuration
├── licensing/               # License management
├── clinic_management/       # Django project settings
│   ├── settings.py         # Project settings
│   ├── urls.py             # URL routing
│   └── wsgi.py             # WSGI application
├── static/                  # Static files (CSS, JS, images)
├── media/                   # User-uploaded files
├── templates/               # HTML templates
├── locale/                  # Translation files
├── manage.py               # Django management script
├── requirements.txt        # Python dependencies
├── Procfile                # Render process types
├── build.sh                # Build script for deployment
└── .env.example            # Environment variables template
```

---

## 2. Files Created/Modified for Deployment

### requirements.txt
Contains all Python dependencies including:
- `gunicorn` - Production WSGI server
- `psycopg2-binary` - PostgreSQL database adapter
- `whitenoise` - Static file serving
- `python-decouple` - Environment variable management

### clinic_management/settings.py
Updated for production:
- Environment variable support via `python-decouple`
- PostgreSQL database configuration
- WhiteNoise for static file compression
- Configurable DEBUG and ALLOWED_HOSTS

### Procfile
```
web: gunicorn clinic_management.wsgi:application --bind 0.0.0.0:$PORT
```

### build.sh
Automates:
- Installing dependencies
- Collecting static files
- Running database migrations

---

## 3. Deployment Steps

### Step 1: Prepare Your GitHub Repository

1. **Add files to Git:**
   ```bash
   git add .
   git commit -m "Prepare for Render deployment"
   ```

2. **Push to GitHub:**
   ```bash
   git push origin main
   ```

### Step 2: Create a Render Account

1. Go to [render.com](https://render.com)
2. Sign up with your GitHub account
3. Authorize Render to access your repositories

### Step 3: Create a PostgreSQL Database

1. In Render dashboard, click **New** → **PostgreSQL**
2. Configure:
   - **Name**: `clinic-db` (or your preferred name)
   - **Database**: `clinic_db`
   - **User**: `postgres` (default)
   - **Plan**: Free tier is sufficient for testing
3. Click **Create Database**
4. **Important**: Copy the "Internal Database URL" (not the public one)

### Step 4: Create a Web Service

1. In Render dashboard, click **New** → **Web Service**
2. Configure:
   - **GitHub**: Select your repository
   - **Branch**: `main` (or your deployment branch)
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn clinic_management.wsgi:application --bind 0.0.0.0:$PORT`
3. Click **Advanced**
4. Add the following **Environment Variables**:

| Key | Value |
|-----|-------|
| `SECRET_KEY` | Generate a secure key (see below) |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | Your Render domain (e.g., `clinic-app.onrender.com`) |
| `DATABASE_NAME` | `clinic_db` |
| `DATABASE_USER` | `postgres` |
| `DATABASE_PASSWORD` | [From PostgreSQL connection string] |
| `DATABASE_HOST` | [From PostgreSQL internal URL] |
| `DATABASE_PORT` | `5432` |
| `LICENSE_SECRET` | `ClinicTech-Secret-Key-2024-Licensing-System` |

5. Click **Create Web Service**

### Step 5: Generate a Secret Key

Generate a new Django secret key:
```python
# Run this in Python
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
```

Or use this command:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## 4. Build and Start Commands

### Build Command
```bash
pip install -r requirements.txt
```

### Start Command
```bash
gunicorn clinic_management.wsgi:application --bind 0.0.0.0:$PORT
```

### Alternative: Using build.sh
If you prefer automatic static file collection during build:
```bash
./build.sh
```

---

## 5. Database Migration

After deployment, you need to run migrations. You can:

**Option A: Via Render Shell**
1. In Render dashboard, go to your web service
2. Click **Shell**
3. Run:
   ```bash
   python manage.py migrate
   ```

**Option B: Automatic (via build.sh)**
The build.sh script already includes migration running.

---

## 6. Troubleshooting

### Static Files Not Loading
1. Check that `STATIC_ROOT` is set correctly
2. Ensure WhiteNoise is in MIDDLEWARE
3. Run `python manage.py collectstatic` manually in shell

### Database Connection Error
1. Verify DATABASE_* environment variables are correct
2. Ensure PostgreSQL is fully provisioned (not suspended)
3. Check that psycopg2-binary is in requirements.txt

### 500 Error on First Visit
1. Set DEBUG to `True` temporarily to see error details
2. Check that all required environment variables are set
3. Verify migrations have been run

### Allowed Hosts Error
Add your Render domain to ALLOWED_HOSTS:
```
ALLOWED_HOSTS=your-app.onrender.com,localhost
```

---

## 7. Important Notes

### Security
- Never commit `.env` files to GitHub
- Keep `DEBUG=False` in production
- Use strong, unique SECRET_KEY

### Static Files
- Static files are automatically served by WhiteNoise
- No need for separate static file hosting (like AWS S3)

### Media Files
- For production media file storage, consider using AWS S3 or Cloudflare R2
- Update MEDIA_ROOT and MEDIA_URL accordingly

### Database
- SQLite is NOT suitable for production
- PostgreSQL on Render is recommended (free tier available)
- Make sure to back up your database regularly

---

## 8. Optional: Using SQLite for Testing

If you want to test without PostgreSQL initially, you can keep SQLite:

1. In environment variables, remove DATABASE_* variables
2. The app will use SQLite (db.sqlite3) by default
3. **Note**: This is NOT recommended for production!

---

## 9. Quick Reference

| Item | Value |
|------|-------|
| Project Name | clinic_management |
| WSGI Module | clinic_management.wsgi:application |
| Django Admin | /admin/ |
| Static URL | /static/ |
| Media URL | /media/ |

---

## Support

If you encounter issues:
1. Check Render logs in the dashboard
2. Verify all environment variables are set
3. Ensure database is accessible from the web service
