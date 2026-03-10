from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from accounts.models import HospitalProfile, PatientProfile
from .models import Doctor, DoctorAvailability
from records.models import Record
from django.contrib import messages


def get_hospital_for_user(user):
    return getattr(user, 'hospital_profile', None)


@login_required
def dashboard(request):
    hp = get_hospital_for_user(request.user)
    if not hp:
        messages.error(request, 'Not a hospital user')
        return redirect('accounts:hospital_login')
    doctors = hp.doctors.all()
    return render(request, 'hospital_dashboard.html', {'hospital': hp, 'doctors': doctors})


@login_required
def doctor_list(request):
    hp = get_hospital_for_user(request.user)
    if not hp:
        messages.error(request, 'Not a hospital user')
        return redirect('accounts:hospital_login')
    doctors = hp.doctors.all()
    return render(request, 'doctor_list.html', {'doctors': doctors})


@login_required
def add_doctor(request):
    """Add a new doctor to the hospital."""
    hp = get_hospital_for_user(request.user)
    if not hp:
        messages.error(request, 'Not a hospital user')
        return redirect('accounts:hospital_login')
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        spec = request.POST.get('specialization', '').strip()
        license_number = request.POST.get('license_number', '').strip()
        
        # Validate doctor name
        if not name:
            messages.error(request, 'Doctor name is required')
            return render(request, 'add_doctor.html', {
                'form_data': request.POST
            })
        
        # Validate license number
        if not license_number:
            messages.error(request, 'License number is required')
            return render(request, 'add_doctor.html', {
                'form_data': request.POST
            })
        
        # Check if license number already exists
        if Doctor.objects.filter(license_number=license_number).exists():
            messages.error(request, 'Doctor with this license number already exists')
            return render(request, 'add_doctor.html', {
                'form_data': request.POST
            })
        
        # Create doctor with all fields
        try:
            doctor = Doctor.objects.create(
                hospital=hp,
                name=name,
                specialization=spec,
                license_number=license_number
            )
            messages.success(request, f'Doctor {name} added successfully')
            return redirect('hospital:dashboard')
        except Exception as e:
            messages.error(request, f'Error adding doctor: {str(e)}')
            return render(request, 'add_doctor.html', {
                'form_data': request.POST
            })
    
    # GET request - render the form
    return render(request, 'add_doctor.html')
