from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import HospitalProfile


class Command(BaseCommand):
    help = 'Create multiple hospital accounts'

    def handle(self, *args, **options):
        hospitals_data = [
            {
                'username': 'siva_admin',
                'password': 'siva123',
                'name': 'Siva Medical Hospital',
                'email': 'admin@sivamedical.com',
                'address': '456 Care Avenue, Medical Zone',
                'city': 'Bangalore',
                'state': 'KA',
                'postal_code': '560001',
                'phone': '+91-80-2555-0200',
                'website': 'https://www.sivamedical.com',
                'license_number': 'LIC-KA-2024-001',
                'total_beds': 180,
            },
            {
                'username': 'kmc_admin',
                'password': 'kmc123',
                'name': 'KMC (Kasturba Medical College)',
                'email': 'admin@kmc.edu',
                'address': '789 Education Road, Health District',
                'city': 'Mangalore',
                'state': 'KA',
                'postal_code': '575001',
                'phone': '+91-824-2555-0300',
                'website': 'https://www.kmc.edu',
                'license_number': 'LIC-KA-2024-002',
                'total_beds': 350,
            },
            {
                'username': 'cauvery_admin',
                'password': 'cauvery123',
                'name': 'Cauvery Hospital',
                'email': 'admin@cauveryhospital.com',
                'address': '321 River Road, Healthcare Park',
                'city': 'Mysore',
                'state': 'KA',
                'postal_code': '570001',
                'phone': '+91-821-2555-0400',
                'website': 'https://www.cauveryhospital.com',
                'license_number': 'LIC-KA-2024-003',
                'total_beds': 220,
            },
            {
                'username': 'agarwal_admin',
                'password': 'agarwal123',
                'name': "Agarwal's Medical Center",
                'email': 'admin@agarwalmedical.com',
                'address': '654 General Street, Medical Complex',
                'city': 'Delhi',
                'state': 'DL',
                'postal_code': '110001',
                'phone': '+91-11-4555-0500',
                'website': 'https://www.agarwalmedical.com',
                'license_number': 'LIC-DL-2024-001',
                'total_beds': 300,
            },
        ]

        created_count = 0
        updated_count = 0
        hospital_credentials = {}

        for hospital_data in hospitals_data:
            username = hospital_data['username']
            password = hospital_data['password']
            hospital_name = hospital_data['name']
            first_name = hospital_name.split()[0]
            last_name = ' '.join(hospital_name.split()[1:])

            # Create or get user
            user, user_created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': hospital_data['email'],
                    'first_name': first_name,
                    'last_name': last_name,
                }
            )

            if user_created:
                user.set_password(password)
                user.save()

            # Store credentials for later display
            hospital_credentials[hospital_name] = {
                'username': username,
                'password': password
            }

            # Create or update hospital profile
            profile_data = {k: v for k, v in hospital_data.items() if k not in ['username', 'password']}
            hospital_profile, created = HospitalProfile.objects.get_or_create(
                user=user,
                defaults=profile_data
            )

            if created:
                created_count += 1
                status = 'CREATED'
            else:
                updated_count += 1
                status = 'EXISTS'

            self.stdout.write(
                self.style.SUCCESS(f'✓ [{status}] {hospital_name}')
            )

        # Display summary
        self.stdout.write('\n' + '='*70)
        self.stdout.write(self.style.SUCCESS('HOSPITAL ACCOUNTS SUMMARY'))
        self.stdout.write('='*70)
        
        for hospital in HospitalProfile.objects.filter(user__username__in=[h['username'] for h in hospitals_data]):
            user = hospital.user
            creds = hospital_credentials.get(hospital.name, {})
            self.stdout.write(f'\nHospital: {hospital.name}')
            self.stdout.write(f'  Login ID: {user.username}')
            self.stdout.write(f'  Password: {creds.get("password", "N/A")}')
            self.stdout.write(f'  City: {hospital.city}')
            self.stdout.write(f'  Beds: {hospital.total_beds}')
            self.stdout.write(f'  License: {hospital.license_number}')

        self.stdout.write('\n' + '='*70)
        self.stdout.write(
            self.style.SUCCESS(
                f'Total: {created_count} created, {updated_count} already exist'
            )
        )
        self.stdout.write('='*70 + '\n')
