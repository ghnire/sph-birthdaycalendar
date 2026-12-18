"""Birthday date calculations for sph-birthdaycalendar."""

from datetime import date, timedelta
from zoneinfo import ZoneInfo
from datetime import datetime


TIMEZONE = ZoneInfo("Europe/Amsterdam")


def today_local():
    """Return today's date in the configured timezone."""
    return datetime.now(TIMEZONE).date()


def birthday_in_year(day: int, month: int, year: int) -> date:
    """Return the birthday occurrence for a particular year.

    February 29 is observed on February 28 in non-leap years.
    """
    if day == 29 and month == 2:
        try:
            return date(year, 2, 29)
        except ValueError:
            return date(year, 2, 28)

    return date(year, month, day)


def birthday_occurrences(
    day: int,
    month: int,
    past_days: int = 7,
    future_days: int = 14,
    today: date | None = None,
) -> list[dict]:
    """Return birthday occurrences within the configured date window.

    Negative days_until values indicate past birthdays.
    Zero indicates today.
    Positive values indicate upcoming birthdays.
    """
    if today is None:
        today = today_local()

    if not 0 <= past_days <= 365:
        raise ValueError("past_days must be between 0 and 365")

    if not 0 <= future_days <= 365:
        raise ValueError("future_days must be between 0 and 365")

    start = today - timedelta(days=past_days)
    end = today + timedelta(days=future_days)

    occurrences = []

    for year in range(start.year, end.year + 1):
        birthday = birthday_in_year(day, month, year)

        if start <= birthday <= end:
            occurrences.append(
                {
                    "date": birthday.isoformat(),
                    "day": birthday.day,
                    "month": birthday.month,
                    "days_until": (birthday - today).days,
                }
            )

    return sorted(occurrences, key=lambda item: item["date"])