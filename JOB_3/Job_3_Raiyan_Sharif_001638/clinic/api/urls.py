from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from .views import (
    ActivateAccountAPIView,
    AppointmentRequestViewSet,
    DepartmentViewSet,
    DoctorViewSet,
    PatientProfileAPIView,
    RegisterAPIView,
)

router = DefaultRouter()
router.register("departments", DepartmentViewSet)
router.register("doctors", DoctorViewSet)
router.register("appointments", AppointmentRequestViewSet, basename="appointment")

urlpatterns = [
    path("token/", obtain_auth_token, name="api_token"),
    path("register/", RegisterAPIView.as_view(), name="api_register"),
    path("activate/<uidb64>/<token>/", ActivateAccountAPIView.as_view(), name="api_activate"),
    path("profile/", PatientProfileAPIView.as_view(), name="api_profile"),
    path("", include(router.urls)),
]
