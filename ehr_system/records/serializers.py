"""
Serializers for records app - REST API
"""
from rest_framework import serializers
from .models import Record, Report


class ReportSerializer(serializers.ModelSerializer):
    """Serialize Report model"""
    report_type_display = serializers.CharField(source='get_report_type_display', read_only=True)
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Report
        fields = [
            'id', 'record', 'report_type', 'report_type_display',
            'file', 'file_url', 'title', 'description', 'is_verified',
            'verified_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'file_url']
    
    def get_file_url(self, obj):
        """Get absolute URL to file"""
        if obj.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file.url)
        return None


class RecordSerializer(serializers.ModelSerializer):
    """Serialize Record model with nested report data"""
    reports = ReportSerializer(many=True, read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.name', read_only=True)
    hospital_name = serializers.CharField(source='hospital.name', read_only=True)
    
    class Meta:
        model = Record
        fields = [
            'id', 'patient', 'patient_name', 'doctor', 'doctor_name',
            'hospital', 'hospital_name', 'disease_name', 'disease_description',
            'diagnosis_date', 'prescription', 'severity', 'severity_display',
            'notes', 'is_confidential', 'reports', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_diagnosis_date(self, value):
        """Validate diagnosis date is not in the future"""
        from django.utils import timezone
        from datetime import date
        
        if value > date.today():
            raise serializers.ValidationError("Diagnosis date cannot be in the future.")
        return value
    
    def validate(self, data):
        """Additional validation"""
        if data.get('doctor') and data.get('hospital'):
            if data['doctor'].hospital != data['hospital']:
                raise serializers.ValidationError(
                    "Doctor must belong to the specified hospital."
                )
        return data
