import frappe
from frappe.model.document import Document
from dal_hospitality.services.folio import recalculate_folio_balance
from dal_hospitality.utils import require_value, set_property_and_company, ensure_room_matches_property, get_stay_snapshot, get_reservation_snapshot

class GuestFolio(Document):
    def validate(self):
        require_value(self.property, "Property")
        require_value(self.bill_to_customer, "Bill To Customer")
        set_property_and_company(self, self.property)
        if self.room: ensure_room_matches_property(self.room, self.property, "Current room")
        if self.guest_stay:
            stay = get_stay_snapshot(self.guest_stay)
            if stay:
                if stay.property != self.property: frappe.throw("Guest Stay property must match Folio property")
                self.room = stay.current_room
                if self.reservation and stay.reservation and self.reservation != stay.reservation: frappe.throw("Reservation must match linked Guest Stay")
                self.reservation = self.reservation or stay.reservation
        if self.reservation:
            reservation = get_reservation_snapshot(self.reservation)
            if reservation and reservation.property != self.property: frappe.throw("Reservation property must match Folio property")
        recalculate_folio_balance(self)

def validate_folio(doc, method=None):
    doc.validate()
