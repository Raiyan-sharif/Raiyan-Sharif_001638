from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .data import DEPARTMENTS, DOCTORS, get_doctor, search_doctors


def home(request):
    """Home page with a search box (query string ?q=)."""
    query = request.GET.get("q", "").strip()
    context = {
        "query": query,
        "doctors": search_doctors(query) if query else [],
        "total": len(DOCTORS),
        "available_count": sum(1 for d in DOCTORS if d["available"]),
        "departments": DEPARTMENTS,
    }
    return render(request, "clinic/home.html", context)


def doctor_list(request):
    """All doctors, searchable by name and specialization (?q=)."""
    query = request.GET.get("q", "").strip()
    doctors = search_doctors(query)
    return render(request, "clinic/doctor_list.html",
                  {"doctors": doctors, "query": query})


def department_doctors(request, dept_slug):
    """Doctors of one department, chosen by URL parameter."""
    if dept_slug not in DEPARTMENTS:
        raise Http404("Department not found")
    doctors = [d for d in DOCTORS if d["dept_slug"] == dept_slug]
    return render(request, "clinic/department.html", {
        "department": DEPARTMENTS[dept_slug],
        "doctors": doctors,
    })


def doctor_detail(request, doctor_id):
    """Details of one doctor; returns 404 for an unknown id."""
    doctor = get_doctor(doctor_id)
    if doctor is None:
        raise Http404("Doctor not found")
    return render(request, "clinic/doctor_detail.html", {"doctor": doctor})


def about(request):
    return render(request, "clinic/about.html")


@require_http_methods(["GET", "POST"])     # any other method -> 405
def enquiry(request):
    """Enquiry page - accepts only GET and POST."""
    errors = {}
    data = {"name": "", "email": "", "doctor": "", "message": ""}
    if request.method == "POST":
        for key in data:
            data[key] = request.POST.get(key, "").strip()
        if not data["name"]:
            errors["name"] = "Please enter your name."
        if "@" not in data["email"]:
            errors["email"] = "Please enter a valid email address."
        if len(data["message"]) < 10:
            errors["message"] = "Message must be at least 10 characters."
        if not errors:
            messages.success(
                request,
                f"Thank you {data['name']}, your enquiry has been sent. "
                "We will contact you soon.",
            )
            return redirect("clinic:enquiry")   # Post/Redirect/Get
        messages.error(request, "Please correct the errors below.")
    return render(request, "clinic/enquiry.html", {
        "data": data, "errors": errors, "doctors": DOCTORS,
    })
