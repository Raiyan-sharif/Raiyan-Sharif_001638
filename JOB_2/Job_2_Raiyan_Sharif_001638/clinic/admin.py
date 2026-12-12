from django.contrib import admin

from .models import AppointmentRequest, Department, Doctor, PatientProfile


class DoctorInline(admin.TabularInline):
    model = Doctor
    extra = 0


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ["name", "floor"]
    inlines = [DoctorInline]


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ["name", "department", "specialization", "joining_date",
                    "consultation_fee", "is_available"]
    list_filter = ["department", "specialization", "is_available"]
    list_editable = ["is_available"]
    search_fields = ["name", "specialization"]
    date_hierarchy = "joining_date"


@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "phone", "address"]
    search_fields = ["user__username", "phone"]


@admin.action(description="Approve selected requests")
def approve_requests(modeladmin, request, queryset):
    queryset.update(status=AppointmentRequest.Status.APPROVED)


@admin.action(description="Reject selected requests")
def reject_requests(modeladmin, request, queryset):
    queryset.update(status=AppointmentRequest.Status.REJECTED)


@admin.register(AppointmentRequest)
class AppointmentRequestAdmin(admin.ModelAdmin):
    list_display = ["patient", "doctor", "appointment_date", "status", "created_at"]
    list_filter = ["status", "doctor"]
    actions = [approve_requests, reject_requests]
