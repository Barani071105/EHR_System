from django.db import models
from accounts.models import PatientProfile, HospitalProfile, BaseModel
from hospital.models import Doctor
import uuid


class Record(BaseModel):
    """Medical record with enhanced tracking and relationships"""
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    patient = models.ForeignKey(
        PatientProfile,
        on_delete=models.CASCADE,
        related_name='records',
        db_index=True
    )
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='patient_records',
        db_index=True
    )
    hospital = models.ForeignKey(
        HospitalProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='patient_records',
        db_index=True
    )
    disease_name = models.CharField(max_length=255, db_index=True)
    disease_description = models.TextField()
    diagnosis_date = models.DateField(db_index=True)
    prescription = models.TextField(blank=True)
    severity = models.CharField(
        max_length=20,
        choices=SEVERITY_CHOICES,
        default='medium',
        db_index=True
    )
    notes = models.TextField(blank=True, help_text="Additional clinical notes")
    is_confidential = models.BooleanField(default=False)

    class Meta:
        ordering = ['-diagnosis_date', '-created_at']
        indexes = [
            models.Index(fields=['patient', 'diagnosis_date']),
            models.Index(fields=['doctor']),
            models.Index(fields=['hospital']),
            models.Index(fields=['severity']),
        ]

    def __str__(self):
        return f"{self.patient.user.username} - {self.disease_name} ({self.diagnosis_date})"


class Report(BaseModel):
    """Medical report attachment with file management"""
    REPORT_TYPES = [
        ('lab', 'Laboratory Report'),
        ('imaging', 'Imaging Report'),
        ('pathology', 'Pathology Report'),
        ('pharmacy', 'Pharmacy Report'),
        ('other', 'Other'),
    ]

    record = models.ForeignKey(
        Record,
        on_delete=models.CASCADE,
        related_name='reports',
        db_index=True
    )
    report_type = models.CharField(
        max_length=20,
        choices=REPORT_TYPES,
        default='other',
        db_index=True
    )
    file = models.FileField(upload_to='reports/%Y/%m/%d/')
    title = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    is_verified = models.BooleanField(default=False)
    verified_by = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['record']),
            models.Index(fields=['report_type']),
        ]

    def __str__(self):
        return f"Report for {self.record} - {self.get_report_type_display()}"
