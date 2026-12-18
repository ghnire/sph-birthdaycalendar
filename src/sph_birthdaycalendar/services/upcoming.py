"""REST API service for recent and upcoming birthdays."""

from plone.restapi.services import Service
from Products.CMFCore.utils import getToolByName

from sph_birthdaycalendar.birthday_dates import (
    birthday_occurrences,
    today_local,
)
from sph_birthdaycalendar.birthday_members import get_opted_in_members


class UpcomingBirthdaysGet(Service):
    """Return opted-in birthdays within a configurable date window."""

    def reply(self):
        membership = getToolByName(self.context, "portal_membership")

        if membership.isAnonymousUser():
            self.request.response.setStatus(401)
            return {
                "error": {
                    "type": "Unauthorized",
                    "message": "Authentication required.",
                }
            }

        try:
            past_days = int(self.request.get("past_days", 7))
            future_days = int(self.request.get("future_days", 14))
        except (TypeError, ValueError):
            return self._error(400, "Invalid birthday interval.")

        if not 0 <= past_days <= 365:
            return self._error(400, "past_days must be between 0 and 365.")

        if not 0 <= future_days <= 365:
            return self._error(400, "future_days must be between 0 and 365.")

        today = today_local()
        birthdays = []

        for member in get_opted_in_members(self.context):
            day = member.getProperty("birth_day", 0)
            month = member.getProperty("birth_month", 0)

            if not day or not month:
                continue

            occurrences = birthday_occurrences(
                day=day,
                month=month,
                past_days=past_days,
                future_days=future_days,
                today=today,
            )

            for occurrence in occurrences:
                birthdays.append(
                    {
                        "id": member.getId(),
                        "fullname": member.getProperty("fullname", member.getId()),
                        "birth_day": day,
                        "birth_month": month,
                        "date": occurrence["date"],
                        "days_until": occurrence["days_until"],
                    }
                )

        birthdays.sort(
            key=lambda item: (item["date"], item["fullname"])
        )

        return {
            "past_days": past_days,
            "future_days": future_days,
            "today": today.isoformat(),
            "birthdays": birthdays,
        }

    def _error(self, status, message):
        self.request.response.setStatus(status)
        return {
            "error": {
                "type": "BadRequest",
                "message": message,
            }
        }