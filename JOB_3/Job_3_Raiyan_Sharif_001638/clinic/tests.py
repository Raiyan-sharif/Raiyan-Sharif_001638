from datetime import date, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .dao import AppointmentRequestDAO
from .forms import AppointmentRequestForm, PatientRegistrationForm
from .models import AppointmentRequest, Department, Doctor


class ClinicTestBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.med = Department.objects.create(name="Medicine Department", floor=1)
        cls.child = Department.objects.create(name="Child Care Department", floor=2)
        cls.rafiq = Doctor.objects.create(name="Dr. Rafiq Ahmed", department=cls.med,
                                          specialization="Medicine", joining_date=date(2016, 5, 1),
                                          consultation_fee=800, is_available=True)
        cls.salma = Doctor.objects.create(name="Dr. Salma Begum", department=cls.med,
                                          specialization="Skin", joining_date=date(2019, 8, 15),
                                          consultation_fee=1000, is_available=False)
        cls.staff = User.objects.create_user("staff", "s@x.com", "Staff@12345", is_staff=True)
        cls.patient = User.objects.create_user("rahim", "r@x.com", "Rahim@12345")
        cls.tomorrow = date.today() + timedelta(days=1)


class PublicPagesTests(ClinicTestBase):
    def test_pages(self):
        for url in ["/", "/doctors/", "/about/", "/enquiry/", f"/department/{self.med.pk}/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertContains(self.client.get("/doctors/?q=skin"), "Dr. Salma Begum")
        self.assertEqual(self.client.get("/doctors/999/").status_code, 404)
        self.assertEqual(self.client.delete("/enquiry/").status_code, 405)

    def test_custom_manager(self):
        self.assertEqual(list(Doctor.available.all()), [self.rafiq])


class RegistrationTests(ClinicTestBase):
    def data(self, **kw):
        d = {"username": "karim", "first_name": "Karim", "email": "k@x.com",
             "phone": "+88 01812-345678", "address": "Dhaka",
             "password1": "Strong@pass1", "password2": "Strong@pass1"}
        d.update(kw)
        return d

    def test_password_mismatch_and_unique_username(self):
        f = PatientRegistrationForm(self.data(password2="nope", username="rahim"))
        self.assertFalse(f.is_valid())
        self.assertIn("password2", f.errors)
        self.assertIn("username", f.errors)

    def test_invalid_phone(self):
        f = PatientRegistrationForm(self.data(phone="12345"))
        self.assertIn("phone", f.errors)

    def test_register_creates_profile(self):
        r = self.client.post(reverse("clinic:register"), self.data(), follow=True)
        self.assertContains(r, "activation link")
        user = User.objects.get(username="karim")
        self.assertFalse(user.is_active)
        self.assertEqual(user.patient_profile.phone, "01812345678")


class AppointmentTests(ClinicTestBase):
    def test_login_required(self):
        r = self.client.get(reverse("clinic:request_appointment"))
        self.assertEqual(r.status_code, 302)

    def test_duplicate_request_rejected(self):
        AppointmentRequestDAO.create(self.patient, self.rafiq, self.tomorrow, "Fever")
        f = AppointmentRequestForm({"doctor": self.rafiq.pk, "appointment_date": self.tomorrow,
                                    "problem": "Again"}, patient=self.patient)
        self.assertFalse(f.is_valid())
        self.assertIn("already requested", str(f.non_field_errors()))

    def test_staff_approve(self):
        a = AppointmentRequestDAO.create(self.patient, self.rafiq, self.tomorrow, "Fever")
        self.client.login(username="staff", password="Staff@12345")
        self.client.post(reverse("clinic:appointment_set_status", args=[a.pk, "approve"]))
        a.refresh_from_db()
        self.assertEqual(a.status, AppointmentRequest.Status.APPROVED)


class StaffDoctorViewTests(ClinicTestBase):
    def test_patient_forbidden(self):
        self.client.login(username="rahim", password="Rahim@12345")
        self.assertEqual(self.client.get(reverse("clinic:doctor_add")).status_code, 403)

    def test_staff_crud(self):
        self.client.login(username="staff", password="Staff@12345")
        r = self.client.post(reverse("clinic:doctor_add"), {
            "name": "New Doctor", "department": self.child.pk, "specialization": "Eye",
            "joining_date": "2025-01-01", "consultation_fee": "600", "is_available": "on"})
        self.assertRedirects(r, reverse("clinic:manage_doctors"))
        doc = Doctor.objects.get(name="Dr. New Doctor")
        self.client.post(reverse("clinic:doctor_delete", args=[doc.pk]))
        self.assertFalse(Doctor.objects.filter(pk=doc.pk).exists())
