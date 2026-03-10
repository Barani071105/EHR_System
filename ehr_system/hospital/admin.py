from django.contrib import admin
from .models import Doctor, DoctorAvailability

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('name', 'specialization', 'get_hospital')
    search_fields = ('name', 'specialization', 'hospital__name')
    list_filter = ('specialization', 'hospital')
    fieldsets = (
        ('Doctor Information', {
            'fields': ('name', 'specialization', 'hospital')
        }),
    )
    
    def get_hospital(self, obj):
        return obj.hospital.name if obj.hospital else 'N/A'
    get_hospital.short_description = 'Hospital'

@admin.register(DoctorAvailability)
class DoctorAvailabilityAdmin(admin.ModelAdmin):
    list_display = ('get_doctor_name', 'day_of_week', 'start_time', 'end_time')
    search_fields = ('doctor__name', 'doctor__hospital__name')
    list_filter = ('day_of_week', 'doctor')
    fieldsets = (
        ('Availability', {
            'fields': ('doctor', 'day_of_week', 'start_time', 'end_time')
        }),
    )
    
    def get_doctor_name(self, obj):
        return obj.doctor.name if obj.doctor else 'N/A'
    get_doctor_name.short_description = 'Doctor'
