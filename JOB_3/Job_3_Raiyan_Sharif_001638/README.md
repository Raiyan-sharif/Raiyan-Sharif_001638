# Job 03 – Clinic REST API and Online Deployment (Green Life Clinic)

Candidate: Raiyan Sharif (ID: 001638) · Database: SQLite (`sqlite3`)

Job 03 exposes a complete **Django REST Framework (DRF)** API with Token Authentication so every clinic workflow (departments, doctors, patient registration/activation, profile updates, and appointment requests) can be tested directly in **Postman** (as well as through the web UI).

---

## 1. Setup & Run Locally (Windows PowerShell)

```powershell
cd E:\Projects\Raiyan-Sharif_001638\JOB_3\Job_3_Raiyan_Sharif_001638
E:\Projects\Raiyan-Sharif_001638\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata clinic_db_backup.json
python manage.py collectstatic --noinput
```

### Start the Server
`clinic_project/settings.py` automatically loads a local `.env` file (see `.env.example`, ignored by `.gitignore`):
- **With `.env` configured (or Gmail SMTP env vars):**
  ```powershell
  python manage.py runserver
  ```
- **Or via PowerShell variables directly:**
  ```powershell
  $env:EMAIL_HOST_USER="yourgmail@gmail.com"
  $env:EMAIL_HOST_PASSWORD="<16-char-google-app-password>"
  $env:DEFAULT_FROM_EMAIL="Green Life Clinic <yourgmail@gmail.com>"
  $env:DJANGO_DEBUG="True"
  python manage.py runserver
  ```

Base API URL: `http://127.0.0.1:8000/api/`

Demo accounts (from `clinic_db_backup.json`):
- **Admin (staff + superuser):** `admin` / `Admin@12345`
- **Patient:** `rahim` / `Rahim@12345`

---

## 2. Quick Import in Postman

1. Open **Postman** → click **Import** → select **`docs/Green_Life_Clinic_Postman_Collection.json`**.
2. Run **1. Auth & Account → Get Patient Token** and **Get Admin Token** first — their test scripts automatically save `{{patient_token}}` and `{{admin_token}}` into collection variables for all other requests.

---

## 3. Manual Postman Testing Guide (Step-by-Step)

> **Important Postman Header Rules:**
> - For authenticated requests, add Header:
>   - Key: `Authorization`
>   - Value: `Token <your_token_here>` *(Note: keyword is `Token`, NOT `Bearer`)*
> - For `POST` / `PUT` / `PATCH` JSON bodies, choose **Body → raw → JSON** (`Content-Type: application/json`).

### Step A — Obtain Auth Tokens
1. **Patient Token**
   - `POST` `http://127.0.0.1:8000/api/token/`
   - Body (raw JSON):
     ```json
     {
       "username": "rahim",
       "password": "Rahim@12345"
     }
     ```
   - Expected: `200 OK` with `{"token": "..."}`

2. **Admin Token**
   - `POST` `http://127.0.0.1:8000/api/token/`
   - Body (raw JSON):
     ```json
     {
       "username": "admin",
       "password": "Admin@12345"
     }
     ```
   - Expected: `200 OK` with `{"token": "..."}`

---

### Step B — Test Public Read, Search, Filter & Pagination (No Token Needed)
- **List all departments:** `GET` `http://127.0.0.1:8000/api/departments/` (`200 OK`)
- **List doctors (paginated, 5 per page):** `GET` `http://127.0.0.1:8000/api/doctors/?page=1` (`200 OK`)
- **Search by doctor name:** `GET` `http://127.0.0.1:8000/api/doctors/?search=tanvir`
- **Search by department name:** `GET` `http://127.0.0.1:8000/api/doctors/?search=child care`
- **Filter by specialization & availability:** `GET` `http://127.0.0.1:8000/api/doctors/?specialization=Child&is_available=true`
- **Order by fee descending:** `GET` `http://127.0.0.1:8000/api/doctors/?ordering=-consultation_fee`

---

### Step C — Test Doctor & Department Permissions
1. **Anonymous POST (should fail):**
   - `POST` `http://127.0.0.1:8000/api/doctors/` without `Authorization` header → **`401 Unauthorized`**
2. **Add Doctor (any Token):**
   - `POST` `http://127.0.0.1:8000/api/doctors/`
   - Header: `Authorization: Token <PATIENT_OR_ADMIN_TOKEN>`
   - Body (raw JSON):
     ```json
     {
       "name": "Dr. Karim Hossain",
       "department": 1,
       "specialization": "Medicine",
       "joining_date": "2025-01-15",
       "consultation_fee": "650.00",
       "is_available": true
     }
     ```
   - Expected: **`201 Created`**
3. **Update Doctor (any Token):**
   - `PATCH` `http://127.0.0.1:8000/api/doctors/5/`
   - Header: `Authorization: Token <PATIENT_OR_ADMIN_TOKEN>`
   - Body (raw JSON): `{"consultation_fee": "750.00"}`
   - Expected: **`200 OK`**
