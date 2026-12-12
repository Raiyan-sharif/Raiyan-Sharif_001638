# Job 01 – Clinic Doctor Directory (Green Life Clinic)

Candidate: Raiyan Sharif

## Run it (Windows, PowerShell)
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
# DEBUG is False by default (real-use settings). Serve static files locally with --insecure:
python manage.py runserver --insecure
# or for development with debug on:
$env:DJANGO_DEBUG="True"; python manage.py runserver
```
Open http://127.0.0.1:8000/

## Pages (namespace `clinic`)
| URL | Name | What it does |
|---|---|---|
| `/` | `clinic:home` | Home + search (`?q=`) |
| `/doctors/?q=eye` | `clinic:doctor_list` | Doctor table, searchable by name/specialization |
| `/department/<slug>/` | `clinic:department` | Doctors of one department (`medicine`, `child-care`) |
| `/doctors/<id>/` | `clinic:doctor_detail` | Details, 404 for unknown id |
| `/about/` | `clinic:about` | About page |
| `/enquiry/` | `clinic:enquiry` | Enquiry form – GET and POST only (others → 405) |

## Checklist against the specification
- Data kept in a Python list: `clinic/data.py`
- Base template `clinic/templates/clinic/base.html`; built-in filters used: `upper`, `title`, `date`, `yesno`, `length`, `pluralize`, `truncatewords`, `timesince`, `default`, `stringformat`, `intcomma` (humanize)
- Settings for real use: `clinic` in `INSTALLED_APPS`, `ALLOWED_HOSTS`, `SECRET_KEY` and `DEBUG` from environment variables
- Static: `static/img/logo.png` (replace with the assessor's logo), `static/css/style.css`, `static/js/main.js`; `STATIC_ROOT` + `collectstatic`
- Bootstrap 5: navbar, cards, table, form classes, validation alerts
- Tests: `python manage.py test`
