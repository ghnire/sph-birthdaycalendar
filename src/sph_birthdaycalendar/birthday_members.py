"""Member lookup for the birthday calendar."""

from Products.CMFCore.utils import getToolByName


def get_opted_in_members(portal):
    """Return members who opted in to the birthday calendar."""

    acl_users = getToolByName(portal, "acl_users")
    membership = getToolByName(portal, "portal_membership")

    plugin = acl_users.mutable_properties

    results = plugin.enumerateUsers(
        show_birthday=True,
        exact_match=True,
    )

    members = []

    for user_info in results:
        user_id = user_info["id"]

        member = membership.getMemberById(user_id)

        if member is None:
            continue

        if member.getProperty("show_birthday", False) is not True:
            continue

        members.append(member)

    return members