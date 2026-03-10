"""
Serializers for accounts app - REST API
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import PatientProfile, HospitalProfile
import bcrypt


class UserSerializer(serializers.ModelSerializer):
    """Serialize User model"""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class PatientProfileSerializer(serializers.ModelSerializer):
    """Serialize PatientProfile model with nested user data"""
    user = UserSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True, required=True)
    
    class Meta:
        model = PatientProfile
        fields = [
            'id', 'user', 'user_id', 'patient_id', 'phone', 'dob',
            'blood_type', 'allergies', 'emergency_contact', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'patient_id', 'created_at', 'updated_at']


class HospitalProfileSerializer(serializers.ModelSerializer):
    """Serialize HospitalProfile model with nested user data"""
    user = UserSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True, required=True)
    
    class Meta:
        model = HospitalProfile
        fields = [
            'id', 'user', 'user_id', 'name', 'address', 'city', 'state',
            'postal_code', 'country', 'phone', 'email', 'website',
            'license_number', 'total_beds', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_license_number(self, value):
        """Validate license number is unique"""
        if value and HospitalProfile.objects.filter(license_number=value).exists():
            raise serializers.ValidationError("This license number already exists.")
        return value
