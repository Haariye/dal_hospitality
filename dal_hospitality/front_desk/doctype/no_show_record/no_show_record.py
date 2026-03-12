import frappe
from frappe.model.document import Document
from dal_hospitality.utils import money

class NoShowRecord(Document):
    def validate(self):
        if not self.reservation: frappe.throw("Reservation is required")
        reservation = frappe.db.get_value("Reservation", self.reservation, ["property", "status"], as_dict=True)
        if reservation:
            self.property = reservation.property
            if reservation.status in ("Checked In", "In House", "Checked Out"): frappe.throw("Cannot create a no-show for a consumed reservation")
        if money(self.penalty_amount) < 0: frappe.throw("Penalty amount cannot be negative")
