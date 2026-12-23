
# Author: Iwan Next

import frappe


@frappe.whitelist()
def get_by_barcode(barcode):
    """Find a stock item using its barcode."""

    if not barcode or not barcode.strip():
        frappe.throw("Barcode is required")

    barcode = barcode.strip()

    # Check Item read permission
    if not frappe.has_permission("Item", "read"):
        frappe.throw("You do not have permission to read Items")

    # Find the item linked to this barcode
    item_code = frappe.db.get_value(
        "Item Barcode",
        {
            "barcode": barcode,
            "parenttype": "Item",
            "parentfield": "barcodes",
        },
        "parent",
    )

    if not item_code:
        return {
            "found": False,
            "message": "Product not found",
        }

    return get_by_item_code(item_code)


@frappe.whitelist()
def get_by_item_code(item_code):
    """Find an active stock item using its item code."""

    if not item_code or not item_code.strip():
        frappe.throw("Item code is required")

    item_code = item_code.strip()

    # Check Item read permission
    if not frappe.has_permission("Item", "read"):
        frappe.throw("You do not have permission to read Items")

    # Fetch item using permission-aware query
    items = frappe.get_list(
        "Item",
        filters={
            "name": item_code,
            "disabled": 0,
            "is_stock_item": 1,
        },
        fields=[
            "item_code",
            "item_name",
            "stock_uom",
        ],
        limit_page_length=1,
    )

    if not items:
        return {
            "found": False,
            "message": "Product not found or inaccessible",
        }

    item = items[0]

    return {
        "found": True,
        "item": {
            "item_code": item.item_code,
            "item_name": item.item_name,
            "stock_uom": item.stock_uom,
        },
    }

@frappe.whitelist()
def get_by_name(item_name, limit=20):
    """Search active stock items by partial item name."""

    if not item_name or not item_name.strip():
        frappe.throw("Item name is required")

    if not frappe.has_permission("Item", "read"):
        frappe.throw("You do not have permission to read Items")

    item_name = item_name.strip()

    try:
        limit = int(limit)
    except (TypeError, ValueError):
        frappe.throw("Limit must be a number")

    if limit < 1 or limit > 100:
        frappe.throw("Limit must be between 1 and 100")

    items = frappe.get_list(
        "Item",
        filters={
            "disabled": 0,
            "is_stock_item": 1,
        },
        or_filters={
            "item_name": ["like", f"%{item_name}%"],
            "item_code": ["like", f"%{item_name}%"],
        },
        fields=[
            "item_code",
            "item_name",
            "stock_uom",
        ],
        limit_page_length=limit,
        order_by="item_name asc",
    )

    return {
        "found": bool(items),
        "count": len(items),
        "items": items,
    }

