import frappe
from frappe.model.document import Document
from dal_hospitality.utils import derive_property_from_links, get_stay_snapshot, set_property_and_company, ensure_room_matches_property
from dal_hospitality.services.folio import post_charge_to_folio

class ServiceRequest(Document):
    def validate(self):
        self.property = self.property or derive_property_from_links(room=self.room, stay=self.guest_stay, folio=self.folio)
        set_property_and_company(self, self.property)
        if self.guest_stay:
            stay = get_stay_snapshot(self.guest_stay)
            if stay:
                self.room = self.room or stay.current_room
                self.folio = self.folio or stay.folio
        if self.room and self.property: ensure_room_matches_property(self.room, self.property, "Room")
        if self.chargeable and not (self.linked_item or self.charge_item): frappe.throw("Chargeable Service Request needs a linked item")
        if self.status == "Completed" and self.chargeable and self.charge_amount and self.folio:
            item = self.charge_item or self.linked_item
            post_charge_to_folio(self.folio, item, self.charge_amount, source_doctype=self.doctype, source_name=self.name, description=f"Service Request {self.name}", revenue_category=self.request_type)
