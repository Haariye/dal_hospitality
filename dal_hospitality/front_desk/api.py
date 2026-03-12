import frappe
from frappe.utils import now_datetime, get_datetime
from dal_hospitality.services.availability import get_room_availability
from dal_hospitality.services.folio import post_charge_to_folio, transfer_folio_charge
from dal_hospitality.services.pricing import calculate_reservation_pricing
from dal_hospitality.utils import require_value, get_active_stay_by_room, log_hospitality_event, get_open_folio_for_stay, derive_property_from_links, get_property_company, get_folio_snapshot, get_stay_snapshot

@frappe.whitelist()
def availability(property_name, start_dt, end_dt, room_type=None):
    return get_room_availability(property_name, start_dt, end_dt, room_type=room_type, include_unsellable=True)

@frappe.whitelist()
def reservation_quote(reservation_name):
    return calculate_reservation_pricing(reservation_name)

@frappe.whitelist()
def get_room_context(room_name):
    require_value(room_name, "Room")
    room = frappe.db.get_value("Room", room_name, ["name", "property", "room_type", "status_sellable", "physical_status", "housekeeping_status", "maintenance_status", "default_warehouse"], as_dict=True)
    stay = get_active_stay_by_room(room_name)
    return {"room": room, "stay": stay, "folio": get_folio_snapshot(stay.folio) if stay and stay.get("folio") else None}

@frappe.whitelist()
def get_stay_context(stay_name):
    require_value(stay_name, "Guest Stay")
    stay = get_stay_snapshot(stay_name)
    return {"stay": stay, "folio": get_folio_snapshot(stay.folio) if stay and stay.get("folio") else None}

@frappe.whitelist()
def get_reservation_context(reservation_name):
    require_value(reservation_name, "Reservation")
    reservation = frappe.get_doc("Reservation", reservation_name)
    return {"reservation": {"name": reservation.name, "property": reservation.property, "company": reservation.company, "customer": reservation.customer, "currency": reservation.currency, "arrival_date": reservation.arrival_date, "departure_date": reservation.departure_date, "status": reservation.status, "corporate_account": reservation.corporate_account, "travel_agent_contract": reservation.travel_agent_contract}, "room_details": [row.as_dict() for row in reservation.room_details]}

@frappe.whitelist()
def create_walkin(property_name, customer, arrival_date, departure_date, room_type, base_rate, assigned_room=None, adults=1, children=0):
    res = frappe.get_doc({"doctype": "Reservation", "property": property_name, "company": get_property_company(property_name), "booking_source": "Walk In", "customer": customer, "arrival_date": arrival_date, "departure_date": departure_date, "status": "Confirmed", "reservation_type": "Walk In", "room_details": [{"room_type": room_type, "assigned_room": assigned_room, "adults": adults, "children": children, "rate_plan": None, "base_rate": base_rate, "status": "Reserved"}]})
    res.insert(ignore_permissions=True)
    calculate_reservation_pricing(res.name)
    return res.name

@frappe.whitelist()
def check_in(reservation_name, room_name=None, id_verified=1, key_card_count=1):
    reservation = frappe.get_doc("Reservation", reservation_name)
    require_value(reservation.customer, "Reservation customer")
    room_row = reservation.room_details[0]
    room_name = room_name or room_row.assigned_room
    require_value(room_name, "Assigned room")
    stay = frappe.get_doc({"doctype": "Guest Stay", "property": reservation.property, "company": reservation.company, "reservation": reservation.name, "primary_guest": reservation.customer, "arrival_datetime": now_datetime(), "departure_datetime": get_datetime(reservation.departure_date), "status": "In House", "current_room": room_name})
    stay.insert(ignore_permissions=True)
    folio = frappe.get_doc({"doctype": "Guest Folio", "property": reservation.property, "company": reservation.company, "folio_type": "Company" if reservation.corporate_account else "Personal", "reservation": reservation.name, "guest_stay": stay.name, "room": room_name, "bill_to_customer": reservation.customer, "currency": reservation.currency, "status": "Open"})
    folio.insert(ignore_permissions=True)
    stay.folio = folio.name; stay.save(ignore_permissions=True)
    checkin = frappe.get_doc({"doctype": "Check-in Record", "property": reservation.property, "reservation": reservation.name, "guest_stay": stay.name, "checkin_datetime": now_datetime(), "front_desk_user": frappe.session.user, "key_card_count": key_card_count, "payment_status": "Pending", "id_verified": int(id_verified), "registration_card_signed": 0, "status": "Checked In"})
    checkin.insert(ignore_permissions=True)
    reservation.status = "Checked In"; reservation.save(ignore_permissions=True)
    frappe.db.set_value("Room", room_name, {"status_sellable": "Occupied", "housekeeping_status": "Occupied"})
    log_hospitality_event("Reservation", reservation.name, "Guest Checked In", property=reservation.property)
    return {"reservation": reservation.name, "stay": stay.name, "folio": folio.name, "checkin": checkin.name}

