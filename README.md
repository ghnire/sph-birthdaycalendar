# sph-birthdaycalendar

Plone backend add-on for an opt-in employee birthday calendar on the Spark intranet. Employees manage their own birthday preferences; authenticated users can retrieve a chronological list of recent and upcoming birthdays. Birth years and ages are not collected or returned.

## Status and compatibility

- Version: 0.1.0 (development)
- Tested development environment: Plone 6.0.14, Python 3.12, plone.restapi 9.9.0
- Development checkout: `/opt/plone/sph-birthdaycalendar`
- Development site: `/opt/plone/sparknet-test/backend` (`/Plone`)
- Frontend integration planned: `volto-sph-birthdaycalendar` for Volto 18.7.0
- Production deployment is not part of the current work.

## Member properties

The add-on uses Plone's existing member-property infrastructure. Its GenericSetup profile defines:

| Property | Type | Default | Meaning |
| --- | --- | --- | --- |
| `birth_day` | integer | `0` | Day of birth (unset when zero) |
| `birth_month` | integer | `0` | Month of birth (unset when zero) |
| `show_birthday` | boolean | `False` | Explicit consent to appear in the calendar |

Only the day and month are stored, not the birth year. The calendar excludes members unless `show_birthday` is explicitly `True` and a usable day/month is present. Users can opt out without deleting their stored birthday.

## Development installation

The package is installed in the development backend as an editable dependency using `uv`; its GenericSetup profile must be activated in the Plone site. Work and verify changes on `ploneclone`, not on the production intranet. Restart the development backend after changing Python service code or ZCML.

## REST API

Examples assume the development site at `http://127.0.0.1:8080/Plone`. All endpoints below require authentication. For curl commands, `-u birthdaytest` prompts for the test user's password.

### GET `@birthday-preferences`

Read the authenticated user's own birthday preferences:

```bash
curl -u birthdaytest -H 'Accept: application/json' \
  'http://127.0.0.1:8080/Plone/++api++/@birthday-preferences'
```

Example response:

```json
{
  "birth_day": 17,
  "birth_month": 12,
  "show_birthday": true
}
```

### PATCH `@birthday-preferences`

Update the authenticated user's own preferences:

```bash
curl -u birthdaytest -X PATCH \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{"birth_day":17,"birth_month":12,"show_birthday":true}' \
  'http://127.0.0.1:8080/Plone/++api++/@birthday-preferences'
```

The service validates preference values. A day/month must form a valid birthday; February 29 is supported. `show_birthday` controls visibility, while day/month remain stored when a user opts out. Do not send a birth year.

To opt out:

```bash
curl -u birthdaytest -X PATCH \
  -H 'Content-Type: application/json' \
  -d '{"show_birthday":false}' \
  'http://127.0.0.1:8080/Plone/++api++/@birthday-preferences'
```

### GET `@upcoming-birthdays`

Return opted-in birthdays within a configurable window around the current local date:

```bash
curl -u birthdaytest -H 'Accept: application/json' \
  'http://127.0.0.1:8080/Plone/++api++/@upcoming-birthdays?past_days=7&future_days=14'
```

| Query parameter | Default | Allowed | Description |
| --- | ---: | --- | --- |
| `past_days` | `7` | Integer 0–365 | Days before today to include |
| `future_days` | `14` | Integer 0–365 | Days after today to include |

Today is included. Results are ordered by occurrence date and then full name. `days_until` is negative for a past birthday, zero for today, and positive for an upcoming birthday.

Example response for December 18, 2026:

```json
{
  "birthdays": [
    {
      "birth_day": 17,
      "birth_month": 12,
      "date": "2026-12-17",
      "days_until": -1,
      "fullname": "Birthday Test User",
      "id": "birthdaytest"
    }
  ],
  "future_days": 14,
  "past_days": 7,
  "today": "2026-12-18"
}
```

A window with `past_days=0` excludes yesterday's birthday. An out-of-range or non-integer interval returns HTTP 400; anonymous requests are rejected (HTTP 401 in manual testing).

### Date handling

- Current date is determined in the `Europe/Amsterdam` timezone.
- The window spans December/January correctly.
- February 29 birthdays are observed on February 28 in non-leap years.
- The original stored `birth_day` and `birth_month` are preserved in responses, even if the observed occurrence date differs.
- Date calculations are implemented in `birthday_dates.py`.

## Member discovery and privacy

The backend uses the existing PlonePAS `mutable_properties` plugin:

```python
portal.acl_users.mutable_properties.enumerateUsers(
    show_birthday=True,
    exact_match=True,
)
```

`birthday_members.py` resolves matching member IDs and checks the opt-in property again. The REST response exposes only the fields needed for the calendar, not full member records. The PAS property plugin scans its stored member-property records; no separate opt-in index or elevated directory-search permission is introduced. The service must remain restricted to authenticated users.

## Verification to date

Manual checks completed in the development environment:

- Date calculation for recent birthdays and signed offsets.
- December/January boundary handling.
- February 29 behavior in leap and non-leap years.
- PAS property filtering and member lookup for `birthdaytest`.
- Anonymous calendar request rejected.
- Authenticated calendar request returned HTTP 200 and a recent birthday.
- `past_days=0` excluded the prior day's birthday.
- Opting out removed the user from calendar results.
- `past_days=400` returned HTTP 400.

Automated regression tests are deferred for a later iteration.

## Planned frontend work

A separate Volto add-on, `volto-sph-birthdaycalendar`, will display the calendar as a configurable block. Planned editor settings include past and future day windows (defaults 7 and 14), and presentation of recent, today's, and upcoming birthdays. The backend API is available for this integration; the Volto block is not claimed as implemented here.

## Development workflow

Keep the working preferences endpoints unchanged while extending the feature. Current development branch: `feature/upcoming-birthdays`. Review changes before committing or merging; this README does not imply a Git commit or production deployment.
