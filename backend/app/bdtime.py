"""Bangladesh time (a fixed UTC+6, no daylight saving) for day-based features: due days, daily XP, streaks.

Tests replace utc_now() to move the clock; everything else calls through this module.
"""
from datetime import date, datetime, timedelta, timezone

BD = timezone(timedelta(hours=6), "Asia/Dhaka")


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def bd_date(dt: datetime) -> date:
    """The Bangladesh calendar day of a stored time. SQLite gives back naive values; they are UTC."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(BD).date()


def today() -> date:
    return bd_date(utc_now())


def day_start_utc(d: date) -> datetime:
    """Midnight in Bangladesh at the start of day d, as a UTC time (for database range queries)."""
    return datetime(d.year, d.month, d.day, tzinfo=BD).astimezone(timezone.utc)


def parse_day(s: str | None) -> date | None:
    try:
        return date.fromisoformat(s) if s else None
    except ValueError:
        return None
