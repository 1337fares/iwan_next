import frappe


SUPPORTED_LOCALES = ("ar", "en", "es", "fr")


def require_authenticated_user():
    user = frappe.session.user

    if user == "Guest":
        frappe.throw(
            "Authentication required",
            frappe.AuthenticationError,
        )

    if not frappe.db.get_value("User", user, "enabled"):
        frappe.throw(
            "User account is disabled",
            frappe.AuthenticationError,
        )

    return user


def get_enabled_locales():
    enabled = set(
        frappe.get_all(
            "Language",
            filters={
                "enabled": 1,
                "name": ["in", SUPPORTED_LOCALES],
            },
            pluck="name",
        )
    )

    return [
        locale
        for locale in SUPPORTED_LOCALES
        if locale in enabled
    ]


@frappe.whitelist()
def get_allowed_locales():
    require_authenticated_user()

    locales = get_enabled_locales()

    language_names = frappe.get_all(
        "Language",
        filters={"name": ["in", locales]},
        fields=["name", "language_name"],
    )

    names = {
        item.name: item.language_name
        for item in language_names
    }

    return [
        {
            "code": locale,
            "name": names.get(locale, locale),
        }
        for locale in locales
    ]


@frappe.whitelist()
def get_user_language():
    user = require_authenticated_user()

    language = frappe.db.get_value(
        "User",
        user,
        "language",
    )

    if language not in get_enabled_locales():
        language = "en"

    return {"locale": language}


@frappe.whitelist()
def get_translations(lang=None):
    require_authenticated_user()

    if not lang:
        lang = frappe.db.get_value(
            "User",
            frappe.session.user,
            "language",
        )

    if lang not in get_enabled_locales():
        frappe.throw("Unsupported language")

    return frappe.translate.get_all_translations(lang)


@frappe.whitelist()
def change_user_language(locale):
    user = require_authenticated_user()

    if locale not in get_enabled_locales():
        frappe.throw("Unsupported language")

    frappe.db.set_value(
        "User",
        user,
        "language",
        locale,
        update_modified=True,
    )

    return {
        "success": True,
        "locale": locale,
    }
