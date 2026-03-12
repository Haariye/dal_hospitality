import frappe
from dal_hospitality.utils import log_hospitality_event


def on_update(doc, method=None):
    if not doc.room:
        return
    if doc.status in ("Open", "Assigned", "In Progress", "Awaiting Parts"):
        frappe.db.set_value("Room", doc.room, {"maintenance_status": "Under Repair", "status_sellable": "Out of Order"})
    elif doc.status in ("Resolved", "Verified", "Closed"):
        frappe.db.set_value("Room", doc.room, {"maintenance_status": "Normal", "status_sellable": "Sellable"})
    log_hospitality_event("Maintenance Ticket", doc.name, f"Maintenance Status {doc.status}", property=doc.property)
