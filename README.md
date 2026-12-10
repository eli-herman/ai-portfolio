# Eli Herman · AI Portfolio

Django portfolio for MIS 4357 (Artificial Intelligence), Baylor University.
The main feature is a case study of Hermos, the desktop AI workspace built at Hermos Consulting.

## Pages
Home · Hermos · Projects (one detail page each) · Skills · Resume · About · Contact

## How it's built
- **Django 5.2** with three models: `Project` (the portfolio content), `Skill` and `ContactMessage`.
- Content is loaded by `python manage.py seed` (`portfolio/management/commands/seed.py`), which runs on every deploy.
- The contact form saves to the database; messages are read in the Django admin.
- Authentication: the Django admin at `/admin` (staff only) for editing content and reading messages.
- Project pages read live data from the GitHub API (`portfolio/github.py`), cached for an hour.
- Styling follows the Hermos app design system: icon rail, one content pane, Public Sans + Space Grotesk, 1px outlines, Sage and Ochre accents. Bootstrap 5 CSS for the grid.
- The Hermos page's diagrams are plain HTML/SVG with vanilla JavaScript (`portfolio/static/portfolio/js/hermos.js`).

## Tests
`python manage.py test` runs 7 tests: every page loads, the contact form saves and blocks bots, and a GitHub outage can't break a page. GitHub Actions runs them on every push.

## Run locally
```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate && python manage.py seed
python manage.py createsuperuser   # optional, for /admin
python manage.py runserver
```

## Deploy (Render)
Live at https://eli.hermosconsulting.com (Cloudflare DNS → Render).

New → Blueprint → this repo. `render.yaml` sets up the web service; `build.sh` installs, collects static files, migrates and seeds.
Set `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL` and `DJANGO_SUPERUSER_PASSWORD` to create the admin account.
