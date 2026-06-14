import frappe

def get_context(context):

    context.memberships = frappe.get_all(
        "Library Membership",
        fields=[
            "name",
            "library_member",
            "full_name",
            "from_date",
            "to_date",
            "is_paid"
        ],
        order_by="creation desc"
    )

    # Convert dates to strings for JSON serialization
    for membership in context.memberships:
        if membership.from_date:
            membership.from_date = str(membership.from_date)
        if membership.to_date:
            membership.to_date = str(membership.to_date)

    context.members = frappe.get_all(
        "Library Member",
        fields=[
            "name",
            "full_name"
        ],
        order_by="full_name asc"
    )

    return context