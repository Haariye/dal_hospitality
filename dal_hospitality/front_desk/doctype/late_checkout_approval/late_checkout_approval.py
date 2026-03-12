import frappe
from frappe.model.document import Document
from dal_hospitality.utils import get_stay_snapshot, money
from dal_hospitality.services.folio import post_charge_to_folio

class LateCheckoutApproval(Document):
    def validate(self):
        if not self.guest_stay: frappe.throw("Guest Stay is required")
        stay = get_stay_snapshot(self.guest_stay)
        if stay:
            self.property = stay.property; self.folio = stay.folio
            if stay.status not in ("In House", "Due Out"): frappe.throw("Late checkout can only be approved for an active in-house stay")
        if self.approved_time and self.requested_time and self.approved_time < self.requested_time: frappe.throw("Approved Time must be after Requested Time")
        if self.status == "Approved" and money(self.fee_amount) > 0 and not self.waived_flag and not self.fee_item: frappe.throw("Fee Item is required when late checkout fee is charged")
    def on_submit(self):
        if self.status == "Approved" and money(self.fee_amount) > 0 and not self.waived_flag and self.folio and self.fee_item:
            post_charge_to_folio(self.folio, self.fee_item, self.fee_amount, source_doctype=self.doctype, source_name=self.name, description=f"Late checkout {self.name}", revenue_category="Late Checkout")
