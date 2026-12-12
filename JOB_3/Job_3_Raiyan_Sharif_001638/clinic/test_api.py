"""Job 03 tests: REST API, permissions, search/filter/pagination, emails."""
import re
from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .dao import AppointmentRequestDAO
from .models import Department, Doctor


class ApiTestBase(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.med = Department.objects.create(name="Medicine Department", floor=1)
        cls.child = Department.objects.create(name="Child Care Department", floor=2)
        rows = [
            ("Dr. Rafiq Ahmed", cls.med, "Medicine", 800, True),
            ("Dr. Salma Begum", cls.med, "Skin", 1000, False),
            ("Dr. Tanvir Hasan", cls.child, "Child", 900, True),
            ("Dr. Nusrat Jahan", cls.child, "Eye", 700, True),
        ]
        for name, dept, spec, fee, avail in rows:
            Doctor.objects.create(name=name, department=dept, specialization=spec,
                                  joining_date=date(2020, 1, 1), consultation_fee=fee,
                                  is_available=avail)
        for i in range(3):   # extra doctors so pagination has 2 pages
            Doctor.objects.create(name=f"Dr. Extra {i}", department=cls.med, specialization="Medicine",
                                  joining_date=date(2022, 1, 1), consultation_fee=500)
        cls.user = User.objects.create_user("rahim", "rahim@x.com", "Rahim@12345")
        cls.admin = User.objects.create_user("admin", "a@x.com", "Admin@12345", is_staff=True)
        cls.user_token = Token.objects.create(user=cls.user)
        cls.admin_token = Token.objects.create(user=cls.admin)

    def auth(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    def new_doctor(self):
        return {"name": "Dr. New", "department": self.child.pk, "specialization": "Eye",
                "joining_date": "2025-01-01", "consultation_fee": "650.00", "is_available": True}


class PermissionTests(ApiTestBase):
    def test_1_anyone_can_read(self):
        r = self.client.get("/api/doctors/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["count"], 7)
        self.assertEqual(self.client.get("/api/departments/").status_code, 200)

    def test_2_anonymous_cannot_add(self):
        r = self.client.post("/api/doctors/", self.new_doctor(), format="json")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_3_token_user_can_add_and_update_but_not_delete(self):
        self.auth(self.user_token)
        r = self.client.post("/api/doctors/", self.new_doctor(), format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        pk = r.data["id"]
        r = self.client.patch(f"/api/doctors/{pk}/", {"consultation_fee": "750"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["consultation_fee"], "750.00")
        r = self.client.delete(f"/api/doctors/{pk}/")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_4_admin_can_delete(self):
        self.auth(self.admin_token)
        pk = Doctor.objects.get(name="Dr. Extra 0").pk
        self.assertEqual(self.client.delete(f"/api/doctors/{pk}/").status_code, 204)

    def test_5_obtain_token(self):
        r = self.client.post("/api/token/", {"username": "rahim", "password": "Rahim@12345"})
        self.assertEqual(r.data["token"], self.user_token.key)


class SearchFilterPaginationTests(ApiTestBase):
    def test_pagination_5_per_page(self):
        r = self.client.get("/api/doctors/")
        self.assertEqual(len(r.data["results"]), 5)
        self.assertIsNotNone(r.data["next"])
        self.assertEqual(len(self.client.get("/api/doctors/?page=2").data["results"]), 2)

    def test_search_name_and_department(self):
        r = self.client.get("/api/doctors/?search=tanvir")
        self.assertEqual([d["name"] for d in r.data["results"]], ["Dr. Tanvir Hasan"])
        r = self.client.get("/api/doctors/?search=child care")
        self.assertEqual(r.data["count"], 2)

    def test_filter_specialization_and_availability(self):
        r = self.client.get("/api/doctors/?specialization=Skin&is_available=false")
        self.assertEqual([d["name"] for d in r.data["results"]], ["Dr. Salma Begum"])
        r = self.client.get("/api/doctors/?is_available=true&specialization=Medicine")
        self.assertEqual(r.data["count"], 4)


class EmailTests(TestCase):
    def setUp(self):
        dept = Department.objects.create(name="Medicine Department", floor=1)
        self.doctor = Doctor.objects.create(name="Dr. Rafiq Ahmed", department=dept,
                                            specialization="Medicine", joining_date=date(2016, 5, 1),
                                            consultation_fee=800)

    def test_activation_flow(self):
        self.client.post(reverse("clinic:register"), {
            "username": "karim", "first_name": "Karim", "email": "karim@x.com",
            "phone": "01812345678", "address": "Dhaka",
            "password1": "Strong@pass1", "password2": "Strong@pass1"})
        user = User.objects.get(username="karim")
        self.assertFalse(user.is_active)
        self.assertEqual(len(mail.outbox), 1)
        link = re.search(r"http://testserver(\S+)", mail.outbox[0].body).group(1)
        r = self.client.get(link, follow=True)
        self.assertContains(r, "now active")
        user.refresh_from_db()
        self.assertTrue(user.is_active)
        # the link works only once
        self.assertContains(self.client.get(link, follow=True), "invalid")

    def test_status_email(self):
        patient = User.objects.create_user("rahim", "rahim@x.com", "Rahim@12345")
        staff = User.objects.create_user("staff", "s@x.com", "Staff@12345", is_staff=True)
        a = AppointmentRequestDAO.create(patient, self.doctor, date.today() + timedelta(days=2), "Cough")
        self.client.force_login(staff)
        self.client.post(reverse("clinic:appointment_set_status", args=[a.pk, "reject"]))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["rahim@x.com"])
        self.assertIn("REJECTED", mail.outbox[0].body)


class PatientAndAppointmentApiTests(ApiTestBase):
    def test_register_and_activate_api(self):
        r = self.client.post("/api/register/", {
            "username": "sadia",
            "first_name": "Sadia",
            "email": "sadia@x.com",
            "phone": "+88 01912-345678",
            "address": "Banani, Dhaka",
            "password1": "Strong@pass1",
            "password2": "Strong@pass1",
        }, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertFalse(r.data["is_active"])
        self.assertEqual(len(mail.outbox), 1)
        path = re.search(r"http://testserver(\S+)", mail.outbox[0].body).group(1)
        api_path = path.replace("/activate/", "/api/activate/")
        self.assertEqual(self.client.get(api_path).status_code, status.HTTP_200_OK)
        self.assertTrue(User.objects.get(username="sadia").is_active)

    def test_profile_api_read_and_update(self):
        self.auth(self.user_token)
        r = self.client.get("/api/profile/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        r = self.client.patch("/api/profile/", {"phone": "01712345678", "address": "Uttara"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["phone"], "01712345678")
        self.assertEqual(r.data["address"], "Uttara")

    def test_appointment_api_flow(self):
        day = (date.today() + timedelta(days=3)).isoformat()
        doc_id = Doctor.objects.get(name="Dr. Rafiq Ahmed").pk

        # Patient creates appointment
        self.auth(self.user_token)
        r = self.client.post("/api/appointments/", {
            "doctor": doc_id,
            "appointment_date": day,
            "problem": "Fever for 2 days",
        }, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        appt_id = r.data["id"]

        # Duplicate date with same doctor is rejected
        r_dup = self.client.post("/api/appointments/", {
            "doctor": doc_id,
            "appointment_date": day,
            "problem": "Again",
        }, format="json")
        self.assertEqual(r_dup.status_code, status.HTTP_400_BAD_REQUEST)

        # Patient cannot approve
        r_forbid = self.client.post(f"/api/appointments/{appt_id}/approve/")
        self.assertEqual(r_forbid.status_code, status.HTTP_403_FORBIDDEN)

        # Admin approves and sends email
        self.auth(self.admin_token)
        r_ok = self.client.post(f"/api/appointments/{appt_id}/approve/")
        self.assertEqual(r_ok.status_code, status.HTTP_200_OK)
        self.assertEqual(r_ok.data["status"], "Approved")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("APPROVED", mail.outbox[0].body)
