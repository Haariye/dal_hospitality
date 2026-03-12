import frappe
from frappe.model.document import Document
from dal_hospitality.utils import require_value


class CheckInRecord(Document):
    def validate(self):
        require_value(self.reservation, "Reservation")
        if self.status == "Checked In" and not self.id_verified:
            frappe.throw("ID verification is required before check-in")
