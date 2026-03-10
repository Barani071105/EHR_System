# EHR System - Quick Start Guide (PostgreSQL)

## 🚀 5-Minute Quick Start

### Step 1: Setup Database (2 minutes)
```bash
# Create PostgreSQL database and user
psql -U postgres

# In PostgreSQL shell:
CREATE DATABASE ehr_system;
CREATE USER ehr_app WITH PASSWORD 'your_password';
ALTER ROLE ehr_app SET client_encoding TO 'utf8';
ALTER ROLE ehr_app SET default_transaction_isolation TO 'read committed';
GRANT ALL PRIVILEGES ON DATABASE ehr_system TO ehr_app;
\q
```

### Step 2: Configure Environment (1 minute)
```bash
# Update .env file with your PostgreSQL credentials
DB_ENGINE=django.db.backends.postgresql
DB_NAME=ehr_system
DB_USER=ehr_app
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

### Step 3: Install & Migrate (2 minutes)
```bash
# Install dependencies
pip install -r requirements.txt

# Load PostgreSQL schema
psql -U ehr_app -d ehr_system -f ehr_schema.sql

# Run Django migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

### Step 4: Run Server
```bash
python manage.py runserver
```

**Now access:** http://localhost:8000 ✅

---

## 📚 Project Structure

```
ehr_system/
├── ehr_system/                 # Main project folder
│   ├── settings.py            # ✅ PostgreSQL configured + env vars
│   ├── urls.py                # ✅ API endpoints included
│   ├── db_utils.py            # ✅ Database utilities & connection pooling
│   └── wsgi.py
│
├── accounts/                   # User authentication
│   ├── models.py              # ✅ UUID + timestamps + enhanced fields
│   ├── views.py               # ✅ Error handling & transactions
│   ├── serializers.py         # ✅ REST API serializers
│   └── api_urls.py            # ✅ API endpoints
│   └── api_views.py           # ✅ REST API views
│
├── hospital/                   # Hospital management
│   ├── models.py              # ✅ Doctor & availability with UUID
│   ├── serializers.py         # ✅ DRF serializers
│   └── api_views.py           # ✅ REST API views
│
├── records/                    # Medical records
│   ├── models.py              # ✅ Records & reports with UUID + relationships
│   ├── views.py               # ✅ Enhanced views + REST API
│   ├── serializers.py         # ✅ DRF serializers
│   └── api_urls.py            # ✅ API endpoints
│
├── ehr_schema.sql             # ✅ PostgreSQL schema with all tables
└── POSTGRES_MIGRATION_GUIDE.md # ✅ Complete migration documentation
```

---

## 🔑 Key Features Implemented

### Database
- ✅ **PostgreSQL** - Enterprise-grade database
- ✅ **UUID Primary Keys** - Better than auto-increment
- ✅ **Timestamps** - created_at & updated_at on all models
- ✅ **Connection Pooling** - Optimized performance
- ✅ **Parameterized Queries** - SQL injection protection
- ✅ **Foreign Key Constraints** - Data integrity

### Models
- ✅ **PatientProfile** - UUID, blood_type, allergies, emergency_contact
- ✅ **HospitalProfile** - UUID, license_number, address fields, statistics
- ✅ **Doctor** - UUID, specialization, license, years_experience, bio
- ✅ **DoctorAvailability** - UUID, day_of_week, time slots
- ✅ **Record** - UUID, severity levels, confidentiality flag
- ✅ **Report** - UUID, report_type, file management, verification

### API Endpoints
- ✅ **Patient Management** - Register, list, get, update, delete
- ✅ **Hospital Management** - List, create, update, get statistics
- ✅ **Doctor Management** - Add, list, manage availability
- ✅ **Records Management** - Create, search, filter by severity
- ✅ **Reports** - Upload, verify, manage attachments

### Security
- ✅ **Password Hashing** - PBKDF2 + Bcrypt support
- ✅ **Permissions** - Role-based access control (patient, hospital, admin)
- ✅ **Parameterized Queries** - All queries are safe
- ✅ **Transaction Support** - Atomic operations with rollback

---

## 🔗 API Usage Examples

### Register as Patient
```bash
curl -X POST http://localhost:8000/api/v1/auth/patients/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "patient@example.com",
    "password": "secure_password",
    "first_name": "John",
    "last_name": "Doe",
    "phone": "555-0101",
    "blood_type": "O+"
  }'
```

