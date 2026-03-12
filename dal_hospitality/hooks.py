app_name = "dal_hospitality"
app_title = "DAL Hospitality"
app_publisher = "OpenAI for Abdiazziz"
app_description = "Hotel + Restaurant Management for ERPNext with POS Awesome integration"
app_email = "abdi.hassan@dalmar.no"
app_license = "MIT"

required_apps = ["erpnext"]

fixtures = [
    {"dt": "Custom Field", "filters": [["module", "=", "DAL Hospitality"]]},
    {"dt": "Property Setter", "filters": [["module", "=", "DAL Hospitality"]]},
    {"dt": "Workflow", "filters": [["workflow_name", "like", "Hotel %"]]},
    {"dt": "Workspace", "filters": [["module", "=", "DAL Hospitality"]]},
]

app_include_css = ["/assets/dal_hospitality/css/dal_hospitality.css"]
app_include_js = ["/assets/dal_hospitality/js/dal_hospitality.js"]

scheduler_events = {
    "hourly": [
        "dal_hospitality.tasks.hourly.send_operational_alerts",
        "dal_hospitality.tasks.hourly.release_expired_holds",
    ],
    "daily": [
        "dal_hospitality.tasks.daily.prepare_arrivals",
        "dal_hospitality.tasks.daily.generate_housekeeping_tasks",
        "dal_hospitality.tasks.daily.send_daily_manager_reports",
    ],
}

doc_events = {
    "Reservation": {
        "validate": "dal_hospitality.front_desk.doctype.reservation.reservation.validate_reservation",
        "on_submit": "dal_hospitality.events.reservation.on_submit",
        "on_update_after_submit": "dal_hospitality.events.reservation.on_update_after_submit",
    },
    "Guest Folio": {
        "validate": "dal_hospitality.front_desk.doctype.guest_folio.guest_folio.validate_folio",
    },
    "Housekeeping Task": {
        "on_update": "dal_hospitality.events.housekeeping.on_update",
    },
    "Maintenance Ticket": {
        "on_update": "dal_hospitality.events.maintenance.on_update",
    },
    "POS Invoice": {
        "on_submit": "dal_hospitality.events.pos_invoice.on_submit",
        "on_cancel": "dal_hospitality.events.pos_invoice.on_cancel",
    },
    "Payment Entry": {
        "on_submit": "dal_hospitality.events.payment_entry.on_submit",
    },
}

permission_query_conditions = {
    "Room": "dal_hospitality.permissions.property_query_condition",
    "Reservation": "dal_hospitality.permissions.property_query_condition",
    "Guest Stay": "dal_hospitality.permissions.property_query_condition",
    "Guest Folio": "dal_hospitality.permissions.property_query_condition",
}

has_permission = {
    "Guest ID Verification": "dal_hospitality.permissions.has_guest_id_permission",
}

override_whitelisted_methods = {}

after_install = "dal_hospitality.install.after_install"
