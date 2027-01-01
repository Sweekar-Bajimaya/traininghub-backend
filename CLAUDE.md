# traininghub-backend

Django + DRF backend for **TrainingHub**, a Merojob training marketplace. Verified institutes publish
trainings (physical / online); admins review them; visitors browse and send enquiries without
an account. The frontend is a separate Next.js project.

## Source of truth

- `docs/Training for Merojob (PRD).md` - product requirements.
- `docs/System Design.md` - architecture and every decision made so far, plus open questions.
  Read it before designing anything; where the PRD and the design prototypes disagree, the decisions
  in System Design.md win.
- `docs/institutes-checklist.md` - the work list `institutes` was built from (decisions assumed, milestones, snippets);
  mirrored in Notion. A record of the plan, not of the code: where they differ, the code wins.
- `docs/catalog-checklist.md` - the work list categories (built as the `catalog` app, since merged into `common`) and
  trainings (`training`) were built from: the
  sixteen decisions, a comparison with the UI, milestones C0 to C6, snippets; mirrored in Notion. A record of the plan,
  like the one above: where they differ, the code wins.
- `docs/analytics-checklist.md` - the work list for `analytics`: the reports and the enquiry trend's date filter (Phase 1)
  and page views (Phase 2), both built; the decisions of 2026-12-02, the API contract for the frontend, milestones R0 to
  R5 and V1 to V4, snippets; mirrored in Notion. A record of the plan, like the ones above: where they differ, the code wins.
- `design/*.html` - three UI prototypes (Training Hub, Institute Portal, Admin Console). Each is a
  bundled single file: the screens live in a base64/gzip `__bundler/template` + `__bundler/manifest`
  script, so grepping the HTML for UI text finds nothing - decode it first.

## Keeping this file current

This file and `docs/System Design.md` must change in the **same change** as the code they describe.
Update them when you add, remove or rename: an app, a model or workflow, an endpoint group, a setting or
environment variable, a dependency, a management command, or when a decision in System Design.md changes
or an open question gets answered. Rules:

- Only write what exists in the repo now. Unbuilt work goes under "Planned" and moves out when built.
- Verify a command or path before listing it. If it can't be verified, write "unverified".
- Delete lines that stop being true instead of leaving them.
- Don't record transient state (a half-done refactor, a bug being fixed right now).

## Stack

- Python 3.12 (`.venv`), Django 5.2, DRF 3.16, `djangorestframework-simplejwt` 5.5 (RS256),
  `django-filter`, `django-cors-headers`, `drf-yasg`, `django-q2`, `django-redis`, `django-allauth`
  (installed, not in `INSTALLED_APPS`), Pillow, Argon2 password hashing - `requirements/base.txt`.
- Dev extras in `requirements/dev.txt`: debug toolbar, django-extensions, ipdb, ipython, fabric3, pylint.
- PostgreSQL (`django.contrib.postgres` is installed: `ArrayField`, full-text search). Redis for cache and the django-q2
  broker. SMTP email. Google reCAPTCHA (planned).
- Files: local `media/` now, S3 later - use Django's storage API, never hard-code paths.

## Product decisions that shape the code

- No learner accounts. Only **institute staff** and **admins** log in. Visitors submit anonymous
  **Enquiries** (rate limited per IP and per phone number; no captcha for now). A visitor has no identity after the
  submit: no device token, no "My enquiries" list (dropped 2026-11-02); the answer to the `POST` is all they get back.
- Enquiries (`apps/enquiries`): the portal's seven statuses (`NEW`, `CONTACTED`, `FOLLOW_UP`, `INTERESTED`, `CONVERTED`,
  `NOT_INTERESTED`, `CLOSED`); any status moves to any other, staff and owner both change them, only `CONVERTED` is
  guarded by `seats`. `type` is `ENQUIRY` or `INTEREST`: an interest is always accepted for a published training, a plain
  enquiry is refused when registration has closed (`training.services.registration_open_q`) or the seats are full. One
  open enquiry per phone number and training; 3 a day per phone number. Notes are internal. No preferred-location field.
  The institute's staff are notified of a new enquiry, a converted one and the milestones (see Notifications below;
  the no-alert decision of 2026-10-10 was reversed on 2026-11-18). Admins only read: `admin/enquiries/` (`enquiries.view`)
  lists every institute's enquiries and counts them; only the institute's own staff change a status or add a note.
- Notifications (`apps/notification`, decided 2026-11-18): two audiences. The institute's staff (owner and staff) get
  in-app and email; admins get in-app only, except the welcome note for a new admin, which is also emailed (email for another admin event is
  one registry entry plus a template). An admin audience is
  `users.services.admins_with_permission("area.code")`: the admins holding that code plus the Super Admin. Enquirers
  are never notified (no email, no SMS). Events (`notification/constants.py::EventType`): an institute status change, a
  rejected document, a training submitted / approved / rejected / sent back for changes, a new enquiry or interest, an
  enquiry set to `CONVERTED` (the other staff, not the person who changed it) and per-training milestones (10 / 25 / 50 / 100
  enquiries, the same counts of interests, 50% / 100% of `seats` converted; each fires once, only the highest newly
  crossed), and an admin acting on its behalf (profile edited, at most one message a day; document uploaded; training added; training
  edited). Admins are told of an institute registering or resubmitting, a training submitted or resubmitted and a
  re-uploaded rejected document; a new admin gets a note, in-app and by email, to change the initial password (nothing forces it yet; the email
  never holds the password, the Super Admin hands it over separately). A row is
  plain text (`title`, `body`) plus a JSON `payload`, one per recipient; the frontend polls `GET notifications/unread-count/`
  about once a minute (no websockets). A daily purge deletes read rows after 90 days and any row after 180.
- Reports (`apps/analytics`, decided and built 2026-12-02): the Admin Console's Reports & Analytics screen and the Dashboard's
  enquiry trend, and the Institute Portal's Analytics screen and dashboard trend. The backend does the maths: a rate is a
  percentage with one decimal and `null` when the denominator is 0, a series is zero-filled, dates are plain Nepal dates. Only
  the enquiry **trend** takes `?period=` (`last-7-days`, `last-month`, `this-month`, `last-90-days`; default `last-month`) and
  `?interval=day|week` (default `day`, `week` for 90 days); the cards, the breakdowns and the tables are all-time. "This week" is
  the rolling last 7 days against the 7 before. The conversion rate is a snapshot (enquiries currently `CONVERTED`: there is no
  status history). Admin reports need `reports.view`; the portal's are for institute members and see only their own
  institute. Page views (built 2026-12-03): the browser calls `POST analytics/views/` when a training page opens, and a visitor
  counts once a day per training (`TrainingViewDaily`, a count only); they fill the portal's `page_views`, per-training `views`
  and `enquiry_rate`. Not built: enquiries by location, the Users/Visitors section, "interested users", "Avg per live training"
  (static in the frontend), "Active visitors".
- Admin review queue (`admin/dashboard/review-queue/`, decided and built 2026-12-03): the dashboard's "Needs your review" list, one flat
  list, newest first (`?limit=`, default 5, at most 20), with `counts` per kind that the limit does not cut. It holds the institutes in
  `PENDING` (new, or resubmitted after an info request or a rejection), the approved institutes whose owner uploaded a rejected document
  again (`RE_UPLOADED`), and the `SUBMITTED` trainings (new, resubmitted after changes were requested, or a live training that was
  edited). An `INFO_REQUESTED` institute is not in it: it waits for the owner. Institute items need `institutes.view` and
  trainings `trainings.view`. The admin notifications stay the event feed ("Recent activity"); they are not the queue.
