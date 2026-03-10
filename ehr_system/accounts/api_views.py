"""
API Views for Accounts App - REST API
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth.models import User
from .models import PatientProfile, HospitalProfile
from .serializers import PatientProfileSerializer, HospitalProfileSerializer, UserSerializer
import logging

logger = logging.getLogger(__name__)


class PatientProfileViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Patient Profile management
    
    Endpoints:
    - GET /api/patients/ - List all accessible patients
    - POST /api/patients/ - Create new patient profile (staff only)
    - GET /api/patients/{id}/ - Get patient details
    - PUT /api/patients/{id}/ - Update patient profile
    - DELETE /api/patients/{id}/ - Delete patient
    - GET /api/patients/{id}/records/ - Get patient's records
    - POST /api/patients/register/ - Patient self-registration
    """
    queryset = PatientProfile.objects.select_related('user').all()
    serializer_class = PatientProfileSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['is_active', 'blood_type']
    search_fields = ['patient_id', 'user__username', 'user__email']
    ordering_fields = ['created_at', 'patient_id']
    ordering = ['-created_at']

    def get_queryset(self):
        """Filter patient profiles based on user permissions"""
        user = self.request.user
        
        # Superusers see all
        if user.is_superuser:
            return PatientProfile.objects.select_related('user')
        
        # Patients see only their own profile
        if hasattr(user, 'patient_profile'):
            return PatientProfile.objects.filter(id=user.patient_profile.id)
        
        # Hospital staff can see all active patients
        if hasattr(user, 'hospital_profile'):
            return PatientProfile.objects.filter(is_active=True)
        
        return PatientProfile.objects.none()

    def perform_create(self, serializer):
        """Create patient profile with error handling"""
        try:
            user_id = serializer.validated_data.pop('user_id', None)
            if not user_id:
                raise ValueError("User ID is required")
            
            user = User.objects.get(id=user_id)
            serializer.save(user=user)
            logger.info(f"Patient profile created for user {user.username}")
        except User.DoesNotExist:
            raise ValueError("User not found")
        except Exception as e:
            logger.error(f"Error creating patient profile: {str(e)}")
            raise

    def perform_update(self, serializer):
        """Update patient profile with authorization checks"""
        try:
            user = self.request.user
            
            # Patients can only update their own profile
            if hasattr(user, 'patient_profile'):
                if serializer.instance.id != user.patient_profile.id and not user.is_superuser:
                    raise PermissionError("Can only update your own profile")
            
            serializer.save()
            logger.info(f"Patient profile updated: {serializer.data['id']}")
        except PermissionError as e:
            logger.warning(f"Unauthorized update attempt: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error updating patient profile: {str(e)}")
            raise

    @action(detail=True, methods=['get'])
    def records(self, request, pk=None):
        """Get all records for a patient"""
        try:
            patient = self.get_object()
            records = patient.records.all()
            from records.serializers import RecordSerializer
            serializer = RecordSerializer(records, many=True, context={'request': request})
            return Response(serializer.data)
        except Exception as e:
            logger.error(f"Error fetching patient records: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        """Patient self-registration endpoint"""
        try:
            # Create user from request data
            username = request.data.get('email')
            email = request.data.get('email')
            password = request.data.get('password')
            first_name = request.data.get('first_name', '')
            last_name = request.data.get('last_name', '')
            
            if not all([username, email, password]):
                return Response(
                    {'error': 'Email and password are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if User.objects.filter(username=username).exists():
                return Response(
                    {'error': 'Email already registered'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            
            # Create patient profile
            serializer_data = {
                'user_id': user.id,
                'phone': request.data.get('phone', ''),
                'dob': request.data.get('dob', None),
                'blood_type': request.data.get('blood_type', ''),
            }
            
            patient_profile = PatientProfile.objects.create(**serializer_data)
            
            serializer = PatientProfileSerializer(patient_profile)
            logger.info(f"New patient registered: {patient_profile.patient_id}")
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error(f"Error during patient registration: {str(e)}")
            return Response(
                {'error': f'Registration failed: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )


class HospitalProfileViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Hospital Profile management
    
    Endpoints:
    - GET /api/hospitals/ - List all hospitals
    - POST /api/hospitals/ - Create new hospital (admin only)
    - GET /api/hospitals/{id}/ - Get hospital details
    - PUT /api/hospitals/{id}/ - Update hospital profile
    - DELETE /api/hospitals/{id}/ - Delete hospital
    - GET /api/hospitals/{id}/doctors/ - Get hospital's doctors
    - GET /api/hospitals/{id}/statistics/ - Get hospital statistics
    """
    queryset = HospitalProfile.objects.select_related('user').all()
    serializer_class = HospitalProfileSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['city', 'is_active']
    search_fields = ['name', 'city', 'license_number']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']

    def get_queryset(self):
        """Filter hospitals based on user permissions"""
        user = self.request.user
        
        # Superusers see all
        if user.is_superuser:
            return HospitalProfile.objects.select_related('user')
        
        # Hospital staff see only their own hospital
        if hasattr(user, 'hospital_profile'):
            return HospitalProfile.objects.filter(id=user.hospital_profile.id)
        
        # Patients see all active hospitals (public view)
        if hasattr(user, 'patient_profile'):
            return HospitalProfile.objects.filter(is_active=True)
        
        return HospitalProfile.objects.filter(is_active=True)

    def perform_create(self, serializer):
        """Create hospital profile - admin only"""
        try:
            if not self.request.user.is_superuser:
                raise PermissionError("Only admins can create hospitals")
            
            user_id = serializer.validated_data.pop('user_id', None)
            if not user_id:
                raise ValueError("User ID is required")
            
            user = User.objects.get(id=user_id)
            serializer.save(user=user)
            logger.info(f"Hospital profile created: {serializer.data['name']}")
        except PermissionError as e:
            logger.warning(f"Unauthorized hospital creation: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error creating hospital profile: {str(e)}")
            raise

    def perform_update(self, serializer):
        """Update hospital profile with authorization"""
        try:
            user = self.request.user
            
            # Hospital staff can only update their own profile
            if hasattr(user, 'hospital_profile'):
                if serializer.instance.id != user.hospital_profile.id and not user.is_superuser:
                    raise PermissionError("Can only update your own hospital profile")
            
            serializer.save()
            logger.info(f"Hospital profile updated: {serializer.data['name']}")
        except PermissionError as e:
            logger.warning(f"Unauthorized hospital update: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error updating hospital profile: {str(e)}")
            raise

    @action(detail=True, methods=['get'])
    def doctors(self, request, pk=None):
        """Get all doctors for a hospital"""
        try:
            hospital = self.get_object()
            doctors = hospital.doctors.filter(is_active=True)
            from hospital.serializers import DoctorSerializer
            serializer = DoctorSerializer(doctors, many=True, context={'request': request})
            return Response(serializer.data)
        except Exception as e:
            logger.error(f"Error fetching hospital doctors: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        """Get hospital statistics"""
        try:
            hospital = self.get_object()
            from records.models import Record
            
            stats = {
                'total_doctors': hospital.doctors.filter(is_active=True).count(),
                'total_records': Record.objects.filter(hospital=hospital).count(),
                'unique_patients': Record.objects.filter(hospital=hospital).values('patient').distinct().count(),
                'critical_records': Record.objects.filter(hospital=hospital, severity='critical').count(),
                'records_this_month': Record.objects.filter(
                    hospital=hospital,
                    diagnosis_date__month=request.query_params.get('month', None) or 
                    __import__('django.utils', fromlist=['timezone']).timezone.now().month
                ).count() if request.query_params.get('month') else 0,
            }
            return Response(stats)
        except Exception as e:
            logger.error(f"Error fetching hospital statistics: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
