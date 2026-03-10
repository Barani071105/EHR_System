from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.db.models import Q
import logging

from .models import PatientProfile, HospitalProfile
from .serializers import PatientProfileSerializer, HospitalProfileSerializer
from ehr_system.db_utils import DatabaseConfig

User = get_user_model()
logger = logging.getLogger(__name__)


# ==================== Traditional Views (HTML) ====================

def home(request):
    """Home page with all login options"""
    return render(request, 'home.html')

def _find_user_by_identifier(identifier):
    """Find user by username or email"""
    if not identifier:
        return None
    qs = User.objects.filter(Q(username__iexact=identifier) | Q(email__iexact=identifier))
    return qs.first()

@require_http_methods(["GET", "POST"])
def register_patient(request):
    """Register a new patient with validation"""
    if request.method == 'POST':
        try:
            first_name = request.POST.get('first_name', '').strip()
            last_name = request.POST.get('last_name', '').strip()
            email = request.POST.get('email', '').strip()
            password = request.POST.get('password', '')
            password_confirm = request.POST.get('password_confirm', '')
            phone = request.POST.get('phone', '').strip()
            dob = request.POST.get('dob', '')

            # Validation
            if not email or not password:
                messages.error(request, 'Email and password are required.')
            elif User.objects.filter(email__iexact=email).exists():
                messages.error(request, 'Email already registered.')
            elif password != password_confirm:
                messages.error(request, 'Passwords do not match.')
            elif len(password) < 8:
                messages.error(request, 'Password must be at least 8 characters.')
            else:
                # Create user with email as username
                user = User.objects.create_user(
                    username=email,
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name
                )
                # Create patient profile - patient_id auto-generated in save()
                patient_profile = PatientProfile.objects.create(
                    user=user,
                    phone=phone,
                    dob=dob if dob else None
                )
                messages.success(
                    request,
                    f'Account created successfully! Your Patient ID is: {patient_profile.patient_id}'
                )
                login(request, user)
                return render(request, 'register_patient.html', {
                    'registration_success': True,
                    'patient_id': patient_profile.patient_id,
                    'patient_name': user.get_full_name() or user.username
                })
        except Exception as e:
            logger.error(f"Patient registration error: {str(e)}")
            messages.error(request, 'An error occurred during registration. Please try again.')
    
    return render(request, 'register_patient.html')


@require_http_methods(["GET", "POST"])
def user_login(request):
    """Patient login with patient ID"""
    if request.method == 'POST':
        try:
            patient_id = request.POST.get('patient_id', '').strip().upper()
            password = request.POST.get('password')

            if not patient_id or not password:
                messages.error(request, 'Patient ID and password are required.')
                return render(request, 'user_login.html')

            # Find user by patient ID
            try:
                patient_profile = PatientProfile.objects.get(patient_id=patient_id)
                user = patient_profile.user
                user_auth = authenticate(request, username=user.username, password=password)
                
                if user_auth:
                    login(request, user_auth)
                    logger.info(f"Patient {patient_id} logged in successfully")
                    return redirect('records:view_records')
                else:
                    messages.error(request, 'Invalid patient ID or password.')
                    logger.warning(f"Failed login attempt for patient {patient_id}")
            except PatientProfile.DoesNotExist:
                messages.error(request, 'Patient ID not found.')
                logger.warning(f"Login attempt with invalid patient ID: {patient_id}")
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            messages.error(request, 'An error occurred during login. Please try again.')
    
    return render(request, 'user_login.html')


@require_http_methods(["GET", "POST"])
def hospital_login(request):
    """Hospital staff login"""
    if request.method == 'POST':
        try:
            identifier = request.POST.get('identifier') or request.POST.get('username')
            password = request.POST.get('password')
            user_obj = _find_user_by_identifier(identifier)
            
            if user_obj:
                user = authenticate(request, username=user_obj.username, password=password)
            else:
                user = None

            if user and hasattr(user, 'hospital_profile'):
                login(request, user)
                logger.info(f"Hospital staff {user.username} logged in successfully")
                return redirect('hospital:dashboard')
            else:
                messages.error(request, 'Invalid hospital credentials.')
                logger.warning(f"Failed login attempt for hospital user: {identifier}")
        except Exception as e:
            logger.error(f"Hospital login error: {str(e)}")
            messages.error(request, 'An error occurred during login. Please try again.')
    
    return render(request, 'hospital_login.html')


