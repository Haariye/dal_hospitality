import frappe
from frappe.model.document import Document

class RoomType(Document):
    def validate(self):
        if self.max_occupancy and self.base_capacity_adults and self.max_occupancy < self.base_capacity_adults: frappe.throw("Max Occupancy cannot be lower than base adult capacity")
        if self.default_rate_plan and self.property:
            plan_property = frappe.db.get_value("Rate Plan", self.default_rate_plan, "property")
            if plan_property and plan_property != self.property: frappe.throw("Default Rate Plan must belong to the same property")
