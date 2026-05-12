# Faculty Deanery Communication & Workflow Management System

A production-ready, enterprise-grade Django application for digitizing and centralizing all official communications and administrative workflows for a Faculty of Engineering.

## Features

- **Role-Based Dashboards** - Tailored views for Dean, Deputy Dean, Assistant Dean, HODs, Faculty Officers, and Admin Staff
- **Memo & Circular Management** - Create, send, and acknowledge official memos with priority levels
- **Workflow Approval System** - Multi-level approval chain (HOD → Assistant Dean → Deputy Dean → Dean)
- **Internal Messaging** - Threaded conversations with file attachments and read receipts
- **Document Repository** - Centralized file management with permissions and download tracking
- **Meeting Management** - Schedule meetings, track attendance, upload minutes
- **Task Assignment** - Assign tasks with deadlines, progress tracking, and comments
- **Notification System** - Real-time in-app notifications with email alerts
- **Reports & Analytics** - Visual charts and statistics for faculty activities
- **Audit Trail** - Complete activity logging with IP tracking
- **Dark Mode** - Toggle between light and dark themes

## Quick Start

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
# Clone or navigate to project directory
cd deaneryPaperless

# Create virtual environment
python -m venv myenv
myenv\Scripts\activate  # Windows
source myenv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env .env.local  # Edit as needed

# Run migrations
python manage.py migrate

# Seed demo data
python manage.py seed_data

# Start development server
python manage.py runserver
```

Visit: http://127.0.0.1:8000/

## Demo Credentials

| Role | Username | Password |
|------|----------|----------|
| Super Admin | admin | admin123 |
| Dean | dean | admin123 |
| Deputy Dean | deputy | admin123 |
| Assistant Dean | assistant | admin123 |
| Faculty Officer | officer | admin123 |
| HOD (Civil Eng) | hod1 | admin123 |
| HOD (Electrical) | hod2 | admin123 |
| HOD (Mechanical) | hod3 | admin123 |
| HOD (Computer Sci) | hod4 | admin123 |
| HOD (Chemical) | hod5 | admin123 |

## Project Structure

```
deaneryPaperless/
├── DjangoApp/              # Main project configuration
│   ├── settings.py         # Django settings
│   ├── urls.py             # Root URL configuration
│   └── wsgi.py
├── accounts/               # User management & authentication
├── departments/            # Department management
├── communications/         # Internal messaging system
├── memos/                  # Memo & circular management
├── documents/              # Document repository
├── workflows/              # Approval workflow system
├── meetings/               # Meeting management
├── tasks/                  # Task assignment & tracking
├── notifications/          # Notification system
├── reports/                # Analytics & reporting
├── audit/                  # Audit trail & activity logs
├── dashboard/              # Role-based dashboards
├── templates/              # HTML templates
├── static/                 # CSS, JS, images
├── media/                  # User-uploaded files
├── requirements.txt
└── .env                    # Environment configuration
```

## User Roles & Permissions

| Role | Key Capabilities |
|------|-----------------|
| Super Admin | Full system access, user management, settings |
| Dean | Approve workflows, send memos, schedule meetings, view all analytics |
| Deputy Dean | Second-level workflow review, faculty oversight |
| Assistant Dean | First-level workflow review, department coordination |
| Faculty Officer | Upload documents, assist communications |
| HOD | Submit requests, respond to memos, manage department tasks |
| Admin Staff | Limited departmental access |

## Approval Workflow

```
HOD Submission → Assistant Dean Review → Deputy Dean Review → Dean Final Approval
```

Each step can: **Approve** | **Return for Correction** | **Reject**

## Technology Stack

- **Backend**: Django 6.0.5 (Python 3.12)
- **Database**: SQLite (development) / PostgreSQL (production)
- **Frontend**: Bootstrap 5.3 + Bootstrap Icons
- **Forms**: django-crispy-forms + crispy-bootstrap5
- **Charts**: Chart.js
- **File Handling**: Pillow, openpyxl, reportlab
- **Authentication**: Django built-in auth system

## Production Deployment

### Environment Variables (.env)
```
SECRET_KEY=your-production-secret-key
DEBUG=False
ALLOWED_HOSTS=your-domain.com
DATABASE_URL=postgres://user:pass@host:5432/dbname
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your@email.com
EMAIL_HOST_PASSWORD=your-app-password
```

### With Gunicorn + Nginx

```bash
# Install Gunicorn
pip install gunicorn

# Collect static files
python manage.py collectstatic

# Run with Gunicorn
gunicorn DjangoApp.wsgi:application --workers 4 --bind 0.0.0.0:8000

# Nginx configuration
# See deployment/nginx.conf for sample configuration
```

## Security Features

- CSRF protection on all forms
- XSS prevention via Django template escaping
- Role-based access control on all views
- Session security with 8-hour timeout
- Activity logging and IP tracking
- Secure file upload validation
- HSTS, X-Frame-Options, Content-Type-Options (production)

## License

Faculty of Engineering Internal Use Only
