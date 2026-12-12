from django.urls import path

from . import views

app_name = "clinic"

urlpatterns = [
    # public
    path("", views.home, name="home"),
    path("doctors/", views.doctor_list, name="doctor_list"),
    path("doctors/<int:pk>/", views.doctor_detail, name="doctor_detail"),
    path("department/<int:pk>/", views.department_doctors, name="department"),
    path("about/", views.about, name="about"),
    path("enquiry/", views.enquiry, name="enquiry"),
    # patients
    path("register/", views.register, name="register"),
    path("activate/<uidb64>/<token>/", views.activate, name="activate"),
    path("profile/", views.profile_update, name="profile"),
    path("appointments/", views.my_appointments, name="my_appointments"),
    path("appointments/new/", views.request_appointment, name="request_appointment"),
    path("appointments/<int:pk>/cancel/", views.cancel_appointment, name="cancel_appointment"),
    # staff
    path("manage/doctors/", views.DoctorManageListView.as_view(), name="manage_doctors"),
    path("manage/doctors/add/", views.DoctorCreateView.as_view(), name="doctor_add"),
    path("manage/doctors/<int:pk>/edit/", views.DoctorUpdateView.as_view(), name="doctor_edit"),
    path("manage/doctors/<int:pk>/delete/", views.DoctorDeleteView.as_view(), name="doctor_delete"),
    path("manage/appointments/", views.appointment_requests, name="appointment_requests"),
    path("manage/appointments/<int:pk>/<str:action>/", views.appointment_set_status,
         name="appointment_set_status"),
]
