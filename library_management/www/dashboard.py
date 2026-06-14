import frappe

def get_context(context):
    context.stats = {
        "total_articles": frappe.db.count("Article"),
        "available_articles": frappe.db.count(
            "Article", {"status": "Available"}
        ),
        "issued_articles": frappe.db.count(
            "Article", {"status": "Issued"}
        ),
        "members": frappe.db.count("Library Member"),
        "memberships": frappe.db.count("Library Membership"),
        "transactions": frappe.db.count("Library Transaction")
    }