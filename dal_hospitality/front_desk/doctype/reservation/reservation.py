import frappe
from frappe.model.document import Document
from frappe.utils import date_diff
from dal_hospitality.utils import ensure_future_date, require_value, ensure_room_matches_property, set_property_and_company
from dal_hospitality.services.pricing import calculate_reservation_pricing

class Reservation(Document):
    def validate(self):
        ensure_future_date(self.arrival_date, self.departure_date, "Arrival Date", "Departure Date")
        require_value(self.property, "Property")
        require_value(self.customer, "Customer")
        set_property_and_company(self, self.property)
        self.nights = date_diff(self.departure_date, self.arrival_date)
        if not self.room_details:
            frappe.throw("At least one room detail is required")
        room_types = []
        for row in self.room_details:
            require_value(row.room_type, "Room Type")
            row.status = row.status or "Reserved"
            if row.adults is not None and row.adults < 1:
                frappe.throw("At least one adult is required per room line")
            if row.assigned_room:
                ensure_room_matches_property(row.assigned_room, self.property, "Assigned room")
                room_room_type = frappe.db.get_value("Room", row.assigned_room, "room_type")
                if room_room_type and row.room_type and room_room_type != row.room_type:
                    frappe.throw(f"Assigned room {row.assigned_room} does not match room type {row.room_type}")
            room_types.append(row.room_type)
        self.primary_room_type = room_types[0] if room_types else None
        pricing = calculate_reservation_pricing(self.name) if self.name and not self.is_new() else {"total": sum(((row.base_rate or 0) * max(self.nights or 1, 1)) + (row.extra_bed_charge or 0) for row in self.room_details)}
        self.total_estimated_amount = pricing["total"]

def validate_reservation(doc, method=None):
    doc.validate()
