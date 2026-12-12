# GitHub steps (commit after every major step)

```bash
git init
git add .gitignore requirements.txt manage.py clinic_project
git commit -m "Create Django project and settings"
# ... one commit per step (see `git log` in this repo for the history)
git branch -M main
git remote add origin https://github.com/<github-user>/green-life-clinic.git
git push -u origin main
```
`.gitignore` keeps out `venv/`, `db.sqlite3`, `staticfiles/`, `__pycache__/` and `.env`.
Use a GitHub *Personal access token* as the password when `git push` asks.