- Admins act on behalf of an institute (`apps/control_panel/services.py`, built 2026-12-30): they edit its whole profile (not the owner's
  login email), upload or replace documents, and add, edit and submit trainings. Each wrapper calls the same service the portal uses, writes an
  `InstituteAdminLog` row (append only: action, detail, who) and notifies the institute's staff. A document an admin uploads is `VERIFIED` at
  once. A training an admin adds is a `DRAFT` that `publish/` puts live without a review, once only: any later edit of a live training goes
  back to `SUBMITTED`, and an institute's own draft is always reviewed. An admin may also edit a `SUBMITTED` training (it stays in the
  queue). `InstituteDocument.uploaded_by` and `Training.created_by` name the admin; null means the institute did it. `resubmit/` moves an
  `INFO_REQUESTED` or `REJECTED` institute back to `PENDING` without telling the admins.
- Learner **Applications** (approve/reject/capacity) are phase 2 - keep the schema open to them.
- Providers are verified **Institutes** only; an Institute has several staff users (owner + staff; the owner
  invites more) and **several locations** (its offices; a training's venue is separate, see below).
- Roles: `SUPER_ADMIN` (exactly one), `ADMIN`, `INSTITUTE_STAFF` (`apps/users/constants.py::Role`).
  Admins and institute staff are invited by email (`team/invitations/`). The Super Admin and each institute's owner hold
  every permission and manage their own team. Everybody else has one role (`User.access_role`, a list of codes such as
  `trainings.edit`) and may have extra codes of their own (`User.extra_permissions`). Codes are in `apps/team/constants.py`.
  A new view sets `HasPlatformPermission` or `HasInstitutePermission` and names its codes; a new code goes there and in
  the frontend's `lib/permissions.ts`.
- Training mode: `PHYSICAL`, `ONLINE`. A training has one venue, `TrainingLocation` (`training.venue`, API key `venue`): a
  physical training takes a municipality (any active one, not tied to the institute's offices) plus an address, an online
  one takes only an address text (the platform or a link) and no municipality. Create requires a venue; an edit checks it
  only when `venue` or `mode` is sent (changing the mode needs the new venue); submit needs a complete one. Single fee,
  NPR only. All times are NPT, online included.
  Locations are a managed Nepal province/district/municipality list. Search is PostgreSQL full-text (`simple`
  configuration, word-prefix match).
- Trainings (`apps/training/constants.py`): levels `BEGINNER` / `INTERMEDIATE` / `ADVANCED`; duration is a value plus a
  unit (days, weeks, months) and the service derives `duration_weeks`; the schedule is a start / end date plus weekly
  class slots (`TrainingSession.class_days` and times). A training uses a category or a sub-category (two levels): the
  portal API takes `category` (top-level) and an optional `sub_category` and answers with both, while the database keeps
  one `Training.category` column that holds the leaf. `shifts` is a list of `TrainingShift` values (Morning, Day, Evening):
  an independent label, not checked against the sessions, empty in a draft and required to submit. `target_audience` (on
  `TrainingDetail`, shown flat in the API) is a list of up to 10 texts of up to 300 characters, empty in a draft and
  required to submit. A training also has up to 25 **FAQs** (`apps/faq`: a question and an answer each, optional, shown on
  the public detail), sent as a nested `faqs` list like `sessions`: a list replaces the whole list, leaving it out keeps it.
  Statuses `DRAFT` → `SUBMITTED` → `APPROVED` / `CHANGES_REQUESTED` / `REJECTED`; then `UNPUBLISHED`, `CANCELLED`, and
  `EXPIRED` (set by a daily job after `end_date`). Editing an `APPROVED` / `UNPUBLISHED` training sends it back to
  `SUBMITTED`; only a `DRAFT` can be deleted; only an `APPROVED` institute creates, submits or republishes. Empty
  `seats` means unlimited.
  `is_featured` is set only by an admin (`PATCH admin/trainings/{slug}/` through `services.set_featured`), only on an `APPROVED`
  training of an `APPROVED` institute, and clears itself when the training leaves `APPROVED`; it is shown and filterable
  (`?is_featured=`) but no ordering uses it yet.
- Institute types (fixed list): Private Training Affiliated, CTEVT Affiliated, Vocational Training, Language School,
  Company, NGO/INGO, Government.
- Institute status workflow: `PENDING` → `APPROVED` / `REJECTED` / `INFO_REQUESTED`; a rejected institute can re-apply
  (`REJECTED` → `PENDING`). Only `APPROVED` institutes are visible publicly. Registration is JSON only (institute with its
  registration number and a unique nine-digit PAN/VAT number, owner with a verified email, contact person, at least one
  location); the owner then logs in (even while `PENDING`) and
  uploads verification documents. Approval needs at least one active location and one document. A suspended institute's staff keep their accounts. Every status change (the admin actions and the owner's resubmit) writes an `InstituteStatusLog` row through `services._transition`; `GET admin/institutes/{slug}/activity/` turns that log, `InstituteAdminLog`, the registration date and the non-draft trainings into the review page's timeline.
- Verification documents: one row per name per institute (`Lower(name)` is unique in the database). `POST institute/documents/`
  only adds (a name the institute already has is a 400, in any status). A rejected document is uploaded again with
  `PATCH institute/documents/{id}/` (only `file`; same id, status `RE_UPLOADED`, the rejected file deleted after commit);
  any other status is a 400. No `PUT` or `DELETE`. Statuses: `PENDING`, `VERIFIED`, `REJECTED`, `RE_UPLOADED`; an admin
  reviews with `VERIFIED` or `REJECTED`, and may send a `reason` with a rejection (kept only for `REJECTED`; the institute
  sees it on the document and its staff are notified).
- Registration email: the institute's login is `owner.email` + `owner.password` (there is no separate institute email
  column). It is verified with a one-time code: `POST institute/register/send-otp/` emails the code to that address (400 if
  a user already has it), then the code goes in `POST institute/register/` as `otp` (`verify-otp/` is an optional check in
  between). Codes are six digits, valid 5 minutes, one per address per minute, 5 wrong guesses lock a code (limits in
  `apps/users/constants.py`).
- Institute profile: the institute's own columns (name, type, registration number, PAN/VAT number, established year,
  description, logo, cover image) are edited with `PATCH institute/profile/` (the registration and PAN/VAT numbers are shown there but
  read-only); the cover image also has its own `PUT institute/cover-image/` (multipart `cover_img`, owner or staff,
  `services.set_cover_img` deletes the replaced file after commit; the profile `PATCH` does not); the required contact person (with an optional telephone number and website), the optional CEO and the social
  links (one per platform, any number of `other`) are separate tables edited at `institute/contact/`, `institute/ceo/` and
  `institute/social-links/`. The contact's `website` has no column: it is the `website` social link, written through
  `services.update_contact` / `register` (`InstituteContactSerializer.to_representation` only reads it). The public detail shows them, the
  locations and the gallery, never the owner's login; the public card and detail carry the `logo` and the `cover_img`. The
  detail also lists `categories` (`[{id, slug, name}]`): the active top-level categories of the institute's `APPROVED` trainings
  (a retired top-level category is left out, a retired sub-category does not hide its active parent), the same rule as the
  card's `category_count` (`training.services.annotate_institute_public_categories`, applied to the detail only). It also lists
  `training_modes` (`["ONLINE", "PHYSICAL"]`, alphabetical): the distinct modes of its `APPROVED` trainings, `[]` when it has none
  (`annotate_institute_public_training_modes`, detail only).
