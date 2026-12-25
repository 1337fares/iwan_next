# Author: Iwan Next

import frappe
from frappe import _
from frappe.utils import cint, flt


def _get_company():
    """Get and validate the current user's default company."""

    company = (
        frappe.defaults.get_user_default("Company")
        or frappe.defaults.get_user_default("company")
        or frappe.db.get_single_value("Global Defaults", "default_company")
    )

    if not company:
        frappe.throw(_("Please set a default Company for your user"))

    if not frappe.has_permission("Company", "read"):
        frappe.throw(
            _("You do not have permission to read Companies"),
            frappe.PermissionError,
        )

    allowed = frappe.get_list(
        "Company",
        filters={"name": company},
        fields=["name"],
        limit_page_length=1,
    )

    if not allowed:
        frappe.throw(
            _("You do not have access to the selected Company"),
            frappe.PermissionError,
        )

    return company


def _check_read_permissions():
    """Check permissions required by inventory endpoints."""

    for doctype in ("Item", "Bin", "Warehouse"):
        if not frappe.has_permission(doctype, "read"):
            frappe.throw(
                _("You do not have permission to read {0}").format(doctype),
                frappe.PermissionError,
            )


def _get_warehouses(company):
    """Return active leaf warehouses accessible to the current user."""

    return frappe.get_list(
        "Warehouse",
        filters={
            "company": company,
            "is_group": 0,
            "disabled": 0,
        },
        fields=[
            "name",
            "warehouse_name",
            "parent_warehouse",
            "company",
        ],
        order_by="warehouse_name asc",
        limit_page_length=500,
    )


def _sum_bins(bins):
    """Calculate totals from permission-filtered Bin records."""

    return {
        "actual_qty": sum(flt(row.actual_qty) for row in bins),
        "reserved_qty": sum(flt(row.reserved_qty) for row in bins),
        "projected_qty": sum(flt(row.projected_qty) for row in bins),
        "stock_value": sum(flt(row.stock_value) for row in bins),
    }


def _get_reorder_rows(item_codes, allowed_warehouses=None):
    """Read reorder settings belonging to accessible Item records."""

    if not item_codes:
        return []

    rows = frappe.get_all(
        "Item Reorder",
        filters={
            "parent": ["in", item_codes],
            "parenttype": "Item",
            "parentfield": "reorder_levels",
        },
        fields=[
            "parent",
            "warehouse",
            "warehouse_reorder_level",
            "warehouse_reorder_qty",
            "material_request_type",
        ],
        limit_page_length=0,
    )

    if allowed_warehouses is not None:
        rows = [
            row for row in rows
            if row.warehouse in allowed_warehouses
        ]

    return rows


def _get_stock_status(actual_qty, reorder_level):
    """Determine stock status for one item in one warehouse."""

    actual_qty = flt(actual_qty)

    if actual_qty <= 0:
        return "out_of_stock"

    if reorder_level is None:
        return "unconfigured"

    if actual_qty <= flt(reorder_level):
        return "low_stock"

    return "available"


def _get_overall_status(warehouse_statuses):
    """Determine the overall status using positive stock across warehouses."""

    total_actual_qty = sum(
        flt(row.get("actual_qty"))
        for row in warehouse_statuses
    )

    if total_actual_qty <= 0:
        return "out_of_stock"

    positive_stock_rows = [
        row for row in warehouse_statuses
        if flt(row.get("actual_qty")) > 0
    ]

    if any(
        row.get("stock_status") == "low_stock"
        for row in positive_stock_rows
    ):
        return "low_stock"

    if any(
        row.get("stock_status") == "unconfigured"
        for row in positive_stock_rows
    ):
        return "unconfigured"

    return "available"


