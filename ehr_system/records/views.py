from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from accounts.models import PatientProfile, HospitalProfile
from hospital.models import Doctor
from .models import Record, Report
from .serializers import RecordSerializer, ReportSerializer
from django.contrib import messages
from django.db import transaction
import logging

logger = logging.getLogger(__name__)


# ==================== Traditional Views (HTML) ====================

@login_required
@require_http_methods(["GET", "POST"])
def view_records(request):
    """View medical records - patient sees their own, hospital staff search for patient"""
    try:
        # Patient users see their own records
        if hasattr(request.user, 'patient_profile'):
            patient = request.user.patient_profile
            records = patient.records.all().select_related('doctor', 'hospital')
            return render(request, 'view_records.html', {
                'patient': patient,
                'records': records
            })

        # Hospital users can search for patient records
        if hasattr(request.user, 'hospital_profile') and request.method == 'POST':
            patient_id = request.POST.get('patient_id', '').strip().upper()

            try:
                patient = PatientProfile.objects.get(patient_id=patient_id)
                records = patient.records.all().select_related('doctor', 'hospital')

                return render(request, 'view_records.html', {
                    'patient': patient,
                    'records': records
                })

            except PatientProfile.DoesNotExist:
                messages.error(request, f'Patient ID {patient_id} not found.')
                return render(request, 'view_records.html', {'error': 'Patient ID not found'})
    except Exception as e:
        logger.error(f"Error viewing records: {str(e)}")
        messages.error(request, 'An error occurred while fetching records.')
    
    return render(request, 'view_records.html')


@login_required
@require_http_methods(["GET", "POST"])
def patient_records_for_hospital(request):
    """Hospital user lookup patient and view records (read-only)"""
    try:
        hp = getattr(request.user, 'hospital_profile', None)
        if not hp:
            messages.error(request, 'Only hospitals can access this page')
            return redirect('accounts:hospital_login')
        
        records = None
        patient = None
        
        if request.method == 'POST':
            patient_id = request.POST.get('patient_id', '').strip().upper()
            try:
                patient = PatientProfile.objects.get(patient_id=patient_id)
                records = patient.records.all().select_related('doctor', 'hospital')
            except PatientProfile.DoesNotExist:
                messages.error(request, 'Patient ID not found')
        
        return render(request, 'view_records.html', {'records': records, 'patient': patient})
    except Exception as e:
        logger.error(f"Error in patient records lookup: {str(e)}")
        messages.error(request, 'An error occurred.')
        return render(request, 'view_records.html')


@login_required
@require_http_methods(["GET", "POST"])
def add_record(request):
    """Add medical record - hospital staff only"""
    try:
        hp = getattr(request.user, 'hospital_profile', None)
        if not hp:
            messages.error(request, 'Only hospitals can add records')
            return redirect('accounts:hospital_login')

        doctors = hp.doctors.all()

        if request.method == 'POST':
            patient_id = request.POST.get('patient_id', '').strip().upper()
            doctor_id = request.POST.get('doctor')
            disease = request.POST.get('disease_name', '').strip()
            desc = request.POST.get('disease_description', '').strip()
            diag_date = request.POST.get('diagnosis_date')
            prescription = request.POST.get('prescription', '').strip()
            files = request.FILES.getlist('reports')

            # Validation
            if not disease or not diag_date:
                messages.error(request, 'Disease name and diagnosis date are required.')
                return render(request, 'add_record.html', {'doctors': doctors, 'patient_id': patient_id})

            # Check patient exists
            try:
                patient = PatientProfile.objects.get(patient_id=patient_id)
            except PatientProfile.DoesNotExist:
                messages.error(request, f"Patient ID {patient_id} not found. Please create the patient first.")
                return render(request, 'add_record.html', {'doctors': doctors, 'patient_id': patient_id})

            # Get doctor if specified
            doctor = None
            if doctor_id:
                doctor = Doctor.objects.filter(id=doctor_id, hospital=hp).first()
                if not doctor:
                    messages.error(request, 'Invalid doctor selection.')
                    return render(request, 'add_record.html', {'doctors': doctors, 'patient_id': patient_id})

            # Create record with transaction
            try:
                with transaction.atomic():
                    record = Record.objects.create(
                        patient=patient,
                        doctor=doctor,
                        hospital=hp,
                        disease_name=disease,
                        disease_description=desc,
                        diagnosis_date=diag_date,
                        prescription=prescription,
                    )
                    
                    for f in files:
                        Report.objects.create(record=record, file=f)

                messages.success(request, f"Record added successfully for Patient ID: {patient_id}")
                logger.info(f"Record created for patient {patient_id} by {request.user.username}")
                return redirect('hospital:dashboard')
            except Exception as e:
                logger.error(f"Error creating record: {str(e)}")
                messages.error(request, 'An error occurred while creating the record.')

        return render(request, 'add_record.html', {'doctors': doctors})
    except Exception as e:
        logger.error(f"Error in add_record: {str(e)}")
        messages.error(request, 'An error occurred.')
        return render(request, 'add_record.html')


