import frappe

def execute(filters=None):
    filters = filters or {}
    columns = [
        {"label": "Room", "fieldname": "room", "fieldtype": "Link", "options": "Room", "width": 130},
        {"label": "Property", "fieldname": "property", "fieldtype": "Link", "options": "Hotel Property", "width": 140},
        {"label": "Room Type", "fieldname": "room_type", "fieldtype": "Link", "options": "Room Type", "width": 140},
        {"label": "Sellable Status", "fieldname": "status_sellable", "fieldtype": "Data", "width": 120},
        {"label": "Housekeeping", "fieldname": "housekeeping_status", "fieldtype": "Data", "width": 120},
        {"label": "Maintenance", "fieldname": "maintenance_status", "fieldtype": "Data", "width": 120},
        {"label": "Active Stay", "fieldname": "active_stay", "fieldtype": "Link", "options": "Guest Stay", "width": 150},
        {"label": "Reservation", "fieldname": "reservation", "fieldtype": "Link", "options": "Reservation", "width": 150},
    ]
    rooms = frappe.get_all('Room', filters={k: filters[k] for k in ('property', 'room_type') if filters.get(k)}, fields=['name as room', 'property', 'room_type', 'status_sellable', 'housekeeping_status', 'maintenance_status'], order_by='property asc, room_number asc')
    stay_map = {d.current_room: d for d in frappe.get_all('Guest Stay', filters={'status': ['in', ['Reserved', 'In House', 'Due Out']]}, fields=['name', 'current_room', 'reservation'])}
    for row in rooms:
        stay = stay_map.get(row.room)
        row['active_stay'] = stay.name if stay else None
        row['reservation'] = stay.reservation if stay else None
    return columns, rooms
