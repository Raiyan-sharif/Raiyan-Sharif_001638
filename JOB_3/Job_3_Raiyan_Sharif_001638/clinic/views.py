from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods, require_POST
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .dao import AppointmentRequestDAO
from .forms import (AppointmentRequestForm, DoctorForm, EnquiryForm,
                    PatientProfileUpdateForm, PatientRegistrationForm)
from .models import Department, Doctor, PatientProfile
from .notifications import send_activation_email, send_appointment_status_email


# ===========================================================================
# Public pages (from Job 01, now reading from the database)
# ===========================================================================
def search_doctors(query):
    qs = Doctor.objects.select_related("department")
    if query:
        qs = qs.filter(Q(name__icontains=query) | Q(specialization__icontains=query))
    return qs


def home(request):
    query = request.GET.get("q", "").strip()
    return render(request, "clinic/home.html", {
        "query": query,
        "doctors": search_doctors(query) if query else [],
        "total": Doctor.objects.count(),
        "available_count": Doctor.available.count(),
        "departments": Department.objects.annotate(n=Count("doctors")),
    })


def doctor_list(request):
    query = request.GET.get("q", "").strip()
    return render(request, "clinic/doctor_list.html",
                  {"doctors": search_doctors(query), "query": query})


def department_doctors(request, pk):
    department = get_object_or_404(Department, pk=pk)
    return render(request, "clinic/department.html", {
        "department": department,
        "doctors": department.doctors.select_related("department"),
    })


def doctor_detail(request, pk):
    doctor = get_object_or_404(Doctor.objects.select_related("department"), pk=pk)
    return render(request, "clinic/doctor_detail.html", {"doctor": doctor})


def about(request):
    return render(request, "clinic/about.html")


@require_http_methods(["GET", "POST"])
def enquiry(request):
    if request.method == "POST":
        form = EnquiryForm(request.POST)
        if form.is_valid():
            messages.success(request, f"Thank you {form.cleaned_data['name']}, "
                                      "your enquiry has been sent.")
            return redirect("clinic:enquiry")
        messages.error(request, "Please correct the errors below.")
    else:
        form = EnquiryForm(initial={"doctor": request.GET.get("doctor")})
    return render(request, "clinic/enquiry.html", {"form": form})


# ===========================================================================
# Patients: registration, profile, appointment requests
# ===========================================================================
@require_http_methods(["GET", "POST"])
def register(request):
    if request.user.is_authenticated:
        return redirect("clinic:home")
    if request.method == "POST":
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(is_active=False)          # inactive until email link is clicked
            send_activation_email(request, user)
            messages.info(request, f"Thank you {user.first_name}! We sent an activation link to "
                                   f"{user.email}. Please open it to activate your account.")
            return redirect("login")
        messages.error(request, "Please correct the errors below.")
    else:
        form = PatientRegistrationForm()
    return render(request, "registration/register.html", {"form": form})


def activate(request, uidb64, token):
    """Activate a new patient account from the emailed link."""
    User = get_user_model()
    try:
        user = User.objects.get(pk=force_str(urlsafe_base64_decode(uidb64)))
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    if user is not None and not user.is_active and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save(update_fields=["is_active"])
        login(request, user)
        messages.success(request, f"Welcome {user.first_name}! Your account is now active.")
        return redirect("clinic:my_appointments")
    messages.error(request, "The activation link is invalid or has already been used.")
    return redirect("login")


@login_required
def profile_update(request):
    profile, _ = PatientProfile.objects.get_or_create(user=request.user,
                                                      defaults={"phone": "", "address": ""})
    form = PatientProfileUpdateForm(
        request.POST if request.method == "POST" else None, instance=profile
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your phone number and address have been updated.")
        return redirect("clinic:my_appointments")
    return render(request, "clinic/profile_form.html", {"form": form})


@login_required
def my_appointments(request):
    return render(request, "clinic/my_appointments.html", {
        "appointments": AppointmentRequestDAO.list_for_patient(request.user),
    })


@login_required
def request_appointment(request):
    if request.user.is_staff:
        messages.info(request, "Staff accounts cannot request appointments.")
        return redirect("clinic:appointment_requests")
    initial = {"doctor": request.GET.get("doctor")}
    form = AppointmentRequestForm(
        request.POST if request.method == "POST" else None,
        patient=request.user,
        initial=initial,
    )
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        AppointmentRequestDAO.create(request.user, d["doctor"], d["appointment_date"], d["problem"])
        messages.success(request, "Your appointment request has been sent. Status: Pending.")
        return redirect("clinic:my_appointments")
    return render(request, "clinic/appointment_form.html", {"form": form})


@login_required
@require_POST
def cancel_appointment(request, pk):
    if AppointmentRequestDAO.delete(pk, patient=request.user):
        messages.success(request, "Your pending request was cancelled.")
    else:
        messages.error(request, "Only your own pending requests can be cancelled.")
    return redirect("clinic:my_appointments")


# ===========================================================================
# Staff: class-based views to manage doctors (logged-in staff only)
# ===========================================================================
class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Allow only logged-in staff users."""

    def test_func(self):
        return self.request.user.is_staff


class DoctorManageListView(StaffRequiredMixin, ListView):
    model = Doctor
    template_name = "clinic/manage/doctor_list.html"
    context_object_name = "doctors"
    paginate_by = 10

    def get_queryset(self):
        return Doctor.objects.select_related("department").order_by("department__name", "name")


class DoctorCreateView(StaffRequiredMixin, SuccessMessageMixin, CreateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "clinic/manage/doctor_form.html"
    success_url = reverse_lazy("clinic:manage_doctors")
    success_message = "%(name)s was added."


class DoctorUpdateView(StaffRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "clinic/manage/doctor_form.html"
    success_url = reverse_lazy("clinic:manage_doctors")
    success_message = "%(name)s was updated."


class DoctorDeleteView(StaffRequiredMixin, DeleteView):
    model = Doctor
    template_name = "clinic/manage/doctor_confirm_delete.html"
    success_url = reverse_lazy("clinic:manage_doctors")

    def form_valid(self, form):
        messages.success(self.request, f"{self.object.name} was deleted.")
        return super().form_valid(form)


# ===========================================================================
# Staff: approve or reject appointment requests (through the DAO)
# ===========================================================================
def staff_check(user):
    return user.is_active and user.is_staff


@user_passes_test(staff_check)
def appointment_requests(request):
    status = request.GET.get("status", "")
    return render(request, "clinic/manage/appointment_requests.html", {
        "appointments": AppointmentRequestDAO.list_all(status or None),
        "counts": AppointmentRequestDAO.count_by_status(),
        "status": status,
    })


def on_status_changed(request, appointment):
    """After approve/reject, email the patient."""
    send_appointment_status_email(appointment)


@user_passes_test(staff_check)
@require_POST
def appointment_set_status(request, pk, action):
    if action == "approve":
        obj = AppointmentRequestDAO.approve(pk)
    elif action == "reject":
        obj = AppointmentRequestDAO.reject(pk)
    else:
        messages.error(request, "Unknown action.")
        return redirect("clinic:appointment_requests")
    on_status_changed(request, obj)
    messages.success(request, f"Request #{obj.pk} for {obj.patient.username} is now {obj.status}.")
    return redirect(request.POST.get("next") or "clinic:appointment_requests")
