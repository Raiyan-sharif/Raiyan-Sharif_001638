from django.conf import settings
from django.db import models
from django.urls import reverse


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    floor = models.PositiveSmallIntegerField(help_text="Floor number of the department")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class AvailableDoctorManager(models.Manager):
    """Custom manager: only the doctors who are available."""

    def get_queryset(self):
        return super().get_queryset().filter(is_available=True)

    def by_specialization(self, specialization):
        return self.get_queryset().filter(specialization=specialization)


class Doctor(models.Model):
    class Specialization(models.TextChoices):
        MEDICINE = "Medicine", "Medicine"
        CHILD = "Child", "Child"
        SKIN = "Skin", "Skin"
        EYE = "Eye", "Eye"

    name = models.CharField(max_length=100)
    department = models.ForeignKey(
        Department, on_delete=models.PROTECT, related_name="doctors"
    )
    specialization = models.CharField(max_length=20, choices=Specialization.choices)
    joining_date = models.DateField()
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2)
    is_available = models.BooleanField(default=True, verbose_name="Available")

    objects = models.Manager()            # default manager (all doctors)
    available = AvailableDoctorManager()  # custom manager

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("clinic:doctor_detail", args=[self.pk])


class PatientProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="patient_profile"
    )
    phone = models.CharField(max_length=14)
    address = models.TextField()

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.phone})"


class AppointmentRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "Pending", "Pending"
        APPROVED = "Approved", "Approved"
        REJECTED = "Rejected", "Rejected"

    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="appointment_requests"
    )
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="appointment_requests")
    appointment_date = models.DateField()
    problem = models.TextField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-appointment_date", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["patient", "doctor", "appointment_date"],
                name="one_request_per_doctor_per_day",
            )
        ]

    def __str__(self):
        return f"{self.patient.username} -> {self.doctor} on {self.appointment_date} [{self.status}]"
