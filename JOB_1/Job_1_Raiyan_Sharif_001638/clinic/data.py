"""Annexure-A sample data - kept in a Python list (no model in Job 01)."""
from datetime import date

DOCTORS = [
    {
        "id": 1,
        "name": "Dr. Rafiq Ahmed",
        "department": "Medicine Department",
        "dept_slug": "medicine",
        "specialization": "Medicine",
        "joining_date": date(2016, 5, 1),
        "fee": 800,
        "available": True,
    },
    {
        "id": 2,
        "name": "Dr. Salma Begum",
        "department": "Medicine Department",
        "dept_slug": "medicine",
        "specialization": "Skin",
        "joining_date": date(2019, 8, 15),
        "fee": 1000,
        "available": False,
    },
    {
        "id": 3,
        "name": "Dr. Tanvir Hasan",
        "department": "Child Care Department",
        "dept_slug": "child-care",
        "specialization": "Child",
        "joining_date": date(2014, 1, 10),
        "fee": 900,
        "available": True,
    },
    {
        "id": 4,
        "name": "Dr. Raiyan Sharif",
        "department": "Child Care Department",
        "dept_slug": "child-care",
        "specialization": "Eye",
        "joining_date": date(2021, 3, 20),
        "fee": 700,
        "available": True,
    },
     {
        "id": 5,
        "name": "Dr. X",
        "department": "Child Care Department",
        "dept_slug": "child-care",
        "specialization": "Eye",
        "joining_date": date(2021, 3, 20),
        "fee": 700,
        "available": True,
    },
    {
        "id": 6,
        "name": "Dr. X",
        "department": "Child Care Department",
        "dept_slug": "child-care",
        "specialization": "Eye",
        "joining_date": date(2021, 3, 20),
        "fee": 700,
        "available": True,
    },
]

DEPARTMENTS = {
    "medicine": "Medicine Department",
    "child-care": "Child Care Department",
}


def search_doctors(query):
    """Return doctors whose name or specialization contains the query."""
    if not query:
        return DOCTORS
    q = query.lower()
    return [
        d for d in DOCTORS
        if q in d["name"].lower() or q in d["specialization"].lower()
    ]


def get_doctor(doctor_id):
    return next((d for d in DOCTORS if d["id"] == doctor_id), None)
