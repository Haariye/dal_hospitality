import frappe
from frappe.model.document import Document
from dal_hospitality.utils import ensure_future_date

class RatePlan(Document):
    def validate(self):
        if self.active_from and self.active_to: ensure_future_date(self.active_from, self.active_to, "Active From", "Active To")
        if self.room_type and self.property:
            room_type_property = frappe.db.get_value("Room Type", self.room_type, "property")
            if room_type_property and room_type_property != self.property: frappe.throw("Room Type must belong to the same property")
