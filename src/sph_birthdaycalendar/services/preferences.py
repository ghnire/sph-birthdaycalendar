from plone.restapi.services import Service
from Products.CMFCore.utils import getToolByName
import json
from datetime import date


class BirthdayPreferencesGet(Service):
    """Return birthday preferences for the authenticated user."""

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

        member = membership.getAuthenticatedMember()

        return {
            "birth_day": member.getProperty("birth_day", 0),
            "birth_month": member.getProperty("birth_month", 0),
            "show_birthday": member.getProperty("show_birthday", False),
        }

class BirthdayPreferencesPatch(Service):
    """Update birthday preferences for the authenticated user."""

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
            data = json.loads(self.request.get("BODY", "{}"))
        except (ValueError, TypeError):
            return self._error(400, "Invalid JSON request body.")

        if not isinstance(data, dict):
            return self._error(400, "Request body must be a JSON object.")

        allowed_fields = {
            "birth_day",
            "birth_month",
            "show_birthday",
        }

        unknown_fields = set(data) - allowed_fields

        if unknown_fields:
            return self._error(
                400,
                "Unknown birthday preference fields.",
            )

        member = membership.getAuthenticatedMember()

        current_day = member.getProperty("birth_day", 0)
        current_month = member.getProperty("birth_month", 0)
        current_show = member.getProperty("show_birthday", False)

        day = data.get("birth_day", current_day)
        month = data.get("birth_month", current_month)
        show = data.get("show_birthday", current_show)

        if type(day) is not int or type(month) is not int:
            return self._error(
                400,
                "Birth day and month must be integers.",
            )

        if type(show) is not bool:
            return self._error(
                400,
                "show_birthday must be a boolean.",
            )

        if day == 0 and month == 0:
            if show:
                return self._error(
                    400,
                    "Cannot enable birthday calendar without a birthday.",
                )
        else:
            if not (1 <= month <= 12):
                return self._error(400, "Invalid birth month.")

            if not (1 <= day <= 31):
                return self._error(400, "Invalid birth day.")

            try:
                date(2000, month, day)
            except ValueError:
                return self._error(
                    400,
                    "Invalid day for the selected month.",
                )

        member.setMemberProperties(
            {
                "birth_day": day,
                "birth_month": month,
                "show_birthday": show,
            },
            force_empty=True,
        )

        return {
            "birth_day": day,
            "birth_month": month,
            "show_birthday": show,
        }

    def _error(self, status, message):
        self.request.response.setStatus(status)
        return {
            "error": {
                "type": "BadRequest",
                "message": message,
            }
        }
