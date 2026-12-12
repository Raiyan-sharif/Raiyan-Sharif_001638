import django_filters
from rest_framework import filters, viewsets
from django_filters.rest_framework import DjangoFilterBackend

from clinic.models import Department, Doctor

from .permissions import ReadAnyoneWriteTokenDeleteAdmin
from .serializers import DepartmentSerializer, DoctorSerializer


class DoctorFilter(django_filters.FilterSet):
    """Filter by specialization and availability (and optional fee range)."""
    specialization = django_filters.ChoiceFilter(choices=Doctor.Specialization.choices)
    is_available = django_filters.BooleanFilter()
    min_fee = django_filters.NumberFilter(field_name="consultation_fee", lookup_expr="gte")
    max_fee = django_filters.NumberFilter(field_name="consultation_fee", lookup_expr="lte")

    class Meta:
        model = Doctor
        fields = ["specialization", "is_available", "department"]


class DepartmentViewSet(viewsets.ModelViewSet):
    """/api/departments/ - list, create, retrieve, update, delete."""
    queryset = Department.objects.prefetch_related("doctors").order_by("name")
    serializer_class = DepartmentSerializer
    permission_classes = [ReadAnyoneWriteTokenDeleteAdmin]
    search_fields = ["name"]


class DoctorViewSet(viewsets.ModelViewSet):
    """
    /api/doctors/
      search:     ?search=<name or department>
      filter:     ?specialization=Child&is_available=true
      pagination: 5 per page (?page=2)
    """
    queryset = Doctor.objects.select_related("department").order_by("name")
    serializer_class = DoctorSerializer
    permission_classes = [ReadAnyoneWriteTokenDeleteAdmin]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = DoctorFilter
    search_fields = ["name", "department__name"]
    ordering_fields = ["name", "consultation_fee", "joining_date"]
