import frappe
from frappe.model.document import Document
from dal_hospitality.utils import derive_property_from_links, get_stay_snapshot, set_property_and_company, ensure_room_matches_property
from dal_hospitality.services.folio import post_charge_to_folio

class LaundryTicket(Document):
    def validate(self):
        self.property = self.property or derive_property_from_links(room=self.room, stay=self.guest_stay, folio=self.folio)
        set_property_and_company(self, self.property)
        if self.room and self.property: ensure_room_matches_property(self.room, self.property, "Room")
        if self.guest_stay:
            stay = get_stay_snapshot(self.guest_stay)
            if stay:
                self.room = self.room or stay.current_room; self.folio = self.folio or stay.folio
        if self.delivered_datetime and self.received_datetime and self.delivered_datetime < self.received_datetime: frappe.throw("Delivered Datetime must be after Received Datetime")
        if self.posting_status == "Posted" and not self.folio: frappe.throw("Folio is required before posting laundry charge")
    def on_submit(self):
        if self.posting_status == "Posted" and self.charge_amount and self.folio and self.charge_item:
            post_charge_to_folio(self.folio, self.charge_item, self.charge_amount, source_doctype=self.doctype, source_name=self.name, description=f"Laundry Ticket {self.name}", revenue_category="Laundry")
