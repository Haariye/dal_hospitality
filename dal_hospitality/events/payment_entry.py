import frappe
from dal_hospitality.services.folio import post_payment_to_folio
from dal_hospitality.utils import log_hospitality_event

def on_submit(doc, method=None):
    target_folio = doc.get("guest_folio") or None
    reservation = doc.get("reservation") or getattr(doc, "reference_no", None) or doc.get("reference_no")
    refs = getattr(doc, "references", None) or []
    if not target_folio:
        for ref in refs:
            if getattr(ref, "reference_doctype", None) == "Sales Invoice":
                target_folio = frappe.db.get_value("Guest Folio", {"linked_sales_invoice": ref.reference_name}, "name")
                if target_folio: break
    if not target_folio and reservation:
        target_folio = frappe.db.get_value("Guest Folio", {"reservation": reservation, "status": ["in", ["Open", "Pending Settlement"]]}, "name")
    if not target_folio: return
    post_payment_to_folio(target_folio, amount=doc.paid_amount, mode_of_payment=doc.mode_of_payment, payment_entry=doc.name, reference_no=doc.reference_no, source_type="Payment Entry", currency=doc.paid_to_account_currency or doc.paid_from_account_currency, exchange_rate=doc.source_exchange_rate or 1)
    log_hospitality_event("Payment Entry", doc.name, "Payment Applied To Folio", property=frappe.db.get_value("Guest Folio", target_folio, "property"))
