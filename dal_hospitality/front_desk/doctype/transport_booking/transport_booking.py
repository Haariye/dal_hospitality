import frappe
from frappe.model.document import Document
from dal_hospitality.utils import derive_property_from_links, set_property_and_company, get_stay_snapshot, money
from dal_hospitality.services.folio import post_charge_to_folio

class TransportBooking(Document):
    def validate(self):
        self.property = self.property or derive_property_from_links(stay=self.guest_stay, reservation=self.reservation, folio=self.folio)
        set_property_and_company(self, self.property)
        if self.guest_stay:
            stay = get_stay_snapshot(self.guest_stay)
            if stay:
                self.folio = self.folio or stay.folio; self.reservation = self.reservation or stay.reservation
        if self.pax and self.pax < 1: frappe.throw("Pax must be greater than zero")
    def on_submit(self):
        if self.chargeable and money(self.charge_amount) > 0 and self.folio:
            charge_item = frappe.db.get_single_value("Hotel Settings", "default_room_revenue_item")
            if charge_item: post_charge_to_folio(self.folio, charge_item, self.charge_amount, source_doctype=self.doctype, source_name=self.name, description=f"Transport {self.name}", revenue_category="Transport")
