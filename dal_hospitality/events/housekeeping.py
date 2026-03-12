import frappe
from dal_hospitality.utils import log_hospitality_event


def on_update(doc, method=None):
    if not doc.room:
        return
    if doc.status == "Inspected":
        frappe.db.set_value("Room", doc.room, {"housekeeping_status": "Inspected", "status_sellable": "Sellable"})
    elif doc.status in ("In Progress", "Assigned", "Open"):
        frappe.db.set_value("Room", doc.room, "housekeeping_status", "Dirty")
    log_hospitality_event("Housekeeping Task", doc.name, f"Housekeeping Status {doc.status}", property=doc.property)
