import frappe
from frappe.utils import today


# =========================
# GENERIC CRUD
# =========================

@frappe.whitelist()
def upload_article_image():
    file = frappe.request.files.get('file')
    if not file:
        return {"success": False, "error": "No file provided"}
    
    from frappe.utils.file_manager import save_file
    file_doc = save_file(file.filename, file.read(), "Article", "Article", is_private=0)
    return {"success": True, "file_url": file_doc.file_url}

@frappe.whitelist()
def update_doc(doctype, name, data):
    if isinstance(data, str):
        import json
        data = json.loads(data)
    
    doc = frappe.get_doc(doctype, name)
    doc.update(data)
    doc.save(ignore_permissions=True)
    frappe.db.commit()
    return {"success": True}

@frappe.whitelist()
def delete_doc(doctype, name):
    frappe.delete_doc(doctype, name, ignore_permissions=True)
    frappe.db.commit()
    return {"success": True}


# =========================
# ARTICLE
# =========================

@frappe.whitelist(allow_guest=True)
def create_article(
    article_name,
    author=None,
    isbn=None,
    publisher=None,
    description=None,
    image=None
):

    if isbn and frappe.db.exists("Article", {"isbn": isbn}):
        frappe.throw("Article with this ISBN already exists")

    doc = frappe.get_doc({
        "doctype": "Article",
        "article_name": article_name,
        "author": author,
        "isbn": isbn,
        "publisher": publisher,
        "description": description,
        "image": image,
        "status": "Available"
    })

    doc.insert(ignore_permissions=True)
    frappe.db.commit()

    return {
        "success": True,
        "name": doc.name
    }


@frappe.whitelist(allow_guest=True)
def get_articles():

    return frappe.get_all(
        "Article",
        fields=[
            "name",
            "article_name",
            "author",
            "isbn",
            "publisher",
            "status",
            "image",
            "description"
        ],
        order_by="creation desc"
    )


# =========================
# MEMBER
# =========================

@frappe.whitelist(allow_guest=True)
def create_member(
    first_name,
    last_name=None,
    email=None,
    phone=None
):

    full_name = first_name

    if last_name:
        full_name = f"{first_name} {last_name}"

    doc = frappe.get_doc({
        "doctype": "Library Member",
        "first_name": first_name,
        "last_name": last_name,
        "full_name": full_name,
        "email": email,
        "phone": phone
    })

    doc.insert(ignore_permissions=True)
    frappe.db.commit()

    return {
        "success": True,
        "name": doc.name
    }


@frappe.whitelist(allow_guest=True)
def get_members():

    return frappe.get_all(
        "Library Member",
        fields=[
            "name",
            "first_name",
            "last_name",
            "full_name",
            "email",
            "phone"
        ],
        order_by="creation desc"
    )


# =========================
# MEMBERSHIP
# =========================

@frappe.whitelist(allow_guest=True)
def create_membership(
    library_member,
    from_date,
    to_date,
    is_paid=0
):

    member = frappe.get_doc(
        "Library Member",
        library_member
    )

    doc = frappe.get_doc({
        "doctype": "Library Membership",
        "library_member": library_member,
        "full_name": member.full_name,
        "from_date": from_date,
        "to_date": to_date,
        "is_paid": is_paid
    })

    doc.insert(ignore_permissions=True)
    frappe.db.commit()

    return {
        "success": True,
        "name": doc.name
    }


@frappe.whitelist(allow_guest=True)
def get_memberships():

    return frappe.get_all(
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


# =========================
# SETTINGS
# =========================

@frappe.whitelist(allow_guest=True)
def get_settings():

    settings = frappe.get_single(
        "Library Settings"
    )

    return {
        "loan_period": settings.loan_period,
        "max_articles": settings.max_articles
    }


@frappe.whitelist()
def update_settings(
    loan_period,
    max_articles
):

    settings = frappe.get_single(
        "Library Settings"
    )

    settings.loan_period = loan_period
    settings.max_articles = max_articles

    settings.save()
    frappe.db.commit()

    return {
        "success": True
    }


# =========================
# MEMBERSHIP CHECK
# =========================

def has_active_membership(member):

    memberships = frappe.get_all(
        "Library Membership",
        filters={
            "library_member": member
        },
        fields=[
            "name",
            "from_date",
            "to_date"
        ]
    )

    current_date = today()

    for membership in memberships:

        if (
            str(membership.from_date) <= current_date
            and
            str(membership.to_date) >= current_date
        ):
            return True

    return False


# =========================
# ISSUE ARTICLE
# =========================

@frappe.whitelist()
def issue_article(
    article,
    library_member
):

    article_doc = frappe.get_doc(
        "Article",
        article
    )

    if article_doc.status == "Issued":
        frappe.throw("Article already issued")

    if not has_active_membership(
        library_member
    ):
        frappe.throw(
            "Member does not have an active membership"
        )

    settings = frappe.get_single(
        "Library Settings"
    )

    issued_count = frappe.db.count(
        "Library Transaction",
        filters={
            "library_member": library_member,
            "type": "Issue"
        }
    )

    returned_count = frappe.db.count(
        "Library Transaction",
        filters={
            "library_member": library_member,
            "type": "Return"
        }
    )

    current_issued = (
        issued_count - returned_count
    )

    if current_issued >= settings.max_articles:
        frappe.throw(
            f"Maximum {settings.max_articles} articles already issued"
        )

    transaction = frappe.get_doc({
        "doctype": "Library Transaction",
        "article": article,
        "library_member": library_member,
        "type": "Issue",
        "date": today()
    })

    transaction.insert(
        ignore_permissions=True
    )

    article_doc.status = "Issued"
    article_doc.save()

    frappe.db.commit()

    return {
        "success": True,
        "transaction": transaction.name
    }


# =========================
# RETURN ARTICLE
# =========================

@frappe.whitelist()
def return_article(
    article,
    library_member
):

    article_doc = frappe.get_doc(
        "Article",
        article
    )

    transaction = frappe.get_doc({
        "doctype": "Library Transaction",
        "article": article,
        "library_member": library_member,
        "type": "Return",
        "date": today()
    })

    transaction.insert(
        ignore_permissions=True
    )

    article_doc.status = "Available"
    article_doc.save()

    frappe.db.commit()

    return {
        "success": True,
        "transaction": transaction.name
    }


# =========================
# TRANSACTIONS
# =========================

@frappe.whitelist(allow_guest=True)
def get_transactions():

    return frappe.get_all(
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


# =========================
# DASHBOARD
# =========================

@frappe.whitelist(allow_guest=True)
def get_dashboard():

    return {
        "total_articles":
            frappe.db.count("Article"),

        "available_articles":
            frappe.db.count(
                "Article",
                {"status": "Available"}
            ),

        "issued_articles":
            frappe.db.count(
                "Article",
                {"status": "Issued"}
            ),

        "members":
            frappe.db.count(
                "Library Member"
            ),

        "memberships":
            frappe.db.count(
                "Library Membership"
            ),

        "transactions":
            frappe.db.count(
                "Library Transaction"
            )
    }
