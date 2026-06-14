import frappe

def get_context(context):

    context.articles = frappe.get_all(
        "Article",
        fields=[
            "name",
            "article_name",
            "status"
        ],
        order_by="article_name asc"
    )

    context.members = frappe.get_all(
        "Library Member",
        fields=[
            "name",
            "full_name"
        ],
        order_by="full_name asc"
    )

    context.transactions = frappe.get_all(
        "Library Transaction",
        fields=[
            "name",
            "article",
            "library_member",
            "type",
            "date"
        ],
        order_by="creation desc"
    )

    # Convert dates to strings for JSON serialization
    for trans in context.transactions:
        if trans.date:
            trans.date = str(trans.date)

    return context