- Reviews & ratings are out of the MVP.
- The Next.js app calls this API directly from the browser (may change): CORS allow-list, throttling can key
  on client IP.

## Layout

```
config/
  settings/__init__.py    `from .base import *` then `from .env import *`
  settings/base.py        shared settings; reads secrets/toggles from os.environ; the CORS allow-list and, with DEBUG off,
                          the transport-security settings and the proxy count `NUM_PROXIES` (see Landmines)
  settings/env.sample.py  template -> copy to env.py (gitignored): DB, SECRET_KEY (required when DEBUG is off), ALLOWED_HOSTS,
                          allow-all CORS only under DEBUG, JWT key loading
  exception_handlers.py   maps Django ValidationError -> 400, database IntegrityError -> 409 and `TooManyRequests` -> 429
  urls.py                 admin/, api/v1/ -> apps.api.v1.urls; swagger/redoc/debug toolbar only if DEBUG
apps/
  app_key/                `DistributedAppKey` (a UUID key per client, managed in the Django admin) and the permission
                          `api/v1/permissions.DistributedKeyAuthentication`: a signed-in user, an `Origin` in `CORS_ALLOWED_ORIGINS`
                          or a valid `App-Key` header passes, anything else is a 403. `services.is_valid_key` caches a key that exists
                          for 5 minutes and a `post_delete` signal forgets it at once. Required (decided 2026-11-20) on the public
                          write endpoints only: `POST enquiries/`, `POST analytics/views/`, `institute/register/` and its `send-otp/` / `verify-otp/`; every
                          read, login, the password-reset codes and reset, and the invitation accept stay open. Those views set `authentication_classes = []`,
                          so on them a signed-in user gets no pass: the origin or the key decides. Imports no domain app
  api/v1/urls.py          declares every URL prefix: `user/`, `locations/`, `categories/`, `trainings/`, `institutes/`,
                          `enquiries/`, `institute/trainings/`, `institute/enquiries/`, `institute/analytics/`, `institute/`, `admin/`,
                          `notifications/`, `analytics/` (one
                          include per resource group; `admin/` is one include, of `control_panel`)
  common/                 the one shared app (installed, label `common`): base classes and reference data.
                          `models/`: `base.py` (`BaseModel` created_at/modified_at, `SlugModel`), `location.py`,
                          `category.py`; `BaseViewSet` + mixin viewsets, `ActionAPIView` (POST that answers 200),
                          DynamicFields serializers, validators, `exceptions.py` (`TooManyRequests`), `throttling.py`
                          (`IdentityScopedRateThrottle`: keyed on the submitted email), `pagination.py`
                          (`CappedLimitOffsetPagination`, the project default: `limit` capped at 100), `utils/` (plain helpers, no models).
                          `Location` (province / district / municipality in one table, denormalised
                          `province` / `district`), management command `load_locations` (data in
                          `common/data/`: provinces.json, districts.json, cities.json), public read-only API
                          under `locations/` (list with filters, detail, cached `tree/`); `Category` (two-level
                          tree, `services.py`), public cached tree under `categories/` (its admin API is in
                          `control_panel`); starter categories in
                          `common/data/categories.json`, loaded by `load_categories`; `signals.py` clears the
                          tree caches
  team/                   roles and permissions for both portals: `constants.py` (the codes), `Role`, `TeamLog`, `permissions.py`,
                          `services.py` (roles, members, extra permissions, invitations), API under `team/`
  users/                  custom User (email login, `access_role`, `extra_permissions`, `can()`), JWT auth, `services.py` (suspend, password change, one-time codes: `send_otp`, `verify_otp`,
                          `consume_otp`, plus `send_password_reset_otp` and the institute-registration pair
                          `send_registration_otp` / `verify_registration_otp`; cache only; `reset_password` uses
                          a reset code up and calls `change_password`), `tasks.py` (OTP and "password changed"
                          emails), API under `user/` (auth/, me/, users/{id}/status/,
                          auth/otp/{send,verify}/ and auth/password/reset/ for a forgotten password; the team
                          API is in `team`),
                          management command `generate_rsa_keys`;
                          also owns the registration OTP serializers that `institute/register/send-otp|verify-otp/` use;
                          `services.admins_with_permission` resolves the admin recipients of a notification
  training/               `Training`, `TrainingDetail` (overview, eligibility, certification, skills, target audience) and `TrainingContact`
                          (one row each, created with the training; the API still shows them as flat fields),
                          `TrainingLocation` (the venue, one row), `TrainingSession` (weekly slot), `TrainingModule`, `LearningOutcome` (modules and outcomes keep
                          the order they were sent in: ordered by pk, no position column);
                          `services.py` (create / edit with the review rule, workflow, `set_featured`, search vector, expiry),
                          `tasks.py` (search refreshes, `expire_trainings`), management command `expire_trainings`;
                          APIs: public `trainings/` (filters, prefix search, ordering; the `duration` and `start` filter
                          options are served by `trainings/durations/` and `trainings/start-dates/`, built from
                          `DurationBucket` / `StartBucket` in `constants.py`), portal `institute/trainings/`
                          (nested sessions / modules / outcomes / faqs, submit, withdraw, unpublish, republish, cancel,
                          cover); the admin review API and the featuring are in `control_panel`. `services.institute_counts` feeds the
                          portal's `institute/summary/` (served by `institutes`). `submit`, the review rule in `update_training`,
                          `approve`, `reject` and `request_changes` call `notification.services.notify`; `create_training` and
                          `update_training` call `faq.services.replace_faqs`; `_ready_for_submission` (submit, and the edit of an
                          `APPROVED` / `UNPUBLISHED` training) also needs a `target_audience`
  faq/                    `FAQ` (`training`, `question` up to 255 characters, `answer`; ordered by pk, so the order sent is the
                          display order); `services.replace_faqs(training, faqs)` (`None` keeps the list, a list, even an empty
                          one, replaces it; at most `FAQ_MAX_PER_TRAINING` = 25, both fields required once stripped, all checked
                          before the old rows are deleted); `api/v1/serializers.py` (`FAQSerializer`: `question`, `answer`). No
                          URLs of its own: FAQs are the nested `faqs` list of the portal training (writable) and of the public
                          and admin training details (read-only). A child of `training`: `faq.models` imports `training.models`,
                          and `training` imports `faq.services` and `faq.api.v1.serializers`, so `faq` must never import
                          `training.services` or the training serializers (a cycle). FAQs do not feed the search vector
  institutes/             Institute, members, invitations, documents, locations, gallery, contact, CEO, social links, `InstituteStatusLog` (one row per status change), `InstituteAdminLog` (one row per thing an admin did on its behalf); `services.py` (status
                          workflow, registration, locations, documents, gallery), `tasks.py`
                          (invitation email), private `storage.py`; APIs: public `institutes/`, portal `institute/`
                          (register, `register/send-otp/`, `register/verify-otp/`, profile, cover-image, contact, ceo,
                          social-links, locations, documents, gallery, resubmit, action-required,
                          `summary/`: the counts of the institute's trainings and enquiries, one nested answer, from the
                          `training` and `enquiries` services); the admin review API and the activity timeline are in `control_panel`.
                          `InstituteDocument.reason` holds the admin's rejection reason. `services.staff_users` resolves an
                          institute's notification recipients; `_transition`, `register`, `review_document` and `reupload_document`
                          call `notify`
  enquiries/              `Enquiry` (training and institute, name, phone, `type`, `preferred_time`, status) and
                          `EnquiryNote`; `services.py` (`submit_enquiry`: rules, per-phone allowance, one open enquiry per phone
                          and training; `change_status`: free moves, the seat guard; notes, `summary`),
                          `validators.py` (Nepal mobile number); APIs: public `enquiries/` (POST only) and portal
                          `institute/enquiries/` (list, detail, PATCH status, `{id}/notes/`). `services.summary` feeds the
                          portal's `institute/summary/` (served by `institutes`). The admin monitor is
                          in `control_panel`; `services.counts` (total and converted) feeds its `summary/`. `constants.py` holds the
                          milestone thresholds (`MILESTONE_COUNTS`, `MILESTONE_SEAT_PERCENTS`); `submit_enquiry` and `change_status`
                          notify the institute's staff and check them
  notification/           `Notification` (one row per recipient per event: `type`, `title`, `body`, JSON `payload`, `read_at`) and
                          `NotificationDedupe` (recipient + key, unique, never purged); `registry.py` (`EVENTS`: channels, title and
                          body templates, `email_subject`), `constants.py` (`EventType`, `Channel`, retention), `services.py`
                          (`notify` is the only writer; `claim`, `mark_seen`, `unread_count`, `mark_read`, `mark_all_read`,
                          `purge_old`), `emails.py` and `tasks.py` (the email task, `purge_notifications`), management command
                          `purge_notifications`; API `notifications/` (list, `unread-count/`, `{id}/read/`, `read-all/`) for any
                          signed-in user, so it is not in `control_panel`. Imports no domain app
  analytics/              the enquiry reports and the page-view counter. `models.py` (`TrainingViewDaily`: one row per training per Nepal
                          day, a count only, unique on training + day), `constants.py` (`ReportPeriod`, `TrendInterval`, the breakdown
                          limits), `services.py` (pure date and percent helpers: `period_range`, `day_bounds`, `week_windows`,
                          `buckets`, `percent`, `change_percent`, every `today` injectable for tests; and `record_view`, the only writer
                          of `TrainingViewDaily`), `selectors.py` (read-only queries that take an `Enquiry` queryset, all rows for the
                          admin and one institute's for the portal: `enquiry_trend`, `admin_summary`, `breakdown`,
                          `institute_conversion`, `portal_summary`, `training_table` and `total_page_views`, which read the views too),
                          `api/v1/` (the shared serializers and the base views `TrendView`, `BreakdownView`, `PeriodsView`; the portal
                          API `institute/analytics/`: `summary/`, `trend/`, `trainings/`, `periods/`; and the public beacon
                          `POST analytics/views/`). The admin API is in `control_panel` (`admin/reports/`). Reads `enquiries` and
                          `training` (and `institutes.permissions`); only `control_panel` and `apps/api/v1/urls.py` import it
  control_panel/          the one home of the admin API, served under `admin/`. No models. `services.py` holds only what an admin does on an
                          institute's behalf (each wraps the owning app's service, logs it and notifies the staff). `api/v1/` is flat for now: one
                          `serializers.py`, `views.py`, `urls.py`, `filters.py` and `selectors.py` (read-only queries that join several apps, today the institute activity timeline and the review queue, plus `pending_documents_count`, a subquery the institutes list and the queue share; split them per resource if they
                          grow). Groups: `categories/` (`categories.view` / `.edit`, no DELETE), `institutes/` (review actions, document
                          review and download, `{slug}/activity/`: the review timeline; on its behalf: `PATCH {slug}/`, `{slug}/images/`,
                          `{slug}/gallery/`, `{slug}/documents/` (POST), `{slug}/documents/{id}/file/`, `{slug}/resubmit/`; `institutes.view` / `.edit` / `.review` / `.suspend`),
                          `trainings/` (approve, request-changes, reject, and `PATCH {slug}/` to feature or un-feature; on an institute's behalf:
                          POST, `{slug}/content/`, `{slug}/cover/`, `{slug}/publish/`, `{slug}/submit/`; `trainings.view` / `.edit` / `.review`), `enquiries/` (list and `summary/` only, read-only, `?period=` keeps the enquiries created in a report period; `enquiries.view`);
                          `GET admin/` lists the four. Also `reports/` (`summary/`, `trend/`, `breakdown/`, `institutes/`, `periods/`; read-only,
                          from `analytics.selectors`; `reports.view`), `dashboard/review-queue/` (the dashboard's "Needs your review" list,
                          from `selectors.review_queue`; institute items need `institutes.view`, trainings `trainings.view`) and
                          `dashboard/summary/`, plain `path`s so not in that list: the
                          console's cards for institutes, trainings and enquiries in one call, a section per permission
                          (open to every admin; a section the caller may not see is left out), from each app's
                          `services.admin_counts`. List and detail rows carry annotated counts, each a correlated `COUNT` subquery on
                          the viewset's queryset (`_count_of` in `views.py`: no join fan-out, no query per row): `categories/`
                          `live_trainings_count` (`APPROVED` trainings of `APPROVED` institutes in the category or its
                          sub-categories) and `enquiries_count` (every enquiry for those trainings), `institutes/` `trainings_count`
                          (all its trainings, any status), `trainings/` `enquiries_count`; a category's create and `PATCH` re-read
                          the row through the annotated queryset so their answer has the counts too. It only calls the services
                          of the other apps, which keep the rules. `users/{id}/status/` (suspend) is still in `users`.
                          Nothing imports `control_panel` except `apps/api/v1/urls.py`; new admin endpoints go here,
                          not in the resource's own app (the notification inbox is the exception: it serves every signed-in user)
  templates/email/        HTML email templates. All extend `base_email.html`, which holds the markup; a child only sets
                          values with `{% with %}` inside `{% block email %}` (the list is at the top of the base). `otp_email`,
                          `registration_otp_email`, `invitation_email`, `password_changed_email`, and one per notification
                          event in `events/<type>.html`, with `notification_email.html` for an event that has none
                          (`notification/emails.py`). `TEMPLATES["DIRS"]` points at `apps/templates`
docs/  design/            see "Source of truth"
.graphifyignore           what the knowledge graph leaves out; see "Knowledge graph scope"
graphify-out/             the generated knowledge graph (graph.json, GRAPH_REPORT.md, graph.html); written by graphify, never hand-edited; only graph.json and GRAPH_REPORT.md are committed
```

