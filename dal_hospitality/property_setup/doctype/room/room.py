import frappe
from frappe.model.document import Document

class Room(Document):
    def validate(self):
        if not self.room_name: self.room_name = self.room_number
        if self.status_sellable == "Occupied": self.physical_status = "Occupied"
        elif self.status_sellable in ("Sellable", "Not Ready", "Out of Order", "Out of Service") and self.physical_status == "Occupied": self.physical_status = "Vacant"
        if self.connected_room and self.connected_room == self.name: frappe.throw("Connected room cannot reference itself")
        if self.default_warehouse and self.property:
            company = frappe.db.get_value("Hotel Property", self.property, "company")
            wh_company = frappe.db.get_value("Warehouse", self.default_warehouse, "company")
            if company and wh_company and wh_company != company: frappe.throw("Default Warehouse must belong to the same company as the property")
