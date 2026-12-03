# Analytics and reports: implementation checklist (TrainingHub backend)

> **Status (2026-12-03): Phase 1 (R0 to R5) and Phase 2 (V1 to V4, page views) are built and their boxes are ticked.** Scope and every decision below were confirmed on 2026-12-02. This is a
> record of the plan, not of the code: where they differ, the code wins (same rule as the other checklists). Mirrored in
> Notion as "Analytics and reports: implementation checklist (TrainingHub backend)". Work on a branch such as
> `feature/analytics-reports` and do the milestones in order. Every milestone ends with a green test run and a docs update
> in the same change, as `CLAUDE.md` requires.

## How to use this page

- Tick a box when the step is done. Snippets match the repo as of 2026-12-02 (branch `main-v2`, commit `31f8582`); line
  numbers drift, so find code by function name.
- Run commands inside the venv (`source .venv/bin/activate`). Redis must be running for the tests. `qcluster` is not needed
  for either phase.
- Where a snippet says `# existing`, keep the surrounding code and add only the marked lines.
- Phase 1 (R0 to R5) needs no migration. Phase 2 (V1 to V4) adds one table.
- Section "API contract" is what the frontend team needs; the rest is backend.

## What the screens need

| Screen | Widget | Endpoint | `period`? |
| --- | --- | --- | --- |
| Admin Dashboard | Enquiry trend (line) | `GET admin/reports/trend/` | yes |
| Admin Reports | Cards: Total enquiries, Conversion rate, This week vs last week | `GET admin/reports/summary/` | no |
| Admin Reports | Enquiry trend over time (bars) | `GET admin/reports/trend/` | yes |
| Admin Reports | Enquiries by training, institute, category | `GET admin/reports/breakdown/?by=` | no |
| Admin Reports | Conversion rate by institute (table) | `GET admin/reports/institutes/` | no |
| Admin Dashboard and Reports | The period dropdown | `GET admin/reports/periods/` | n/a |
| Portal Dashboard | Enquiry trend | `GET institute/analytics/trend/` | yes |
| Portal Analytics | Cards (total, conversion rate, page views) and the status bar | `GET institute/analytics/summary/` | no |
| Portal Analytics | Enquiries by training, per-training table | `GET institute/analytics/trainings/` | no |
| Portal | The period dropdown | `GET institute/analytics/periods/` | n/a |

These stay as they are: `admin/dashboard/summary/`, `admin/enquiries/summary/` and `institute/summary/`.

## Decisions locked in (2026-12-02)

