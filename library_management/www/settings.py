import frappe

def get_context(context):

    settings =frappe.get_single(
            "Library Settings"
        )

    context.loan_period =settings.loan_period

    context.max_articles =settings.max_articles

    return context