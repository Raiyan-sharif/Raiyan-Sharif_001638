# Deploying to PythonAnywhere (free account)

1. **Create the account** at https://www.pythonanywhere.com (Beginner/free). Username below = `raiyan`.
2. **Get the code** — open a *Bash console*:
   ```bash
   git clone https://github.com/<github-user>/green-life-clinic.git
   cd green-life-clinic
   python3.12 -m venv venv && source venv/bin/activate     # pick a Python version offered by PythonAnywhere
   pip install -r requirements.txt
   ```
3. **Environment variables** — create `/home/raiyan/green-life-clinic/.env` is NOT needed; set them in the WSGI file (step 5).
4. **Database + static**:
   ```bash
   export DJANGO_SECRET_KEY='<long-random-key>' DJANGO_ALLOWED_HOSTS='raiyan.pythonanywhere.com'
   python manage.py migrate
   python manage.py loaddata clinic_db_backup.json
   python manage.py collectstatic --noinput
   ```
   (or `python manage.py createsuperuser` and add data in the Admin)
5. **Web tab → Add a new web app → Manual configuration** (same Python version).
   - *Virtualenv*: `/home/raiyan/green-life-clinic/venv`
   - *WSGI configuration file* — replace its content with:
     ```python
     import os, sys
     path = "/home/raiyan/green-life-clinic"
     if path not in sys.path:
         sys.path.insert(0, path)
     os.environ["DJANGO_SETTINGS_MODULE"] = "clinic_project.settings"
     os.environ["DJANGO_SECRET_KEY"] = "<long-random-key>"
     os.environ["DJANGO_ALLOWED_HOSTS"] = "raiyan.pythonanywhere.com"
     os.environ["DJANGO_DEBUG"] = "False"
     os.environ["DJANGO_HTTPS"] = "True"
     # real email (Gmail: create an App Password)
     os.environ["EMAIL_HOST_USER"] = "yourclinic@gmail.com"
     os.environ["EMAIL_HOST_PASSWORD"] = "<16-char app password>"
     os.environ["DEFAULT_FROM_EMAIL"] = "Green Life Clinic <yourclinic@gmail.com>"
     from django.core.wsgi import get_wsgi_application
     application = get_wsgi_application()
     ```
   - *Static files*: URL `/static/` → Directory `/home/raiyan/green-life-clinic/staticfiles`
   - Turn on **Force HTTPS**.
6. Click **Reload**. Open `https://raiyan.pythonanywhere.com/` and `https://raiyan.pythonanywhere.com/api/doctors/`.

Note: free PythonAnywhere accounts can only send SMTP mail to an allow-listed set of hosts; Gmail SMTP works. If email is blocked, the
activation link can be shown from the *Error/Server log* while demonstrating, or the account activated from the Admin.
Generate a secret key: `python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"`

## Updating after a change
```bash
cd ~/green-life-clinic && git pull && source venv/bin/activate
python manage.py migrate && python manage.py collectstatic --noinput
```
then **Reload** on the Web tab.
