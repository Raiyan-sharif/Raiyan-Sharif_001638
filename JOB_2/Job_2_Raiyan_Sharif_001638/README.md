# Job 02 – Clinic Patient and Appointment Request System

Candidate: Raiyan Sharif · Database: SQLite (built into Python, driver `sqlite3`)

## Run it (Windows, PowerShell)
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata clinic_db_backup.json      # sample data + demo users
python manage.py collectstatic --noinput
$env:DJANGO_DEBUG="True"; python manage.py runserver
```
To enter the data yourself instead of loading the backup:
`python manage.py shell < shell_commands.txt` then `python manage.py createsuperuser`.

Demo accounts (from the backup): **admin / Admin@12345** (staff + superuser), **rahim / Rahim@12345** (patient).

## Where each specification item is
| # | Item | File |
|---|---|---|
| 1 | Models Department, Doctor, PatientProfile, AppointmentRequest + migration; Job 01 Python list replaced | `clinic/models.py`, `clinic/migrations/0001_initial.py` |
| 2 | Shell: single, multiple (`bulk_create`), related records, update, delete; Admin registration | `shell_commands.txt`, `clinic/admin.py` |
| 3 | Queries (related, count, order) + custom manager `Doctor.available` | `shell_commands.txt`, `clinic/models.py` |
| 4 | CBVs list/add/edit/delete doctor, staff only (`StaffRequiredMixin`) | `clinic/views.py` → `/manage/doctors/` |
| 5 | Registration form from scratch, initialised in `__init__` (labels, help texts, initial, CSS), rendered field by field | `clinic/forms.py` `PatientRegistrationForm`, `templates/registration/register.html` |
| 6 | POST, validate (matching passwords, unique username), save; partial form (phone + address) | `PatientRegistrationForm.clean*`, `PatientProfileUpdateForm` → `/profile/` |
| 7 | Model forms: appointment request (no two requests with same doctor on same date) and doctor add/edit | `AppointmentRequestForm`, `DoctorForm` |
| 8 | Custom phone field, customised built-in widgets, custom widget with options | `clinic/fields.py` (`PhoneNumberField`, `PhoneInputWidget(prefix=…, placeholder=…, css_class=…)`), `DoctorForm.Meta.widgets` |
| 9 | Built-in auth (register/login/logout); only logged-in patients request; staff approve/reject; DAO CRUD | `clinic/dao.py` `AppointmentRequestDAO`, `/accounts/login/`, `/manage/appointments/` |

## Deliverables
- Project (no venv) · `shell_commands.txt` · database export `clinic_db_backup.json` (Django `dumpdata`) and `clinic_db_backup.sql` (SQL dump)
- Tests: `python manage.py test` (10 tests)
