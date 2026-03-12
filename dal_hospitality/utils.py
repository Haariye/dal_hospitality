import frappe
from frappe.utils import getdate, now_datetime, get_datetime, flt

SELLABLE_HK_STATUSES = {"Cleaned", "Inspected"}
SELLABLE_MAINT_STATUSES = {"Normal", "Minor Issue"}
NON_SELLABLE_ROOM_STATUSES = {"Out of Order", "Out of Service", "Blocked", "Occupied"}
ACTIVE_RESERVATION_STATUSES = {"Tentative", "Confirmed", "Guaranteed", "Checked In", "In House"}
ACTIVE_STAY_STATUSES = {"Reserved", "In House", "Due Out"}
OPEN_FOLIO_STATUSES = {"Open", "Pending Settlement", "Closed on Credit"}


def get_hotel_settings():
    return frappe.get_single("Hotel Settings")


def ensure_future_date(start_date, end_date, start_label="Start Date", end_label="End Date"):
    if getdate(end_date) <= getdate(start_date):
        frappe.throw(f"{end_label} must be after {start_label}")


def require_value(value, label):
    if value in (None, "", []):
        frappe.throw(f"{label} is required")


def normalize_datetime(value):
    return get_datetime(value) if value else None


def overlaps(start_a, end_a, start_b, end_b):
    start_a = normalize_datetime(start_a)
    end_a = normalize_datetime(end_a)
    start_b = normalize_datetime(start_b)
    end_b = normalize_datetime(end_b)
    if not all([start_a, end_a, start_b, end_b]):
        return False
    return start_a < end_b and start_b < end_a


def money(value):
    return flt(value or 0, 2)


def is_room_operationally_sellable(room_doc):
    return (
        room_doc.status_sellable == "Sellable"
        and room_doc.physical_status not in NON_SELLABLE_ROOM_STATUSES
        and room_doc.housekeeping_status in SELLABLE_HK_STATUSES
        and room_doc.maintenance_status in SELLABLE_MAINT_STATUSES
    )


def get_property_company(property_name):
    return frappe.db.get_value("Hotel Property", property_name, "company") if property_name else None


def ensure_room_matches_property(room_name, property_name, room_label="Room"):
    if not room_name or not property_name:
        return
    room_property = frappe.db.get_value("Room", room_name, "property")
    if room_property and room_property != property_name:
        frappe.throw(f"{room_label} {room_name} does not belong to property {property_name}")


def get_reservation_snapshot(reservation_name):
    return frappe.db.get_value("Reservation", reservation_name, ["name", "property", "customer", "arrival_date", "departure_date", "status", "currency", "corporate_account", "travel_agent_contract"], as_dict=True) if reservation_name else None


def get_stay_snapshot(stay_name):
    return frappe.db.get_value("Guest Stay", stay_name, ["name", "property", "reservation", "primary_guest", "current_room", "folio", "status", "arrival_datetime", "departure_datetime"], as_dict=True) if stay_name else None


def get_folio_snapshot(folio_name):
    return frappe.db.get_value("Guest Folio", folio_name, ["name", "property", "reservation", "guest_stay", "bill_to_customer", "currency", "status", "current_balance", "room"], as_dict=True) if folio_name else None


def get_open_folio_for_stay(stay_name):
    rows = frappe.get_all("Guest Folio", filters={"guest_stay": stay_name, "status": ["in", list(OPEN_FOLIO_STATUSES)]}, fields=["name", "property", "reservation", "bill_to_customer", "currency", "status", "room"], order_by="modified desc", limit=1)
    return rows[0] if rows else None


def get_active_stay_by_room(room_name):
    rows = frappe.get_all("Guest Stay", filters={"current_room": room_name, "status": ["in", list(ACTIVE_STAY_STATUSES)]}, fields=["name", "property", "folio", "primary_guest", "reservation", "arrival_datetime", "departure_datetime", "status", "current_room"], order_by="modified desc", limit=1)
    return rows[0] if rows else None


def get_open_folio_by_room(room_name):
    stay = get_active_stay_by_room(room_name)
    if stay and stay.get("folio"):
        folio = get_folio_snapshot(stay.folio)
        if folio and folio.status in OPEN_FOLIO_STATUSES:
            return folio
    return None


def validate_guest_stay_linkage(stay_doc):
    if stay_doc.reservation:
        reservation = get_reservation_snapshot(stay_doc.reservation)
        if reservation:
            if stay_doc.property and reservation.property != stay_doc.property:
                frappe.throw("Guest Stay property must match Reservation property")
            if stay_doc.primary_guest and reservation.customer != stay_doc.primary_guest:
                frappe.throw("Primary Guest must match Reservation customer")
    if stay_doc.current_room:
        ensure_room_matches_property(stay_doc.current_room, stay_doc.property, "Current room")


def set_property_and_company(doc, property_name=None):
    property_name = property_name or getattr(doc, "property", None)
    if property_name and hasattr(doc, "property"):
        doc.property = property_name
    if property_name and hasattr(doc, "company"):
        doc.company = get_property_company(property_name)


def log_hospitality_event(reference_doctype, reference_name, event_type, notes=None, property=None, severity="Info"):
    payload = {"doctype": "Duty Log", "datetime": now_datetime(), "event_type": event_type, "reference_doctype": reference_doctype, "reference_name": reference_name, "notes": notes, "severity": severity}
    if property:
        payload["property"] = property
    doc = frappe.get_doc(payload)
    doc.insert(ignore_permissions=True)
    return doc.name


def derive_property_from_links(room=None, stay=None, reservation=None, folio=None):
    for doctype, value in (("Guest Folio", folio), ("Guest Stay", stay), ("Reservation", reservation), ("Room", room)):
        if value:
            prop = frappe.db.get_value(doctype, value, "property")
            if prop:
                return prop
    return None


def parse_json(value, fallback=None):
    import json
    if not value:
        return fallback if fallback is not None else []
    if isinstance(value, (list, dict)):
        return value
    try:
        return json.loads(value)
    except Exception:
        return fallback if fallback is not None else []
