# Prep Tracker

A daily preparation to-do list with a monthly calendar report.
Built with Python 3, Django, SQLite, plain HTML + CSS.

Pages: **/plan/** (create tasks), **/today/** (tick tasks off), **/report/** (green/red/grey calendar).

## Run locally

```bash
git clone https://github.com/<your-username>/prep_tracker.git
cd prep_tracker
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # optional, for /admin/
python manage.py runserver
```

Open http://127.0.0.1:8000/ (redirects to /today/).

Run the tests:

```bash
python manage.py test
```

## Deploy on PythonAnywhere (free plan)

1. **Push to GitHub**
   ```bash
   git init && git add . && git commit -m "Prep tracker"
   git branch -M main
   git remote add origin https://github.com/<your-username>/prep_tracker.git
   git push -u origin main
   ```
2. **Create a free "Beginner" account** at pythonanywhere.com.
3. **Clone the code** (Consoles -> Bash):
   ```bash
   git clone https://github.com/<your-username>/prep_tracker.git
   cd prep_tracker
   ```
4. **Create a virtualenv and install requirements**
   ```bash
   mkvirtualenv --python=/usr/bin/python3.10 myenv
   pip install -r requirements.txt
   ```
   (Use the Python version offered on the Web tab if 3.10 is not available.)
5. **Migrate, create admin, collect static files**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py collectstatic
   ```
6. **Create the web app**: Web tab -> Add a new web app -> **Manual configuration** -> same Python version as your virtualenv.
7. **Virtualenv path**: `/home/<username>/.virtualenvs/myenv`
8. **Source code**: `/home/<username>/prep_tracker`
9. **WSGI file**: open the WSGI configuration file link, delete everything, paste:
   ```python
   import os
   import sys

   path = "/home/<username>/prep_tracker"
   if path not in sys.path:
       sys.path.insert(0, path)

   os.environ["DJANGO_SETTINGS_MODULE"] = "prep_tracker.settings"
   os.environ["SECRET_KEY"] = "paste-a-long-random-string-here"
   os.environ["DEBUG"] = "False"
   os.environ["ALLOWED_HOSTS"] = "<username>.pythonanywhere.com"

   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```
   Generate a key with:
   `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`
10. **Static files**: Web tab -> Static files -> add URL `/static/` -> Directory `/home/<username>/prep_tracker/staticfiles`
11. **Reload** the web app and open `https://<username>.pythonanywhere.com/`.

### Updating later
```bash
cd ~/prep_tracker && git pull
workon myenv
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```
Then click **Reload** on the Web tab.

### Free plan notes
- Click "Run until 3 months from today" on the Web tab periodically, or the app is disabled.
- `DisallowedHost` error -> check `ALLOWED_HOSTS` in the WSGI file.
- 500 error -> check the **Error log** on the Web tab.
