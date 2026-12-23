# Author: Iwan Next

import json

import frappe
from frappe.utils import getdate, today


@frappe.whitelist()
def create_purchase_receipt(
    supplier=None,
    items=None,
    posting_date=None,
):
    """Create and submit a Purchase Receipt."""

    # Use default supplier when none is selected
    if not supplier:
        supplier = "Walk-in Supplier"

    if not frappe.db.exists("Supplier", supplier):
        frappe.throw(f"Supplier '{supplier}' does not exist")

    # Validate items input
    if isinstance(items, str):
        try:
            items = json.loads(items)
        except (TypeError, ValueError):
            frappe.throw("Invalid items format")

    if not isinstance(items, list) or not items:
        frappe.throw("At least one item is required")

    # Get default company
    company = frappe.defaults.get_user_default("Company")

    if not company:
        frappe.throw("Please set a default Company for your user")

    posting_date = getdate(posting_date or today())

    # Create Purchase Receipt
    doc = frappe.new_doc("Purchase Receipt")

    doc.supplier = supplier
    doc.company = company
    doc.posting_date = posting_date

    # Add received products
    for item in items:

        if not isinstance(item, dict):
            frappe.throw("Invalid item data")

        item_code = item.get("item_code")
        qty = item.get("qty")
        rate = item.get("rate")
        warehouse = item.get("warehouse")

        if not item_code:
            frappe.throw("Item code is required")

        if qty is None or rate is None:
            frappe.throw("Quantity and rate are required")

        try:
            qty = float(qty)
            rate = float(rate)
        except (TypeError, ValueError):
            frappe.throw("Quantity and rate must be numbers")

        if qty <= 0 or rate < 0:
            frappe.throw(
                "Quantity must be positive and rate cannot be negative"
            )

        if not warehouse:
            frappe.throw("Warehouse is required for every item")

        doc.append("items", {
            "item_code": item_code,
            "qty": qty,
            "rate": rate,
            "warehouse": warehouse,
        })

    # Let ERPNext populate missing values and calculate totals
    doc.set_missing_values()
    doc.calculate_taxes_and_totals()

    # Save and submit
    doc.insert()
    doc.submit()

    return {
        "success": True,
        "purchase_receipt": doc.name,
        "supplier": doc.supplier,
        "status": doc.status,
        "total_qty": doc.total_qty,
        "grand_total": doc.grand_total,
        "currency": doc.currency,
    }


@frappe.whitelist()
def get_purchase_receipts(
    supplier=None,
    status=None,
    limit=20,
    start=0,
):
    """Get a paginated list of Purchase Receipts."""

    try:
        limit = int(limit)
        start = int(start)
    except (TypeError, ValueError):
        frappe.throw("Limit and start must be numbers")

    if limit < 1 or limit > 100:
        frappe.throw("Limit must be between 1 and 100")

    if start < 0:
        frappe.throw("Start cannot be negative")

    filters = {}

    if supplier:
        filters["supplier"] = supplier

    if status:
        filters["status"] = status

    receipts = frappe.get_list(
        "Purchase Receipt",
        filters=filters,
        fields=[
            "name",
            "supplier",
            "supplier_name",
            "posting_date",
            "posting_time",
            "status",
            "total_qty",
            "base_net_total",
            "grand_total",
            "currency",
            "docstatus",
        ],
        order_by="creation desc",
        start=start,
        page_length=limit,
    )

    return {
        "success": True,
        "count": len(receipts),
        "receipts": receipts,
    }


@frappe.whitelist()
def get_purchase_receipt_details(purchase_receipt):
    """Get details of a specific Purchase Receipt."""

    if not purchase_receipt:
        frappe.throw("Purchase Receipt ID is required")

    if not frappe.db.exists("Purchase Receipt", purchase_receipt):
        frappe.throw(
            f"Purchase Receipt '{purchase_receipt}' does not exist"
        )

    doc = frappe.get_doc("Purchase Receipt", purchase_receipt)

    if not frappe.has_permission(
        "Purchase Receipt",
        "read",
        doc=doc,
    ):
        frappe.throw(
            "You do not have permission to view this Purchase Receipt",
            frappe.PermissionError,
        )

    items = []

    for item in doc.items:
        items.append({
            "item_code": item.item_code,
            "item_name": item.item_name,
            "qty": item.qty,
            "received_qty": item.received_qty,
            "stock_qty": item.stock_qty,
            "uom": item.uom,
            "stock_uom": item.stock_uom,
            "rate": item.rate,
            "amount": item.amount,
            "warehouse": item.warehouse,
        })

    return {
        "success": True,
        "purchase_receipt": {
            "name": doc.name,
            "supplier": doc.supplier,
            "supplier_name": doc.supplier_name,
            "company": doc.company,
            "posting_date": doc.posting_date,
            "posting_time": doc.posting_time,
            "status": doc.status,
            "total_qty": doc.total_qty,
            "base_net_total": doc.base_net_total,
            "grand_total": doc.grand_total,
            "currency": doc.currency,
            "docstatus": doc.docstatus,
            "items": items,
        },
    }
