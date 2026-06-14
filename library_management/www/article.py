import frappe

def get_context(context):
    name = frappe.form_dict.get("name")
    if not name:
        return context
        
    try:
        doc = frappe.get_doc("Article", name)
        context.article = doc
        context.article_json = frappe.as_json({
            "name": doc.name,
            "article_name": doc.article_name,
            "author": doc.author,
            "isbn": doc.isbn,
            "publisher": doc.publisher,
            "image": doc.image,
            "status": doc.status,
            "description": doc.description
        })
    except frappe.DoesNotExistError:
        context.article = None
        
    context.no_cache = 1
    return context
