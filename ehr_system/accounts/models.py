from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid


class BaseModel(models.Model):
    """Abstract base model with UUID and timestamps"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    updated_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        abstract = True


class PatientProfile(BaseModel):
    """Patient profile with enhanced fields and relationships"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile')
    patient_id = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        editable=False,
        db_index=True
    )
    phone = models.CharField(max_length=20, blank=True, db_index=True)
    dob = models.DateField(null=True, blank=True)
    blood_type = models.CharField(
        max_length=5,
        blank=True,
        choices=[
            ('O+', 'O+'), ('O-', 'O-'),
            ('A+', 'A+'), ('A-', 'A-'),
            ('B+', 'B+'), ('B-', 'B-'),
            ('AB+', 'AB+'), ('AB-', 'AB-'),
        ]
    )
    allergies = models.TextField(blank=True, help_text="Known allergies and sensitivities")
    emergency_contact = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['patient_id']),
            models.Index(fields=['user']),
            models.Index(fields=['is_active']),
        ]

    def save(self, *args, **kwargs):
        if not self.patient_id:
            # Generate unique patient ID: PID-XXXXXX (6 random chars)
            self.patient_id = f"PID-{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Patient {self.patient_id}: {self.user.get_full_name() or self.user.username}"


class HospitalProfile(BaseModel):
    """Hospital profile with enhanced fields"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='hospital_profile')
    name = models.CharField(max_length=255, db_index=True)
    address = models.TextField()
    city = models.CharField(max_length=100, blank=True, db_index=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    license_number = models.CharField(max_length=100, unique=True, blank=True)
    total_beds = models.IntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['city']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return self.name
