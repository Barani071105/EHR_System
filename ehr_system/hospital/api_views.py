"""
API Views for Hospital App - REST API
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Doctor, DoctorAvailability
from .serializers import DoctorSerializer, DoctorAvailabilitySerializer
import logging

logger = logging.getLogger(__name__)


class DoctorViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Doctor management
    
    Endpoints:
    - GET /api/doctors/ - List all accessible doctors
    - POST /api/doctors/ - Create new doctor (hospital staff only)
    - GET /api/doctors/{id}/ - Get doctor details
    - PUT /api/doctors/{id}/ - Update doctor profile
    - DELETE /api/doctors/{id}/ - Delete doctor
    - GET /api/doctors/{id}/availability/ - Get doctor's availability
    - POST /api/doctors/{id}/availability/ - Add availability slot
    """
    queryset = Doctor.objects.select_related('hospital').prefetch_related('availabilities').all()
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['hospital', 'specialization', 'is_active']
    search_fields = ['name', 'specialization', 'license_number']
    ordering_fields = ['name', 'years_experience']
    ordering = ['name']

    def get_queryset(self):
        """Filter doctors based on user permissions"""
        user = self.request.user
        
        # Superusers see all
        if user.is_superuser:
            return Doctor.objects.select_related('hospital').prefetch_related('availabilities')
        
        # Hospital staff see doctors in their hospital
        if hasattr(user, 'hospital_profile'):
            return Doctor.objects.filter(hospital=user.hospital_profile).select_related('hospital').prefetch_related('availabilities')
        
        # Patients see all active doctors
        if hasattr(user, 'patient_profile'):
            return Doctor.objects.filter(is_active=True).select_related('hospital').prefetch_related('availabilities')
        
        return Doctor.objects.filter(is_active=True)

    def perform_create(self, serializer):
        """Create doctor - hospital staff only"""
        try:
            user = self.request.user
            
            if not hasattr(user, 'hospital_profile'):
                raise PermissionError("Only hospital staff can create doctors")
            
            # Ensure doctor is created in user's hospital
            if serializer.validated_data.get('hospital') != user.hospital_profile:
                raise PermissionError("Can only create doctors in your hospital")
            
            serializer.save()
            logger.info(f"Doctor created: {serializer.data['name']} in {user.hospital_profile.name}")
        except PermissionError as e:
            logger.warning(f"Unauthorized doctor creation: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error creating doctor: {str(e)}")
            raise

    def perform_update(self, serializer):
        """Update doctor - hospital staff only"""
        try:
            user = self.request.user
            
            if not hasattr(user, 'hospital_profile'):
                raise PermissionError("Only hospital staff can update doctors")
            
            if serializer.instance.hospital != user.hospital_profile and not user.is_superuser:
                raise PermissionError("Can only update doctors in your hospital")
            
            serializer.save()
            logger.info(f"Doctor updated: {serializer.data['name']}")
        except PermissionError as e:
            logger.warning(f"Unauthorized doctor update: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error updating doctor: {str(e)}")
            raise

    @action(detail=True, methods=['get'])
    def availability(self, request, pk=None):
        """Get doctor's availability schedule"""
        try:
            doctor = self.get_object()
            availabilities = doctor.availabilities.filter(is_available=True).order_by('day_of_week', 'start_time')
            serializer = DoctorAvailabilitySerializer(availabilities, many=True)
            return Response(serializer.data)
        except Exception as e:
            logger.error(f"Error fetching doctor availability: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['post'])
    def add_availability(self, request, pk=None):
        """Add availability slot for doctor"""
        try:
            doctor = self.get_object()
            user = request.user
            
            # Authorization check
            if not hasattr(user, 'hospital_profile'):
                raise PermissionError("Only hospital staff can add availability")
            
            if doctor.hospital != user.hospital_profile and not user.is_superuser:
                raise PermissionError("Can only add availability for doctors in your hospital")
            
            serializer = DoctorAvailabilitySerializer(data=request.data)
            serializer.initial_data['doctor'] = doctor.id
            
            if serializer.is_valid():
                serializer.save(doctor=doctor)
                logger.info(f"Availability added for doctor {doctor.name}")
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except PermissionError as e:
            logger.warning(f"Unauthorized availability addition: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_403_FORBIDDEN
            )
        except Exception as e:
            logger.error(f"Error adding availability: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['get'])
    def records(self, request, pk=None):
        """Get all records for a doctor"""
        try:
            doctor = self.get_object()
            from records.models import Record
            from records.serializers import RecordSerializer
            
            records = Record.objects.filter(doctor=doctor).select_related('patient', 'hospital')
            serializer = RecordSerializer(records, many=True, context={'request': request})
            return Response(serializer.data)
        except Exception as e:
            logger.error(f"Error fetching doctor records: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
