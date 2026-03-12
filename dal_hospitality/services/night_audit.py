import json
import frappe
from frappe.utils import now_datetime
from dal_hospitality.services.availability import get_room_unavailability_reasons


def run_basic_checks(property_name, business_date):
    open_folios = frappe.get_all("Guest Folio", filters={"property": property_name, "status": ["in", ["Open", "Pending Settlement"]]}, fields=["name", "current_balance", "guest_stay"])
    open_maintenance = frappe.get_all("Maintenance Ticket", filters={"property": property_name, "status": ["not in", ["Closed"]]}, fields=["name", "room", "status", "priority"])
    pending_housekeeping = frappe.get_all("Housekeeping Task", filters={"property": property_name, "status": ["not in", ["Closed", "Inspected"]]}, fields=["name", "room", "status", "priority"])
    active_stays = frappe.get_all("Guest Stay", filters={"property": property_name, "status": ["in", ["In House", "Due Out"]]}, fields=["name", "current_room", "arrival_datetime", "departure_datetime"])
    occupancy_issues = []
    for stay in active_stays:
        room = frappe.db.get_value("Room", stay.current_room, ["name", "status_sellable", "housekeeping_status", "maintenance_status"], as_dict=True) if stay.current_room else None
        if room:
            reasons = get_room_unavailability_reasons(room.name, stay.arrival_datetime, stay.departure_datetime, room_doc=room)
            if not reasons:
                continue
            occupancy_issues.append({"stay": stay.name, "room": room.name, "issues": reasons})
    unmatched_room_service = frappe.get_all("Room Service Order Link", filters={"posting_status": ["not in", ["Posted to Folio", "Voided"]]}, fields=["name", "pos_invoice", "room", "posting_status"])
    return {
        "property": property_name,
        "business_date": str(business_date),
        "generated_at": str(now_datetime()),
        "open_folios": open_folios,
        "open_maintenance": open_maintenance,
        "pending_housekeeping": pending_housekeeping,
        "occupancy_issues": occupancy_issues,
        "unmatched_room_service": unmatched_room_service,
        "summary": {
            "open_folio_count": len(open_folios),
            "open_maintenance_count": len(open_maintenance),
            "pending_housekeeping_count": len(pending_housekeeping),
            "occupancy_issue_count": len(occupancy_issues),
            "unmatched_room_service_count": len(unmatched_room_service),
        },
    }


def create_night_audit_run(property_name, business_date, auditor=None):
    payload = run_basic_checks(property_name, business_date)
    status = "Completed" if not any(payload['summary'].values()) else "Completed with Exceptions"
    doc = frappe.get_doc({
        "doctype": "Night Audit Run",
        "property": property_name,
        "business_date": business_date,
        "run_start": now_datetime(),
        "run_end": now_datetime(),
        "auditor": auditor,
        "status": status,
        "occupancy_snapshot": json.dumps(payload["summary"], indent=2),
        "room_revenue_check": json.dumps(payload["occupancy_issues"], indent=2),
        "folio_exceptions": json.dumps(payload["open_folios"], indent=2),
        "pos_reconciliation_status": json.dumps(payload["unmatched_room_service"], indent=2),
        "notes": "Auto-generated night audit checks",
    })
    doc.insert(ignore_permissions=True)
    return doc.name
