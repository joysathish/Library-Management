import frappe

def get_context(context):
    context.no_cache = 1

    # Get stats
    context.stats = {
        "total_articles": frappe.db.count("Article"),
        "available_articles": frappe.db.count("Article", {"status": "Available"}),
        "issued_articles": frappe.db.count("Article", {"status": "Issued"}),
        "members": frappe.db.count("Library Member"),
        "memberships": frappe.db.count("Library Membership"),
        "transactions": frappe.db.count("Library Transaction")
    }

    # Get recent articles
    context.recent_articles = frappe.get_all(
        "Article",
        fields=["name", "article_name", "author", "status"],
        order_by="creation desc",
        limit=5
    )

    # Get recent members
    context.recent_members = frappe.get_all(
        "Library Member",
        fields=["name", "full_name", "email"],
        order_by="creation desc",
        limit=5
    )

    # Get recent transactions
    context.recent_transactions = frappe.get_all(
        "Library Transaction",
        fields=["name", "article", "library_member", "type", "date"],
        order_by="creation desc",
        limit=5
    )

    for trans in context.recent_transactions:
        if trans.date:
            trans.date = str(trans.date)

    return context
