import frappe


def property_query_condition(user=None):
    user = user or frappe.session.user
    allowed = frappe.get_all("User Permission", filters={"user": user, "allow": "Hotel Property"}, pluck="for_value")
    if not allowed:
        return ""
    escaped = ", ".join([frappe.db.escape(x) for x in allowed])
    return f"property in ({escaped})"


def has_guest_id_permission(doc, user=None, ptype=None):
    user = user or frappe.session.user
    if user == "Administrator":
        return True
    roles = set(frappe.get_roles(user))
    allowed_roles = {"System Manager", "Hotel General Manager", "Front Office Manager", "Internal Auditor"}
    return bool(roles.intersection(allowed_roles))
