# TrainingHub Backend

Django + DRF backend for **TrainingHub**, a Merojob training marketplace. Verified institutes publish
trainings (physical, online or hybrid), admins review them, and visitors browse and send enquiries
without an account. The frontend is a separate Next.js project.

## Docs

| File                                                                               | What it is                                                    |
| ---------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| [docs/Training for Merojob (PRD).md](docs/Training%20for%20Merojob%20%28PRD%29.md) | Product requirements                                          |
| [docs/System Design.md](docs/System%20Design.md)                                   | Architecture, decisions made, open questions                  |
| [CLAUDE.md](CLAUDE.md)                                                             | Conventions, commands and landmines (read this before coding) |

## Stack

Python 3.12, Django 5.2, DRF, simplejwt (RS256), PostgreSQL, Redis (cache, throttling, django-q2 broker).

## Setup

You need Python 3.12, PostgreSQL and Redis running locally.

```sh
# 1. virtual environment and dependencies
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements/dev.txt

# 2. local settings (gitignored): copy, then edit the DATABASES block
cp config/settings/env.sample.py config/settings/env.py

# 3. create an empty PostgreSQL database with the name/user/password you put in env.py

# 4. JWT signing keys (gitignored, once per checkout)
python manage.py generate_rsa_keys

# 5. database and first user
python manage.py migrate
python manage.py load_locations       # Nepal provinces / districts / municipalities
python manage.py load_categories      # the 13 starter training categories
python manage.py createsuperuser      # creates the one and only Super Admin

# 6. run
python manage.py runserver
```

Check it works: open `http://localhost:8000/api/root/` (Swagger UI, only when `DEBUG=True`). The root `http://localhost:8000/` returns 404 on purpose.

Optional settings are environment variables with defaults: `REDIS_URL` (`redis://localhost:6379/0`),
`EMAIL_*`, `DEFAULT_FROM_EMAIL`, `RECAPTCHA_SECRET_KEY`, `FRONTEND_BASE_URL` (`http://localhost:3000`, used in
staff invitation links and as the default CORS origin).

To run with `DEBUG=false` set `SECRET_KEY` (required) and `ALLOWED_HOSTS` (comma-separated), and `CORS_ALLOWED_ORIGINS` for
any frontend origin besides `FRONTEND_BASE_URL`. `DEBUG=false` also turns on https redirect, secure cookies and HSTS; behind
a proxy that ends TLS add `TRUST_X_FORWARDED_PROTO=true`.

The public write endpoints (enquiry submit, institute registration and its one-time codes) accept a request from the
frontend's origin (`FRONTEND_BASE_URL` / `CORS_ALLOWED_ORIGINS`) or one that sends an `App-Key` header. Create a key in the Django admin
(Distributed app keys > Add) and give it to the client, for example the Next.js server or a mobile app.

Institute verification documents are stored in `private_media/` in the project root (created on first upload,
gitignored, never served by URL). Staff invitation emails are sent by the background worker, so run
`python manage.py qcluster` (needs Redis); with the default console email backend the email appears in that terminal.
The worker also refreshes training search data after an institute, category or location is renamed.

Trainings expire after their end date only if `expire_trainings` runs daily: in the Django admin, add a Django Q
"Scheduled task" for `apps.training.tasks.expire_trainings` with schedule type Daily (or run
`python manage.py expire_trainings` from cron).

## Everyday commands

| Task                    | Command                                                                          |
| ----------------------- | -------------------------------------------------------------------------------- |
| Run tests               | `python manage.py test`                                                          |
| Check before committing | `python manage.py check` and `python manage.py makemigrations --check --dry-run` |
| Create migrations       | `python manage.py makemigrations` then `python manage.py migrate`                |
| Background worker       | `python manage.py qcluster`                                                      |
| Reload location data    | `python manage.py load_locations` (safe to re-run)                               |
| Load starter categories | `python manage.py load_categories` (safe to re-run)                              |
| Expire past trainings   | `python manage.py expire_trainings` (safe to re-run)                             |

Tests create their own test database, so the PostgreSQL user needs permission to create databases.
Redis must be running (throttling uses it).

## Project layout

```
config/       settings (base.py + your local env.py), urls, exception handler
apps/
  api/v1/     mounts each app's URLs under /api/v1/
  common/     base models, base viewsets, shared serializers and validators; Nepal locations (province / district /
              municipality) and training categories, with their loaders and APIs
  users/      User model, roles and permissions, JWT auth
  training/   trainings, weekly class slots, curriculum, search; public and portal APIs
  faq/        a training's questions and answers (no URLs: they travel inside the training's JSON)
  institutes/ institutes, staff and invitations, documents, locations, gallery; public and portal APIs
  enquiries/  visitors' enquiries and interests, internal notes, status changes; public submit and portal APIs
  notification/ in-app inbox and email for institute staff and admins (`/api/v1/notifications/`)
  app_key/    `App-Key` header for the public write endpoints
  control_panel/ the admin API (`/api/v1/admin/`): categories, institute and training review, enquiries monitor, dashboard counts
docs/         PRD and system design
design/       UI prototypes (bundled HTML, decode before searching)
```

