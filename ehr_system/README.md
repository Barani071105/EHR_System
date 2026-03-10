# Web-Based Electronic Health Record (EHR) System

Full-stack Django + MySQL application for managing electronic health records with role-based access.

## Features

- **Patient Login**: View own medical records, prescriptions, and medical reports
- **Hospital Login**: Manage doctors and add/edit patient records
- **Doctor Management**: Hospitals can add doctors with specializations
- **Medical Records**: Immutable record-keeping (no edit/delete of past records)
- **File Uploads**: Support for medical reports (scans, ECGs, X-rays)
- **Doctor Availability**: Track doctor availability by day and time slot
- **Cross-Hospital Access**: Doctors can view patient records from other hospitals (read-only)
- **Role-Based Access Control**: Patients, hospitals, and admin-level permissions

## Project Structure

```
ehr_system/
├── manage.py                      # Django management script
├── ehr_system/
│   ├── settings.py                # Django settings (MySQL config)
│   ├── urls.py                    # Root URL routing
│   └── wsgi.py                    # WSGI application
├── accounts/                      # Authentication & user profiles
│   ├── models.py                  # PatientProfile, HospitalProfile
│   ├── views.py                   # Login views
│   ├── urls.py
│   ├── admin.py
│   └── templates/
│       ├── user_login.html
│       └── hospital_login.html
├── hospital/                      # Hospital & doctor management
│   ├── models.py                  # Doctor, DoctorAvailability
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── templates/
│       ├── hospital_dashboard.html
│       ├── doctor_list.html
│       └── add_doctor.html
├── records/                       # Medical records & reports
│   ├── models.py                  # Record, Report
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── templates/
│       ├── view_records.html
│       └── add_record.html
├── media/                         # Uploaded medical reports
│   └── reports/
├── templates/
│   └── base.html
├── requirements.txt
└── ehr_schema.sql                 # MySQL schema
```

## Setup Instructions

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 2. MySQL Setup

Create the database and user:

```bash
mysql -u root -p

CREATE USER 'ehr_user'@'localhost' IDENTIFIED BY 'ehr_password';
GRANT ALL PRIVILEGES ON ehr_db.* TO 'ehr_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

Load the schema:

```bash
mysql -u ehr_user -p ehr_db < ehr_schema.sql
```

### 3. Configure Django settings.py

Update `ehr_system/settings.py` with your MySQL credentials:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'ehr_db',
        'USER': 'ehr_user',
        'PASSWORD': 'ehr_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### 4. Run Django migrations

```bash
python manage.py migrate
```

### 5. Create superuser (admin account)

```bash
python manage.py createsuperuser
```

### 6. Create test data

You can use the Django shell to create test patients and hospitals:

```bash
python manage.py shell

from django.contrib.auth.models import User
from accounts.models import PatientProfile, HospitalProfile
from hospital.models import Doctor, DoctorAvailability

# Create a patient
patient_user = User.objects.create_user(username='john_patient', password='pass123')
PatientProfile.objects.create(user=patient_user, phone='123456789')

# Create a hospital
hospital_user = User.objects.create_user(username='hospital1', password='pass123')
hospital = HospitalProfile.objects.create(user=hospital_user, name='Central Hospital')

# Add a doctor
doctor = Doctor.objects.create(hospital=hospital, name='Dr. Smith', specialization='Cardiology')

# Add doctor availability (e.g., Monday 9:00-17:00)
from datetime import time
DoctorAvailability.objects.create(doctor=doctor, day_of_week=0, start_time=time(9,0), end_time=time(17,0))

exit()
```

### 7. Run the development server

```bash
python manage.py runserver
```

Visit `http://localhost:8000/accounts/login/` to start.

## Usage

### Patient Flow

1. Login with patient credentials
2. View your medical records
3. See disease descriptions, diagnoses, prescriptions
4. Download uploaded medical reports

### Hospital Flow

1. Login with hospital credentials
2. Add doctors via the dashboard
3. Add medical records for patients (specify patient by username)
4. Select a doctor from your hospital's list
5. Specify disease, diagnosis date, prescription, and upload files
6. Records are immutable (doctors cannot modify past records)

## Security & Access Control

- **Patient Access**: Can only view their own records
- **Hospital Access**: Can add records but cannot delete/modify them
- **Cross-Hospital View**: Doctors from other hospitals can view records (read-only)
- **Admin**: Full access via Django admin panel

## Database Schema Overview

- **auth_user**: Django's user model (parent for Patient and Hospital profiles)
- **accounts_patientprofile**: Patient profile with DOB, phone
- **accounts_hospitalprofile**: Hospital profile with name, address
- **hospital_doctor**: Doctors linked to a hospital
- **hospital_doctoravailability**: Doctor's available time slots
- **records_record**: Medical record with immutable fields
- **records_report**: Uploaded medical report files

## Technology Stack

- **Backend**: Django 4.0+
- **Database**: MySQL 8.0+
- **Python**: 3.8+
- **ORM**: Django ORM
- **File Storage**: Local (configurable for cloud)

## Important Notes

1. **Immutable Records**: Once a medical record is created, it cannot be edited or deleted. New records are always added separately.
2. **File Uploads**: Place uploaded files in the `media/reports/` directory. In production, configure cloud storage.
3. **Admin Panel**: Access at `/admin/` to manage users, hospitals, doctors, and records directly.
4. **Security**: Change `SECRET_KEY` in settings.py before deployment.

## Development Notes

- For development, `DEBUG = True` in settings.py allows template auto-reload
- Use Django admin to test and manage data quickly
- CSRF protection is enabled by default
- Static files are collected at `/static/` when `DEBUG = False`

## Future Enhancements

- Email notifications for new records
- API endpoints for mobile clients
- Appointment scheduling system
- Patient search filters by date range
- Analytics dashboards
- Two-factor authentication
- HIPAA compliance audit logging
