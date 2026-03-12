import frappe
from frappe.utils import now_datetime
from dal_hospitality.utils import money, require_value, OPEN_FOLIO_STATUSES


def recalculate_folio_balance(doc):
    charges = sum(money(d.amount) for d in (doc.charge_lines or []) if not d.void_flag)
    payments = sum(money(d.amount) for d in (doc.payment_lines or []))
    doc.current_balance = money(doc.opening_balance) + charges - payments
    doc.settled_amount = payments
    return doc.current_balance


def ensure_source_not_posted(folio_doc, source_doctype, source_name):
    if not source_doctype or not source_name:
        return
    for row in folio_doc.charge_lines or []:
        if row.source_doctype == source_doctype and row.source_name == source_name and not row.void_flag:
            frappe.throw(f"{source_doctype} {source_name} is already posted to folio {folio_doc.name}")


def validate_folio_open(folio):
    if folio.status not in OPEN_FOLIO_STATUSES:
        frappe.throw(f"Folio {folio.name} is not open for posting")


def post_charge_to_folio(folio_name, item_code, amount, qty=1, source_doctype=None, source_name=None, description=None, revenue_category=None, outlet=None):
    require_value(folio_name, "Folio")
    require_value(item_code, "Item")
    amount = money(amount); qty = money(qty or 1)
    if amount <= 0: frappe.throw("Charge amount must be greater than zero")
    if qty <= 0: frappe.throw("Charge qty must be greater than zero")
    folio = frappe.get_doc("Guest Folio", folio_name)
    validate_folio_open(folio)
    ensure_source_not_posted(folio, source_doctype, source_name)
    line = folio.append("charge_lines", {})
    line.charge_date = now_datetime(); line.item = item_code; line.amount = amount; line.qty = qty; line.rate = money(amount / qty)
    line.source_doctype = source_doctype; line.source_name = source_name; line.description = description or item_code
    line.revenue_category = revenue_category; line.outlet = outlet
    recalculate_folio_balance(folio); folio.save(ignore_permissions=True)
    return folio.name


def void_charge_by_source(folio_name, source_doctype, source_name):
    if not (folio_name and source_doctype and source_name): return 0
    folio = frappe.get_doc("Guest Folio", folio_name)
    changed = 0
    for row in folio.charge_lines or []:
        if row.source_doctype == source_doctype and row.source_name == source_name and not row.void_flag:
            row.void_flag = 1; changed += 1
    if changed:
        recalculate_folio_balance(folio); folio.save(ignore_permissions=True)
    return changed


def post_payment_to_folio(folio_name, amount, mode_of_payment=None, payment_entry=None, reference_no=None, source_type="Settlement", currency=None, exchange_rate=1):
    amount = money(amount)
    if amount <= 0: frappe.throw("Payment amount must be greater than zero")
    folio = frappe.get_doc("Guest Folio", folio_name)
    validate_folio_open(folio)
    row = folio.append("payment_lines", {})
    row.payment_date = now_datetime(); row.mode_of_payment = mode_of_payment; row.amount = amount; row.payment_entry = payment_entry
    row.reference_no = reference_no; row.source_type = source_type; row.currency = currency or folio.currency; row.exchange_rate = exchange_rate or 1
    recalculate_folio_balance(folio); folio.save(ignore_permissions=True)
    return folio.name


def transfer_folio_charge(source_folio_name, target_folio_name, line_idx_list):
    source = frappe.get_doc("Guest Folio", source_folio_name); target = frappe.get_doc("Guest Folio", target_folio_name)
    validate_folio_open(source); validate_folio_open(target)
    moved = 0; keep_rows = []; selected = set(line_idx_list or [])
    for idx, row in enumerate(source.charge_lines, start=1):
        if idx in selected and not row.void_flag:
            new_row = target.append("charge_lines", {})
            for field in ["charge_date", "source_doctype", "source_name", "item", "description", "qty", "rate", "amount", "revenue_category", "outlet"]:
                new_row.set(field, row.get(field))
            moved += money(row.amount)
        else:
            keep_rows.append(row)
    if moved <= 0: frappe.throw("No active folio charge lines selected for transfer")
    source.set("charge_lines", keep_rows)
    recalculate_folio_balance(source); recalculate_folio_balance(target)
    source.save(ignore_permissions=True); target.save(ignore_permissions=True)
    return {"source": source.name, "target": target.name, "moved_amount": moved}
