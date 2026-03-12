import frappe
from frappe.model.document import Document
from dal_hospitality.utils import require_value, set_property_and_company, ensure_room_matches_property

class MaintenanceTicket(Document):
    def validate(self):
        require_value(self.property, "Property")
        set_property_and_company(self, self.property)
        if self.room: ensure_room_matches_property(self.room, self.property, "Room")
        if self.status in ("Resolved", "Verified", "Closed") and self.room_block_required:
            self.room_block_required = 0