def _build_warehouse_statuses(
    item_codes,
    bins,
    reorder_rows,
    allowed_warehouses,
):
    """Combine Bin balances and reorder settings per item and warehouse."""

    result = {
        item_code: {}
        for item_code in item_codes
    }

    for row in bins:
        if row.warehouse not in allowed_warehouses:
            continue

        item_data = result.setdefault(row.item_code, {})
        item_data[row.warehouse] = {
            "warehouse": row.warehouse,
            "actual_qty": flt(row.actual_qty),
            "reserved_qty": flt(row.reserved_qty),
            "projected_qty": flt(row.projected_qty),
            "valuation_rate": flt(row.valuation_rate),
            "stock_value": flt(row.stock_value),
            "reorder_level": None,
            "reorder_qty": None,
            "material_request_type": None,
        }

    for row in reorder_rows:
        if row.warehouse not in allowed_warehouses:
            continue

        item_data = result.setdefault(row.parent, {})
        warehouse_data = item_data.setdefault(
            row.warehouse,
            {
                "warehouse": row.warehouse,
                "actual_qty": 0,
                "reserved_qty": 0,
                "projected_qty": 0,
                "valuation_rate": 0,
                "stock_value": 0,
                "reorder_level": None,
                "reorder_qty": None,
                "material_request_type": None,
            },
        )

        warehouse_data["reorder_level"] = flt(
            row.warehouse_reorder_level
        )
        warehouse_data["reorder_qty"] = flt(
            row.warehouse_reorder_qty
        )
        warehouse_data["material_request_type"] = (
            row.material_request_type
        )

    for item_data in result.values():
        for warehouse_data in item_data.values():
            warehouse_data["stock_status"] = _get_stock_status(
                warehouse_data["actual_qty"],
                warehouse_data["reorder_level"],
            )

    return result


def _get_stock_item_codes():
    """Return all active stock items visible to the current user."""

    return [
        row.name
        for row in frappe.get_list(
            "Item",
            filters={
                "is_stock_item": 1,
                "disabled": 0,
            },
            fields=["name"],
            order_by="name asc",
            limit_page_length=0,
        )
    ]


def _get_summary_status_counts(
    item_codes,
    company,
    allowed_warehouse_names,
):
    """Count unique products by their overall stock status."""

    if not item_codes:
        return {
            "low_stock_count": 0,
            "out_of_stock_count": 0,
        }

    bins = frappe.get_list(
        "Bin",
        filters={
            "company": company,
            "item_code": ["in", item_codes],
        },
        fields=[
            "item_code",
            "warehouse",
            "actual_qty",
            "reserved_qty",
            "projected_qty",
            "valuation_rate",
            "stock_value",
        ],
        limit_page_length=0,
    )

    reorder_rows = _get_reorder_rows(
        item_codes,
        allowed_warehouses=allowed_warehouse_names,
    )

    warehouse_data = _build_warehouse_statuses(
        item_codes,
        bins,
        reorder_rows,
        allowed_warehouse_names,
    )

    low_stock_count = 0
    out_of_stock_count = 0

    for item_code in item_codes:
        statuses = list(
            warehouse_data.get(item_code, {}).values()
        )

        overall_status = _get_overall_status(statuses)

        if overall_status == "low_stock":
            low_stock_count += 1
        elif overall_status == "out_of_stock":
            out_of_stock_count += 1

    return {
        "low_stock_count": low_stock_count,
        "out_of_stock_count": out_of_stock_count,
    }


def _get_barcode_item_codes(search_term, allowed_item_codes):
    """Find accessible stock items by barcode."""

    if not search_term or not allowed_item_codes:
        return set()

    rows = frappe.get_all(
        "Item Barcode",
        filters={
            "parent": ["in", allowed_item_codes],
            "parenttype": "Item",
            "parentfield": "barcodes",
            "barcode": ["like", f"%{search_term}%"],
        },
        fields=["parent"],
        limit_page_length=0,
    )

    return {row.parent for row in rows}


