import frappe
from frappe.utils import nowdate
from dal_hospitality.utils import log_hospitality_event, derive_property_from_links

def send_operational_alerts():
    overdue = frappe.get_all("Service Request", filters={"status": ["not in", ["Completed", "Closed"]]}, fields=["name", "room", "guest_stay", "folio", "property"])
    for row in overdue[:25]:
        property_name = row.get("property") or derive_property_from_links(room=row.get("room"), stay=row.get("guest_stay"), folio=row.get("folio"))
        log_hospitality_event("Service Request", row.name, "Operational Alert", property=property_name, severity="Warning")

def release_expired_holds():
    tentative = frappe.get_all("Reservation", filters={"status": "Tentative", "arrival_date": ["<", nowdate()]}, fields=["name", "property"])
    for row in tentative:
        frappe.db.set_value("Reservation", row.name, "status", "Cancelled")
        log_hospitality_event("Reservation", row.name, "Tentative Hold Auto Released", property=row.property)
