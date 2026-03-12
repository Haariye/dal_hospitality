import frappe
from frappe.model.document import Document
from dal_hospitality.utils import derive_property_from_links, get_stay_snapshot, set_property_and_company, ensure_room_matches_property, parse_json
from dal_hospitality.services.folio import post_charge_to_folio

class MinibarConsumption(Document):
    def validate(self):
        self.property = self.property or derive_property_from_links(room=self.room, stay=self.guest_stay, folio=self.folio)
        set_property_and_company(self, self.property)
        if self.room and self.property: ensure_room_matches_property(self.room, self.property, "Room")
        if self.guest_stay:
            stay = get_stay_snapshot(self.guest_stay)
            if stay:
                self.room = self.room or stay.current_room; self.folio = self.folio or stay.folio
        items = parse_json(self.item_rows_json, fallback=[])
        if self.posted_to_folio and not self.folio: frappe.throw("Folio is required before posting minibar consumption")
        if self.checkout_hold_flag and not items: frappe.throw("Checkout hold should only be used when minibar items exist")
    def on_submit(self):
        if not self.folio or not self.posted_to_folio: return
        items = parse_json(self.item_rows_json, fallback=[])
        total = 0; first_item = None
        for row in items:
            qty = float(row.get('qty') or 1); rate = float(row.get('rate') or 0)
            total += qty * rate; first_item = first_item or row.get('item')
        if total > 0 and first_item:
            post_charge_to_folio(self.folio, first_item, total, source_doctype=self.doctype, source_name=self.name, description=f"Minibar {self.name}", revenue_category="Minibar")
