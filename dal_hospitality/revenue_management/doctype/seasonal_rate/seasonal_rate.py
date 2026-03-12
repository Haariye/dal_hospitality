import frappe
from frappe.model.document import Document
from dal_hospitality.utils import ensure_future_date

class SeasonalRate(Document):
    def validate(self):
        ensure_future_date(self.start_date, self.end_date, "Start Date", "End Date")
        overlaps = frappe.get_all("Seasonal Rate", filters={"rate_plan": self.rate_plan, "name": ["!=", self.name], "start_date": ["<=", self.end_date], "end_date": [">=", self.start_date]}, pluck="name", limit=1)
        if overlaps: frappe.throw(f"Seasonal Rate overlaps with existing entry {overlaps[0]}")
