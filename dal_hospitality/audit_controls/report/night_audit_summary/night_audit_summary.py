import frappe

def execute(filters=None):
    filters = filters or {}
    columns = [
        {"label": "Night Audit Run", "fieldname": "name", "fieldtype": "Link", "options": "Night Audit Run", "width": 160},
        {"label": "Property", "fieldname": "property", "fieldtype": "Link", "options": "Hotel Property", "width": 150},
        {"label": "Business Date", "fieldname": "business_date", "fieldtype": "Date", "width": 110},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 180},
        {"label": "Auditor", "fieldname": "auditor", "fieldtype": "Link", "options": "User", "width": 180},
        {"label": "Run Start", "fieldname": "run_start", "fieldtype": "Datetime", "width": 150},
        {"label": "Run End", "fieldname": "run_end", "fieldtype": "Datetime", "width": 150},
    ]
    query_filters = {}
    if filters.get('property'): query_filters['property'] = filters['property']
    if filters.get('business_date'): query_filters['business_date'] = filters['business_date']
    data = frappe.get_all('Night Audit Run', filters=query_filters, fields=['name', 'property', 'business_date', 'status', 'auditor', 'run_start', 'run_end'], order_by='business_date desc, modified desc')
    return columns, data