@frappe.whitelist()
def get_inventory_summary():
    """Return inventory totals and stock status counts."""

    _check_read_permissions()
    company = _get_company()

    stock_item_codes = _get_stock_item_codes()

    bins = frappe.get_list(
        "Bin",
        filters={"company": company},
        fields=[
            "actual_qty",
            "reserved_qty",
            "projected_qty",
            "stock_value",
        ],
        limit_page_length=0,
    )

    warehouses = _get_warehouses(company)
    allowed_warehouse_names = {
        row.name for row in warehouses
    }

    status_counts = _get_summary_status_counts(
        stock_item_codes,
        company,
        allowed_warehouse_names,
    )

    return {
        "success": True,
        "company": company,
        "summary": {
            "item_count": len(stock_item_codes),
            **_sum_bins(bins),
            "bin_count": len(bins),
            **status_counts,
        },
        "warehouses": warehouses,
    }


@frappe.whitelist()
def get_inventory_items(
    search=None,
    warehouse=None,
    stock_status=None,
    limit=20,
    start=0,
):
    """Return paginated stock items with optional status and warehouse filters."""

    _check_read_permissions()
    company = _get_company()

    try:
        limit = cint(limit)
        start = cint(start)
    except (TypeError, ValueError):
        frappe.throw(_("Limit and start must be numbers"))

    if limit < 1 or limit > 100:
        frappe.throw(_("Limit must be between 1 and 100"))

    if start < 0:
        frappe.throw(_("Start cannot be negative"))

    allowed_statuses = {
        "available",
        "low_stock",
        "out_of_stock",
        "unconfigured",
        "in_stock",
    }

    if stock_status:
        stock_status = stock_status.strip().lower()

        if stock_status not in allowed_statuses:
            frappe.throw(_("Invalid stock status filter"))

    accessible_warehouses = _get_warehouses(company)
    allowed_warehouse_names = {
        row.name for row in accessible_warehouses
    }

    if warehouse and warehouse not in allowed_warehouse_names:
        frappe.throw(
            _("Warehouse does not exist or is not accessible"),
            frappe.PermissionError,
        )

    filters = {
        "is_stock_item": 1,
        "disabled": 0,
    }

    or_filters = None
    search_term = search.strip() if search else ""

    if search_term:
        like_term = f"%{search_term}%"

        or_filters = [
            ["Item", "item_code", "like", like_term],
            ["Item", "item_name", "like", like_term],
        ]

    matching_items = frappe.get_list(
        "Item",
        filters=filters,
        or_filters=or_filters,
        fields=["name"],
        order_by="name asc",
        limit_page_length=0,
    )

    all_item_codes = [row.name for row in matching_items]

    if search_term:
        all_stock_item_codes = _get_stock_item_codes()

        barcode_item_codes = _get_barcode_item_codes(
            search_term,
            all_stock_item_codes,
        )

        if barcode_item_codes:
            all_item_codes = list(
                set(all_item_codes) | barcode_item_codes
            )

    all_item_codes = sorted(set(all_item_codes))

    if warehouse:
        matching_bins = frappe.get_list(
            "Bin",
            filters={
                "company": company,
                "warehouse": warehouse,
                "item_code": ["in", all_item_codes],
            },
            fields=["item_code"],
            limit_page_length=0,
        )

        matching_reorder_rows = _get_reorder_rows(
            all_item_codes,
            allowed_warehouses={warehouse},
        )

        warehouse_item_codes = {
            row.item_code for row in matching_bins
        }

        warehouse_item_codes.update(
            row.parent for row in matching_reorder_rows
        )

        all_item_codes = [
            code for code in all_item_codes
            if code in warehouse_item_codes
        ]

    if not all_item_codes:
        return {
            "success": True,
            "company": company,
            "count": 0,
            "items": [],
            "limit": limit,
            "start": start,
        }

    all_bins = frappe.get_list(
        "Bin",
        filters={
            "company": company,
            "item_code": ["in", all_item_codes],
        },
        fields=[
            "item_code",
            "warehouse",
            "actual_qty",
            "reserved_qty",
            "projected_qty",
            "valuation_rate",
            "stock_value",
        ],
        limit_page_length=0,
    )

    if warehouse:
        all_bins = [
            row for row in all_bins
            if row.warehouse == warehouse
        ]

    all_reorder_rows = _get_reorder_rows(
        all_item_codes,
        allowed_warehouses=allowed_warehouse_names,
    )

    if warehouse:
        all_reorder_rows = [
            row for row in all_reorder_rows
            if row.warehouse == warehouse
        ]

    all_warehouse_data = _build_warehouse_statuses(
        all_item_codes,
        all_bins,
        all_reorder_rows,
        allowed_warehouse_names,
    )

    if stock_status:
        filtered_item_codes = []

        for item_code in all_item_codes:
            item_warehouses = list(
                all_warehouse_data.get(item_code, {}).values()
            )

            actual_qty = sum(
                flt(row.get("actual_qty"))
                for row in item_warehouses
            )

            overall_status = _get_overall_status(item_warehouses)

            if stock_status == "in_stock":
                matches = actual_qty > 0
            elif stock_status == "available":
                matches = overall_status == "available"
            elif stock_status == "low_stock":
                matches = overall_status == "low_stock"
            elif stock_status == "out_of_stock":
                matches = actual_qty <= 0
            else:
                matches = overall_status == stock_status

            if matches:
                filtered_item_codes.append(item_code)

        all_item_codes = filtered_item_codes

    total = len(all_item_codes)
    page_item_codes = all_item_codes[start:start + limit]

    if not page_item_codes:
        return {
            "success": True,
            "company": company,
            "count": total,
            "items": [],
            "limit": limit,
            "start": start,
        }

    items = frappe.get_list(
        "Item",
        filters={"name": ["in", page_item_codes]},
        fields=[
            "item_code",
            "item_name",
            "item_group",
            "stock_uom",
            "image",
        ],
        order_by="item_name asc",
        limit_page_length=limit,
    )

    result_items = []

    for item in items:
        item_warehouses = list(
            all_warehouse_data.get(item.item_code, {}).values()
        )

        balance = {
            "actual_qty": sum(
                row["actual_qty"] for row in item_warehouses
            ),
            "reserved_qty": sum(
                row["reserved_qty"] for row in item_warehouses
            ),
            "projected_qty": sum(
                row["projected_qty"] for row in item_warehouses
            ),
            "stock_value": sum(
                row["stock_value"] for row in item_warehouses
            ),
            "warehouses_count": sum(
                1 for row in item_warehouses
                if row["actual_qty"] != 0
                or row["stock_value"] != 0
                or row["reorder_level"] is not None
            ),
        }

        result_items.append({
            "item_code": item.item_code,
            "item_name": item.item_name,
            "item_group": item.item_group,
            "stock_uom": item.stock_uom,
            "image": item.image,
            **balance,
            "stock_status": _get_overall_status(item_warehouses),
            "warehouse_statuses": item_warehouses,
        })

    return {
        "success": True,
        "company": company,
        "count": total,
        "items": result_items,
        "limit": limit,
        "start": start,
    }


