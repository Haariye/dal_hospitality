import frappe
from frappe.model.document import Document
from dal_hospitality.utils import require_value, validate_guest_stay_linkage, set_property_and_company

class GuestStay(Document):
    def validate(self):
        require_value(self.property, "Property")
        require_value(self.primary_guest, "Primary Guest")
        require_value(self.current_room, "Current Room")
        if self.departure_datetime and self.arrival_datetime and self.departure_datetime <= self.arrival_datetime:
            frappe.throw("Departure datetime must be after arrival datetime")
        validate_guest_stay_linkage(self)
        set_property_and_company(self, self.property)
        if self.folio:
            folio = frappe.db.get_value("Guest Folio", self.folio, ["guest_stay", "property"], as_dict=True)
            if folio:
                if folio.guest_stay and folio.guest_stay != self.name: frappe.throw("Folio is already linked to another stay")
                if folio.property and folio.property != self.property: frappe.throw("Folio property must match Guest Stay property")