@require_http_methods(["POST"])
def user_logout(request):
    """Logout user"""
    try:
        username = request.user.username if request.user.is_authenticated else 'unknown'
        logout(request)
        logger.info(f"User {username} logged out")
    except Exception as e:
        logger.error(f"Logout error: {str(e)}")
    return redirect('home')


# ==================== REST API Views ====================

class PatientProfileViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Patient Profile management
    
    Endpoints:
    - GET /api/patients/ - List all patients
    - POST /api/patients/ - Create new patient
    - GET /api/patients/{id}/ - Get patient details
    - PUT /api/patients/{id}/ - Update patient
    - DELETE /api/patients/{id}/ - Delete patient
    """
    queryset = PatientProfile.objects.select_related('user').filter(is_active=True)
    serializer_class = PatientProfileSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['patient_id', 'is_active']
    search_fields = ['patient_id', 'user__username', 'user__first_name', 'user__last_name']
    ordering_fields = ['created_at', 'patient_id']
    ordering = ['-created_at']

    def get_queryset(self):
        """Filter queryset based on user permissions"""
        user = self.request.user
        
        # Superusers see all
        if user.is_superuser:
            return PatientProfile.objects.select_related('user')
        
        # Patients see only their own profile
        if hasattr(user, 'patient_profile'):
            return PatientProfile.objects.filter(user=user)
        
        # Hospital staff see patients in their hospital
        if hasattr(user, 'hospital_profile'):
            return PatientProfile.objects.filter(records__hospital=user.hospital_profile).distinct()
        
        return PatientProfile.objects.none()

    def perform_create(self, serializer):
        """Create patient profile with error handling"""
        try:
            serializer.save()
            logger.info(f"New patient profile created: {serializer.data['patient_id']}")
        except Exception as e:
            logger.error(f"Error creating patient profile: {str(e)}")
            raise

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        """Register a new patient via API"""
        try:
            username = request.data.get('username')
            email = request.data.get('email')
            password = request.data.get('password')
            first_name = request.data.get('first_name', '')
            last_name = request.data.get('last_name', '')
            phone = request.data.get('phone', '')
            dob = request.data.get('dob')

            # Validation
            if not email or not password:
                return Response(
                    {'error': 'Email and password are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if User.objects.filter(email__iexact=email).exists():
                return Response(
                    {'error': 'Email already registered'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if len(password) < 8:
                return Response(
                    {'error': 'Password must be at least 8 characters'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Create user
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )

            # Create patient profile
            patient_profile = PatientProfile.objects.create(
                user=user,
                phone=phone,
                dob=dob
            )

            serializer = PatientProfileSerializer(patient_profile)
            logger.info(f"New patient registered via API: {patient_profile.patient_id}")
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except Exception as e:
            logger.error(f"Patient registration API error: {str(e)}")
            return Response(
                {'error': 'An error occurred during registration'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class HospitalProfileViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Hospital Profile management
    
    Endpoints:
    - GET /api/hospitals/ - List all hospitals
    - POST /api/hospitals/ - Create new hospital (admin only)
    - GET /api/hospitals/{id}/ - Get hospital details
    - PUT /api/hospitals/{id}/ - Update hospital
    - DELETE /api/hospitals/{id}/ - Delete hospital
    """
    queryset = HospitalProfile.objects.select_related('user').filter(is_active=True)
    serializer_class = HospitalProfileSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['city', 'is_active']
    search_fields = ['name', 'city', 'license_number']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']

    def get_queryset(self):
        """Filter queryset based on user permissions"""
        user = self.request.user
        
        # Superusers see all
        if user.is_superuser:
            return HospitalProfile.objects.select_related('user')
        
        # Hospital staff see only their own hospital
        if hasattr(user, 'hospital_profile'):
            return HospitalProfile.objects.filter(user=user)
        
        # Patients see all active hospitals
        if hasattr(user, 'patient_profile'):
            return HospitalProfile.objects.filter(is_active=True)
        
        return HospitalProfile.objects.none()

    def perform_create(self, serializer):
        """Create hospital profile with error handling"""
        try:
            serializer.save()
            logger.info(f"New hospital profile created: {serializer.data['name']}")
        except Exception as e:
            logger.error(f"Error creating hospital profile: {str(e)}")
            raise

