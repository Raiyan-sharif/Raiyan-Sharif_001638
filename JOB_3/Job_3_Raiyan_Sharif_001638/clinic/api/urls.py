from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from .views import DepartmentViewSet, DoctorViewSet

router = DefaultRouter()
router.register("departments", DepartmentViewSet)
router.register("doctors", DoctorViewSet)

urlpatterns = [
    path("token/", obtain_auth_token, name="api_token"),   # POST username + password -> token
    path("", include(router.urls)),
]