### Create Doctor
```bash
curl -X POST http://localhost:8000/api/v1/hospital/doctors/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "hospital": "hospital-uuid",
    "name": "Dr. Smith",
    "specialization": "Cardiology",
    "license_number": "MD123456",
    "years_experience": 10
  }'
```

### Create Medical Record
```bash
curl -X POST http://localhost:8000/api/v1/records/records/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "patient": "patient-uuid",
    "hospital": "hospital-uuid",
    "doctor": "doctor-uuid",
    "disease_name": "Hypertension",
    "disease_description": "High blood pressure diagnosis",
    "diagnosis_date": "2024-02-23",
    "severity": "medium",
    "prescription": "Take medication daily"
  }'
```

### Upload Report
```bash
curl -X POST http://localhost:8000/api/v1/records/reports/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "record=record-uuid" \
  -F "report_type=lab" \
  -F "file=@lab_report.pdf"
```

### List Patient Records
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  'http://localhost:8000/api/v1/records/records/?patient=patient-uuid'
```

### Get Hospital Statistics
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  'http://localhost:8000/api/v1/auth/hospitals/hospital-uuid/statistics/'
```

---

## 🧪 Testing the System

### Web Interface Tests
1. **Home Page**: http://localhost:8000/
2. **Admin Panel**: http://localhost:8000/admin/
3. **Patient Login**: http://localhost:8000/accounts/patient-login/
4. **Hospital Login**: http://localhost:8000/accounts/hospital-login/
5. **View Records**: http://localhost:8000/records/view-records/
6. **Add Record**: http://localhost:8000/records/add-record/

### API Documentation
- **Swagger UI**: http://localhost:8000/api/docs/
- **Browsable API**: http://localhost:8000/api/v1/auth/patients/

### Database Health Check
```bash
python manage.py dbshell

# In PostgreSQL:
SELECT count(*) FROM accounts_patientprofile;
SELECT count(*) FROM hospital_doctor;
SELECT count(*) FROM records_record;
SELECT * FROM patient_summary_view LIMIT 5;
```

---

## 📊 Database Stats After Setup

Expected table sizes (empty database):
- `auth_user` - Django's user table
- `accounts_patientprofile` - Patient profiles
- `accounts_hospitalprofile` - Hospital profiles
- `hospital_doctor` - Doctor records
- `hospital_doctoravailability` - Doctor schedules
- `records_record` - Medical records
- `records_report` - Medical reports
- `audit_log` - Activity log

Views created:
- `patient_summary_view` - Patient aggregates
- `hospital_activity_view` - Hospital statistics
- `record_summary_view` - Record details with names

---

## 🔧 Common Commands

```bash
# Create superuser
python manage.py createsuperuser

# Load sample data
python manage.py create_demo_data

# Create new migration
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Check migrations
python manage.py showmigrations

# Run tests
python manage.py test

# Backup database
pg_dump -U ehr_app -d ehr_system > backup.dump

# Restore database
pg_restore -U ehr_app -d ehr_system backup.dump

# Clear database (WARNING!)
python manage.py flush

# Start shell
python manage.py shell
```

---

## 🚨 Troubleshooting

### "Connection refused" Error
```bash
# Check PostgreSQL running
# Windows: Check Services > PostgreSQL
# macOS: brew services list
# Linux: sudo systemctl status postgresql

# Verify connection
psql -U ehr_app -d ehr_system
```

### "No module named 'psycopg2'"
```bash
pip install psycopg2-binary
# or
pip install psycopg2
```

### Migrations Not Applied
```bash
python manage.py migrate --run-syncdb
python manage.py migrate
```

### Static Files Not Found
```bash
python manage.py collectstatic --noinput
python manage.py runserver
```

---

## 📋 Checklist for Production

- [ ] Update `.env` with production secrets
- [ ] Set `DEBUG=False` in `.env`
- [ ] Generate strong `SECRET_KEY`
- [ ] Update `ALLOWED_HOSTS` for your domain
- [ ] Enable HTTPS (`SECURE_SSL_REDIRECT=True`)
- [ ] Use production database credentials
- [ ] Run `python manage.py collectstatic`
- [ ] Set up SSL certificate (Let's Encrypt)
- [ ] Configure backup strategy
- [ ] Enable database monitoring
- [ ] Set up error logging (Sentry)
- [ ] Run security check: `python manage.py check --deploy`

---

## 📞 Support

For detailed migration instructions, see: `POSTGRES_MIGRATION_GUIDE.md`

For API documentation, access: http://localhost:8000/api/docs/

---

**Version:** 3.0 (PostgreSQL Edition)
**Last Updated:** February 2026
