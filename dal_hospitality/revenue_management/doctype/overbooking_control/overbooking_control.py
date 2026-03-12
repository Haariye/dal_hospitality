import frappe
from frappe.model.document import Document
from frappe.utils import date_diff
from dal_hospitality.utils import ensure_future_date


class OverbookingControl(Document):
    def validate(self):
        ensure_future_date(self.start_date, self.end_date)
