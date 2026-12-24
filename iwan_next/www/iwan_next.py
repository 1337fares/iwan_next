import frappe
from frappe.translate import get_messages_for_boot


def get_context(context):
    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=/iwan-next"
        raise frappe.Redirect

    context.no_cache = 1
    return context
