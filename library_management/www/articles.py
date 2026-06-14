import frappe

def get_context(context):

    context.no_cache = 1

    context.articles = frappe.get_all(
        "Article",
        fields=[
            "name",
            "article_name",
            "author",
            "isbn",
            "publisher",
            "status",
            "image"
        ],
        order_by="creation desc"
    )

    return context