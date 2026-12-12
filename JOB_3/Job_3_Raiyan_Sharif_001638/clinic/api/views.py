import django_filters
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from clinic.dao import AppointmentRequestDAO
from clinic.models import AppointmentRequest, Department, Doctor, PatientProfile
from clinic.notifications import send_activation_email, send_appointment_status_email

from .permissions import ReadAnyoneWriteTokenDeleteAdmin
from .serializers import (
    AppointmentRequestSerializer,
    DepartmentSerializer,
    DoctorSerializer,
    PatientProfileSerializer,
    PatientRegistrationSerializer,
)

User = get_user_model()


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


class RegisterAPIView(APIView):
    """POST /api/register/ - register an inactive patient and send an activation email."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PatientRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        send_activation_email(request, user)
        return Response(
            {
                "id": user.pk,
                "username": user.username,
                "email": user.email,
                "is_active": user.is_active,
                "detail": "Account created. Check your email for the activation link.",
            },
            status=status.HTTP_201_CREATED,
        )


class ActivateAccountAPIView(APIView):
    """GET /api/activate/<uidb64>/<token>/ - activate a registered patient account."""

    permission_classes = [permissions.AllowAny]

    def get(self, request, uidb64, token):
        try:
            user = User.objects.get(pk=force_str(urlsafe_base64_decode(uidb64)))
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            user = None
        if user is not None and not user.is_active and default_token_generator.check_token(user, token):
            user.is_active = True
            user.save(update_fields=["is_active"])
            return Response({"detail": "Account activated. You can now request a token at /api/token/."})
        return Response(
            {"detail": "The activation link is invalid or has already been used."},
            status=status.HTTP_400_BAD_REQUEST,
        )


class PatientProfileAPIView(generics.RetrieveUpdateAPIView):
    """GET / PATCH / PUT /api/profile/ - view or update phone and address."""

    serializer_class = PatientProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        profile, _ = PatientProfile.objects.get_or_create(
            user=self.request.user, defaults={"phone": "", "address": ""}
        )
        return profile


class AppointmentRequestViewSet(viewsets.ModelViewSet):
    """
    /api/appointments/
      GET    /api/appointments/              -> own requests (or all for staff, filter ?status=Pending)
      POST   /api/appointments/              -> patient creates request
      DELETE /api/appointments/<id>/         -> patient cancels own Pending request (or staff deletes)
      POST   /api/appointments/<id>/approve/ -> staff approves + emails patient
      POST   /api/appointments/<id>/reject/  -> staff rejects + emails patient
    """

    serializer_class = AppointmentRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "post", "delete", "head", "options"]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            status_filter = self.request.query_params.get("status")
            return AppointmentRequestDAO.list_all(status_filter or None)
        return AppointmentRequestDAO.list_for_patient(user)

    def create(self, request, *args, **kwargs):
        if request.user.is_staff:
            return Response(
                {"detail": "Staff accounts cannot request appointments."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().create(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        obj = self.get_object()
        if request.user.is_staff:
            AppointmentRequestDAO.delete(obj.pk)
            return Response(status=status.HTTP_204_NO_CONTENT)
        if AppointmentRequestDAO.delete(obj.pk, patient=request.user):
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response(
            {"detail": "Only your own pending requests can be cancelled."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def approve(self, request, pk=None):
        obj = AppointmentRequestDAO.approve(self.get_object().pk)
        send_appointment_status_email(obj)
        return Response(self.get_serializer(obj).data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def reject(self, request, pk=None):
        obj = AppointmentRequestDAO.reject(self.get_object().pk)
        send_appointment_status_email(obj)
        return Response(self.get_serializer(obj).data)
