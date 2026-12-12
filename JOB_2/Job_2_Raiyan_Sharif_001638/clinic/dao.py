"""
Data Access Object for appointment requests (Job 02, spec item 9).

All CRUD operations on AppointmentRequest go through this class, so the views
never touch the ORM for appointments directly.
"""
from django.db import transaction
from django.shortcuts import get_object_or_404

from .models import AppointmentRequest


class AppointmentRequestDAO:
    model = AppointmentRequest

    # ----- Create ---------------------------------------------------------
    @classmethod
    def create(cls, patient, doctor, appointment_date, problem):
        return cls.model.objects.create(
            patient=patient, doctor=doctor,
            appointment_date=appointment_date, problem=problem,
        )

    # ----- Read -----------------------------------------------------------
    @classmethod
    def get(cls, pk):
        return get_object_or_404(cls.model.objects.select_related("patient", "doctor"), pk=pk)

    @classmethod
    def list_all(cls, status=None):
        qs = cls.model.objects.select_related("patient", "doctor", "doctor__department")
        return qs.filter(status=status) if status else qs

    @classmethod
    def list_for_patient(cls, patient):
        return cls.list_all().filter(patient=patient)

    @classmethod
    def count_by_status(cls):
        return {s: cls.model.objects.filter(status=s).count() for s in cls.model.Status.values}

    # ----- Update ---------------------------------------------------------
    @classmethod
    @transaction.atomic
    def update_status(cls, pk, status):
        if status not in cls.model.Status.values:
            raise ValueError(f"Invalid status: {status}")
        obj = cls.get(pk)
        obj.status = status
        obj.save(update_fields=["status"])
        return obj

    @classmethod
    def approve(cls, pk):
        return cls.update_status(pk, cls.model.Status.APPROVED)

    @classmethod
    def reject(cls, pk):
        return cls.update_status(pk, cls.model.Status.REJECTED)

    # ----- Delete ---------------------------------------------------------
    @classmethod
    def delete(cls, pk, patient=None):
        """Delete a request; if patient is given, only their own pending request."""
        obj = cls.get(pk)
        if patient is not None and (obj.patient != patient or obj.status != cls.model.Status.PENDING):
            return False
        obj.delete()
        return True
