from frappe import _


def get_data():
    return [
        {
            "module_name": "DAL Hospitality",
            "category": "Modules",
            "label": _("DAL Hospitality"),
            "color": "blue",
            "icon": "fa fa-bed",
            "type": "module",
            "description": _("Hotel and restaurant operations"),
        }
    ]