| Topic | Decision |
| --- | --- |
| Phases | Phase 1: enquiry reports and the trend's date filter. Phase 2: page views. A visitors phase was dropped. |
| Date filter | Only the enquiry **trend** (admin Dashboard card, admin Reports chart, portal trend) takes `?period=`. Everything else on these screens is all-time. |
| Presets | `last-7-days`, `last-month`, `this-month`, `last-90-days`; labels "Last 7 days", "Last month", "This month", "90 days"; default `last-month`. English (Gregorian) months. No custom range and no "all time". |
| Trend interval | `day` for the three short periods, `week` for 90 days; `?interval=day\|week` overrides it. |
| This week vs last week | Fixed, not filtered: the last 7 days (today included) against the 7 days before. |
| Total enquiries | Every enquiry, whatever the training's status. It equals `enquiries.total` of `admin/dashboard/summary/`. |
| Conversion rate | All time: enquiries currently `CONVERTED` over all enquiries. There is no status history, so it never means "converted during a period". |
| Rates | A percentage with one decimal; `null` when the denominator is 0 (the frontend shows "-"). |
| Access | Admin endpoints: `users.manage_enquiries`. Portal: institute members. The frontend hides the admin card and page for admins without the permission, and treats `SUPER_ADMIN` as having every permission (the profile's `permissions` list holds only explicit grants). |
| Not built | Enquiries by location; the Users/Visitors section (visitor KPIs, enquirers table, "interested users", phone masking); "Avg per live training" (static in the frontend); "Active visitors"; caching; export; a status history. |
| Page views (Phase 2) | Browser beacon with the app key, deduplicated in Redis by a daily-salted hash of IP and user agent (no cookie), counted in a daily table. |
| Separate change | `apps/common/utils/helpers.get_today()` uses the server's OS timezone, not Kathmandu. Fix it on its own, and never use it for reports. |

## API contract (for the frontend)

Base `/api/v1/`. Dates are `YYYY-MM-DD` Nepal dates, not timestamps. Percentages are numbers with one decimal (`17.2`) and
`null` when they cannot be worked out.

### Query parameters

| Parameter | On | Values |
| --- | --- | --- |
| `period` | the two `trend/` endpoints; `admin/enquiries/` and its `summary/` | `last-7-days`, `last-month`, `this-month`, `last-90-days`. The trend defaults to `last-month`; the enquiry list has no default (no filter until asked). |
| `interval` | the two `trend/` endpoints | `day` or `week`. Default: `day`, except `week` for `last-90-days`. |
| `by` | `admin/reports/breakdown/` | `training`, `institute` or `category` (required) |
| `limit` | `admin/reports/breakdown/` | 1 to 50, default 10 |
| `limit`, `offset` | the paged lists | the project default paging (page size 10, `limit` capped at 100) |

An unknown value is a 400, never a silent default: `{"period": ["\"foo\" is not a valid choice."]}`.

### Endpoints

| Endpoint | Who | Period | Phase |
| --- | --- | --- | --- |
| `GET admin/reports/summary/` | `manage_enquiries` | no | 1 |
| `GET admin/reports/trend/` | `manage_enquiries` | yes | 1 |
| `GET admin/reports/breakdown/` | `manage_enquiries` | no | 1 |
| `GET admin/reports/institutes/` (paged) | `manage_enquiries` | no | 1 |
| `GET admin/reports/periods/` | `manage_enquiries` | n/a | 1 |
| `GET admin/enquiries/?period=` and `.../summary/?period=` | `manage_enquiries` | yes | 1 |
| `GET institute/analytics/summary/` | institute member | no | 1 (`page_views` in 2) |
| `GET institute/analytics/trend/` | institute member | yes | 1 |
| `GET institute/analytics/trainings/` (paged) | institute member | no | 1 (`views` and `enquiry_rate` in 2) |
| `GET institute/analytics/periods/` | institute member | n/a | 1 |
| `POST analytics/views/` | public, app key | n/a | 2 |

### Examples (numbers are from the demo data; ids and slugs are illustrative)

`GET admin/reports/summary/`

```json
{
  "total": 174,
  "trainings_with_enquiries": 18,
  "converted": 30,
  "conversion_rate": 17.2,
  "this_week": {"count": 0, "start": "2026-11-26", "end": "2026-12-02"},
  "last_week": {"count": 0, "start": "2026-11-19", "end": "2026-11-25"},
  "change_percent": null
}
```

`GET admin/reports/trend/?period=last-90-days` (today is 2026-12-02; 13 weekly buckets, the middle ones left out here)

```json
{
  "period": {"value": "last-90-days", "label": "90 days", "start": "2026-09-04", "end": "2026-12-02"},
  "interval": "week",
  "total": 69,
  "peak": 29,
  "current": 0,
  "series": [
    {"start": "2026-09-04", "end": "2026-09-09", "count": 0,  "partial": true},
    {"start": "2026-09-10", "end": "2026-09-16", "count": 19, "partial": false},
    {"start": "2026-09-17", "end": "2026-09-23", "count": 21, "partial": false},
    {"start": "2026-09-24", "end": "2026-09-30", "count": 29, "partial": false},
    "...",
    {"start": "2026-11-26", "end": "2026-12-02", "count": 0,  "partial": false}
  ]
}
```

`GET admin/reports/breakdown/?by=institute&limit=2`

```json
{
  "by": "institute",
  "total": 174,
  "results": [
    {"id": 3, "name": "Everest Accounting Center", "count": 38},
    {"id": 5, "name": "Himalayan Barista Academy", "count": 33}
  ]
}
```

`GET admin/reports/institutes/` (one row; `contacted` means status is not `NEW`)

```json
{
  "count": 8, "next": null, "previous": null,
  "results": [
    {"institute": {"id": 3, "slug": "everest-accounting-center", "name": "Everest Accounting Center"},
     "enquiries": 38, "contacted": 32, "converted": 10, "conversion_rate": 26.3}
  ]
}
```

`GET institute/analytics/summary/`

```json
{
  "total": 38,
  "converted": 10,
  "conversion_rate": 26.3,
  "by_status": [
    {"status": "NEW", "label": "New", "count": 6, "share": 15.8},
    {"status": "CONTACTED", "label": "Contacted", "count": 8, "share": 21.1},
    "... one entry per status, in this order: NEW, CONTACTED, FOLLOW_UP, INTERESTED, CONVERTED, NOT_INTERESTED, CLOSED"
  ],
  "page_views": 412
}
```

`GET institute/analytics/trainings/` (one row; `views` is a count, `0` when none, and `enquiry_rate` is enquiries over views, `null` when there are no views)

```json
{
  "training": {"id": 7, "slug": "tally-prime-computerized-accounting", "title": "Tally Prime & Computerized Accounting"},
  "enquiries": 21, "converted": 5, "conversion_rate": 23.8, "views": 180, "enquiry_rate": 11.7
}
```

`GET admin/reports/periods/` (the portal's is the same)

```json
{
  "default": "last-month",
  "options": [
    {"value": "last-7-days", "label": "Last 7 days"},
    {"value": "last-month", "label": "Last month"},
    {"value": "this-month", "label": "This month"},
    {"value": "last-90-days", "label": "90 days"}
  ]
}
```

`POST analytics/views/` with the body `{"training": "tally-prime-computerized-accounting"}` answers 200 (`false` means this visitor already counted this training today):

```json
{"counted": true}
```

### What each period means

Worked out in Nepal time when the request runs. Example with today = Wed 2 Dec 2026:

| Period | First day to last day (both included) | Default interval |
| --- | --- | --- |
| `last-7-days` | 26 Nov to 2 Dec (today and the 6 days before) | day (7 points) |
| `last-month` | 1 Nov to 30 Nov (the whole previous month) | day (28 to 31 points) |
| `this-month` | 1 Dec to 2 Dec (month to date) | day |
| `last-90-days` | 4 Sep to 2 Dec (today and the 89 days before) | week (13 points) |

Weekly buckets are counted back from the last day, so the newest bucket is always a full 7 days and only the oldest can be
short; it has `"partial": true`. Ask for `interval=day` to avoid a partial bucket (90 daily points).

### Errors

| Case | Answer |
| --- | --- |
| Not signed in | 401 |
| An admin without `manage_enquiries`, or a user who is not an institute member | 403 |
| Unknown `period`, `interval`, `by`, or `limit` out of range | 400 with the field's message |

### Frontend notes

- Dashboard trend card: call `trend/?period=<selected>&interval=day` and draw `series` as the line. The footer is in the
  answer: first label = `series[0].start`, "Peak N / day" = `peak`, "Today: N" = `current`. Read the options and the default
  from `periods/`. Hide the card for admins without `manage_enquiries`.
- Reports trend bars: call `trend/` without `interval`, and style a bucket with `partial: true` differently.
- The cards are all-time and do not move with the dropdown. A `null` rate or `change_percent` shows as "-".
- "This week" is the rolling last 7 days, not the calendar week. The dates are in the answer, so label it from them.
- "Avg per live training" stays static in the frontend. There are no location, visitor or interested-user numbers.
- Page views: call `POST analytics/views/` with `{"training": "<slug>"}` from the browser once when a training page opens (our
  frontend's origin is enough; another client sends its `App-Key`). `counted: false` only means this visitor already counted today,
  so ignore it. Do not call it from the Next.js server: every visitor would share one address and user agent, so only one view a day
  would count. 400 means an unknown or not-live training, 429 too many calls from one address. The portal's `page_views`, `views`
  and `enquiry_rate` are numbers now (`0` when there are no views; `enquiry_rate` is `null` without views).

## Phase 1: enquiry reports and the trend filter (no migration)

### R0. Record the plan in the docs (no behaviour change)

- [ ] Commit this file, `docs/analytics-checklist.md`.
- [x] `CLAUDE.md`, "Source of truth": add the bullet below. Leave "Planned apps" as it is until R1 lands.
- [x] `docs/System Design.md`: add a decision-log entry dated 2026-12-02 that points here, and tick nothing in section 7 yet.

```markdown
- `docs/analytics-checklist.md` - the work list for `analytics` (the reports and the enquiry trend's date filter, then page
  views): the decisions of 2026-12-02, the API contract, milestones R1 to R5 and V1 to V4, snippets; mirrored in Notion.
  A record of the plan, like the others: where they differ, the code wins.
```

### R1. The app and the period

- [x] Create `apps/analytics/` with `__init__.py`, `apps.py`, `constants.py`, `services.py`, `selectors.py`,
  `api/__init__.py`, `api/v1/__init__.py`, `api/v1/urls/__init__.py`, `tests/__init__.py` (every package needs an
  `__init__.py`, or test discovery finds nothing).
- [x] No `models.py` yet (`control_panel` also has none); Phase 2 adds it.

`apps/analytics/apps.py`

```python
from django.apps import AppConfig


class AnalyticsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.analytics"
```

`config/settings/base.py`

```python
LOCAL_APPS = [
    "apps.app_key",
    # ...existing...
    "apps.faq",
    "apps.analytics",  # new
]
```

`apps/analytics/constants.py` (the same shape as `training.constants.StartBucket`)

```python
class ReportPeriod:
    """The trend's date filter. The values are fixed; the dates are worked out when the request
    runs (`services.period_range`), so this list never goes stale."""

    LAST_7_DAYS, LAST_MONTH = "last-7-days", "last-month"
    THIS_MONTH, LAST_90_DAYS = "this-month", "last-90-days"
    CHOICES = (
        (LAST_7_DAYS, "Last 7 days"),
        (LAST_MONTH, "Last month"),
        (THIS_MONTH, "This month"),
        (LAST_90_DAYS, "90 days"),
    )
    VALUES = tuple(value for value, _ in CHOICES)
    DEFAULT = LAST_MONTH
    ROLLING_DAYS = {LAST_7_DAYS: 7, LAST_90_DAYS: 90}  # days ending today, today included


class TrendInterval:
    DAY, WEEK = "day", "week"
    CHOICES = ((DAY, "Day"), (WEEK, "Week"))
    VALUES = tuple(value for value, _ in CHOICES)
    # what a period shows when the request names no interval
    DEFAULT = {
        ReportPeriod.LAST_7_DAYS: DAY,
        ReportPeriod.LAST_MONTH: DAY,
        ReportPeriod.THIS_MONTH: DAY,
        ReportPeriod.LAST_90_DAYS: WEEK,
    }


WEEK_DAYS = 7
BREAKDOWNS = ("training", "institute", "category")
BREAKDOWN_DEFAULT_LIMIT = 10
BREAKDOWN_MAX_LIMIT = 50
```

`apps/analytics/services.py` (pure date and percent helpers; `today` is injectable, like `training.services.start_date_range`)

```python
from datetime import datetime, time, timedelta

from django.utils import timezone

from apps.analytics.constants import WEEK_DAYS, ReportPeriod, TrendInterval


def period_range(period, today=None):
    """(first day, last day) of a ReportPeriod, both included, as Nepal dates."""
    today = today or timezone.localdate()  # never get_today(): that is the OS timezone
    if period == ReportPeriod.THIS_MONTH:
        return today.replace(day=1), today
    if period == ReportPeriod.LAST_MONTH:
        last = today.replace(day=1) - timedelta(days=1)
        return last.replace(day=1), last
    return today - timedelta(days=ReportPeriod.ROLLING_DAYS[period] - 1), today


def day_bounds(first, last):
    """`[start, end)` as aware datetimes covering the whole local days first..last. Filter with
    created_at__gte=start, created_at__lt=end: a plain range, so an index can serve it."""
    zone = timezone.get_current_timezone()
    start = timezone.make_aware(datetime.combine(first, time.min), zone)
    end = timezone.make_aware(datetime.combine(last + timedelta(days=1), time.min), zone)
    return start, end


def week_windows(today=None):
    """The "this week vs last week" card: the last 7 days (today included) and the 7 before."""
    today = today or timezone.localdate()
    this_first = today - timedelta(days=WEEK_DAYS - 1)
    last_last = this_first - timedelta(days=1)
    return (this_first, today), (last_last - timedelta(days=WEEK_DAYS - 1), last_last)


def buckets(first, last, interval):
    """[(start, end)], oldest first. Weeks are counted back from `last`, so the newest is always
    full and only the oldest can be short (the series marks it `partial`)."""
    if interval == TrendInterval.DAY:
        return [(first + timedelta(days=i),) * 2 for i in range((last - first).days + 1)]
    found, end = [], last
    while end >= first:
        start = max(first, end - timedelta(days=WEEK_DAYS - 1))
        found.append((start, end))
        end = start - timedelta(days=1)
    return found[::-1]


def percent(part, whole):
    """part / whole as a percentage with one decimal; None when there is no whole."""
    return round(part / whole * 100, 1) if whole else None


def change_percent(current, previous):
    """How far `current` moved from `previous`; None when previous is 0 (the card shows "-")."""
    return round((current - previous) / previous * 100, 1) if previous else None
```

`apps/analytics/tests/test_periods.py` (no database)

```python
from datetime import date

from django.test import SimpleTestCase

from apps.analytics import services
from apps.analytics.constants import ReportPeriod, TrendInterval


class PeriodRangeTests(SimpleTestCase):
    def test_every_preset_on_a_wednesday(self):
        today = date(2026, 12, 2)
        expected = {
            ReportPeriod.LAST_7_DAYS: (date(2026, 11, 26), today),
            ReportPeriod.THIS_MONTH: (date(2026, 12, 1), today),
            ReportPeriod.LAST_MONTH: (date(2026, 11, 1), date(2026, 11, 30)),
            ReportPeriod.LAST_90_DAYS: (date(2026, 9, 4), today),
        }
        for period, days in expected.items():
            with self.subTest(period):
                self.assertEqual(services.period_range(period, today), days)

    def test_last_month_in_january_is_december_of_the_year_before(self):
        self.assertEqual(
            services.period_range(ReportPeriod.LAST_MONTH, date(2027, 1, 15)),
            (date(2026, 12, 1), date(2026, 12, 31)),
        )

    def test_last_month_after_a_leap_february(self):
        self.assertEqual(
            services.period_range(ReportPeriod.LAST_MONTH, date(2028, 3, 31)),
            (date(2028, 2, 1), date(2028, 2, 29)),
        )

    def test_this_month_on_the_first_is_one_day(self):
        today = date(2026, 12, 1)
        self.assertEqual(services.period_range(ReportPeriod.THIS_MONTH, today), (today, today))

    def test_ninety_days_across_a_year_change(self):
        first, last = services.period_range(ReportPeriod.LAST_90_DAYS, date(2027, 1, 10))
        self.assertEqual((first, last), (date(2026, 10, 13), date(2027, 1, 10)))


class BucketTests(SimpleTestCase):
    def test_ninety_days_by_week_is_13_buckets_and_only_the_oldest_is_short(self):
        first, last = services.period_range(ReportPeriod.LAST_90_DAYS, date(2026, 12, 2))
        found = services.buckets(first, last, TrendInterval.WEEK)
        self.assertEqual(len(found), 13)
        self.assertEqual(found[0], (date(2026, 9, 4), date(2026, 9, 9)))  # 6 days: partial
        self.assertEqual(found[1], (date(2026, 9, 10), date(2026, 9, 16)))
        self.assertEqual(found[-1], (date(2026, 11, 26), date(2026, 12, 2)))

    def test_daily_buckets_cover_every_day_once(self):
        first, last = services.period_range(ReportPeriod.LAST_MONTH, date(2026, 12, 2))
        self.assertEqual(len(services.buckets(first, last, TrendInterval.DAY)), 30)

    def test_the_week_windows_are_the_last_7_days_and_the_7_before(self):
        this, last = services.week_windows(date(2026, 12, 2))
        self.assertEqual(this, (date(2026, 11, 26), date(2026, 12, 2)))
        self.assertEqual(last, (date(2026, 11, 19), date(2026, 11, 25)))


class DayBoundsTests(SimpleTestCase):
    def test_a_day_runs_from_local_midnight(self):
        start, end = services.day_bounds(date(2026, 12, 2), date(2026, 12, 2))
        self.assertEqual(start.isoformat(), "2026-12-02T00:00:00+05:45")
        self.assertEqual(end.isoformat(), "2026-12-03T00:00:00+05:45")


class PercentTests(SimpleTestCase):
    def test_rates(self):
        self.assertEqual(services.percent(30, 174), 17.2)
        self.assertEqual(services.percent(0, 10), 0.0)
        self.assertIsNone(services.percent(0, 0))

    def test_change(self):
        self.assertEqual(services.change_percent(15, 10), 50.0)
        self.assertEqual(services.change_percent(5, 10), -50.0)
        self.assertIsNone(services.change_percent(5, 0))
```

- [x] `python manage.py test apps.analytics` is green.

### R2. The selectors (read-only queries)

Every selector takes an `Enquiry` queryset: all rows for the admin, one institute's rows for the portal. That is the same
pattern as `enquiries.services.summary(enquiries)`. `analytics` imports `enquiries` and never the other way round.

- [x] Write `apps/analytics/selectors.py` with the functions below.
- [x] Tests: `apps/analytics/tests/test_selectors.py` (below).

`apps/analytics/selectors.py`

```python
from datetime import timedelta

from django.db.models import Count, F, Q
from django.db.models.functions import Coalesce, TruncDate

from apps.analytics import services
from apps.analytics.constants import WEEK_DAYS, ReportPeriod, TrendInterval
from apps.enquiries import services as enquiry_services
from apps.enquiries.constants import EnquiryStatus

STATUS_LABELS = dict(EnquiryStatus.CHOICES)


def enquiry_trend(enquiries, period=ReportPeriod.DEFAULT, interval=None, today=None):
    """Enquiries created per day or per week in `period`, zero-filled, in one query. The count is
    grouped by local day (TruncDate uses the current time zone, Asia/Kathmandu) and folded into
    weeks in Python."""
    interval = interval or TrendInterval.DEFAULT[period]
    first, last = services.period_range(period, today)
    start, end = services.day_bounds(first, last)
    per_day = {
        row["day"]: row["n"]
        for row in enquiries.filter(created_at__gte=start, created_at__lt=end)
        .annotate(day=TruncDate("created_at"))
        .order_by()
        .values("day")
        .annotate(n=Count("pk"))
    }
    series = []
    for b_start, b_end in services.buckets(first, last, interval):
        days = (b_end - b_start).days + 1
        series.append(
            {
                "start": b_start,
                "end": b_end,
                "count": sum(per_day.get(b_start + timedelta(days=i), 0) for i in range(days)),
                "partial": interval == TrendInterval.WEEK and days < WEEK_DAYS,
            }
        )
    counts = [bucket["count"] for bucket in series]
    return {
        "period": {
            "value": period,
            "label": dict(ReportPeriod.CHOICES)[period],
            "start": first,
            "end": last,
        },
        "interval": interval,
        "total": sum(counts),
        "peak": max(counts, default=0),
        "current": counts[-1],  # a period always has at least one day
        "series": series,
    }


def admin_summary(enquiries, today=None):
    """The Reports page's cards, in one query. All time, except the two week counts."""
    (this_first, this_last), (prev_first, prev_last) = services.week_windows(today)
    this_start, this_end = services.day_bounds(this_first, this_last)
    prev_start, prev_end = services.day_bounds(prev_first, prev_last)
    counts = enquiries.aggregate(
        total=Count("pk"),
        converted=Count("pk", filter=Q(status=EnquiryStatus.CONVERTED)),
        trainings=Count("training", distinct=True),
        this_week=Count("pk", filter=Q(created_at__gte=this_start, created_at__lt=this_end)),
        last_week=Count("pk", filter=Q(created_at__gte=prev_start, created_at__lt=prev_end)),
    )
    return {
        "total": counts["total"],
        "trainings_with_enquiries": counts["trainings"],
        "converted": counts["converted"],
        "conversion_rate": services.percent(counts["converted"], counts["total"]),
        "this_week": {"count": counts["this_week"], "start": this_first, "end": this_last},
        "last_week": {"count": counts["last_week"], "start": prev_first, "end": prev_last},
        "change_percent": services.change_percent(counts["this_week"], counts["last_week"]),
    }


# what each breakdown groups on; a category rolls up to its top-level parent, like ?category= does
GROUPS = {
    "training": (F("training_id"), F("training__title")),
    "institute": (F("institute_id"), F("institute__name")),
    "category": (
        Coalesce("training__category__parent_id", "training__category_id"),
        Coalesce("training__category__parent__name", "training__category__name"),
    ),
}


def breakdown(enquiries, by, limit):
    """The top `limit` groups by enquiry count, with the true total."""
    group_id, group_name = GROUPS[by]
    rows = (
        enquiries.annotate(group_id=group_id, group_name=group_name)
        .order_by()
        .values("group_id", "group_name")
        .annotate(count=Count("pk"))
        .order_by("-count", "group_name", "group_id")[:limit]
    )
    total = enquiries.count()
    return {
        "by": by,
        "total": total,
        "results": [
            {
                "id": row["group_id"],
                "name": row["group_name"],
                "count": row["count"],
            }
            for row in rows
        ],
    }


def institute_conversion(enquiries):
    """One row per institute that has enquiries (all time). `contacted` is "not NEW". The rate is
    worked out by the serializer."""
    return (
        enquiries.order_by()
        .values("institute_id", "institute__slug", "institute__name")
        .annotate(
            enquiries=Count("pk"),
            contacted=Count("pk", filter=~Q(status=EnquiryStatus.NEW)),
            converted=Count("pk", filter=Q(status=EnquiryStatus.CONVERTED)),
        )
        .order_by("-enquiries", "institute__name", "institute_id")
    )


def portal_summary(enquiries):
    """All time, for one institute. `by_status` comes from `enquiries.services.summary`, the call
    behind `institute/summary/`, so the two screens cannot disagree. `page_views` waits for Phase 2."""
    counts = enquiry_services.summary(enquiries)
    total = counts["total"]
    converted = counts["by_status"][EnquiryStatus.CONVERTED]
    return {
        "total": total,
        "converted": converted,
        "conversion_rate": services.percent(converted, total),
        "by_status": [
            {
                "status": status,
                "label": STATUS_LABELS[status],
                "count": counts["by_status"][status],
                "share": services.percent(counts["by_status"][status], total) or 0.0,
            }
            for status in EnquiryStatus.VALUES
        ],
        "page_views": None,
    }


def training_table(enquiries):
    """One row per training that has enquiries (all time). Phase 2 (V3) replaces this with a query
    that starts from the institute's trainings, so a training with views and no enquiry shows too."""
    return (
        enquiries.order_by()
        .values("training_id", "training__slug", "training__title")
        .annotate(
            enquiries=Count("pk"),
            converted=Count("pk", filter=Q(status=EnquiryStatus.CONVERTED)),
        )
        .order_by("-enquiries", "training__title", "training_id")
    )
```

`apps/analytics/tests/test_selectors.py` (outline; the helpers are the ones the other apps' tests already use)

```python
from datetime import UTC, date, datetime, time

from django.test import TestCase
from django.utils import timezone

from apps.analytics import selectors
from apps.analytics.constants import ReportPeriod, TrendInterval
from apps.enquiries import services as enquiry_services
from apps.enquiries.constants import EnquiryStatus
from apps.enquiries.models import Enquiry
from apps.enquiries.tests.helpers import (
    approved_institute,
    count_queries,
    make_category,
    make_enquiry,
    make_training,
)

TODAY = date(2026, 12, 2)


def noon(day):
    return timezone.make_aware(datetime.combine(day, time(12)))


class ReportSelectorTests(TestCase):
    def setUp(self):
        self.institute, _, _ = approved_institute()
        self.training = make_training(self.institute, category=make_category())

    def enquiry_on(self, when, **overrides):
        enquiry = make_enquiry(self.training, **overrides)
        # created_at is auto_now_add, so move it afterwards; update() skips the auto field
        Enquiry.objects.filter(pk=enquiry.pk).update(created_at=when)
        return enquiry

    def test_the_trend_sums_to_its_total_and_has_the_right_number_of_points(self):
        self.enquiry_on(noon(date(2026, 11, 28)))
        expected_points = {
            (ReportPeriod.LAST_7_DAYS, TrendInterval.DAY): 7,
            (ReportPeriod.LAST_MONTH, TrendInterval.DAY): 30,
            (ReportPeriod.THIS_MONTH, TrendInterval.DAY): 2,
            (ReportPeriod.LAST_90_DAYS, TrendInterval.WEEK): 13,
            (ReportPeriod.LAST_90_DAYS, TrendInterval.DAY): 90,
        }
        # the enquiry (28 Nov) is inside every window except this-month (1 to 2 Dec)
        in_window = {ReportPeriod.THIS_MONTH: 0}
        for (period, interval), points in expected_points.items():
            with self.subTest(period=period, interval=interval):
                trend = selectors.enquiry_trend(Enquiry.objects.all(), period, interval, TODAY)
                self.assertEqual(len(trend["series"]), points)
                self.assertEqual(trend["total"], in_window.get(period, 1))  # the real count, not the series' own sum

    def test_the_enquiry_lands_in_its_own_day_and_week(self):
        self.enquiry_on(noon(date(2026, 11, 28)))
        qs = Enquiry.objects.all()
        daily = selectors.enquiry_trend(qs, ReportPeriod.LAST_7_DAYS, TrendInterval.DAY, TODAY)
        self.assertEqual(
            {b["start"]: b["count"] for b in daily["series"] if b["count"]}, {date(2026, 11, 28): 1}
        )
        weekly = selectors.enquiry_trend(qs, ReportPeriod.LAST_90_DAYS, TrendInterval.WEEK, TODAY)
        # 28 Nov is in the newest bucket, 26 Nov to 2 Dec
        self.assertEqual(
            {b["start"]: b["count"] for b in weekly["series"] if b["count"]}, {date(2026, 11, 26): 1}
        )
        self.assertEqual((weekly["peak"], weekly["current"]), (1, 1))

    def test_the_two_weeks_of_the_summary(self):
        self.enquiry_on(noon(date(2026, 11, 28)))  # this week: 26 Nov to 2 Dec
        self.enquiry_on(noon(date(2026, 11, 20)))  # last week: 19 to 25 Nov
        self.enquiry_on(noon(date(2026, 11, 20)))
        summary = selectors.admin_summary(Enquiry.objects.all(), TODAY)
        # plain dates (a datetime would not equal them), and the contract's key names
        self.assertEqual(
            summary["this_week"], {"count": 1, "start": date(2026, 11, 26), "end": date(2026, 12, 2)}
        )
        self.assertEqual(
            summary["last_week"], {"count": 2, "start": date(2026, 11, 19), "end": date(2026, 11, 25)}
        )
        self.assertEqual(summary["change_percent"], -50.0)
        self.assertEqual(summary["trainings_with_enquiries"], 1)

    def test_the_month_ends_at_local_midnight(self):
        # 23:59 on 30 Nov (Nepal) is last month; 18:30 UTC on 30 Nov is 00:15 on 1 Dec, so this month
        self.enquiry_on(timezone.make_aware(datetime(2026, 11, 30, 23, 59)))
        self.enquiry_on(datetime(2026, 11, 30, 18, 30, tzinfo=UTC))
        last = selectors.enquiry_trend(Enquiry.objects.all(), ReportPeriod.LAST_MONTH, today=TODAY)
        this = selectors.enquiry_trend(Enquiry.objects.all(), ReportPeriod.THIS_MONTH, today=TODAY)
        self.assertEqual((last["total"], this["total"]), (1, 1))

    def test_the_summary_total_is_the_dashboards_total(self):
        make_enquiry(self.training)
        make_enquiry(self.training, status=EnquiryStatus.CONVERTED)
        summary = selectors.admin_summary(Enquiry.objects.all(), TODAY)
        dashboard = enquiry_services.admin_counts(Enquiry.objects.all())
        self.assertEqual(summary["total"], dashboard["total"])
        self.assertEqual(summary["converted"], dashboard["converted"])
        self.assertEqual(summary["conversion_rate"], 50.0)

    def test_the_status_split_sums_to_the_total(self):
        make_enquiry(self.training)
        make_enquiry(self.training, status=EnquiryStatus.CONTACTED)
        result = selectors.portal_summary(Enquiry.objects.all())
        self.assertEqual(sum(row["count"] for row in result["by_status"]), result["total"])

    def test_a_breakdown_with_room_for_every_group_sums_to_the_total(self):
        make_enquiry(self.training)
        result = selectors.breakdown(Enquiry.objects.all(), "category", limit=50)
        self.assertEqual(sum(row["count"] for row in result["results"]), result["total"])

    def test_queries(self):
        qs = Enquiry.objects.all()
        self.assertEqual(count_queries(lambda: selectors.admin_summary(qs, TODAY)), 1)
        self.assertEqual(count_queries(lambda: selectors.enquiry_trend(qs, today=TODAY)), 1)
        self.assertEqual(count_queries(lambda: selectors.breakdown(qs, "institute", 8)), 2)
        self.assertEqual(count_queries(lambda: list(selectors.institute_conversion(qs))), 1)
```

- [x] Also test: an empty platform reads zeros and `null` rates; `breakdown` ties order by name then id.
- [x] `python manage.py test apps.analytics` is green.

### R3. The admin API (in `control_panel`)

The reports are plain `path`s, like `dashboard/summary/`, so `GET admin/` still lists the same five groups and
`ControlPanelRoutesTests.test_root_lists_every_admin_group` stays green.

- [x] Shared serializers and base views in `analytics/api/v1/`; the admin-only serializers and views in `control_panel`.
- [x] Add the `period` filter to `AdminEnquiryFilter`.
- [x] Register the five routes.

`apps/analytics/api/v1/serializers.py` (shared by the admin and the portal)

```python
from rest_framework import serializers

from apps.analytics.constants import (
    BREAKDOWN_DEFAULT_LIMIT,
    BREAKDOWN_MAX_LIMIT,
    BREAKDOWNS,
    ReportPeriod,
    TrendInterval,
)


class TrendQuerySerializer(serializers.Serializer):
    period = serializers.ChoiceField(choices=ReportPeriod.CHOICES, default=ReportPeriod.DEFAULT)
    interval = serializers.ChoiceField(choices=TrendInterval.CHOICES, required=False)


class BreakdownQuerySerializer(serializers.Serializer):
    by = serializers.ChoiceField(choices=BREAKDOWNS)
    limit = serializers.IntegerField(
        min_value=1, max_value=BREAKDOWN_MAX_LIMIT, default=BREAKDOWN_DEFAULT_LIMIT
    )


class PeriodSerializer(serializers.Serializer):
    value = serializers.CharField()
    label = serializers.CharField()
    start = serializers.DateField()
    end = serializers.DateField()


class TrendBucketSerializer(serializers.Serializer):
    start = serializers.DateField()
    end = serializers.DateField()
    count = serializers.IntegerField()
    partial = serializers.BooleanField()


class TrendSerializer(serializers.Serializer):
    period = PeriodSerializer()
    interval = serializers.CharField()
    total = serializers.IntegerField()
    peak = serializers.IntegerField()
    current = serializers.IntegerField()
    series = TrendBucketSerializer(many=True)


class BreakdownRowSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    count = serializers.IntegerField()


class BreakdownSerializer(serializers.Serializer):
    by = serializers.CharField()
    total = serializers.IntegerField()
    results = BreakdownRowSerializer(many=True)


class PeriodOptionsSerializer(serializers.Serializer):
    default = serializers.CharField()
    options = serializers.ListField(child=serializers.DictField(child=serializers.CharField()))
```

`apps/analytics/api/v1/views.py` (the shared bases; a subclass sets the permission and `get_enquiries`)

```python
from rest_framework.generics import RetrieveAPIView

from apps.analytics import selectors
from apps.analytics.api.v1.serializers import (
    BreakdownQuerySerializer,
    BreakdownSerializer,
    PeriodOptionsSerializer,
    TrendQuerySerializer,
    TrendSerializer,
)
from apps.analytics.constants import ReportPeriod


def as_options(choices):
    return [{"value": value, "label": label} for value, label in choices]


class EnquiryReportMixin:
    """The rows every report reads: all enquiries for the admin, one institute's for the portal."""

    def get_enquiries(self):
        raise NotImplementedError


class TrendView(EnquiryReportMixin, RetrieveAPIView):
    serializer_class = TrendSerializer

    def get_object(self):
        query = TrendQuerySerializer(data=self.request.query_params)
        query.is_valid(raise_exception=True)
        return selectors.enquiry_trend(self.get_enquiries(), **query.validated_data)


class BreakdownView(EnquiryReportMixin, RetrieveAPIView):
    serializer_class = BreakdownSerializer

    def get_object(self):
        query = BreakdownQuerySerializer(data=self.request.query_params)
        query.is_valid(raise_exception=True)
        return selectors.breakdown(self.get_enquiries(), **query.validated_data)


class PeriodsView(RetrieveAPIView):
    serializer_class = PeriodOptionsSerializer

    def get_object(self):
        return {"default": ReportPeriod.DEFAULT, "options": as_options(ReportPeriod.CHOICES)}
```

`apps/control_panel/api/v1/serializers.py` (add)

```python
from apps.analytics.services import percent


class WeekSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    start = serializers.DateField()
    end = serializers.DateField()


class AdminReportSummarySerializer(serializers.Serializer):
    total = serializers.IntegerField()
    trainings_with_enquiries = serializers.IntegerField()
    converted = serializers.IntegerField()
    conversion_rate = serializers.FloatField(allow_null=True)
    this_week = WeekSerializer()
    last_week = WeekSerializer()
    change_percent = serializers.FloatField(allow_null=True)


class AdminInstituteConversionSerializer(serializers.Serializer):
    institute = serializers.SerializerMethodField()
    enquiries = serializers.IntegerField()
    contacted = serializers.IntegerField()
    converted = serializers.IntegerField()
    conversion_rate = serializers.SerializerMethodField()

    def get_institute(self, row):
        return {
            "id": row["institute_id"],
            "slug": row["institute__slug"],
            "name": row["institute__name"],
        }

    def get_conversion_rate(self, row):
        return percent(row["converted"], row["enquiries"])
```

`apps/control_panel/api/v1/views.py` (add; the existing `AdminDashboardSummaryView` stays)

```python
from rest_framework.generics import ListAPIView

from apps.analytics import selectors as analytics_selectors
from apps.analytics.api.v1 import views as analytics_views
from apps.control_panel.api.v1.serializers import (
    AdminInstituteConversionSerializer,
    AdminReportSummarySerializer,
)


# reports
class ReportAccess:
    """Every report: admins with `manage_enquiries`, reading every institute's enquiries."""

    permission_classes = [HasPlatformPermission]  # existing import
    required_permission = "users.manage_enquiries"

    def get_enquiries(self):
        return Enquiry.objects.all()


class AdminReportSummaryView(ReportAccess, RetrieveAPIView):
    serializer_class = AdminReportSummarySerializer

    def get_object(self):
        return analytics_selectors.admin_summary(self.get_enquiries())


class AdminReportTrendView(ReportAccess, analytics_views.TrendView):
    pass


class AdminReportBreakdownView(ReportAccess, analytics_views.BreakdownView):
    pass


class AdminReportPeriodsView(ReportAccess, analytics_views.PeriodsView):
    pass


class AdminReportInstitutesView(ReportAccess, ListAPIView):
    """The conversion table: paged (limit / offset), most enquiries first."""

    serializer_class = AdminInstituteConversionSerializer

    def get_queryset(self):
        return analytics_selectors.institute_conversion(self.get_enquiries())
```

`apps/control_panel/api/v1/urls.py` (add to `urlpatterns`, next to `dashboard/summary/`)

```python
    path("reports/summary/", views.AdminReportSummaryView.as_view(), name="admin-report-summary"),
    path("reports/trend/", views.AdminReportTrendView.as_view(), name="admin-report-trend"),
    path("reports/breakdown/", views.AdminReportBreakdownView.as_view(), name="admin-report-breakdown"),
    path("reports/institutes/", views.AdminReportInstitutesView.as_view(), name="admin-report-institutes"),
    path("reports/periods/", views.AdminReportPeriodsView.as_view(), name="admin-report-periods"),
```

`apps/control_panel/api/v1/filters.py` (`AdminEnquiryFilter`: add the filter and its method; `Meta` stays as it is)

```python
from apps.analytics import services as analytics_services
from apps.analytics.constants import ReportPeriod


class AdminEnquiryFilter(django_filters.FilterSet):
    institute = django_filters.CharFilter(field_name="institute__slug")  # existing
    category = django_filters.CharFilter(method="filter_category")  # existing
    # ?period=last-month: enquiries created in that period. No default: the list shows everything
    # until asked, unlike the trend.
    period = django_filters.ChoiceFilter(choices=ReportPeriod.CHOICES, method="filter_period")

    def filter_period(self, queryset, name, value):
        start, end = analytics_services.day_bounds(*analytics_services.period_range(value))
        return queryset.filter(created_at__gte=start, created_at__lt=end)
```

`AdminEnquiryViewSet.summary` already calls `self.filter_queryset(...)`, so `?period=` reaches `admin/enquiries/summary/` with no
further change.

Tests (add `apps/analytics/tests/test_api_admin.py`; `make_admin(email, permissions=(...))` takes codenames)

- [x] An admin with `manage_enquiries` and a Super Admin get 200 on all five routes; an admin with only `manage_trainings` gets 403;
  anonymous gets 401.
- [x] `trend/?period=nope` is 400; `breakdown/` without `by` is 400; `breakdown/?by=location` is 400; `limit=0` and `limit=51` are 400.
- [x] `institutes/` is paged and ordered by `enquiries` then name.
- [x] `admin/enquiries/?period=last-7-days` keeps only recent rows; `admin/enquiries/summary/?period=...` follows it; without
  `period` nothing is filtered; `?period=nope` is 400.
- [x] Query counts per route with `count_queries` (the paged list adds one `COUNT`).

### R4. The portal API (in `analytics`)

The prefix `institute/analytics/` goes before `institute/` in `apps/api/v1/urls.py`, like `institute/trainings/` and
`institute/enquiries/`.

`apps/analytics/api/v1/serializers.py` (add)

```python
from apps.analytics.services import percent


class StatusShareSerializer(serializers.Serializer):
    status = serializers.CharField()
    label = serializers.CharField()
    count = serializers.IntegerField()
    share = serializers.FloatField()


class PortalSummarySerializer(serializers.Serializer):
    total = serializers.IntegerField()
    converted = serializers.IntegerField()
    conversion_rate = serializers.FloatField(allow_null=True)
    by_status = StatusShareSerializer(many=True)
    page_views = serializers.IntegerField(allow_null=True)  # null until Phase 2


class PortalTrainingRowSerializer(serializers.Serializer):
    training = serializers.SerializerMethodField()
    enquiries = serializers.IntegerField()
    converted = serializers.IntegerField()
    conversion_rate = serializers.SerializerMethodField()
    views = serializers.SerializerMethodField()  # Phase 2 fills these two
    enquiry_rate = serializers.SerializerMethodField()

    def get_training(self, row):
        return {"id": row["training_id"], "slug": row["training__slug"], "title": row["training__title"]}

    def get_conversion_rate(self, row):
        return percent(row["converted"], row["enquiries"])

    def get_views(self, row):
        return None

    def get_enquiry_rate(self, row):
        return None
```

`apps/analytics/api/v1/views.py` (add)

```python
from rest_framework.generics import ListAPIView

from apps.analytics.api.v1.serializers import PortalSummarySerializer, PortalTrainingRowSerializer
from apps.enquiries.models import Enquiry
from apps.institutes.permissions import IsInstituteMember


class PortalAccess:
    """The caller's own institute only, so there is no way to read another institute's numbers."""

    permission_classes = [IsInstituteMember]

    def get_enquiries(self):
        return Enquiry.objects.filter(institute_id=self.request.user.membership.institute_id)


class PortalSummaryView(PortalAccess, RetrieveAPIView):
    serializer_class = PortalSummarySerializer

    def get_object(self):
        return selectors.portal_summary(self.get_enquiries())


class PortalTrendView(PortalAccess, TrendView):
    pass


class PortalPeriodsView(PortalAccess, PeriodsView):
    pass


class PortalTrainingsView(PortalAccess, ListAPIView):
    """Paged (limit / offset), most enquiries first."""

    serializer_class = PortalTrainingRowSerializer

    def get_queryset(self):
        return selectors.training_table(self.get_enquiries())
```

`apps/analytics/api/v1/urls/portal.py`

```python
from django.urls import path

from apps.analytics.api.v1 import views

app_name = "analytics_portal"

urlpatterns = [
    path("summary/", views.PortalSummaryView.as_view(), name="portal-analytics-summary"),
    path("trend/", views.PortalTrendView.as_view(), name="portal-analytics-trend"),
    path("trainings/", views.PortalTrainingsView.as_view(), name="portal-analytics-trainings"),
    path("periods/", views.PortalPeriodsView.as_view(), name="portal-analytics-periods"),
]
```

`apps/api/v1/urls.py`

```python
    # before "institute/" so the more specific prefix is matched first
    path("institute/trainings/", include("apps.training.api.v1.urls.portal")),  # existing
    path("institute/enquiries/", include("apps.enquiries.api.v1.urls.portal")),  # existing
    path("institute/analytics/", include("apps.analytics.api.v1.urls.portal")),  # new
    path("institute/", include("apps.institutes.api.v1.urls.portal")),  # existing
```

Tests (`apps/analytics/tests/test_api_portal.py`)

- [x] Institute staff and owner get 200; an admin gets 403; anonymous gets 401.
- [x] Another institute's enquiries never show: two institutes, each sees only its own `total`.
- [x] `summary/` `total` and the `by_status` counts equal `institute/summary/`'s for the same institute.
- [x] `trend/` honours `period` and `interval`; `trainings/` is paged, most enquiries first, and `views` and `enquiry_rate` are `null`.
- [x] Query counts per route.

### R5. Docs, graph, checks

- [x] `CLAUDE.md`: layout entry for `analytics/`; `control_panel` groups gain `reports/`; the `apps/api/v1/urls.py` prefix list gains
  `institute/analytics/`; the test row gains `apps/analytics/tests/`; "Planned apps" drops `analytics` (the table and the beacon stay under "Planned").
- [x] `docs/System Design.md`: section 3 endpoint table (the new routes), section 5 (`analytics` is built, without models), section 7 step
  5b, the decision log (2026-12-02), and open questions 8 and 16 (reports are answered; the featured ranking still waits for views).
- [x] This checklist: tick the boxes and change the status callout to what was built.

```bash
source .venv/bin/activate
python manage.py check
python manage.py makemigrations --check --dry-run   # Phase 1 adds no migration: it must say "No changes detected"
python manage.py test apps.analytics apps.control_panel apps.enquiries
python manage.py test
DEBUG=true python manage.py show_urls | grep -E "reports|analytics"
graphify update .
```

## Phase 2: page views

### V1. The table

- [x] `apps/analytics/models.py`, `admin.py` (leave the model out of the admin site, or register it read-only), then
  `python manage.py makemigrations analytics`.

```python
from django.db import models

from apps.common.models.base import BaseModel
from apps.training.models import Training


class TrainingViewDaily(BaseModel):
    """How many times a training's page was opened on one Nepal day: one row per training per day.
    Write it only through `services.record_view`."""

    training = models.ForeignKey(Training, on_delete=models.CASCADE, related_name="+")
    day = models.DateField()
    views = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["training", "day"], name="trainingview_one_row_per_day")
        ]
```

### V2. The beacon

`config/settings/base.py`, `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]` (a scope with no rate makes every request a 500)

```python
        # Page-view beacon, per client IP (the daily dedupe is in the service). Pick the rate.
        "training_view": "120/hour",
```

`apps/analytics/services.py` (add)

```python
import hashlib

from django.conf import settings
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.db.models import F

from apps.analytics.models import TrainingViewDaily

VIEW_DEDUPE_SECONDS = 24 * 60 * 60


def record_view(training, *, ip, user_agent, today=None):
    """Count one page view unless this visitor already counted this training today. The visitor is
    never stored: the Redis key holds a salted hash, and the salt changes every day."""
    today = today or timezone.localdate()
    seed = f"{settings.SECRET_KEY}:{today.isoformat()}:{ip}:{user_agent}"
    key = f"analytics_view_{training.pk}_{hashlib.sha256(seed.encode()).hexdigest()}"
    if not cache.add(key, 1, timeout=VIEW_DEDUPE_SECONDS):  # SET NX EX: False when the key exists
        return False
    rows = TrainingViewDaily.objects.filter(training=training, day=today)
    if not rows.update(views=F("views") + 1):  # atomic increment, no read-modify-write
        try:
            with transaction.atomic():
                TrainingViewDaily.objects.create(training=training, day=today, views=1)
        except IntegrityError:  # another request created today's row first
            rows.update(views=F("views") + 1)
    return True
```

`apps/analytics/api/v1/serializers.py` (add)

```python
from rest_framework.throttling import BaseThrottle

from apps.analytics import services
from apps.institutes.constants import InstituteStatus
from apps.training.constants import TrainingStatus
from apps.training.models import Training


class TrainingViewSerializer(serializers.Serializer):
    # the public rule: an APPROVED training of an APPROVED institute (an unknown slug is a 400, like the enquiry form)
    training = serializers.SlugRelatedField(
        slug_field="slug",
        write_only=True,
        queryset=Training.objects.filter(
            status=TrainingStatus.APPROVED, institute__status=InstituteStatus.APPROVED
        ),
    )
    counted = serializers.BooleanField(read_only=True)

    def create(self, validated_data):
        request = self.context["request"]
        counted = services.record_view(
            validated_data["training"],
            ip=BaseThrottle().get_ident(request),  # the same address the throttle uses
            user_agent=request.META.get("HTTP_USER_AGENT", ""),
        )
        return {"counted": counted}
```

`apps/analytics/api/v1/views.py` (add)

```python
from apps.app_key.api.v1.permissions import DistributedKeyAuthentication
from apps.analytics.api.v1.serializers import TrainingViewSerializer
from apps.common.viewsets import ActionAPIView


class TrainingViewCreateView(ActionAPIView):
    """The browser calls this once when a training page opens; it answers 200 with `counted`."""

    serializer_class = TrainingViewSerializer
    permission_classes = [DistributedKeyAuthentication]  # our frontend's origin, or an App-Key
    authentication_classes = []
    throttle_scope = "training_view"
```

`apps/analytics/api/v1/urls/public.py`, and in `apps/api/v1/urls.py` add `path("analytics/", include("apps.analytics.api.v1.urls.public"))`

```python
from django.urls import path

from apps.analytics.api.v1 import views

app_name = "analytics_public"

urlpatterns = [path("views/", views.TrainingViewCreateView.as_view(), name="training-view")]
```

Tests (`apps/analytics/tests/test_views.py`; mock nothing: use the test Redis, and clear `analytics_view_*` in `setUp` with
`cache.delete_pattern`, never `cache.clear()`)

- [x] The first call counts and the same visitor's second call does not (`counted` false); a different user agent counts; the next day
  counts again (pass `today`).
- [x] No app key and no allowed `Origin` is 403; a draft, a non-public or an unknown slug is 400.
- [x] Two concurrent first views end with one row and `views == 2` (call the `IntegrityError` branch by creating the row between the
  `update` and the `create`).
- [x] The Redis key never contains the IP or the user agent.
- [x] The throttle scope exists in `DEFAULT_THROTTLE_RATES`.

### V3. Fill the portal's numbers

`apps/analytics/selectors.py`: `training_table` now starts from the institute's trainings, so one with views and no enquiry still
shows. The view passes the institute id.

```python
from django.db.models import IntegerField, OuterRef, Subquery, Sum

from apps.analytics.models import TrainingViewDaily
from apps.enquiries.models import Enquiry
from apps.training.constants import TrainingStatus
from apps.training.models import Training


def _per_training(rows, aggregate):
    return Coalesce(
        Subquery(
            rows.filter(training=OuterRef("pk"))
            .order_by()
            .values("training")
            .annotate(n=aggregate)
            .values("n"),
            output_field=IntegerField(),
        ),
        0,
    )


def training_table(institute_id):
    return (
        Training.objects.filter(institute_id=institute_id)
        .annotate(
            enquiry_count=_per_training(Enquiry.objects.all(), Count("pk")),
            converted_count=_per_training(
                Enquiry.objects.filter(status=EnquiryStatus.CONVERTED), Count("pk")
            ),
            view_count=_per_training(TrainingViewDaily.objects.all(), Sum("views")),
        )
        .filter(Q(enquiry_count__gt=0) | Q(view_count__gt=0))
        .order_by("-enquiry_count", "-view_count", "title", "pk")
    )


def total_page_views(institute_id):
    """All time, across the institute's approved trainings (the portal card says "Approved trainings")."""
    return TrainingViewDaily.objects.filter(
        training__institute_id=institute_id, training__status=TrainingStatus.APPROVED
    ).aggregate(n=Sum("views"))["n"] or 0
```

- [x] `portal_summary(enquiries, institute_id)` sets `"page_views": total_page_views(institute_id)`.
- [x] `PortalTrainingsView.get_queryset` returns `selectors.training_table(self.request.user.membership.institute_id)`.
- [x] `PortalTrainingRowSerializer` reads model rows: `training` is `{id, slug, title}` from the training, `enquiries`, `converted`, `views`
  come from `enquiry_count`, `converted_count`, `view_count`, and `enquiry_rate = percent(enquiries, views)` (`null` when there are
  no views).
- [x] Tests: a training with views and no enquiry shows with `enquiry_rate` 0.0; one with enquiries and no views shows `enquiry_rate`
  `null`; `page_views` counts only `APPROVED` trainings of the caller's institute.

### V4. Docs and deploy

- [x] Set `NUM_PROXIES` to the number of proxies in front of Django. Done: an environment variable read in `base.py` (default 0).
  Unset, DRF read the whole `X-Forwarded-For` header, which a visitor can fake (it would inflate views). Set it per deploy: 0 for
  `runserver`, 1 behind one nginx or load balancer, 2 behind a CDN plus nginx.
- [x] The new throttle rate is in `base.py`; Redis must be up (the dedupe fails closed with a 500, like the enquiry limits).
- [x] `CLAUDE.md` and `System Design.md`: the model, the endpoint, the throttle scope, the landmines below; `makemigrations --check`
  is clean after V1's migration; `graphify update .`.

## Done criteria for every milestone

- `python manage.py check`, `python manage.py makemigrations --check --dry-run` and `python manage.py test` pass.
- Docs updated in the same change (`CLAUDE.md`, `docs/System Design.md`, this page); `graphify update .` run.
- Every new endpoint has a permission test, a 400 test for bad input, and a query-count test.
- No `timezone.now().date()`, `date.today()` or `get_today()` anywhere in `apps/analytics`.

## Landmines to add to CLAUDE.md once the code exists

- **Reports are all-time except the trend** (and `?period=` on `admin/enquiries/`). The summary's `total` must equal the dashboard's
  `enquiries.total`; both come from the same enquiry table.
- **Dates and time zones:** use `timezone.localdate()` and `services.day_bounds`; never `get_today()` (OS timezone). A period is a whole-day
  range between local midnights.
- **The conversion rate is a snapshot:** enquiries created in the window that are `CONVERTED` now. There is no status history.
- **"This week" is rolling** (the last 7 days), not the calendar week.
- **The `permissions` list of the profile holds only explicit grants:** the Super Admin passes `has_perm` through `is_superuser`, so the
  frontend must not hide a report from `SUPER_ADMIN` because the list is empty.
- **Page views (Phase 2):** written only through `record_view`; deduplication needs Redis and a correct client IP (`NUM_PROXIES`); the
  Redis key is a salted hash (never the IP), and changing `SECRET_KEY` only resets that day's deduplication.

## Not in this plan (follow-ups)

- Enquiries by location, the Users/Visitors section ("interested users", the enquirers table, phone masking), "Avg per live training"
  (static in the frontend), "Active visitors".
- Caching, custom date ranges, "all time", export.
- A status history (response time, "converted during a period"); an index on `Enquiry.created_at` if the admin-wide trend gets slow
  (measure first; it needs a migration).
- Fixing `get_today()` in `apps/common/utils/helpers.py`: its own small change.
