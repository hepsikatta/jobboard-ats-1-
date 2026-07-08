# Pipeline — Job Board & Applicant Tracking System

A Django job board where candidates search roles, filter by skill/location, and apply
through a validated modal form — and recruiters track every application through a
live status pipeline (Applied → Under Review → Shortlisted → Rejected).

## Features

- **Job board**: Bootstrap 5 cards with company, location badge (Remote/On-site),
  salary range, and deadline warnings.
- **Instant client-side filtering**: search by title/skill, location, and job type,
  plus clickable skill chips — filters the page live, no reload.
- **Application modal**: Bootstrap modal with JS validation (email format, phone
  format, 200-char skills limit) before it ever hits the server, backed by
  Django `ModelForm` validation server-side too.
- **Resume upload**: candidates attach a PDF/Word resume when applying (validated
  client-side and server-side for type and 5MB size limit); recruiters can open it
  straight from the pipeline dashboard.
- **Recruiter dashboard**: staff-only kanban board. One click moves a candidate to
  a new stage via an AJAX call — no page reload, counts update live.
- **Animated, distinctive UI**: navy/gold theme, an animated "pipeline" motif used
  both decoratively (hero) and functionally (dashboard), scroll-friendly card
  entrance animation, respects `prefers-reduced-motion`.

## Project layout

```
jobboard/
├── manage.py
├── requirements.txt
├── render.yaml              # Render Blueprint (1-click deploy)
├── create_superuser.py      # auto-provisions a recruiter login on deploy
├── myproject/                settings, urls, wsgi
├── jobs/                     models, views, forms, admin, urls
│   └── management/commands/seed_demo.py   # demo data
├── templates/                 base.html + jobs/*.html
└── static/css/style.css, static/js/main.js
```

## Run locally

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py makemigrations jobs
python manage.py migrate
python manage.py seed_demo      # optional: adds sample companies/jobs/candidates
python manage.py createsuperuser
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` for the job board and `http://127.0.0.1:8000/dashboard/`
for the recruiter pipeline (sign in with a staff account first, via `/admin/login/`).

## Deploy to Render (free tier, under 512MB RAM)

1. Push this project to a GitHub repo.
2. In Render, choose **New → Blueprint** and point it at the repo — `render.yaml`
   configures everything automatically (build command, migrate, demo data seed,
   and superuser creation).
3. Before or after the first deploy, set the `ADMIN_PASSWORD` environment variable
   in the Render dashboard (it's marked `sync: false` so it isn't committed to git).
4. Once live, sign in at `/admin/login/` with `ADMIN_USERNAME` / `ADMIN_PASSWORD`
   (defaults: `admin` / value you set) to reach `/dashboard/`.

`WEB_CONCURRENCY=2` caps Gunicorn workers so the app stays comfortably under the
free tier's 512MB memory limit, and WhiteNoise serves static files without needing
a separate static host.

### Manual deploy (no Blueprint)

- Build command: `pip install -r requirements.txt && python manage.py collectstatic --no-input`
- Start command: `python manage.py migrate && python create_superuser.py && gunicorn myproject.wsgi:application`

## Notes

- The free tier's disk is ephemeral — SQLite data (and uploaded resumes) reset on
  redeploy, which is why `create_superuser.py` re-provisions the admin account and
  `seed_demo` can be re-run safely (it's idempotent via `get_or_create`). For
  resumes that need to survive redeploys, swap the storage backend for S3 or
  another object store (`django-storages` is the usual choice).
- For persistent data, swap `DATABASES` in `myproject/settings.py` for a managed
  Postgres instance (Render offers a free Postgres tier) and add `psycopg2-binary`
  to `requirements.txt`.
