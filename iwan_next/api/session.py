import frappe
from frappe.sessions import get_csrf_token as get_frappe_csrf_token


@frappe.whitelist()
def get_session_info():
    user = frappe.session.user

    if user == "Guest":
        frappe.throw("Authentication required", frappe.PermissionError)

    user_doc = frappe.get_cached_doc("User", user)

    company = (
        frappe.defaults.get_user_default("Company")
        or frappe.defaults.get_user_default("company")
        or frappe.db.get_single_value("Global Defaults", "default_company")
    )

    return {
        "user": user,
        "full_name": user_doc.full_name or user,
        "email": user_doc.email,
        "user_image": user_doc.user_image,
        "company": company,
    }


@frappe.whitelist()
def get_csrf_token():
    if frappe.session.user == "Guest":
        frappe.throw("Authentication required", frappe.PermissionError)

    return {
        "csrf_token": get_frappe_csrf_token()
    }
