import frappe

def execute(filters=None):
    filters = filters or {}
    columns = [
        {"label": "Folio", "fieldname": "folio", "fieldtype": "Link", "options": "Guest Folio", "width": 160},
        {"label": "Property", "fieldname": "property", "fieldtype": "Link", "options": "Hotel Property", "width": 150},
        {"label": "Guest Stay", "fieldname": "guest_stay", "fieldtype": "Link", "options": "Guest Stay", "width": 150},
        {"label": "Reservation", "fieldname": "reservation", "fieldtype": "Link", "options": "Reservation", "width": 150},
        {"label": "Bill To Customer", "fieldname": "bill_to_customer", "fieldtype": "Link", "options": "Customer", "width": 180},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 130},
        {"label": "Current Balance", "fieldname": "current_balance", "fieldtype": "Currency", "width": 130},
        {"label": "Settled Amount", "fieldname": "settled_amount", "fieldtype": "Currency", "width": 130},
    ]
    query_filters = {}
    if filters.get('property'): query_filters['property'] = filters['property']
    if filters.get('status'): query_filters['status'] = filters['status']
    data = frappe.get_all('Guest Folio', filters=query_filters, fields=['name as folio', 'property', 'guest_stay', 'reservation', 'bill_to_customer', 'status', 'current_balance', 'settled_amount'], order_by='current_balance desc, modified desc')
    return columns, data
