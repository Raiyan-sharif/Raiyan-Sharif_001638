from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Green Life Clinic Admin"
admin.site.site_title = "Green Life Clinic"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("clinic.api.urls")),
    path("api-auth/", include("rest_framework.urls")),          # login for the browsable API
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("clinic.urls")),
]
