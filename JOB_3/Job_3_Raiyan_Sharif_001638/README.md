# Job 03 – Clinic REST API and Online Deployment (Green Life Clinic)

Candidate: Raiyan Sharif (ID: 001638) · Database: SQLite (`sqlite3`)

## Run it (Windows, PowerShell)
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata clinic_db_backup.json
python manage.py collectstatic --noinput
$env:DJANGO_DEBUG="True"; python manage.py runserver
```

Demo accounts (from backup): **admin / Admin@12345** (staff + superuser), **rahim / Rahim@12345** (patient).

## Where each specification item is
| # | Item | File / URL |
|---|---|---|
| 1 | REST API for departments & doctors (serializers + viewsets) | `clinic/api/serializers.py`, `clinic/api/views.py`, `/api/departments/`, `/api/doctors/` |
| 2 | Token auth & permissions (public read, token write, admin delete) | `clinic/api/permissions.py` (`ReadAnyoneWriteTokenDeleteAdmin`), `/api/token/` |
| 3 | Search (name/department), filter (specialization/availability), pagination (5/page) | `clinic/api/views.py` (`DoctorFilter`, `DoctorViewSet`), `clinic_project/settings.py` |
| 4 | Class diagram of all models, fields & relationships | `docs/class_diagram.png`, `docs/class_diagram.pdf`, `docs/class_diagram.dot` |
| 5 | GitHub management & `.gitignore` | `.gitignore`, `docs/GITHUB.md`, https://github.com/Raiyan-sharif/Raiyan-Sharif_001638 |
| 6 | Email activation link + appointment approve/reject email notifications | `clinic/notifications.py`, `clinic/views.py` (`activate`), `clinic/templates/emails/` |
| 7 | Tests (20 total: 10 web/form/model + 8 API + 2 email) | `clinic/tests.py`, `clinic/test_api.py` (`python manage.py test`) |
| 8 | Online deployment instructions | `docs/DEPLOYMENT.md` |

## Documentation
- API usage & curl examples: [docs/API.md](docs/API.md)
- Deployment guide: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
- GitHub workflow: [docs/GITHUB.md](docs/GITHUB.md)
