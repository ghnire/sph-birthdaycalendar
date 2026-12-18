# sph-birthdaycalendar

Employee birthday calendar backend add-on for Plone 6.

## Purpose

`sph-birthdaycalendar` provides the backend foundation for an opt-in employee birthday calendar. It is designed to work with the separate `volto-sph-birthdaycalendar` frontend add-on.

Planned capabilities include birthday preference validation, secure self-service profile editing, and an endpoint listing upcoming opted-in birthdays. These features are not implemented yet.

## Compatibility

Development and initial testing target Plone 6.0.14, Python 3.12, and plone.restapi 9.9.0.

## Birthday Member Properties

The `sph-birthdaycalendar` add-on extends Plone's existing member properties with three fields.

The properties are registered through GenericSetup using:

`src/sph_birthdaycalendar/profiles/default/memberdata_properties.xml`

| Property | Type | Default | Description |
|---|---|---|---|
| `birth_day` | Integer | `0` | Day of birth (1–31) |
| `birth_month` | Integer | `0` | Month of birth (1–12) |
| `show_birthday` | Boolean | `False` | Controls participation in the birthday calendar |

### Privacy

- Only the day and month of birth are stored; no birth year or age is collected.
- Participation is disabled by default.
- Users must explicitly opt in before appearing in the birthday calendar.
- Birthday information must not be exposed through public user profile endpoints.
- These are design requirements. API-level privacy enforcement has not yet been implemented.

### Storage

Birthday preferences are stored using Plone's existing membership infrastructure.

Properties can be accessed through:

```python
member = portal.portal_membership.getMemberById("birthdaytest")

day = member.getProperty("birth_day")
month = member.getProperty("birth_month")
enabled = member.getProperty("show_birthday")
```

Properties can be updated using:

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

In a Zope debugging session, persist changes with `transaction.commit()` only after verifying the intended update. The example assumes `portal` and `member` have been obtained in an authorized Plone context.

### Installation

Install the Python distribution into the Plone environment and activate the `sph-birthdaycalendar` GenericSetup profile through Site Setup → Add-ons.

For an existing installation that predates the member property definitions, import only the `memberdata-properties` step from `profile-sph_birthdaycalendar:default` in `portal_setup` → Advanced Import. Confirm the selected profile and step before executing the import.

### Validation

Values of `0` indicate that no birthday has been configured. Valid day/month combinations, including February 29, will be checked by the planned backend API.

The dedicated REST API will enforce opt-in and ensure that only authorized users can modify their own preferences. It has not yet been implemented.

### Verified development tests

On the Plone 6.0.14 development site, the following were tested successfully:

- GenericSetup registration of all three properties.
- Default values: `birth_day=0`, `birth_month=0`, `show_birthday=False`.
- Reading and writing properties for the dedicated `birthdaytest` account.
- Persistence after committing and reopening the ZODB connection.

The test account was assigned `birth_day=17`, `birth_month=12`, and `show_birthday=True`. These tests confirm storage behavior, not validation, REST permissions, or calendar functionality.

## Status

Initial development version: `0.1.0`. Property storage is verified; REST endpoints and the Volto frontend are future work.
