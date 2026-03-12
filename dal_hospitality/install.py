import frappe
from dal_hospitality.patches.v0_0_1.add_hotel_custom_fields import execute as create_custom_fields_patch
from dal_hospitality.patches.v0_0_1.bootstrap_workspaces import execute as bootstrap_workspaces_patch

def after_install():
    if not frappe.db.exists("Hotel Settings", "Hotel Settings"):
        frappe.get_doc({"doctype": "Hotel Settings"}).insert(ignore_permissions=True)
    create_custom_fields_patch(); bootstrap_workspaces_patch()