Planned apps (not created yet): later `applications`,
`learners`, `reviews`. Planned in `users`: forcing a new admin to change the initial password
(`must_change_password`). Planned in `training`: a status log of its own, so training approvals and rejections join the institute activity timeline.
Planned in `notification`: a link per event in the email (needs the frontend routes) and email for the other admin events (a registry entry each).
Each app (except `control_panel`, which has no models) follows `models.py`, `admin.py`, `migrations/`, `api/v1/{serializers,views,urls}.py`
(`apps/users/api/v1/urls/users.py` and the modules in `apps/common/api/v1/urls/`, `apps/institutes/api/v1/urls/`,
`apps/training/api/v1/urls/`, `apps/enquiries/api/v1/urls/` and `apps/analytics/api/v1/urls/` are the package form: one module per URL group; `apps/common/models/` likewise has one
module per model group, its `__init__.py` imports them all so every model registers, and callers import by module path,
e.g. `apps.common.models.location`).

## Commands

Run through the venv (`source .venv/bin/activate`, or prefix `.venv/bin/python`).

| task | command |
|---|---|
| install | `pip install -r requirements/dev.txt` |
| JWT keys (once per checkout) | `python manage.py generate_rsa_keys` (writes `keys/`, gitignored) |
| check | `python manage.py check` |
| migrate | `python manage.py makemigrations` then `python manage.py migrate` |
| load locations | `python manage.py load_locations` (upserts from `apps/common/data/`; safe to re-run, never re-activates a retired location) |
| load categories | `python manage.py load_categories` (the UI's 13 categories and 22 sub-categories from `apps/common/data/categories.json`; only creates missing rows, never re-activates or overwrites an admin's change) |
| expire trainings | `python manage.py expire_trainings` (sets `EXPIRED` after `end_date`; safe any time). Schedule it daily: Django admin > Django Q > Scheduled tasks, function `apps.training.tasks.expire_trainings` |
| purge notifications | `python manage.py purge_notifications` (deletes read notifications older than 90 days and any older than 180; the once-only `NotificationDedupe` rows stay; safe any time, prints `Deleted N notification(s)`). Schedule it daily: Django admin > Django Q > Scheduled tasks, function `apps.notification.tasks.purge_notifications` |
| dev server | `python manage.py runserver` |
| list URLs and their views | `DEBUG=true python manage.py show_urls` (django-extensions: `DEBUG` must be in the process environment, because `settings/__init__.py` imports `base` before `env.py` can set it; filter with `grep institute/trainings`) |
| task worker | `python manage.py qcluster` (needs Redis); without it, staff invitation emails, one-time-code emails, "password changed" emails, notification emails and search-vector refreshes (institute rename, category rename or move) stay queued; it does not reload code, so restart it after changing a task or a service it calls |
| tests | `python manage.py test` - `apps/users/tests.py` (User constraints, users API, one-time codes) `apps/app_key/tests.py` (the key permission, its cache and revocation, the CORS header) `apps/common/tests/` (Location and Category constraints, loaders, locations and categories API), `apps/control_panel/tests.py` (admin API root, `admin/enquiries/`, `admin/dashboard/summary/`, `admin/dashboard/review-queue/`; the rest of the admin API is tested with its resource), `apps/institutes/tests/` (constraints, services, registration and its email verification, public / admin / portal API, end-to-end journey) `apps/training/tests/` (constraints, services and workflow, search, public / portal / admin API, lifecycle, query counts, the categories and training modes on the public institute detail), `apps/team/tests/` (roles, members, extra permissions, invitations, that every view names a permission), `apps/enquiries/tests/` and `apps/notification/tests/` (the notify service, the inbox API, one file per group of events, the purge), `apps/analytics/tests/` (the period maths, the selectors, the admin and portal report APIs, query counts, the page-view beacon); needs Postgres where the test DB can be created, and Redis for throttling and the tree caches (a test run uses its own Redis database, so it leaves the dev server's codes alone) |
| lint / typecheck | unverified - pylint is in dev.txt but there is no config |
| query the knowledge graph | `graphify query "<symbol or phrase>"`, `graphify explain "<name>"`, `graphify path "<A>" "<B>" --undirected`. `query` matches keywords ("which tests cover X" also hits anything named `cover`), so name the symbol; `path` is directed by default and finds nothing for most pairs without `--undirected` |
| refresh the knowledge graph | `graphify update .` after code changes (code only, no LLM, no API key). After a docs change run `/graphify --update` in Claude Code. For a full rebuild first delete `graph.json`, `graph.html`, `GRAPH_REPORT.md` and `manifest.json` in `graphify-out/` (keep `cache/`, so unchanged docs are not read again), then run `/graphify .`; otherwise the shrink guard refuses to write a smaller graph. graphify is installed on the machine (`uv tool`), it is not in `requirements/` |

## Conventions

- Models extend `apps.common.models.base.BaseModel`; add `SlugModel` (same module) for public-URL objects (needs `name`
  or `title`). Import `Location` and `Category` from `apps.common.models.location` / `.category`.
- `common` holds base classes and reference data that several apps point to (today the locations and categories).
  Anything with its own workflow (enquiries, notification, analytics) gets its own app. `common/models/`,
  `constants.py`, `utils/` and `validators.py` never import another domain app (every app imports them, so it would be a
  cycle); only `common/api/` and `common/tests/` reach into `users` and `institutes`.
- Viewsets extend `apps.common.viewsets.BaseViewSet`. Per-action permissions go in `permission_class_mapper`
  (`{"create": [...]}`); an empty list means public. Plural `permission_classes` elsewhere - the singular
  is silently ignored by DRF.
- Serializers extend `DynamicFieldsModelSerializer`; `Meta.create_only_fields` makes model fields read-only on
  update (declared fields such as `password` are not affected). Serializers read the request from `self.request`.
- Serializer ownership follows the model/domain: `common/api/v1/serializers.py` owns shared reference-data inputs
  (including active-municipality selection and `LocationInputSerializer`); `users` owns identity, registration and
  OTP serializers; `institutes` owns institute-model and institute-workflow serializers. Import a serializer directly
  from its owning app—never route a `users` import through `institutes`. The dependency direction for serializers is
  `institutes` → `users` + `common`, `users` → `common`, and `common` → no domain app. The admin serializers are the
  exception: `control_panel` owns them (admin management, category admin, institute and training review) and may import
  from every app.
- Views are DRF generics (`RetrieveUpdateAPIView`, `UpdateAPIView`, `ActionAPIView` for a POST that does something and
  answers 200, the `apps.common.viewsets` mixins) with only attributes set; no hand-written `post()` / `patch()`. Business rules and state changes live in each app's
  `services.py` (`transaction.atomic()`, `select_for_update()` before check-then-write), called from serializer
  `create()` / `update()`. Admin lists use `prefetch_related` and a deterministic `order_by(..., "-pk")`.
- URL prefixes live only in `apps/api/v1/urls.py`; an app's URL module is relative to its prefix. Routers
  are `DefaultRouter`, which also adds an API-root page and `.json` suffix routes (signed-in only). With an empty prefix
  the root view sits behind the list route and is never reached. `admin/` is a single include (`control_panel`), so
  `GET admin/` lists every admin group.
- Filter on a foreign key with `NumberFilter(field_name="<fk>_id")`, not django-filter's default
  `ModelChoiceFilter`, which runs an extra query per request to check that the row exists.
- Institute-scoped views mix in `InstituteScopedMixin` and use `IsInstituteMember` / `IsInstituteOwner`
  (`apps/institutes/permissions.py`): the queryset is filtered to the caller's institute, so another institute's row is a
  404, not a 403. What a member may do comes from their role and extras (`HasInstitutePermission`); only the owner manages the team.
- Read settings with `from django.conf import settings`, never `from config import settings` (the raw module ignores
  `override_settings`). In tests clear throttles with `cache.delete_pattern("throttle_*")`, never `cache.clear()`: if
  `REDIS_TEST_URL` points at the dev database, that would also wipe the django-q broker.
- Project skills `backend-best-practices` and `drf-generics` are in `.claude/skills/` (that folder is gitignored,
  so they are local to this checkout).
- Public vs authenticated: `ActiveAccountJWTAuthentication` (default auth class) treats a deactivated
  user's token as anonymous on public views and rejects it elsewhere. Suspending = `is_active=False`.
- Public listings return only `APPROVED` trainings of `APPROVED` institutes.
- Lists are paged with `limit` / `offset` through `CappedLimitOffsetPagination` (the `DEFAULT_PAGINATION_CLASS`, page size
  10): a `limit` above 100 is lowered to 100, not refused. A view that really shows every row sets `pagination_class = None`
  and says why (the locations and notes lists do).
- Throttle by scope (`throttle_scope` on the view); rates are in `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`. A scope
  with no rate there makes every request to that view a 500 (`ImproperlyConfigured`). The OTP views use
  `IdentityScopedRateThrottle` (scopes `otp`, `register_otp`, `register_otp_verify`). The public enquiry form uses the plain
  scoped throttle (`enquiry`, per client IP) and the service adds a per-phone allowance. The notification inbox uses the plain
  scoped throttle too (`notifications`, 120/min, because the frontend polls the unread count). The page-view beacon uses it
  as well (`training_view`, 120/hour per client IP; the once-a-day deduplication is in `analytics.services.record_view`).
- `notification` sits below the domain apps: `users`, `institutes`, `training` and `enquiries` import
  `apps.notification.services`, never the reverse. The caller resolves the recipients (`users.services.admins_with_permission`,
  `institutes.services.staff_users`) and passes them to `notify()`; call it from a service, inside the transaction that
  changes the state.
- A service that needs the caller to wait raises `TooManyRequests(message, wait=seconds)`; the exception handler answers
  429 with `Retry-After`.

## Do not touch

- `config/settings/env.py`, `keys/`, `*.pem`, `media/` - gitignored; never commit credentials or keys.
- Existing `migrations/0*.py` - regenerate with `makemigrations`, don't hand-edit.

## Landmines

- **With `DEBUG` off, `base.py` turns on transport security** (never under `manage.py test`, which sets `TESTING`):
  `SECURE_SSL_REDIRECT`, secure session and CSRF cookies, HSTS for 3600 seconds. Behind a proxy that ends TLS, set
  `TRUST_X_FORWARDED_PROTO=true` or every request redirects forever (only when the proxy overwrites `X-Forwarded-Proto`
  itself). `SECURE_SSL_REDIRECT`, `SECURE_HSTS_SECONDS`, `SECURE_HSTS_INCLUDE_SUBDOMAINS` and `SECURE_HSTS_PRELOAD` are
  environment variables too; raise the HSTS seconds only once https works everywhere. `DEBUG=false python manage.py check --deploy`
  is clean except W005 / W021 (subdomains and preload stay off on purpose: they bind every subdomain of the host).
- **CORS is an allow-list**: the origin of `FRONTEND_BASE_URL` plus `CORS_ALLOWED_ORIGINS` (comma-separated). Allow-all is set
  only in `env.py` (`CORS_ALLOW_ALL_ORIGINS = DEBUG` in `env.sample.py`). An `env.py` copied before 2026-11-20 still has
  `CORS_ORIGIN_ALLOW_ALL = True`, `ALLOWED_HOSTS = ["*"]`, an insecure `SECRET_KEY` fallback and a one-day access token
  whatever `DEBUG` says: copy those lines from the current `env.sample.py` before deploying.
- **`NUM_PROXIES` must equal the number of reverse proxies in front of Django.** `base.py` reads it from the environment (default
  `0`) into `REST_FRAMEWORK["NUM_PROXIES"]`, and DRF's `get_ident` uses it to pick the client address that every IP-keyed throttle
  (for example `enquiry`, `training_view`) and the page-view deduplication (`analytics.services.record_view`) use. `0` ignores
  `X-Forwarded-For` and uses `REMOTE_ADDR` (right for `runserver`); `N` takes the Nth address from the right of the header: `1`
  behind one nginx or load balancer, `2` behind a CDN plus nginx. Too high lets a visitor fake the header (a fresh throttle bucket
  and a new "visitor" per request); too low, or the default `0` behind a proxy, makes every visitor share the proxy's address, so the
  throttles hit everyone together. Check it by sending `X-Forwarded-For: 9.9.9.9` through the real chain: Django should receive
  `9.9.9.9, <your IP>`. In tests use `override_settings(REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": n})`: DRF
  reloads its own settings when that setting changes.
- **`config/settings/env.py` is gitignored.** A fresh clone won't boot until `env.sample.py` is copied
  to `env.py` and filled in. `DEBUG` is read from the environment in `base.py`, so it must be set before
  `base.py` is imported (`env.py` does this with `os.environ.setdefault`), otherwise debug toolbar is
  missing from `INSTALLED_APPS`/`MIDDLEWARE`.
- **JWT keys are mandatory.** Settings raise `ImproperlyConfigured` if `keys/private_key.pem` or
  `public_key.pem` is missing. Regenerating with `--force` logs everyone out.
- **`USE_TZ = True`, `TIME_ZONE = "Asia/Kathmandu"`.** Never call `.date()` or `.time()` on
  `timezone.now()` (gives the UTC day); use `timezone.localdate()` / `localtime()`.
- **Redis must be running** for `CACHES` (django-redis), throttling and `qcluster`.
  The default `REDIS_URL` is `redis://localhost:6379/0`.
- **`manage.py test` uses its own Redis database for the cache** (`/15` on the `REDIS_URL` host; set `REDIS_TEST_URL` to
  change it), chosen in `base.py` by `"test" in sys.argv`. The tests delete one-time codes and throttle counters
  (`reset_otps`, `reset_throttles`); on the dev database that wiped codes the developer had just requested, so a code
  "expired" with its 5 minutes still running. The django-q broker stays on `REDIS_URL`. Needs a Redis with at least 16
  databases (the default).
- **User constraints live in the database**: a partial unique index allows one `SUPER_ADMIN`, email is unique on `Lower(email)`,
  `User.save()` stores a blank `phone_number` as NULL (it is unique) and derives `is_superuser` / `is_staff` from `role`
  (check constraints back this up), so never set those flags directly. Migration `0002` also moves `username` from a
  CharField to a UUID, so apply it to a database with existing users only after checking that data.
- **`User.username` is a UUID and `first_name`/`last_name` are removed**; login is by email, looked up
  case-insensitively. Django's stock `UserAdmin` references the removed fields, so `apps/users/admin.py` is a
  **read-only** `ModelAdmin` (no add / change / delete, password hidden). Manage users through the API or the
  service functions, never the admin site, which would skip token revocation and the role rules.
- **The location and category trees are cached in Redis with no expiry** (`common:location-tree:v1`,
  `common:category-tree:v1`). `post_save` / `post_delete` (and `load_locations`) clear them; `QuerySet.update()` and
  `bulk_update()` do not, so delete the key yourself after those.
- **Trainings carry a stored search vector.** Write them through `apps/training/services.py` (it rebuilds the vector and
  `duration_weeks`, and writes the `TrainingDetail` / `TrainingContact` rows and the FAQs); a direct `create()` / `update()` leaves
  search stale and makes no detail or contact row (readers treat a missing row as empty). The overview and skills feed
  the vector, so change them through `update_training(detail={...})` too. Renaming an institute, renaming or moving a
  category refresh the affected trainings through queued tasks, so they need
  `qcluster`.
- **FAQs are written only through `apps/training/services.py`**, which calls `faq.services.replace_faqs`: it deletes the
  training's rows and `bulk_create`s the list, so an FAQ's id changes on every save that sends `faqs`. The rules (at most 25, a
  question and an answer both non-blank after stripping) live in that service, not only in the serializer, because a `PATCH`
  is partial and DRF skips a missing required field of a nested item. The Django admin site registers `FAQ` with add and
  change rights, which skip those rules.
- **`target_audience` is required to submit, and a training saved without one fails.** `training/0005` added the column
  with an empty default and `_ready_for_submission` (the `submit` check, and the one an edit of an `APPROVED` /
  `UNPUBLISHED` training runs before it goes back to review) refuses an empty list or a training with no detail row, with
  a 400 on `target_audience`. So such a training cannot be submitted, and editing it while it is live is refused (the whole
  edit rolls back) until the request sends a `target_audience`.
- **Expiry only happens if `expire_trainings` is scheduled** (daily); otherwise past trainings stay `APPROVED` and
  public.
- **`select_for_update()` with a nullable `select_related`** fails in Postgres ("FOR UPDATE cannot be applied to the
  nullable side of an outer join"); the training services lock with `of=("self",)`.
- A training's venue is its own row, not an `InstituteLocation`: deactivating an institute location never touches
  trainings. "An online training has no municipality" is checked in `training/services._check_venue`, not by the database.
- **`training/0004` drops `Training.institute_location` without copying it** into `TrainingLocation`. On a database that
  already has trainings, they have no venue row: the public `location` is `null`, an edit that sends neither `venue` nor
  `mode` still works, but submitting, or editing an `APPROVED` / `UNPUBLISHED` training (it goes back to review), is refused
  until the request carries a `venue`. Their search vectors keep the old place names until the training is saved again.
- **`institutes/0003` gives every existing institute a random, unique `pan_vat_number`** so the unique index can be built.
  They are placeholders, not real PANs, and the profile API makes the number read-only, so replace them with a data fix.
- **`institutes/0004` deletes rows.** Before it adds the unique index on (institute, `Lower(name)`) for documents, it collapses
  an institute's documents of one name to the newest row (marked `RE_UPLOADED` if that row is `PENDING` and an older one was
  `REJECTED`) and deletes the older rows and their files. It cannot be undone (the reverse step does nothing), so back up the
  database before applying it to one that holds real documents.
- **The PAN/VAT format (nine `[0-9]` digits) is checked in `InstituteRegistrationSerializer`**
  (`apps.common.validators.validate_pan_vat_number`), not on the model: `services.register`, the shell and test factories
  skip it, so only the unique index guards those paths.
- **Verification documents are private.** They are stored under `PRIVATE_MEDIA_ROOT` (`private_media/` in the project
  root, gitignored; note `BASE_DIR` is `config/`, so it is `BASE_DIR.parent`), `PrivateStorage` raises on `.url`, and
  they are only served by `private_file_response` after a permission check. `InstituteDocument` is deliberately not
  registered in the admin site. Upload validators check extension and size only (`INSTITUTE_UPLOAD_MAX_BYTES`, 5 MB).
- **Staff invitation tokens** are stored as a sha256 hash only; the raw token goes into the queued email task with
  `save=False`, so django-q does not keep it in its results table. The link uses `FRONTEND_BASE_URL`.
- **One-time codes live only in the Redis cache** (`<purpose>_otp_<email>`, `..._attempts_...`, `..._cooldown_...`, 5-minute
  expiry). The email task is queued with the address only and reads the code when it runs, so django-q's results table
  never holds a code and an expired code sends no email. Keys are built in `users/services._otp_keys` from the lower-cased
  address; build them nowhere else. Each purpose (`OTPPurpose`) has its own keys, so a code works only for the flow it was
  sent for. In tests mock `apps.users.services.async_task`: a real one lands in the Redis queue that a running `qcluster`
  also reads, and it would send real mail.
- **Django template tags cannot span two lines.** An HTML formatter that wraps a `{% ... %}` tag (Prettier on save did,
  in `base_email.html`) makes every email raise `TemplateSyntaxError`, the one-time codes included. Format the email
  templates with djLint (`djlint apps/templates/email --reformat --profile=django`; installed separately, not in
  `requirements/`), not with an HTML formatter.
- **Enquiries are written only through `apps/enquiries/services.py`.** `submit_enquiry` copies `institute` from the training
  (the serializer hands it the phone already normalised to ten digits), refuses what the rules refuse and counts the phone
  number in Redis (`enquiry_phone_<phone>`, 24 hours; tests clear it with `reset_limits()`); the unique index
  `enquiry_one_open_per_phone_training` is the final judge of two submits at once. `change_status` locks the enquiry, then the
  training (always in that order) before `CONVERTED`. If Redis is down the submit fails with a 500 (fails closed).
  A training with enquiries cannot be deleted (`PROTECT`; `delete_training` says so).
- **`enquiries/0001_initial` was rewritten in place (2026-11-02) to drop `device_token`** instead of adding a migration. A
  database that applied the old `0001` keeps the NOT NULL `device_token` column and every submit fails; check with
  `\d enquiries_enquiry`, and fix with `python manage.py migrate enquiries zero` then `migrate` (this deletes every enquiry).
- **Registration checks the code before writing and uses it up inside the transaction** (`institutes/services.register`), so
  a failed registration keeps the code and a code works once. Every caller of `register` must pass the code.
- **The institute activity timeline only knows what `InstituteStatusLog` recorded.** `institutes/services._transition` is the only
  writer, so a status set with `QuerySet.update()` or in the shell leaves no row; changes made before `institutes/0006` (2026-11-04)
  have none either and nothing backfills them. Training approvals and rejections are not in the timeline (trainings keep no status
  log), and a `TRAINING_CREATED` event shows the training's current status, not the one it was created with.
- **Editing for an institute goes through `control_panel/services.py`, not the owning app's service.** Calling
  `institutes.services` or `training.services` directly from an admin view works but leaves no `InstituteAdminLog` row and tells nobody.
- **`Training.is_featured` follows the status only through the services.** `training/services._transition` clears it when a
  training leaves `APPROVED`, and `expire_trainings` clears it on expiry; a status written any other way (shell, `QuerySet.update()`)
  leaves a non-live training featured, and it shows as featured again once approved. Suspending an institute does not clear it (the
  public rule hides the training; `reinstate` brings it back). Feature through `set_featured`, which locks the row and refuses a
  training that is not `APPROVED` or whose institute is not.
- **Notifications are written only through `apps/notification/services.notify`.** A direct `Notification.objects.create`
  skips the registry, the once-only key and the email. `notify` raises `KeyError` for an unknown event type or a payload that
  lacks a key its templates use (outside the savepoint, so it fails in the caller's tests), but it logs and swallows a
  database error (logger `apps.notification.services`): when a notification is missing, read the log before the calling code.
- **Notification emails need `qcluster`**, which does not reload code: restart it after a deploy. The purge needs a Schedule
  (see the command table); `NotificationDedupe` is never purged, so a milestone cannot fire twice.
- **Milestone keys are `milestone:<metric>:<training id>:<threshold>`** (built in `enquiries/services._fire_highest`; the
  format is stored, so do not change it). Adding a threshold to `MILESTONE_COUNTS` or `MILESTONE_SEAT_PERCENTS` fires once
  for a training that is already past it, if it becomes that training's highest crossed threshold; one below a threshold
  already sent is recorded silently.
- **Notification text is plain text and can hold what a visitor typed** (an enquirer's name). The email template escapes it
  (never use `|safe`), and the registry's `email_subject` keeps the name out of subjects. `Event.render` cuts the title to 200
  and the body to 500 characters, the column sizes; `Notification.type` is `varchar(50)`, so keep event types short.
- **Tests for notifications:** `TestCase` does not run `transaction.on_commit` callbacks, so a test that checks the email queue
  uses `captureOnCommitCallbacks(execute=True)` and mocks `apps.notification.services.async_task`. The
  review, registration and enquiry services now write notification rows, so a test that counts notifications filters by type.
- **Reports are all-time except the trend** (`apps/analytics`). `admin_summary`'s `total` equals the dashboard's `enquiries.total`
  (both count every enquiry); a number that must follow the period goes through `selectors.enquiry_trend` or
  `AdminEnquiryFilter.period`. The conversion rate is a snapshot (enquiries currently `CONVERTED` over all enquiries): there is no
  status history, so it never means "converted during a period" and a recent period understates it. "This week" is rolling (the
  last 7 days), not the calendar week.
- **Report dates:** a period is a whole-day range between local midnights (`analytics.services.day_bounds`, filtered with
  `created_at__gte` and `__lt`) and the trend counts by local day (`TruncDate` uses Asia/Kathmandu), so use `timezone.localdate()` and
  pass `today=` in tests. `apps.common.utils.helpers.get_today()` is `timezone.now().astimezone().date()`, which is the server's OS
  timezone, not Kathmandu: never use it for reports.
- **The profile's `permissions` list is every code the person holds** (role and extras together; all of them for the Super
  Admin and for an owner). `is_team_lead` says who manages the team.
- **Page views are written only through `analytics.services.record_view`.** It counts a visitor once per training per Nepal day:
  `cache.add` of a Redis key (`analytics_view_<training id>_<sha256 of SECRET_KEY, the day, the address and the user agent>`, 24 hours)
  decides, so the visitor is never stored, and the count is added to the day's `TrainingViewDaily` row with an atomic `F()` update (an
  `IntegrityError` on the first create means another request made the row first, so it adds to that row instead). The address is the
  one DRF's throttles use, so it depends on `NUM_PROXIES`. If Redis is down the beacon fails with a 500 (it fails closed, like the
  enquiry limits). Changing `SECRET_KEY` only restarts that day's deduplication, and a direct `TrainingViewDaily` write skips it. The
  browser must call the beacon, not the Next.js server: from the server every visitor would share one address and one user agent.