4. **Delete Doctor (Admin Only):**
   - `DELETE` `http://127.0.0.1:8000/api/doctors/5/` with **patient token** → **`403 Forbidden`**
   - `DELETE` `http://127.0.0.1:8000/api/doctors/5/` with **admin token** → **`204 No Content`**

---

### Step D — Patient Registration, Activation & Profile via API
1. **Register a new patient (sends activation email):**
   - `POST` `http://127.0.0.1:8000/api/register/`
   - Body (raw JSON):
     ```json
     {
       "username": "karim102",
       "first_name": "Karim",
       "last_name": "Uddin",
       "email": "karim@example.com",
       "phone": "01812345678",
       "address": "Dhanmondi, Dhaka",
       "password1": "Strong@pass1",
       "password2": "Strong@pass1"
     }
     ```
   - Expected: **`201 Created`** (`"is_active": false`). Open the activation link from your email/terminal (or call `GET /api/activate/<uidb64>/<token>/` → `200 OK`), then get a token at `/api/token/`.
2. **View / Update Profile:**
   - `GET` `http://127.0.0.1:8000/api/profile/` (Header: `Authorization: Token <PATIENT_TOKEN>`) → `200 OK`
   - `PATCH` `http://127.0.0.1:8000/api/profile/` (Header: `Authorization: Token <PATIENT_TOKEN>`)
     ```json
     {
       "phone": "01712345678",
       "address": "Uttara, Dhaka"
     }
     ```
   - Expected: **`200 OK`**

---

### Step E — Appointment Requests & Staff Approve/Reject via API
1. **Patient creates appointment request:**
   - `POST` `http://127.0.0.1:8000/api/appointments/`
   - Header: `Authorization: Token <PATIENT_TOKEN>`
   - Body (raw JSON):
     ```json
     {
       "doctor": 1,
       "appointment_date": "2026-12-25",
       "problem": "Fever for 2 days"
     }
     ```
   - Expected: **`201 Created`** (`"status": "Pending"`). Sending the same `doctor` + `appointment_date` again returns **`400 Bad Request`**.
2. **List appointments:**
   - `GET` `http://127.0.0.1:8000/api/appointments/`
   - Patient token sees only their own requests; Admin token sees all requests (supports `?status=Pending`).
3. **Staff Approve / Reject (triggers notification email):**
   - `POST` `http://127.0.0.1:8000/api/appointments/1/approve/` (Header: `Authorization: Token <ADMIN_TOKEN>`) → **`200 OK`**
   - `POST` `http://127.0.0.1:8000/api/appointments/1/reject/` (Header: `Authorization: Token <ADMIN_TOKEN>`) → **`200 OK`**
   - Calling `/approve/` or `/reject/` with a patient token returns **`403 Forbidden`**.
4. **Cancel own pending appointment:**
   - `DELETE` `http://127.0.0.1:8000/api/appointments/1/` (Header: `Authorization: Token <PATIENT_TOKEN>`) → **`204 No Content`** if still `Pending`.

---

## 4. All Endpoints Summary

| Method | Endpoint | Auth Required | Purpose |
|---|---|---|---|
| `POST` | `/api/token/` | Public | Obtain auth token |
| `POST` | `/api/register/` | Public | Register patient + send activation email |
| `GET` | `/api/activate/<uidb64>/<token>/` | Public | Activate patient account |
| `GET`, `PATCH` | `/api/profile/` | Token | View / update patient phone & address |
| `GET` | `/api/departments/`, `/api/departments/<id>/` | Public | List / retrieve departments |
| `POST`, `PATCH` | `/api/departments/` | Token | Create / update department |
| `DELETE` | `/api/departments/<id>/` | Admin Token | Delete department |
| `GET` | `/api/doctors/`, `/api/doctors/<id>/` | Public | Search, filter & paginate (5/page) doctors |
| `POST`, `PATCH` | `/api/doctors/`, `/api/doctors/<id>/` | Token | Add / update doctor |
| `DELETE` | `/api/doctors/<id>/` | Admin Token | Delete doctor |
| `GET`, `POST` | `/api/appointments/` | Token | List / create appointment requests |
| `DELETE` | `/api/appointments/<id>/` | Token | Cancel own pending request (or admin delete) |
| `POST` | `/api/appointments/<id>/approve/` | Admin Token | Approve request + email patient |
| `POST` | `/api/appointments/<id>/reject/` | Admin Token | Reject request + email patient |

---

## 5. Specification Checklist & Other Docs
- **Models & Class Diagram:** `docs/class_diagram.png`, `docs/class_diagram.pdf`, `docs/class_diagram.dot`
- **Postman Collection:** `docs/Green_Life_Clinic_Postman_Collection.json`
- **API Reference (`curl`):** [docs/API.md](docs/API.md)
- **Deployment Guide:** [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
- **GitHub Repo:** https://github.com/Raiyan-sharif/Raiyan-Sharif_001638
- **Run Automated Tests:** `python manage.py test`
