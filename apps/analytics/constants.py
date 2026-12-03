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
    ROLLING_DAYS = {
        LAST_7_DAYS: 7,
        LAST_90_DAYS: 90,
    }  # days ending today, today included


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
