import frappe
from frappe.model.document import Document
from dal_hospitality.utils import require_value, get_stay_snapshot, ensure_room_matches_property, set_property_and_company, get_active_stay_by_room

class RoomMove(Document):
    def validate(self):
        require_value(self.guest_stay, "Guest Stay"); require_value(self.from_room, "From Room"); require_value(self.to_room, "To Room")
        if self.from_room == self.to_room: frappe.throw("Destination room must be different from current room")
        stay = get_stay_snapshot(self.guest_stay)
        if not stay: frappe.throw("Guest Stay is required")
        self.property = self.property or stay.property
        set_property_and_company(self, self.property)
        if stay.current_room and self.from_room != stay.current_room: frappe.throw("From Room must match the current room on the stay")
        ensure_room_matches_property(self.from_room, self.property, "From room")
        ensure_room_matches_property(self.to_room, self.property, "To room")
        occupant = get_active_stay_by_room(self.to_room)
        if occupant and occupant.name != self.guest_stay: frappe.throw(f"Destination room {self.to_room} is already occupied by stay {occupant.name}")
        room_status = frappe.db.get_value("Room", self.to_room, ["status_sellable", "housekeeping_status", "maintenance_status"], as_dict=True)
        if room_status and self.housekeeping_status_check and room_status.status_sellable not in ("Sellable", "Occupied"): frappe.throw(f"Destination room {self.to_room} is not sellable")
