# Eli Herman · AI Portfolio

Django portfolio for MIS 4357 (Artificial Intelligence), Baylor University.
The main feature is a case study of Hermos, the desktop AI workspace built at Hermos Consulting.

## Pages
Home · Hermos · Projects (with one detail page each) · About · Skills · Resume · Contact · Admin login

## How it's built
- **Django 5.2** with three models: `Project` (the portfolio content), `Skill` and `ContactMessage`.
- Content is loaded by `python manage.py seed` (`portfolio/management/commands/seed.py`), which runs on every deploy.
- The contact form saves to the database; messages are read in the Django admin.
- Authentication: Django admin plus a login page. Staff see "Edit in admin" links.
- Styling follows the Hermos app design system: Public Sans + Space Grotesk, flat cards with 1px outlines, Sage and Ochre accents. Bootstrap 5 for the grid.
- The Hermos page's diagrams are plain HTML/SVG with vanilla JavaScript (`portfolio/static/portfolio/js/hermos.js`).

## Run locally
```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate && python manage.py seed
python manage.py createsuperuser   # optional, for /admin
python manage.py runserver
```

## Deploy (Render)
New → Blueprint → this repo. `render.yaml` sets up the web service; `build.sh` installs, collects static files, migrates and seeds.
Set `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL` and `DJANGO_SUPERUSER_PASSWORD` to create the admin account.
