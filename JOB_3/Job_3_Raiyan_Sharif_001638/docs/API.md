# Green Life Clinic REST API

Base URL (local): `http://127.0.0.1:8000/api/` · Live: `https://<your-username>.pythonanywhere.com/api/`

| Method | Endpoint | Who |
|---|---|---|
| POST | `/api/token/` (username, password) | anyone → returns `{"token": "..."}` |
| POST | `/api/register/` | anyone → register patient + email activation link |
| GET | `/api/activate/<uidb64>/<token>/` | anyone → activate account |
| GET / PATCH | `/api/profile/` | user with a token → view/update phone & address |
| GET | `/api/departments/`, `/api/departments/<id>/` | anyone |
| GET | `/api/doctors/`, `/api/doctors/<id>/` | anyone |
| POST / PUT / PATCH | `/api/doctors/`, `/api/doctors/<id>/` | user with a token |
| DELETE | `/api/doctors/<id>/` | admin (staff) only |
| GET / POST / DELETE | `/api/appointments/`, `/api/appointments/<id>/` | user with a token |
| POST | `/api/appointments/<id>/approve/` or `reject/` | admin (staff) only → updates status + emails patient |

Search, filter, pagination (5 per page):
```
/api/doctors/?search=tanvir              # name
/api/doctors/?search=child care          # department
/api/doctors/?specialization=Eye
/api/doctors/?is_available=true
/api/doctors/?specialization=Child&is_available=true&page=1
/api/doctors/?ordering=-consultation_fee
```

## curl examples (Windows: use `curl.exe`)
```bash
# 1. get a token
curl -X POST http://127.0.0.1:8000/api/token/ -d "username=rahim&password=Rahim@12345"

# 2. read (no token)
curl http://127.0.0.1:8000/api/doctors/?search=nusrat

# 3. add a doctor (token)
curl -X POST http://127.0.0.1:8000/api/doctors/ -H "Authorization: Token <TOKEN>" -H "Content-Type: application/json" -d "{\"name\":\"Dr. Karim\",\"department\":1,\"specialization\":\"Medicine\",\"joining_date\":\"2025-01-01\",\"consultation_fee\":\"600\",\"is_available\":true}"

# 4. update (token)
curl -X PATCH http://127.0.0.1:8000/api/doctors/5/ -H "Authorization: Token <TOKEN>" -H "Content-Type: application/json" -d "{\"consultation_fee\":\"650\"}"

# 5. delete - 403 for a normal user, 204 for admin
curl -X DELETE http://127.0.0.1:8000/api/doctors/5/ -H "Authorization: Token <ADMIN_TOKEN>"
```
In Postman: Headers → `Authorization: Token <TOKEN>`.