- **`training_table` starts from the institute's trainings, not from its enquiries.** A row is a `Training` carrying `enquiry_count`,
  `converted_count` and `view_count` (one correlated subquery each, so no query per row) and `PortalTrainingRowSerializer` reads those
  attributes; a training with neither an enquiry nor a view is left out. `views` is a number (`0` when none), `enquiry_rate` is
  enquiries over views and `null` when there are no views, and `page_views` counts only the `APPROVED` trainings of the institute.
- **Tests for reports:** `created_at` is `auto_now_add`, so tests move it with `QuerySet.update()`
  (`apps/analytics/tests/helpers.make_enquiry_days_ago`); `make_views` writes a view row directly. The query-count tests warm the
  user's permission cache first, because it loads once per user object. The beacon tests clear `analytics_view_*` with
  `cache.delete_pattern` (never `cache.clear()`) and call `reset_throttles()`.
- **The review queue counts what the cards count, plus one kind.** `counts.institutes` is `PENDING` only (`INFO_REQUESTED` waits for the
  owner) and `counts.trainings` is `SUBMITTED` only, both straight from `admin_counts`, so the list and the dashboard cards always agree.
  `counts.documents` is the number of `APPROVED` institutes with a `RE_UPLOADED` document: a re-upload does not change the institute's
  status, so the cards never showed it. Never count plain `PENDING` documents there: approving an institute does not verify its
  documents, so every approved institute has some (13 on the dev database) and they were never requests.
