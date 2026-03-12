import frappe

def execute(filters=None):
    filters = filters or {}
    columns = [
        {"label": "Room", "fieldname": "room", "fieldtype": "Link", "options": "Room", "width": 120},
        {"label": "Property", "fieldname": "property", "fieldtype": "Link", "options": "Hotel Property", "width": 140},
        {"label": "Room Type", "fieldname": "room_type", "fieldtype": "Link", "options": "Room Type", "width": 130},
        {"label": "Sellable", "fieldname": "status_sellable", "fieldtype": "Data", "width": 110},
        {"label": "Physical", "fieldname": "physical_status", "fieldtype": "Data", "width": 110},
        {"label": "Housekeeping", "fieldname": "housekeeping_status", "fieldtype": "Data", "width": 120},
        {"label": "Maintenance", "fieldname": "maintenance_status", "fieldtype": "Data", "width": 120},
        {"label": "Default Warehouse", "fieldname": "default_warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 160},
    ]
    data = frappe.get_all('Room', filters={k: filters[k] for k in ('property', 'room_type', 'status_sellable') if filters.get(k)}, fields=['name as room', 'property', 'room_type', 'status_sellable', 'physical_status', 'housekeeping_status', 'maintenance_status', 'default_warehouse'], order_by='property asc, room_number asc')
    return columns, data
