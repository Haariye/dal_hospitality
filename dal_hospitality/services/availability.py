import frappe
from frappe.utils import get_datetime
from dal_hospitality.utils import overlaps, is_room_operationally_sellable, ACTIVE_RESERVATION_STATUSES, ACTIVE_STAY_STATUSES


def get_room_availability(property_name, start_dt, end_dt, room_type=None, include_unsellable=False):
    start_dt = get_datetime(start_dt)
    end_dt = get_datetime(end_dt)
    filters = {"property": property_name}
    if room_type:
        filters["room_type"] = room_type
    rooms = frappe.get_all(
        "Room",
        filters=filters,
        fields=[
            "name", "room_number", "room_type", "status_sellable", "physical_status",
            "housekeeping_status", "maintenance_status", "extra_bed_allowed",
        ],
        order_by="room_number asc",
    )
    available = []
    unavailable = []
    for row in rooms:
        room_doc = frappe._dict(row)
        reasons = get_room_unavailability_reasons(room_doc.name, start_dt, end_dt, room_doc=room_doc)
        sellable = is_room_operationally_sellable(room_doc)
        entry = frappe._dict(row)
        entry.available = sellable and not reasons
        entry.unavailable_reasons = reasons
        if entry.available or include_unsellable:
            (available if entry.available else unavailable).append(entry)
    return {"available": available, "unavailable": unavailable}


def get_room_unavailability_reasons(room_name, start_dt, end_dt, room_doc=None):
    reasons = []
    room_doc = room_doc or frappe.get_doc("Room", room_name)
    if not is_room_operationally_sellable(room_doc):
        reasons.append(f"Room not sellable: {room_doc.status_sellable}/{room_doc.housekeeping_status}/{room_doc.maintenance_status}")
    for stay in frappe.get_all(
        "Guest Stay",
        filters={"current_room": room_name, "status": ["in", list(ACTIVE_STAY_STATUSES)]},
        fields=["name", "arrival_datetime", "departure_datetime", "status"],
    ):
        if overlaps(start_dt, end_dt, stay.arrival_datetime, stay.departure_datetime):
            reasons.append(f"Occupied by stay {stay.name}")
    res_rows = frappe.get_all(
        "Reservation Room Detail",
        filters={"assigned_room": room_name, "docstatus": ["<", 2]},
        fields=["name", "parent", "status"],
    )
    if res_rows:
        reservations = {r.parent for r in res_rows}
        res_map = {
            r.name: r
            for r in frappe.get_all(
                "Reservation",
                filters={"name": ["in", list(reservations)], "status": ["in", list(ACTIVE_RESERVATION_STATUSES)]},
                fields=["name", "arrival_date", "departure_date", "status"],
            )
        }
        for row in res_rows:
            res = res_map.get(row.parent)
            if not res:
                continue
            if overlaps(start_dt, end_dt, res.arrival_date, res.departure_date):
                reasons.append(f"Reserved under {res.name}")
    return reasons