Planned apps: `analytics`.

## Users API (`/api/v1/user/`)

| Endpoint                                            | Who                                                     |
| --------------------------------------------------- | ------------------------------------------------------- |
| `POST auth/login/`, `auth/refresh/`, `auth/logout/` | public (login and refresh are throttled)                |
| `GET, PATCH me/` and `PUT me/password/`             | any logged-in user                                      |
| `PATCH users/{id}/status/`                          | `accounts.suspend` permission (suspend / activate)  |

There is no public user registration. Admins and institute staff are invited by email (see the Team API below); institute owners are created by
institute registration (below). Roles: `SUPER_ADMIN` (exactly one), `ADMIN`, `INSTITUTE_STAFF`.

## Team API (`/api/v1/team/`)

Each team manages itself: the Super Admin the admin team, an owner their institute. The team is always the caller's own.
A person has one role and may have extra permissions on top of it. The codes are in `apps/team/constants.py`.

| Endpoint | What it does |
| --- | --- |
| `permissions/` | the areas and codes a role can allow |
| `roles/`, `roles/{id}/` | built-in (read-only) and custom roles; `DELETE ?move_to={id}` moves the people holding it |
| `members/`, `members/{id}/` | list; `PATCH` `role` and `extra_permissions`; admins are suspended / reactivated, staff are removed |
| `invitations/` | invite by email, resend, revoke |
| `invitations/accept/` | public: preview with `?token=`, then `token`, `full_name`, `password` |
| `activity/` | who changed what |

## Locations API (`/api/v1/locations/`)

| Endpoint | What it returns |
| --- | --- |
| `GET /` | active locations; filter with `level`, `parent`, `province`, `district`, search with `search` |
| `GET {id}/` | one location |
| `GET tree/` | province > district > municipality tree (cached) |

All are public and read-only. Example for a district dropdown: `GET /api/v1/locations/?level=DISTRICT&parent=<province id>`.

## Institutes API

| Prefix | Who | What |
| --- | --- | --- |
| `/api/v1/institutes/` | public | approved institutes: list (filter `type`, search `search`) and `{slug}/` |
| `/api/v1/institute/register/` | public | register an institute and its owner (JSON); then log in and upload documents |
| `/api/v1/institute/` `profile/`, `resubmit/`, `locations/`, `documents/`, `gallery/` | institute staff | manage the institute; another institute's rows are a 404 |
| `/api/v1/admin/institutes/` | `institutes.view`, `.edit`, `.review`, `.suspend` | review: `approve`, `reject`, `request-info`, `suspend`, `reinstate`; document review and download |

An institute becomes public only when an admin approves it, which needs at least one active location and one document.

## Categories and trainings API

| Prefix | Who | What |
| --- | --- | --- |
| `/api/v1/categories/` | public | category > sub-category tree (cached), with icon and hue |
| `/api/v1/admin/categories/` | `categories.view`, `.edit` | list, create, rename, move, deactivate (no delete) |
| `/api/v1/trainings/` | public | approved trainings: list and `{slug}/`; filters `category`, `sub_category`, `mode`, `level`, `province`, `district`, `municipality`, `fee_min`, `fee_max`, `start_from`, `start_to`, `duration` (`short`, `mid`, `long`), `institute`, `registration_open`; `search`; `ordering` (`published_at`, `start_date`, `fee_npr`) |
| `/api/v1/institute/trainings/` | institute staff | create and edit (with `sessions`, `modules`, `outcomes`, `faqs`; a `target_audience` is needed to submit), `submit`, `withdraw`, `unpublish`, `republish`, `cancel`, `cover`; delete a draft |
| `/api/v1/admin/trainings/` | `trainings.view`, `.edit`, `.review` | review queue (`?status=SUBMITTED`): `approve`, `request-changes`, `reject` |

A training starts as `DRAFT`, becomes `SUBMITTED` (shown as "Pending Review") when the institute submits it, and is
public once an admin approves it. Editing an approved training sends it back to review.

## Working on the code

- Business rules go in the app's `services.py`; views and serializers stay thin and use DRF generics.
- Avoid N+1 queries (`select_related` / `prefetch_related`) and lock rows (`select_for_update`) before
  check-then-write inside `transaction.atomic()`.
- Do not hand-edit existing migrations; regenerate with `makemigrations`.
- Never commit `config/settings/env.py`, `keys/`, `*.pem` or `media/`.
- Times are Nepal time (`Asia/Kathmandu`); use `timezone.localdate()` / `localtime()`, not `.date()` on `timezone.now()`.
- Change `CLAUDE.md` and `docs/System Design.md` in the same change as the code they describe.
- The Django admin site (`/admin/`) shows users read-only; manage users through the API.

## Known gaps

- `ATTACHMENT_MAX_UPLOAD_SIZE` is not defined yet, so image uploads (profile picture) fail until it is added.
