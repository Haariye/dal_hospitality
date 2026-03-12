import frappe
from frappe.model.document import Document
from frappe.utils import date_diff
from dal_hospitality.utils import ensure_future_date


class PreventiveMaintenancePlan(Document):
    def validate(self):
        pass
