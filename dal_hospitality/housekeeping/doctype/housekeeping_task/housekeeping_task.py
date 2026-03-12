import frappe
from frappe.model.document import Document
from dal_hospitality.utils import require_value, set_property_and_company, ensure_room_matches_property

class HousekeepingTask(Document):
    def validate(self):
        require_value(self.property, "Property")
        require_value(self.room, "Room")
        set_property_and_company(self, self.property)
        ensure_room_matches_property(self.room, self.property, "Room")
        if self.start_time and self.end_time and self.end_time < self.start_time:
            frappe.throw("End Time must be after Start Time")
