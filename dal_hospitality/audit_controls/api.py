import frappe
from dal_hospitality.services.night_audit import run_basic_checks, create_night_audit_run


@frappe.whitelist()
def preview_night_audit(property_name, business_date):
    return run_basic_checks(property_name, business_date)


@frappe.whitelist()
def run_night_audit(property_name, business_date):
    return create_night_audit_run(property_name, business_date, auditor=frappe.session.user)