@frappe.whitelist()
def get_item_stock_details(item_code):
    """Return item information, balances and reorder levels."""

    if not item_code or not item_code.strip():
        frappe.throw(_("Item Code is required"))

    _check_read_permissions()
    company = _get_company()
    item_code = item_code.strip()

    items = frappe.get_list(
        "Item",
        filters={
            "name": item_code,
            "is_stock_item": 1,
            "disabled": 0,
        },
        fields=[
            "item_code",
            "item_name",
            "item_group",
            "stock_uom",
            "image",
        ],
        limit_page_length=1,
    )

    if not items:
        frappe.throw(
            _("Item does not exist or is not accessible"),
            frappe.PermissionError,
        )

    item = items[0]

    accessible_warehouses = _get_warehouses(company)
    allowed_warehouse_names = {
        row.name for row in accessible_warehouses
    }

    bins = frappe.get_list(
        "Bin",
        filters={
            "item_code": item_code,
            "company": company,
        },
        fields=[
            "item_code",
            "warehouse",
            "actual_qty",
            "reserved_qty",
            "projected_qty",
            "valuation_rate",
            "stock_value",
        ],
        order_by="warehouse asc",
        limit_page_length=0,
    )

    reorder_rows = _get_reorder_rows(
        [item_code],
        allowed_warehouses=allowed_warehouse_names,
    )

    warehouse_data = _build_warehouse_statuses(
        [item_code],
        bins,
        reorder_rows,
        allowed_warehouse_names,
    )

    warehouse_balances = list(
        warehouse_data.get(item_code, {}).values()
    )

    return {
        "success": True,
        "company": company,
        "item": {
            "item_code": item.item_code,
            "item_name": item.item_name,
            "item_group": item.item_group,
            "stock_uom": item.stock_uom,
            "image": item.image,
            "stock_status": _get_overall_status(
                warehouse_balances
            ),
        },
        "warehouses": warehouse_balances,
        "totals": _sum_bins(bins),
    }