# ==================== REST API Views ====================

class RecordViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Medical Records management
    
    Endpoints:
    - GET /api/records/ - List all accessible records
    - POST /api/records/ - Create new record
    - GET /api/records/{id}/ - Get record details
    - PUT /api/records/{id}/ - Update record
    - DELETE /api/records/{id}/ - Delete record
    """
    queryset = Record.objects.select_related('patient', 'doctor', 'hospital').all()
    serializer_class = RecordSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['patient', 'doctor', 'hospital', 'severity', 'diagnosis_date']
    search_fields = ['disease_name', 'patient__patient_id', 'patient__user__username']
    ordering_fields = ['diagnosis_date', 'created_at', 'severity']
    ordering = ['-diagnosis_date']

    def get_queryset(self):
        """Filter records based on user permissions"""
        user = self.request.user
        
        # Superusers see all
        if user.is_superuser:
            return Record.objects.select_related('patient', 'doctor', 'hospital')
        
        # Patients see only their own records
        if hasattr(user, 'patient_profile'):
            return Record.objects.filter(patient=user.patient_profile).select_related('patient', 'doctor', 'hospital')
        
        # Hospital staff see records for their hospital
        if hasattr(user, 'hospital_profile'):
            return Record.objects.filter(hospital=user.hospital_profile).select_related('patient', 'doctor', 'hospital')
        
        return Record.objects.none()

    def perform_create(self, serializer):
        """Create record with error handling and authorization"""
        try:
            user = self.request.user
            
            # Check if user is hospital staff
            if not hasattr(user, 'hospital_profile'):
                raise PermissionError("Only hospital staff can create records")
            
            # Ensure record belongs to user's hospital
            if serializer.validated_data.get('hospital') != user.hospital_profile:
                raise PermissionError("Can only create records for your hospital")
            
            serializer.save()
            logger.info(f"Record created by {user.username}: {serializer.data['id']}")
        except PermissionError as e:
            logger.warning(f"Unauthorized record creation attempt by {user.username}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error creating record: {str(e)}")
            raise

    def perform_update(self, serializer):
        """Update record with authorization checks"""
        try:
            user = self.request.user
            
            # Check authorization
            if not hasattr(user, 'hospital_profile'):
                raise PermissionError("Only hospital staff can update records")
            
            if serializer.instance.hospital != user.hospital_profile:
                raise PermissionError("Can only update records for your hospital")
            
            serializer.save()
            logger.info(f"Record updated by {user.username}: {serializer.data['id']}")
        except PermissionError as e:
            logger.warning(f"Unauthorized record update attempt by {user.username}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error updating record: {str(e)}")
            raise

    @action(detail=True, methods=['get'])
    def reports(self, request, pk=None):
        """Get all reports for a record"""
        try:
            record = self.get_object()
            reports = record.reports.all()
            serializer = ReportSerializer(reports, many=True, context={'request': request})
            return Response(serializer.data)
        except Exception as e:
            logger.error(f"Error fetching reports: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ReportViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Medical Reports management
    
    Endpoints:
    - GET /api/reports/ - List all accessible reports
    - POST /api/reports/ - Upload new report
    - GET /api/reports/{id}/ - Get report details
    - DELETE /api/reports/{id}/ - Delete report
    """
    queryset = Report.objects.select_related('record', 'record__patient').all()
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['record', 'report_type', 'is_verified']
    search_fields = ['title', 'record__disease_name']
    ordering_fields = ['created_at', 'report_type']
    ordering = ['-created_at']

    def get_queryset(self):
        """Filter reports based on user permissions"""
        user = self.request.user
        
        # Superusers see all
        if user.is_superuser:
            return Report.objects.select_related('record', 'record__patient')
        
        # Patients see reports from their own records
        if hasattr(user, 'patient_profile'):
            return Report.objects.filter(
                record__patient=user.patient_profile
            ).select_related('record', 'record__patient')
        
        # Hospital staff see reports for their hospital's records
        if hasattr(user, 'hospital_profile'):
            return Report.objects.filter(
                record__hospital=user.hospital_profile
            ).select_related('record', 'record__patient')
        
        return Report.objects.none()

    def perform_create(self, serializer):
        """Upload report with authorization and validation"""
        try:
            user = self.request.user
            record = serializer.validated_data['record']
            
            # Authorization check
            if hasattr(user, 'hospital_profile'):
                if record.hospital != user.hospital_profile:
                    raise PermissionError("Can only add reports to records in your hospital")
            elif hasattr(user, 'patient_profile'):
                if record.patient != user.patient_profile:
                    raise PermissionError("Can only add reports to your own records")
            else:
                raise PermissionError("Unauthorized to add reports")
            
            serializer.save()
            logger.info(f"Report created by {user.username} for record {record.id}")
        except PermissionError as e:
            logger.warning(f"Unauthorized report upload by {user.username}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error creating report: {str(e)}")
            raise

