from django.db import models
from accounts.models import HospitalProfile, BaseModel
import uuid


class Doctor(BaseModel):
    """Doctor model with enhanced fields and relationships"""
    hospital = models.ForeignKey(
        HospitalProfile,
        on_delete=models.CASCADE,
        related_name='doctors',
        db_index=True
    )
    name = models.CharField(max_length=255, db_index=True)
    specialization = models.CharField(max_length=255, blank=True, db_index=True)
    license_number = models.CharField(max_length=100, unique=True, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    bio = models.TextField(blank=True)
    years_experience = models.IntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['hospital', 'is_active']),
            models.Index(fields=['specialization']),
            models.Index(fields=['license_number']),
        ]

    def __str__(self):
        return f"{self.name} ({self.specialization}) - {self.hospital.name}"


class DoctorAvailability(BaseModel):
    """Doctor availability with time management"""
    WEEK_DAYS = [
        (0, 'Monday'), (1, 'Tuesday'), (2, 'Wednesday'),
        (3, 'Thursday'), (4, 'Friday'), (5, 'Saturday'), (6, 'Sunday')
    ]

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='availabilities',
        db_index=True
    )
    day_of_week = models.IntegerField(choices=WEEK_DAYS, db_index=True)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_available = models.BooleanField(default=True, db_index=True)

    class Meta:
        unique_together = ('doctor', 'day_of_week', 'start_time', 'end_time')
        ordering = ['day_of_week', 'start_time']
        indexes = [
            models.Index(fields=['doctor', 'day_of_week']),
            models.Index(fields=['is_available']),
        ]

    def __str__(self):
        return f"{self.doctor.name} - {self.get_day_of_week_display()} {self.start_time}-{self.end_time}"