- **A training's `reason` and `since` in the review queue are inferred**, because trainings keep no status log. `RESUBMITTED` when
  `review_feedback` is still set (only an approval clears it), `EDITED` when `published_at` is set, else `NEW`; `since` is `modified_at`,
  which is the submit time because a `SUBMITTED` training cannot be edited and the search refreshes use `update()`. An institute's
  `since` is its latest status-log row into `PENDING` (`RESUBMITTED`), else its registration date: a registration writes no log row.
  An exact training submit time needs the planned training status log, or a `submitted_at` column.
- `validate_attachment` reads `settings.ATTACHMENT_MAX_UPLOAD_SIZE`, which is not defined yet; image
  uploads raise `AttributeError` until it is added to `base.py`.

## Open decisions (also in System Design.md)

- Keep every enquiry indefinitely, or delete old ones? Nothing deletes them today.
- Where the frontend stores access/refresh tokens (memory, `localStorage`, httpOnly cookie).
- Whether `/admin/` is renamed or restricted at the proxy before production (it is on the default path, no 2FA).
- The team still has to document where the location data came from.
- Who edits Nepal locations at runtime (today only `load_locations` writes them; the admin site is read-only).
- Whether "Instructor name" search is needed.
- Whether the contact person's name and the CEO profile stay public, whether `registration_number` must be unique, and
  whether the relevance sort ranks featured trainings first and uses view counts (the featured flag and the view counts exist; no
  ordering uses them yet).