@frappe.whitelist()
def check_out(stay_name):
    stay = frappe.get_doc("Guest Stay", stay_name)
    folio = frappe.get_doc("Guest Folio", stay.folio)
    folio.status = "Pending Settlement" if folio.current_balance and folio.current_balance > 0 else "Closed"
    folio.save(ignore_permissions=True)
    stay.status = "Checked Out"; stay.save(ignore_permissions=True)
    if stay.current_room: frappe.db.set_value("Room", stay.current_room, {"status_sellable": "Not Ready", "housekeeping_status": "Dirty", "physical_status": "Vacant"})
    if stay.reservation: frappe.db.set_value("Reservation", stay.reservation, "status", "Checked Out")
    task = frappe.get_doc({"doctype": "Housekeeping Task", "property": stay.property, "room": stay.current_room, "task_type": "Departure Clean", "priority": "High", "status": "Open", "linked_stay": stay.name})
    task.insert(ignore_permissions=True)
    log_hospitality_event("Guest Stay", stay.name, "Guest Checked Out", property=stay.property)
    return {"stay": stay.name, "folio_status": folio.status, "housekeeping_task": task.name}

@frappe.whitelist()
def post_manual_charge(folio_name, item_code, amount, description=None, revenue_category=None, outlet=None):
    return post_charge_to_folio(folio_name, item_code, amount, description=description, revenue_category=revenue_category, outlet=outlet)

@frappe.whitelist()
def move_room(stay_name, new_room):
    stay = frappe.get_doc("Guest Stay", stay_name)
    old_room = stay.current_room
    require_value(old_room, "Current room"); require_value(new_room, "New room")
    move = frappe.get_doc({"doctype": "Room Move", "property": stay.property, "guest_stay": stay.name, "from_room": old_room, "to_room": new_room, "move_datetime": now_datetime(), "reason": "Operational move", "housekeeping_status_check": 1, "status": "Executed"})
    move.insert(ignore_permissions=True)
    stay.current_room = new_room; stay.save(ignore_permissions=True)
    folio = get_open_folio_for_stay(stay.name)
    if folio: frappe.db.set_value("Guest Folio", folio.name, "room", new_room)
    frappe.db.set_value("Room", old_room, {"status_sellable": "Not Ready", "housekeeping_status": "Dirty"})
    frappe.db.set_value("Room", new_room, {"status_sellable": "Occupied", "housekeeping_status": "Occupied"})
    log_hospitality_event("Guest Stay", stay.name, f"Room moved {old_room} -> {new_room}", property=stay.property)
    return move.name

@frappe.whitelist()
def stay_by_room(room_name):
    return get_active_stay_by_room(room_name)

@frappe.whitelist()
def split_folio(source_folio_name, target_bill_to_customer, line_indexes):
    source = frappe.get_doc("Guest Folio", source_folio_name)
    target = frappe.get_doc({"doctype": "Guest Folio", "property": source.property, "company": source.company, "folio_type": "Company" if target_bill_to_customer != source.bill_to_customer else "Personal", "reservation": source.reservation, "guest_stay": source.guest_stay, "room": source.room, "bill_to_customer": target_bill_to_customer, "currency": source.currency, "status": "Open"})
    target.insert(ignore_permissions=True)
    indexes = [int(x) for x in (line_indexes if isinstance(line_indexes, list) else str(line_indexes).split(',')) if str(x).strip()]
    result = transfer_folio_charge(source.name, target.name, indexes)
    return {"target_folio": target.name, **result}

@frappe.whitelist()
def room_charge_context(room=None, stay=None, folio=None):
    property_name = derive_property_from_links(room=room, stay=stay, folio=folio)
    stay_doc = get_stay_snapshot(stay) if stay else (get_active_stay_by_room(room) if room else None)
    folio_doc = get_folio_snapshot(folio) if folio else (get_folio_snapshot(stay_doc.folio) if stay_doc and stay_doc.get('folio') else None)
    return {"property": property_name, "stay": stay_doc, "folio": folio_doc}
