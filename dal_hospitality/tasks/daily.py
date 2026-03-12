import frappe
from frappe.utils import nowdate
from dal_hospitality.utils import log_hospitality_event

def prepare_arrivals():
    today = nowdate()
    arrivals = frappe.get_all("Reservation", filters={"arrival_date": today, "status": ["in", ["Confirmed", "Guaranteed"]]}, fields=["name", "property"])
    for row in arrivals: log_hospitality_event("Reservation", row.name, "Arrival Preparation Queue", property=row.property)

def generate_housekeeping_tasks():
    checked_out = frappe.get_all("Guest Stay", filters={"status": "Checked Out"}, fields=["name", "property", "current_room"])
    for stay in checked_out:
        exists = frappe.db.exists("Housekeeping Task", {"linked_stay": stay.name, "task_type": "Departure Clean"})
        if not exists and stay.current_room:
            frappe.get_doc({"doctype": "Housekeeping Task", "property": stay.property, "room": stay.current_room, "task_type": "Departure Clean", "priority": "High", "status": "Open", "linked_stay": stay.name}).insert(ignore_permissions=True)

def send_daily_manager_reports():
    for property_name in frappe.get_all("Hotel Property", filters={"active": 1}, pluck="name"):
        log_hospitality_event("Hotel Property", property_name, "Daily Manager Report Generated", property=property_name)
