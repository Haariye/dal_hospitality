import frappe
from frappe.model.document import Document
from dal_hospitality.utils import derive_property_from_links, set_property_and_company, money

class RefundRequest(Document):
    def validate(self):
        self.property = self.property or derive_property_from_links(reservation=self.reservation, folio=self.guest_folio)
        set_property_and_company(self, self.property)
        if money(self.amount) <= 0: frappe.throw("Refund amount must be greater than zero")
        if self.guest_folio:
            folio = frappe.db.get_value("Guest Folio", self.guest_folio, ["bill_to_customer", "currency", "reservation"], as_dict=True)
            if folio:
                self.customer = self.customer or folio.bill_to_customer; self.currency = self.currency or folio.currency; self.reservation = self.reservation or folio.reservation
