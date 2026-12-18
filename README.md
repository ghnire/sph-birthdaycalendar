# sph-birthdaycalendar

Employee birthday calendar backend add-on for Plone 6.

## Purpose

`sph-birthdaycalendar` provides opt-in birthday preference storage and a self-service REST API for Plone members. It is designed to work with the separate `volto-sph-birthdaycalendar` frontend add-on.

The upcoming-birthdays listing endpoint and Volto UI are not implemented yet.

## Compatibility

Developed and tested with Plone 6.0.14, Python 3.12, and plone.restapi 9.9.0.

## Birthday Member Properties

The add-on registers three Plone member properties through GenericSetup:

`src/sph_birthdaycalendar/profiles/default/memberdata_properties.xml`

| Property | Type | Default | Meaning |
|---|---|---|---|
| `birth_day` | Integer | `0` | Day of birth (1–31) |
| `birth_month` | Integer | `0` | Month of birth (1–12) |
| `show_birthday` | Boolean | `False` | Whether the user opts in to the birthday calendar |

A day and month of `0` mean that no birthday is configured. Birth years and ages are not stored.

### Storage

The properties are stored through Plone's membership infrastructure. For example, in an authorized Plone context:

```python
member = portal.portal_membership.getMemberById("birthdaytest")

day = member.getProperty("birth_day")
month = member.getProperty("birth_month")
enabled = member.getProperty("show_birthday")
```

An administrative or test script can update them with:

```python
member.setMemberProperties(
    {
        "birth_day": 17,
        "birth_month": 12,
        "show_birthday": True,
    },
    force_empty=True,
)
```

Direct member-property writes bypass the birthday REST API's validation. Application clients should use the API instead. In a Zope debugging session, commit intentional updates with `transaction.commit()`.

## Birthday Preferences REST API

The following services are implemented at the Plone site root. When using the REST API traversal prefix, the URL is:

`/Plone/++api++/@birthday-preferences`

Both methods operate on the **currently authenticated user only**. Neither accepts a user ID. Anonymous requests return HTTP `401 Unauthorized`.

### GET `@birthday-preferences`

Returns the authenticated member's saved settings.

Example response (`200 OK`):

```json
{
  "birth_day": 17,
  "birth_month": 12,
  "show_birthday": true
}
```

### PATCH `@birthday-preferences`

Accepts a JSON object with any subset of these keys:

- `birth_day`: integer
- `birth_month`: integer
- `show_birthday`: boolean

Omitted keys retain their existing values. The resulting combination is validated before any properties are updated.

Example request:

```http
PATCH /Plone/++api++/@birthday-preferences
Content-Type: application/json

{"birth_day":29,"birth_month":2,"show_birthday":true}
```

A successful request returns the resulting preferences as JSON (`200 OK`).

#### Validation rules

- The month must be from 1 to 12 and the day must be valid for that month.
- February 29 is accepted; validation uses a leap year without storing a birth year.
- Day and month must both be `0` to clear a birthday; partial clearing is rejected.
- `show_birthday` must be a JSON boolean, not a number or string.
- Opting in (`true`) without a configured birthday is rejected.
- Unknown fields, invalid JSON, non-object payloads, and invalid dates are rejected with HTTP `400 Bad Request`.
- Anonymous GET and PATCH requests return HTTP `401 Unauthorized`.

To clear the birthday and opt out:

```json
{
  "birth_day": 0,
  "birth_month": 0,
  "show_birthday": false
}
```

To opt out while keeping the birthday stored:

```json
{"show_birthday": false}
```

#### Testing with curl

Use a development-only account. `-u birthdaytest` prompts for its password rather than placing it in shell history.

```bash
curl -i -u birthdaytest \
  -H "Accept: application/json" \
  http://127.0.0.1:8080/Plone/++api++/@birthday-preferences
```

```bash
curl -i -u birthdaytest -X PATCH \
  -H "Accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{"birth_day":29,"birth_month":2,"show_birthday":true}' \
  http://127.0.0.1:8080/Plone/++api++/@birthday-preferences
```

### Privacy and security scope

- Only day and month are collected, never birth year or age.
- Participation defaults to `False` and requires explicit opt-in.
- The preferences endpoints return or update only the authenticated member's properties.
- The standard Plone `/@users` serializer has not been customized to expose these fields.
- A separate, privacy-filtered upcoming-birthdays endpoint is **planned**, not yet implemented.

Before production deployment, additional authorization, data disclosure, and integration tests are required. The completed tests establish the behavior described below, not a full security audit.

## Installation and GenericSetup

Install the Python package into the Plone environment and activate `sph-birthdaycalendar` in **Site Setup → Add-ons**.

For a site where the add-on was installed before the birthday properties were added, open `portal_setup` → **Advanced Import**, select `profile-sph_birthdaycalendar:default`, and run only `memberdata-properties`. Verify existing member properties remain present.

The package uses the `z3c.autoinclude.plugin` entry point and its own ZCML and GenericSetup profiles. It does not require changes to Plone core.

## Verified development tests

On the Plone 6.0.14 development site, using the `birthdaytest` account:

- GenericSetup registered all three member properties with the expected defaults.
- Direct membership reads, writes, and ZODB persistence succeeded.
- Anonymous GET and PATCH returned `401`.
- Authenticated GET returned the stored preferences (`200`).
- PATCH rejected April 31 (`400`) and left the original values unchanged.
- PATCH accepted February 29 and persisted the updated values.
- PATCH cleared day/month to `0` with `show_birthday=false` and persisted them.
- PATCH rejected opting in when no birthday was configured (`400`).

## Roadmap

- Implement `GET @upcoming-birthdays`, returning only opted-in birthdays within a default 14-day window.
- Decide how February 29 birthdays appear in non-leap years.
- Use `Europe/Amsterdam` for date calculations.
- Implement and test the `volto-sph-birthdaycalendar` frontend block and profile editing integration.
- Add automated API, authorization, and date-boundary tests before the first production release.

## Status

Development version: `0.1.0`. Member properties and authenticated GET/PATCH preferences endpoints have been tested. The birthday listing endpoint and frontend are not yet implemented.