@frappe.whitelist()
def set_item_reorder_level(
    item_code,
    warehouse,
    reorder_level,
    reorder_qty,
    material_request_type=None,
):
    """Create or update an item's reorder settings for one warehouse."""

    if not item_code or not item_code.strip():
        frappe.throw(_("Item Code is required"))

    if not warehouse or not warehouse.strip():
        frappe.throw(_("Warehouse is required"))

    try:
        reorder_level = flt(reorder_level)
        reorder_qty = flt(reorder_qty)
    except (TypeError, ValueError):
        frappe.throw(_("Reorder level and reorder quantity must be numbers"))

    if reorder_level < 0 or reorder_qty < 0:
        frappe.throw(_("Reorder values cannot be negative"))

    _check_read_permissions()
    company = _get_company()

    item_code = item_code.strip()
    warehouse = warehouse.strip()

    accessible_items = frappe.get_list(
        "Item",
        filters={
            "name": item_code,
            "is_stock_item": 1,
            "disabled": 0,
        },
        fields=["name"],
        limit_page_length=1,
    )

    if not accessible_items:
        frappe.throw(
            _("Item does not exist or is not accessible"),
            frappe.PermissionError,
        )

    item = frappe.get_doc("Item", item_code)

    if not frappe.has_permission("Item", "write", doc=item):
        frappe.throw(
            _("You do not have permission to update this Item"),
            frappe.PermissionError,
        )

    accessible_warehouse = frappe.get_list(
        "Warehouse",
        filters={
            "name": warehouse,
            "company": company,
            "is_group": 0,
            "disabled": 0,
        },
        fields=["name"],
        limit_page_length=1,
    )

    if not accessible_warehouse:
        frappe.throw(
            _("Warehouse does not exist or is not accessible"),
            frappe.PermissionError,
        )

    existing_rows = [
        row for row in item.reorder_levels
        if row.warehouse == warehouse
    ]

    if len(existing_rows) > 1:
        frappe.throw(
            _("Multiple reorder settings exist for this warehouse. Please correct the Item first.")
        )

    if existing_rows:
        reorder_row = existing_rows[0]
    else:
        reorder_row = item.append(
            "reorder_levels",
            {"warehouse": warehouse},
        )

    reorder_row.warehouse_reorder_level = reorder_level
    reorder_row.warehouse_reorder_qty = reorder_qty

    field = frappe.get_meta("Item Reorder").get_field(
        "material_request_type"
    )

    allowed_types = [
        value.strip()
        for value in (field.options or "").splitlines()
        if value.strip()
    ]

    if material_request_type:
        if allowed_types and material_request_type not in allowed_types:
            frappe.throw(_("Invalid Material Request Type"))

        reorder_row.material_request_type = material_request_type

    elif not reorder_row.material_request_type:
        default_type = "Purchase"

        if allowed_types and default_type not in allowed_types:
            default_type = allowed_types[0] if allowed_types else None

        reorder_row.material_request_type = default_type

    item.save()

    return {
        "success": True,
        "message": _("Reorder settings saved successfully"),
        "item_code": item.item_code,
        "warehouse": warehouse,
        "reorder_level": flt(reorder_row.warehouse_reorder_level),
        "reorder_qty": flt(reorder_row.warehouse_reorder_qty),
        "material_request_type": reorder_row.material_request_type,
    }
