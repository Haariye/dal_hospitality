import frappe
from frappe.model.document import Document
from dal_hospitality.utils import ensure_future_date

class TravelAgentContract(Document):
    def validate(self):
        if self.valid_from and self.valid_to: ensure_future_date(self.valid_from, self.valid_to, "Valid From", "Valid To")
        if self.rate_plan and not frappe.db.exists("Rate Plan", self.rate_plan): frappe.throw("Selected Rate Plan does not exist")
