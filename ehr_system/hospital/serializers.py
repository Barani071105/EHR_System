"""
Serializers for hospital app - REST API
"""
from rest_framework import serializers
from .models import Doctor, DoctorAvailability


class DoctorAvailabilitySerializer(serializers.ModelSerializer):
    """Serialize DoctorAvailability model"""
    day_of_week_display = serializers.CharField(source='get_day_of_week_display', read_only=True)
    
    class Meta:
        model = DoctorAvailability
        fields = [
            'id', 'doctor', 'day_of_week', 'day_of_week_display',
            'start_time', 'end_time', 'is_available', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class DoctorSerializer(serializers.ModelSerializer):
    """Serialize Doctor model with nested availability data"""
    availabilities = DoctorAvailabilitySerializer(many=True, read_only=True)
    
    class Meta:
        model = Doctor
        fields = [
            'id', 'hospital', 'name', 'specialization', 'license_number',
            'phone', 'email', 'bio', 'years_experience', 'is_active',
            'availabilities', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_license_number(self, value):
        """Validate license number is unique"""
        if value and Doctor.objects.filter(license_number=value).exists():
            raise serializers.ValidationError("This license number already exists.")
        return value
    
    def validate_years_experience(self, value):
        """Validate years of experience"""
        if value is not None and value < 0:
            raise serializers.ValidationError("Years of experience cannot be negative.")
        return value
