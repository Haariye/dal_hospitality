import frappe
from frappe.model.document import Document
from dal_hospitality.utils import ensure_future_date, money, parse_json

class BanquetBooking(Document):
    def validate(self):
        ensure_future_date(self.start_datetime, self.end_datetime, "Start Datetime", "End Datetime")
        if self.pax_expected and self.pax_expected < 1: frappe.throw("Expected pax must be greater than zero")
        if self.package:
            package = frappe.db.get_value("Banquet Package", self.package, ["property", "base_rate", "included_services_json"], as_dict=True)
            if package:
                if package.property and self.property and package.property != self.property: frappe.throw("Banquet Package must belong to the same property")
                if not self.service_items:
                    for row in parse_json(package.included_services_json, fallback=[]): self.append("service_items", row)
                self.total_estimated_amount = money(package.base_rate)
        overlap = frappe.get_all("Banquet Booking", filters={"name": ["!=", self.name], "property": self.property, "hall_resource": self.hall_resource, "status": ["not in", ["Cancelled", "Closed"]], "start_datetime": ["<", self.end_datetime], "end_datetime": [">", self.start_datetime]}, pluck="name", limit=1)
        if self.hall_resource and overlap: frappe.throw(f"Hall resource is already booked in {overlap[0]}")
        line_total = sum(money(row.qty) * money(row.rate) for row in (self.service_items or []))
        self.total_estimated_amount = money(self.total_estimated_amount) + line_total
