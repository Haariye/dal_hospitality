import frappe
from frappe.model.document import Document
from dal_hospitality.utils import money

class CorporateAccount(Document):
    def validate(self):
        if not self.customer: frappe.throw("Customer is required")
        if money(self.credit_limit) < 0: frappe.throw("Credit Limit cannot be negative")
