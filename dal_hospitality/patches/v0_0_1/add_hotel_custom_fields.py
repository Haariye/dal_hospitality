import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

def execute():
    custom_fields = {
        "POS Invoice": [
            {"fieldname": "custom_hotel_section", "label": "DagaarSoft Hospitality", "fieldtype": "Section Break", "insert_after": "customer"},
            {"fieldname": "charge_to_room", "label": "Charge to Room", "fieldtype": "Check", "insert_after": "custom_hotel_section"},
            {"fieldname": "room", "label": "Room", "fieldtype": "Link", "options": "Room", "insert_after": "charge_to_room"},
            {"fieldname": "guest_stay", "label": "Guest Stay", "fieldtype": "Link", "options": "Guest Stay", "insert_after": "room"},
            {"fieldname": "guest_folio", "label": "Guest Folio", "fieldtype": "Link", "options": "Guest Folio", "insert_after": "guest_stay"},
            {"fieldname": "reservation", "label": "Reservation", "fieldtype": "Link", "options": "Reservation", "insert_after": "guest_folio"},
            {"fieldname": "hotel_property", "label": "Property", "fieldtype": "Link", "options": "Hotel Property", "insert_after": "reservation"},
            {"fieldname": "custom_payment_mode", "label": "Hospitality Payment Mode", "fieldtype": "Select", "options": "\nCash\nCard\nRoom Charge", "insert_after": "hotel_property"},
        ],
        "Sales Invoice": [
            {"fieldname": "guest_folio", "label": "Guest Folio", "fieldtype": "Link", "options": "Guest Folio", "insert_after": "customer"},
            {"fieldname": "guest_stay", "label": "Guest Stay", "fieldtype": "Link", "options": "Guest Stay", "insert_after": "guest_folio"},
            {"fieldname": "reservation", "label": "Reservation", "fieldtype": "Link", "options": "Reservation", "insert_after": "guest_stay"},
            {"fieldname": "hotel_property", "label": "Property", "fieldtype": "Link", "options": "Hotel Property", "insert_after": "reservation"},
        ],
        "Payment Entry": [
            {"fieldname": "guest_folio", "label": "Guest Folio", "fieldtype": "Link", "options": "Guest Folio", "insert_after": "reference_no"},
            {"fieldname": "reservation", "label": "Reservation", "fieldtype": "Link", "options": "Reservation", "insert_after": "guest_folio"},
            {"fieldname": "guest_stay", "label": "Guest Stay", "fieldtype": "Link", "options": "Guest Stay", "insert_after": "reservation"},
        ],
    }
    create_custom_fields(custom_fields, update=True)
    frappe.clear_cache()
