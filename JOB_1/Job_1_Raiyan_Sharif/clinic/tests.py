from django.test import TestCase
from django.urls import reverse


class Job01Tests(TestCase):
    def test_pages_load(self):
        for name in ["home", "doctor_list", "about", "enquiry"]:
            self.assertEqual(self.client.get(reverse(f"clinic:{name}")).status_code, 200)

    def test_search(self):
        r = self.client.get(reverse("clinic:doctor_list"), {"q": "child"})
        self.assertContains(r, "Dr. Tanvir Hasan")
        self.assertNotContains(r, "Dr. Rafiq Ahmed")

    def test_department(self):
        r = self.client.get(reverse("clinic:department", args=["child-care"]))
        self.assertContains(r, "Dr. Nusrat Jahan")
        self.assertEqual(self.client.get("/department/xyz/").status_code, 404)

    def test_detail_and_404(self):
        self.assertContains(self.client.get(reverse("clinic:doctor_detail", args=[1])), "Dr. Rafiq Ahmed")
        self.assertEqual(self.client.get(reverse("clinic:doctor_detail", args=[99])).status_code, 404)

    def test_enquiry_methods(self):
        url = reverse("clinic:enquiry")
        self.assertEqual(self.client.put(url).status_code, 405)
        r = self.client.post(url, {"name": "", "email": "x", "message": "hi"})
        self.assertContains(r, "is-invalid")
        r = self.client.post(url, {"name": "Rahim", "email": "r@x.com", "message": "Need an appointment"}, follow=True)
        self.assertContains(r, "Thank you Rahim")
