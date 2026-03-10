from django.contrib import admin
from .models import PatientProfile, HospitalProfile

@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ('patient_id', 'user', 'phone', 'dob')
    search_fields = ('patient_id', 'user__email', 'user__first_name', 'user__last_name')
    list_filter = ('dob',)
    readonly_fields = ('patient_id',)
    fieldsets = (
        ('Patient Information', {
            'fields': ('user', 'patient_id', 'phone', 'dob')
        }),
    )

@admin.register(HospitalProfile)
class HospitalProfileAdmin(admin.ModelAdmin):
    list_display = ('name', 'get_admin_username', 'address')
    search_fields = ('name', 'address', 'user__username', 'user__email')
    list_filter = ('name',)
    fieldsets = (
        ('Hospital Information', {
            'fields': ('user', 'name', 'address')
        }),
    )
    
    def get_admin_username(self, obj):
        return obj.user.username if obj.user else 'N/A'
    get_admin_username.short_description = 'Admin Username'
