from dal_hospitality.services.pricing import calculate_reservation_pricing
from dal_hospitality.utils import log_hospitality_event


def on_submit(doc, method=None):
    calculate_reservation_pricing(doc.name)
    log_hospitality_event("Reservation", doc.name, "Reservation Submitted", property=doc.property)


def on_update_after_submit(doc, method=None):
    calculate_reservation_pricing(doc.name)
    log_hospitality_event("Reservation", doc.name, "Reservation Updated After Submit", property=doc.property)
