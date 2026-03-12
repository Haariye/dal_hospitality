import frappe
from dal_hospitality.services.folio import post_charge_to_folio, void_charge_by_source
from dal_hospitality.utils import get_active_stay_by_room, log_hospitality_event, get_open_folio_by_room

ROOM_CHARGE_MODE_LABELS = {"Room Charge", "Charge to Room", "Room", "Post to Room"}

def _extract_room_charge_context(doc):
    room = getattr(doc, "room", None) or doc.get("room") or doc.get("custom_room")
    charge_flag = getattr(doc, "charge_to_room", None) or doc.get("charge_to_room") or doc.get("custom_charge_to_room")
    charge_mode = getattr(doc, "custom_payment_mode", None) or doc.get("custom_payment_mode") or doc.get("mode_of_payment")
    if room and (charge_flag or charge_mode in ROOM_CHARGE_MODE_LABELS): return room, charge_mode or "Room"
    return None, None

def _detect_primary_item(doc):
    if not getattr(doc, "items", None): return frappe.db.get_single_value("Hotel Settings", "default_room_revenue_item")
    return doc.items[0].item_code

def on_submit(doc, method=None):
    room, charge_mode = _extract_room_charge_context(doc)
    if not room: return
    stay = get_active_stay_by_room(room); folio = get_open_folio_by_room(room)
    if not stay or not folio: frappe.throw(f"No active stay with open folio found for room {room}")
    item_code = _detect_primary_item(doc) or "ROOM-CHARGE"
    post_charge_to_folio(folio.name, item_code=item_code, amount=doc.grand_total, source_doctype=doc.doctype, source_name=doc.name, description=f"POS room charge from {doc.name}", revenue_category="Restaurant", outlet=getattr(doc, "pos_profile", None) or doc.get("pos_profile"))
    if not frappe.db.exists("Room Service Order Link", {"pos_invoice": doc.name}):
        frappe.get_doc({"doctype": "Room Service Order Link", "property": folio.property, "pos_invoice": doc.name, "sales_invoice": getattr(doc, "consolidated_invoice", None) or doc.get("consolidated_invoice"), "room": room, "guest_stay": stay.name, "folio": folio.name, "posting_amount": doc.grand_total, "outlet": getattr(doc, "pos_profile", None) or doc.get("pos_profile"), "posting_status": "Posted to Folio", "verification_mode": charge_mode}).insert(ignore_permissions=True)
    log_hospitality_event("POS Invoice", doc.name, "POS Charge Posted To Room", property=folio.property)

def on_cancel(doc, method=None):
    folio_name = frappe.db.get_value("Room Service Order Link", {"pos_invoice": doc.name}, "folio")
    for name in frappe.get_all("Room Service Order Link", filters={"pos_invoice": doc.name}, pluck="name"):
        link = frappe.get_doc("Room Service Order Link", name); link.posting_status = "Voided"; link.save(ignore_permissions=True)
    void_charge_by_source(folio_name, doc.doctype, doc.name)
    log_hospitality_event("POS Invoice", doc.name, "POS Room Charge Cancelled")