## Verification

- `python manage.py check` and `python manage.py makemigrations --check --dry-run` before committing.
- Swagger UI at `/api/root/` and Redoc at `/redoc/` - only mounted when `DEBUG=True`. The site root `/` has no route (404).
- Every package under `apps/` needs an `__init__.py`, or test discovery silently finds zero tests.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.

## Knowledge graph scope

`.graphifyignore` (repo root, `.gitignore` syntax) decides what the graph covers. The section above is written by graphify; the
project's own notes are here.

- **In the graph:** application code, the test files (`test_*.py`, `tests.py`; their method names record what is already
  tested, so check the graph before writing a test), `docs/System Design.md`, the PRD and `requirements/`.
- **Left out:** migrations, `**/tests/helpers.py`, `apps.py` / `admin.py` / `__init__.py` / `wsgi.py` / `asgi.py` / `manage.py`,
  the email templates, `README.md`, `docs/*-checklist.md`, `docs/control_panel_migration.md`, `design/` (bundled base64, no
  readable text) and this file. The Landmines and the command table exist only here, so `graphify query` does not find
  them; read them in this file.
- A pattern with a slash in the middle only matches from the repo root: write `**/tests/helpers.py`, not `tests/helpers.py`
  (the second matched nothing, and the helpers stayed in the graph).
- Imported libraries (`django_db`, `rest_framework`, `atomic`) appear as nodes with no source file; a pattern cannot remove
  them. `INFERRED` edges are the extractor's guess, so check the code before relying on one. Test classes that import a
  shared name (`Role`, `Institute`) add many `uses` edges to it, which inflates its connections.
- **Committed:** only `graphify-out/graph.json` and `graphify-out/GRAPH_REPORT.md` (see `.gitignore`). `graph.html`, `cache/`,
  `cost.json`, `manifest.json` (file mtimes) and `.graphify_python` / `.graphify_root` (this machine's paths) are not shared;
  none of the committed files contains an absolute path.
- **Per clone:** the git hooks and the merge driver for `graph.json` (`.gitattributes`) live in `.git`, not in the repo, so each
  clone runs `graphify hook install` once (`graphify hook status` checks it). The post-commit hook rebuilds the code graph in
  the background after a commit that touches files outside `graphify-out/`, so expect `graph.json` to show as modified
  afterwards and commit it with the next change; `GRAPHIFY_SKIP_HOOK=1` skips the hook.
