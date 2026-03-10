from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import HospitalProfile


class Command(BaseCommand):
    help = 'Create default hospital account for testing'

    def handle(self, *args, **options):
        # Check if hospital user already exists
        if User.objects.filter(username='hospital_admin').exists():
            self.stdout.write(self.style.WARNING('Hospital account already exists!'))
            hospital_user = User.objects.get(username='hospital_admin')
        else:
            # Create hospital user
            hospital_user = User.objects.create_user(
                username='hospital_admin',
                email='admin@hospital.com',
                password='hospital123',
                first_name='St.',
                last_name='Mary Hospital'
            )
            self.stdout.write(self.style.SUCCESS('✓ Hospital user created'))

        # Create or update hospital profile
        hospital_profile, created = HospitalProfile.objects.get_or_create(
            user=hospital_user,
            defaults={
                'name': 'St. Mary Medical Center',
                'address': '123 Health Street, Medical Plaza',
                'city': 'New York',
                'state': 'NY',
                'postal_code': '10001',
                'country': 'USA',
                'phone': '+1-212-555-0100',
                'email': 'info@stmary.com',
                'website': 'https://www.stmary.com',
                'license_number': 'LIC-NY-2024-001',
                'total_beds': 250,
                'is_active': True,
            }
        )

        if created:
            self.stdout.write(self.style.SUCCESS('✓ Hospital profile created'))
        else:
            self.stdout.write(self.style.WARNING('Hospital profile already exists (updated)'))

        # Display login credentials
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS('HOSPITAL ACCOUNT CREATED'))
        self.stdout.write('='*60)
        self.stdout.write(f'Hospital Name: {hospital_profile.name}')
        self.stdout.write(f'Login ID (Username): hospital_admin')
        self.stdout.write(f'Password: hospital123')
        self.stdout.write(f'Email: {hospital_user.email}')
        self.stdout.write(f'Hospital ID: {hospital_profile.id}')
        self.stdout.write(f'License: {hospital_profile.license_number}')
        self.stdout.write(f'Total Beds: {hospital_profile.total_beds}')
        self.stdout.write(f'City: {hospital_profile.city}')
        self.stdout.write('='*60 + '\n')
