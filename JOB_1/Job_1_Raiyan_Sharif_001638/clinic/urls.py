from django.urls import path

from . import views

app_name = "clinic"          # URL namespace

urlpatterns = [
    path("", views.home, name="home"),
    path("doctors/", views.doctor_list, name="doctor_list"),
    path("doctors/<int:doctor_id>/", views.doctor_detail, name="doctor_detail"),
    path("department/<slug:dept_slug>/", views.department_doctors, name="department"),
    path("about/", views.about, name="about"),
    path("enquiry/", views.enquiry, name="enquiry"),
]
