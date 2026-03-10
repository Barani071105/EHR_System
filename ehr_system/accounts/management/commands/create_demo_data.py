from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import PatientProfile, HospitalProfile
from hospital.models import Doctor, DoctorAvailability
from datetime import time


class Command(BaseCommand):
    help = 'Create demo patients, hospitals, and doctors for testing'

    def handle(self, *args, **options):
        self.stdout.write("Creating demo data...\n")

        # Create 2 Patient Users
        self.stdout.write("Creating patients...")
        patient1_user = User.objects.create_user(
            username='john_doe',
            password='patient123',
            first_name='John',
            last_name='Doe',
            email='john@example.com'
        )
        PatientProfile.objects.get_or_create(
            user=patient1_user,
            defaults={'phone': '555-0001', 'dob': '1990-05-15'}
        )
        self.stdout.write(f"  ✓ Created patient: john_doe (password: patient123)")

        patient2_user = User.objects.create_user(
            username='jane_smith',
            password='patient123',
            first_name='Jane',
            last_name='Smith',
            email='jane@example.com'
        )
        PatientProfile.objects.get_or_create(
            user=patient2_user,
            defaults={'phone': '555-0002', 'dob': '1985-03-22'}
        )
        self.stdout.write(f"  ✓ Created patient: jane_smith (password: patient123)\n")

        # Create 2 Hospitals with Doctors
        self.stdout.write("Creating hospitals and doctors...")
        
        # Hospital 1
        hospital1_user = User.objects.create_user(
            username='central_hospital',
            password='hospital123',
            email='central@hospital.com'
        )
        hospital1, _ = HospitalProfile.objects.get_or_create(
            user=hospital1_user,
            defaults={
                'name': 'Central Medical Hospital',
                'address': '123 Main St, Healthcare City'
            }
        )
        self.stdout.write(f"  ✓ Created hospital: {hospital1.name} (username: central_hospital)")

        # Add doctors to Hospital 1
        doctor1 = Doctor.objects.create(
            hospital=hospital1,
            name='Dr. Smith',
            specialization='Cardiology'
        )
        self.stdout.write(f"    ✓ Added doctor: {doctor1.name} ({doctor1.specialization})")

        # Add availability for Dr. Smith (Monday-Friday, 9AM-5PM)
        for day in range(5):  # 0-4 = Mon-Fri
            DoctorAvailability.objects.get_or_create(
                doctor=doctor1,
                day_of_week=day,
                start_time=time(9, 0),
                end_time=time(17, 0)
            )
        self.stdout.write(f"    ✓ Added availability: Monday-Friday 9:00 AM - 5:00 PM")

        doctor2 = Doctor.objects.create(
            hospital=hospital1,
            name='Dr. Johnson',
            specialization='Neurology'
        )
        self.stdout.write(f"    ✓ Added doctor: {doctor2.name} ({doctor2.specialization})")

        # Add availability for Dr. Johnson (Mon, Wed, Fri, 10AM-6PM)
        for day in [0, 2, 4]:
            DoctorAvailability.objects.get_or_create(
                doctor=doctor2,
                day_of_week=day,
                start_time=time(10, 0),
                end_time=time(18, 0)
            )
        self.stdout.write(f"    ✓ Added availability: Mon/Wed/Fri 10:00 AM - 6:00 PM\n")

        # Hospital 2
        hospital2_user = User.objects.create_user(
            username='city_hospital',
            password='hospital123',
            email='city@hospital.com'
        )
        hospital2, _ = HospitalProfile.objects.get_or_create(
            user=hospital2_user,
            defaults={
                'name': 'City General Hospital',
                'address': '456 Oak Ave, Medical Town'
            }
        )
        self.stdout.write(f"  ✓ Created hospital: {hospital2.name} (username: city_hospital)")

        doctor3 = Doctor.objects.create(
            hospital=hospital2,
            name='Dr. Williams',
            specialization='Orthopedics'
        )
        self.stdout.write(f"    ✓ Added doctor: {doctor3.name} ({doctor3.specialization})")

        for day in range(5):
            DoctorAvailability.objects.get_or_create(
                doctor=doctor3,
                day_of_week=day,
                start_time=time(8, 0),
                end_time=time(16, 0)
            )
        self.stdout.write(f"    ✓ Added availability: Monday-Friday 8:00 AM - 4:00 PM\n")

        self.stdout.write(self.style.SUCCESS("\n✅ Demo data created successfully!\n"))
        self.stdout.write("=" * 60)
        self.stdout.write("PATIENT LOGIN ACCOUNTS:")
        self.stdout.write("=" * 60)
        self.stdout.write("  Username: john_doe          | Password: patient123")
        self.stdout.write("  Username: jane_smith        | Password: patient123")
        self.stdout.write("\n" + "=" * 60)
        self.stdout.write("HOSPITAL LOGIN ACCOUNTS:")
        self.stdout.write("=" * 60)
        self.stdout.write("  Username: central_hospital  | Password: hospital123")
        self.stdout.write("    Doctors: Dr. Smith (Cardiology), Dr. Johnson (Neurology)")
        self.stdout.write("  Username: city_hospital     | Password: hospital123")
        self.stdout.write("    Doctors: Dr. Williams (Orthopedics)")
        self.stdout.write("\n" + "=" * 60)
        self.stdout.write("ADMIN ACCOUNT:")
        self.stdout.write("=" * 60)
        self.stdout.write("  Username: admin             | Password: admin123")
        self.stdout.write("=" * 60)
